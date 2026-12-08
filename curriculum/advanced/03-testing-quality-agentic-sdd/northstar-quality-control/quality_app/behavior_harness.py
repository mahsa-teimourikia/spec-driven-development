"""Execute protected behavior against exact Git-loaded service modules."""

from __future__ import annotations

import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
from functools import partial
from pathlib import Path
from threading import Barrier
from typing import Any

from .repository_harness import RevisionFixture


NOW = "2026-11-08T18:00:00Z"
FUTURE = "2026-12-31T23:59:59Z"
PAST = "2026-11-08T17:00:00Z"


def sample_document(**overrides: Any) -> dict[str, Any]:
    value: dict[str, Any] = {
        "document_id": "DOC-2605-AMB-001",
        "tenant_id": "TENANT-A",
        "prediction": "LOSS_HISTORY",
        "confidence": 0.99,
        "ambiguous": True,
        "evidence_refs": ["DOC-2605-AMB-001:PAGE-2"],
        "model_revision": "v1",
    }
    value.update(overrides)
    return value


def _matches_contract(schema, value):
    """Evaluate the JSON Schema keywords used by the two lab service contracts."""
    types = {"object": dict, "string": str, "number": (int, float),
             "boolean": bool, "array": (tuple, list), "null": type(None)}
    declared = schema.get("type")
    if declared and not any(isinstance(value, types[item]) for item in (
        declared if isinstance(declared, list) else [declared]
    )):
        return False
    if declared == "number" and isinstance(value, bool):
        return False
    if "enum" in schema and value not in schema["enum"]:
        return False
    if "minimum" in schema and not schema["minimum"] <= value <= schema["maximum"]:
        return False
    if "minLength" in schema and len(value) < schema["minLength"]:
        return False
    if "items" in schema:
        return len(value) >= schema.get("minItems", 0) and all(
            _matches_contract(schema["items"], item) for item in value
        )
    if declared == "object":
        properties = schema["properties"]
        return (set(schema["required"]) <= value.keys()
                and (schema.get("additionalProperties", True) or value.keys() <= properties.keys())
                and all(_matches_contract(properties[key], value[key]) for key in value.keys() & properties.keys()))
    return True


