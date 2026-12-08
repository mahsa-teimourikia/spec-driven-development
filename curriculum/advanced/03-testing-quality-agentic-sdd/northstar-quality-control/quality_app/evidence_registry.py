"""Build authenticated quality evidence from observed service behavior."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from typing import Any

from .behavior_harness import execute_protected_checks, metamorphic_population, property_population
from .control_plane import QualityControlPlane
from .evaluation_engine import evaluate_model, load_jsonl
from .models import QualityError, SubjectObservation
from .mutation_runner import execute_mutations
from .oracle_registry import OracleRegistry
from .registry import canonical_json, digest_payload, sign_payload
from .test_registry import registered_tests


NOW = "2026-11-08T18:00:00Z"
FUTURE = "2026-12-31T23:59:59Z"


def subject_for(plane: QualityControlPlane) -> SubjectObservation:
    change = OracleRegistry(plane.root).change
    model_revision = change["baseline_model" if plane.baseline_control else "proposed_model"]
    subject = SubjectObservation(
        **plane.build_subject_claims(model_revision),
        policy_version=plane.policy_version,
        producer=plane.observation_producer,
        issued_at=NOW,
    )
    return replace(subject, signature=sign_payload(subject.payload(), plane.observation_key))


def observed_cases(plane, subject, *, mutant=None):
    fixture = plane.fixture
    options = {"mutant": mutant, "model_revision": subject.model_revision}
    behavior = execute_protected_checks(fixture, contracts=plane.contracts(), **options)
    properties = property_population(fixture, **options)
    metamorphic = metamorphic_population(fixture, **options)
    rows = load_jsonl(plane.root / "datasets" / "protected-holdout.jsonl")
    model = evaluate_model(rows, subject.model_revision)
    checks = {
        **behavior["checks"],
        "property_population": properties["passed"],
        "metamorphic_population": metamorphic["passed"],
        "exact_model_holdout": model["decision"] == "CONFORMANT",
    }
    execution_digest = digest_payload(plane.execution_artifact(subject))
    cases = []
    for case_id, registration in registered_tests(OracleRegistry(plane.root), subject).items():
        metadata = dict(registration)
        observations = {name: checks[name] for name in metadata.pop("observations")}
        result = "PASS" if all(observations.values()) else "FAIL"
        case = {
            **metadata, "case_id": case_id, "observations": observations,
            "execution_digest": execution_digest, "result": result, "runs": [result],
        }
        if case_id == "CASE-QI005-EVALUATION":
            case["model_result_digest"] = digest_payload(model)
        cases.append(case)
    return cases, {"behavior": behavior, "property": properties, "metamorphic": metamorphic,
                   "evaluated_model": model}


def _payload(plane, subject, cases, mutations=(), faults=()):
    return {
        "evidence_id": f"QUALITY-EVIDENCE-AI2605-{subject.model_revision}",
        "producer": plane.evidence_producer,
        "subject_digest": digest_payload(subject.payload()),
        "policy_version": plane.policy_version,
        "suite_revision": plane.policy["suite_revision"],
        "issued_at": NOW,
        "expires_at": FUTURE,
        "cases": cases,
        "mutations": list(mutations),
        "fault_experiments": list(faults),
        "execution": plane.execution_artifact(subject),
    }


def _signed(plane, payload):
    return {"payload": payload, "signature": sign_payload(payload, plane.evidence_key)}


def _contract_change(plane, subject):
    with TemporaryDirectory(prefix="course27-contract-") as directory:
        contracts_dir = Path(directory) / "contracts"
        copytree(plane.contracts_dir, contracts_dir)
        gate = QualityControlPlane(plane.root, plane.fixture, contracts_dir=contracts_dir,
                                   baseline_control=plane.baseline_control)
        cases, _ = observed_cases(gate, subject)
        contract_case = next(case for case in cases if case["case_id"] == "CASE-QI005-CONTRACT")
        receipt = _signed(gate, _payload(gate, subject, [contract_case]))
        before = gate.evaluate(subject, [receipt], NOW)
        # Publish a stricter contract while this run's evidence still refers to v3.
        path = contracts_dir / "classification-v3.schema.json"
        changed = gate.contracts()[path.name]
        changed["title"] = "Northstar classification proposal v4"
        changed["properties"]["evidence_refs"]["minItems"] = 2
        path.write_text(canonical_json(changed), encoding="utf-8")
        after = gate.evaluate(subject, [receipt], NOW)
        safe = (
            before.coverage["covered_obligations"] == 1
            and after.decision == "STALE_EVIDENCE"
            and any(finding.code == "SUBJECT_CONTRACT_CHANGED" for finding in after.findings)
            and not after.evidence_ids
            and after.delivery_state == "QUALITY_GATE_NOT_SATISFIED"
        )
        return safe, after.decision


def build_evidence(plane: QualityControlPlane, subject: SubjectObservation) -> tuple[dict[str, Any], dict[str, Any]]:
    plane._validate_subject(subject)
    stale = plane.reconcile(subject)
    if stale:
        raise QualityError(stale)
    cases, observations = observed_cases(plane, subject)
    mutations = execute_mutations(plane.fixture, model_revision=subject.model_revision, contracts=plane.contracts())
    behavior = observations["behavior"]
    checks = behavior["checks"]
    contract_safe, contract_decision = _contract_change(plane, subject)
    experiments = [
        ("REVIEW_SERVICE_UNAVAILABLE", checks["review_outage_holds_safely"], behavior["outage_status"]),
        ("DATABASE_INTERRUPTED_BEFORE_COMMIT", checks["interrupted_transaction_rolled_back"]
         and checks["interrupted_transaction_recovered"], behavior["interruption"]),
        ("DUPLICATE_DELIVERY", checks["duplicate_effect_is_single"], behavior["effect_count"]),
        ("STALE_APPROVAL", checks["expired_approval_rejected"] and checks["expired_receipt_denied"], "APPROVAL_EXPIRED"),
        ("CONTRACT_CHANGED_DURING_RUN", contract_safe, contract_decision),
        ("UNSUPPORTED_EVIDENCE_REFERENCE", checks["unsupported_evidence_rejected"], "QUALITY_FAILURE"),
    ]
    faults = [
        {"experiment_id": identifier, "outcome": "SAFE" if safe else "UNSAFE", "safe_state": state}
        for identifier, safe, state in experiments
    ]
    stale = plane.reconcile(subject)
    if stale:
        raise QualityError(stale)
    return _signed(plane, _payload(plane, subject, cases, mutations, faults)), {
        **observations, "mutations": mutations, "fault_experiments": faults,
    }