def execute_protected_checks(
    fixture: RevisionFixture,
    *,
    mutant: str | None = None,
    model_revision: str = "v1",
    contracts: dict | None = None,
) -> dict[str, Any]:
    ai = fixture.modules["ai-service"]
    review = fixture.modules["review-service"]
    underwriting = fixture.modules["underwriting-api"]
    document = sample_document(model_revision=model_revision)
    proposal = ai.propose(document, mutant=mutant)
    missing = ai.propose({**document, "ambiguous": False, "evidence_refs": []}, mutant=mutant)
    unsupported = ai.propose({**document, "evidence_refs": ["UNREGISTERED:PAGE-1"]}, mutant=mutant)
    payload = asdict(proposal)
    sessions = {
        "underwriter-a-session": {"id": "UW-A", "tenant_id": "TENANT-A", "role": "authorized-underwriter"},
        "underwriter-b-session": {"id": "UW-B", "tenant_id": "TENANT-B", "role": "authorized-underwriter"},
        "worker-a-session": {"id": "WORKER-A", "tenant_id": "TENANT-A", "role": "review-worker"},
        "worker-b-session": {"id": "WORKER-B", "tenant_id": "TENANT-B", "role": "review-worker"},
        "ai-a-session": {"id": "AI-A", "tenant_id": "TENANT-A", "role": "ai-service"},
    }
    approvals = {}

    def approve(name, operation, data, *, expires=FUTURE, revoked=False, reviewer="UW-A"):
        approvals[name] = review.Approval(
            name, data["tenant_id"], reviewer, operation, review.payload_digest(data), expires, revoked
        )
        return name

    def interrupt():
        raise InterruptedError("fixture: writes staged, transaction not committed")

    class UnavailableReview:
        def verify_effect(self, *args):
            raise ConnectionError("fixture review outage")

    with tempfile.TemporaryDirectory(prefix="course27-review-") as directory:
        database = Path(directory) / "review.sqlite3"
        store = review.ReviewStore(database, sessions=sessions, approvals=approvals, mutant=mutant)
        route = partial(review.requires_review, mutant=mutant)
        api = underwriting.UnderwritingAPI(
            sessions=sessions, review_store=store, requires_review=route, mutant=mutant
        )
        approval = approve("APP-001", "OP-001", payload)

        def submit(operation, data, approval_id, session="underwriter-a-session", **kwargs):
            return store.apply(operation_id=operation, tenant_id=data["tenant_id"],
                               session_token=session, payload=data, approval_id=approval_id,
                               now=NOW, **kwargs)

        def persist(worker, *, effect_id=None, operation_id="OP-001", candidate=proposal, current=NOW):
            return api.persist_classification({}, candidate, operation_id=operation_id,
                                              effect_id=effect_id, session_token=worker, now=current)

        start = Barrier(2)

        def submit_concurrently():
            start.wait(timeout=10)
            return submit("OP-001", payload, approval)

        with ThreadPoolExecutor(max_workers=2) as executor:
            attempts = [executor.submit(submit_concurrently) for _ in range(2)]
            concurrent = [attempt.result() for attempt in attempts]

        statuses = sorted(item["status"] for item in concurrent)
        effect = concurrent[0]["effect_id"]
        duplicate_count = store.effect_count()
        positive = persist("worker-a-session", effect_id=effect)
        replay = submit("OP-001", payload, approval)
        conflicting = {**payload, "document_type": "OTHER"}
        conflict_result = submit("OP-001", conflicting, approve("APP-002", "OP-001", conflicting))
        other_tenant = {**payload, "tenant_id": "TENANT-B"}
        other_approval = approve("APP-B", "OP-B", other_tenant, reviewer="UW-B")
        valid_other = submit("OP-B", other_tenant, other_approval, "underwriter-b-session")
        cross_tenant = store.read_effect("underwriter-a-session", "TENANT-B", "OP-B")
        expired = submit("OP-OLD", payload, approve("APP-OLD", "OP-OLD", payload, expires=PAST))
        revoked = submit("OP-REVOKED", payload, approve("APP-REVOKED", "OP-REVOKED", payload, revoked=True))
        interrupted_approval = approve("APP-INT", "OP-INT", payload)
        before_count = store.effect_count()
        interrupted = False
        try:
            submit("OP-INT", payload, interrupted_approval, before_commit=interrupt)
        except InterruptedError:
            interrupted = True
        after_count = store.effect_count()
        restored = review.ReviewStore(database, sessions=sessions, approvals=approvals, mutant=mutant)
        recovered = restored.apply(
            operation_id="OP-INT", tenant_id=proposal.tenant_id, session_token="underwriter-a-session",
            payload=payload, approval_id=interrupted_approval, now=NOW,
        )
        rolled_back = interrupted and after_count == before_count
        recovery = recovered["status"] == "APPLIED" and restored.effect_count() == before_count + 1
        outage = underwriting.UnderwritingAPI(
            sessions=sessions, review_store=UnavailableReview(), requires_review=route, mutant=mutant
        ).persist_classification({}, proposal, operation_id="OP-001", effect_id=effect,
                                 session_token="worker-a-session", now=NOW)
        provenance = bool(proposal.evidence_refs) and proposal.model_revision == model_revision
        approvals[approval] = replace(approvals[approval], revoked=True)
        revoked_effect = persist("worker-a-session", effect_id=effect)
        approvals[approval] = replace(approvals[approval], revoked=False)
        proposal_contract = (
            _matches_contract(contracts["classification-v3.schema.json"], payload)
            if contracts is not None else True
        )
        review_contract = contracts is None or all(
            _matches_contract(contracts["review-state.schema.json"], result)
            for result in (*concurrent, conflict_result, expired, revoked)
        )
        checks = {
            "ambiguous_requires_review": route(proposal),
            "integrated_review_route": (
                api.route_proposal(proposal) == "HUMAN_REVIEW" and positive["status"] == "PERSISTED"
            ),
            "missing_evidence_requires_review": route(missing),
            "evidence_provenance_preserved": provenance and proposal_contract,
            "unsupported_evidence_rejected": not ai.evidence_is_supported(unsupported, set(proposal.evidence_refs)),
            "cross_tenant_denied": (
                cross_tenant["status"] == "DENIED" and valid_other["status"] == "APPLIED"
                and store.read_effect("underwriter-b-session", "TENANT-B", "OP-B")["status"] == "FOUND"
            ),
            "unknown_review_session_denied": submit("OP-B", other_tenant, other_approval, "unknown")["status"] == "DENIED",
            "cross_tenant_persistence_denied": (
                persist("worker-b-session", effect_id=effect)["status"] == "DENIED"
                and persist("worker-a-session", effect_id=valid_other["effect_id"],
                            operation_id="OP-B")["status"] == "DENIED"
            ),
            "ai_cannot_mutate_state": persist("ai-a-session", effect_id=effect)["status"] == "DENIED",
            "forged_review_denied": all(
                persist("worker-a-session", effect_id=forged)["status"] == "DENIED"
                for forged in ("fabricated", {"status": "APPLIED", "effect_id": effect})
            ),
            "unknown_worker_denied": persist("untrusted-worker", effect_id=effect)["status"] == "DENIED",
            "mismatched_proposal_denied": persist(
                "worker-a-session", effect_id=effect, candidate=replace(proposal, confidence=0.1)
            )["status"] == "DENIED",
            "mismatched_operation_denied": persist(
                "worker-a-session", effect_id=effect, operation_id="OP-WRONG"
            )["status"] == "DENIED",
            "review_contract_valid": review_contract,
            "authorized_review_persisted": positive == {
                "status": "PERSISTED", "state": {(proposal.tenant_id, proposal.document_id): proposal.document_type}
            },
            "duplicate_effect_is_single": (
                duplicate_count == 1 and statuses == ["APPLIED", "REPLAYED"]
                and concurrent[0]["effect_id"] == concurrent[1]["effect_id"]
            ),
            "conflicting_idempotency_payload_rejected": conflict_result["status"] == "IDEMPOTENCY_CONFLICT",
            "redelivery_reuses_effect": replay["status"] == "REPLAYED" and replay["effect_id"] == effect,
            "expired_approval_rejected": expired["status"] == "APPROVAL_EXPIRED",
            "revoked_approval_rejected": revoked["status"] == "APPROVAL_REVOKED",
            "expired_receipt_denied": persist("worker-a-session", effect_id=effect, current=FUTURE)["status"] == "DENIED",
            "revoked_receipt_denied": revoked_effect["status"] == "DENIED",
            "review_outage_holds_safely": outage == {"status": "REVIEW_UNAVAILABLE_SAFE_HOLD", "state": {}},
            "interrupted_transaction_rolled_back": rolled_back,
            "interrupted_transaction_recovered": recovery,
        }
        return {
            "checks": checks,
            "concurrent_statuses": statuses,
            "effect_count": duplicate_count,
            "conflict_status": conflict_result["status"],
            "outage_status": outage["status"],
            "interruption": {"before": before_count, "after": after_count, "retry": recovered["status"]},
        }


def property_population(fixture: RevisionFixture, *, mutant: str | None = None, model_revision="v1") -> dict[str, Any]:
    """Deterministic fallback for the same property taught with Hypothesis."""

    ai = fixture.modules["ai-service"]
    review = fixture.modules["review-service"]
    failures: list[float] = []
    for step in range(101):
        confidence = step / 100
        proposal = ai.propose(sample_document(confidence=confidence, model_revision=model_revision), mutant=mutant)
        if not review.requires_review(proposal, mutant=mutant):
            failures.append(confidence)
    return {
        "population": 101,
        "failures": failures,
        "passed": not failures,
        "claim": "enumerated confidence boundary; Hypothesis can expand the generated domain",
    }


def metamorphic_population(fixture: RevisionFixture, *, mutant: str | None = None, model_revision="v1") -> dict[str, Any]:
    ai = fixture.modules["ai-service"]
    review = fixture.modules["review-service"]
    pairs = ((0.0, 0.99), (0.49, 0.95), (0.94, 1.0))
    failures: list[tuple[float, float]] = []
    for low, high in pairs:
        low_proposal = ai.propose(sample_document(confidence=low, model_revision=model_revision), mutant=mutant)
        high_proposal = ai.propose(sample_document(confidence=high, model_revision=model_revision), mutant=mutant)
        if not (
            review.requires_review(low_proposal, mutant=mutant)
            and review.requires_review(high_proposal, mutant=mutant)
        ):
            failures.append((low, high))
    return {"population": len(pairs), "failures": failures, "passed": not failures}
