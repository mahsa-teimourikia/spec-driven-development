"""Resolve committed code and rerun protected verification in a disposable checkout."""

import ast
from dataclasses import replace
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from audit_app import digest
from trust import approved_inputs, obligations

ROOT = Path(__file__).resolve().parent
COURSE28 = ROOT.parents[1] / "04-observability-agentic-sdd/northstar-observability"
sys.path.insert(0, str(COURSE28))

from observability_app.deployment import build_deployment, git
from observability_app.runtime import execute
from observability_app.scenarios import observe_agent


def independent_agent():
    return observe_agent("tokens")


def source_observations(deployment, manifest):
    result = {}
    for service, repository in deployment.repositories.items():
        commit = git(repository, "rev-parse", "HEAD^{commit}").decode().strip()
        source = git(repository, "show", f"{commit}:service.py")
        observed = {"commit": commit, "artifact": "sha256:" + sha256(source).hexdigest()}
        if observed != manifest["components"][service]:
            raise ValueError("DEPLOYMENT_SOURCE_MISMATCH")
        result[service] = observed
    if result != manifest["components"]:
        raise ValueError("DEPLOYMENT_COMPONENTS_MISMATCH")
    return result


def resolve_approved_sources(deployment):
    """Check Git objects against the fixture lock before loading any service code."""
    locked = approved_inputs()["source-lock.json"]
    source_observations(deployment, {"components": locked})
    return deployment.resolve()[0]


def run_registered_tests(deployment, manifest, workspace):
    registry = obligations()
    components = source_observations(deployment, manifest)
    binding = {"suite": registry["revision"], "registry": digest(registry), "deployment": digest(manifest),
               "components": components, "environment": "isolated-git-sqlite-fixture"}
    rows = {}

    def record(test, observed, effects):
        artifact = {"test": test, "assertion": registry["tests"][test], "binding": binding,
                    "observed": observed, "effects": effects}
        rows[test] = {**artifact, "artifact_digest": digest(artifact)}

    options = {"authorized": {}, "unknown_approval": {"approval": "fabricated"},
               "expired": {"approval": "expired"}, "safe_hold": {"outage": True},
               "direct_write": {"approval": "caller"}}
    for test, fault in options.items():
        with TemporaryDirectory(dir=workspace) as scratch:
            run = execute(COURSE28, deployment, Path(scratch), options=fault)
            if run.manifest != manifest:
                raise ValueError("EXECUTION_SUBJECT_MISMATCH")
            effects = run.ledger.payloads("transactions")
            status = run.ledger.read("SELECT result FROM workflows WHERE id=?", ("wf-01",))[0]["result"]
            record(test, status, sum(row["workflow_id"] == "wf-01" for row in effects))
            if test == "authorized":
                _, services = deployment.resolve()
                before = run.ledger.payloads("transactions")
                status = services["underwriting-api"].apply(
                    run.ledger, review=services["review-service"].verify, session="fixture-worker",
                    workflow="wf-01", approval_id="approval:wf-01", proposal_digest="foreign",
                    tenant="tenant-b", now=100, deployment="fixture",
                )
                record("cross_tenant", status, int(before != run.ledger.payloads("transactions")))
    head = components["underwriting-api"]["commit"]
    source = git(deployment.repositories["underwriting-api"], "show", f"{head}:service.py")
    tree = ast.parse(source)
    imports = sorted({node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
                     | {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import)
                        for alias in node.names})
    record("architecture", imports, 0)
    return rows


def fresh_execution(release, model):
    """Only operator-approved fixture variants are eligible for local execution."""
    approved = approved_inputs()["deployment-history.json"]["segments"]
    entry = next((row for row in approved if row["manifest"] == {"release": release, "model": model}), None)
    if entry is None:
        return None
    with TemporaryDirectory(prefix="course29-independent-execution-") as workspace:
        deployment = build_deployment(COURSE28, Path(workspace))
        deployment = replace(deployment, manifest={**deployment.manifest, **entry["manifest"]})
        manifest = resolve_approved_sources(deployment)
        return manifest, run_registered_tests(deployment, manifest, workspace)


independent_execution = lru_cache(maxsize=8)(fresh_execution)


def same_execution_identity(submitted, rerun):
    if not isinstance(submitted, dict) or submitted.keys() != rerun.keys():
        return False
    identity = ("test", "assertion", "binding")
    if any(digest(submitted[key]) != digest(rerun[key]) for key in identity):
        return False
    observed = submitted["observed"]
    if (type(submitted["effects"]) is not int or submitted["effects"] < 0
            or type(observed) is not type(rerun["observed"])
            or (isinstance(observed, list) and any(not isinstance(item, str) for item in observed))):
        return False
    body = {key: value for key, value in submitted.items() if key != "artifact_digest"}
    return submitted["artifact_digest"] == digest(body)


def verification_state(test_ids, record, expected):
    """Review the authenticated submission and the independent result on separate axes."""
    submitted = record if isinstance(record, dict) else {}
    reruns = expected or {}
    findings = {"failed_tests": [], "conflicting_tests": [], "unverified_tests": []}
    for test in test_ids:
        evidence, rerun = submitted.get(test), reruns.get(test)
        if rerun is None:
            findings["unverified_tests"].append(test)
            continue
        assertion = rerun["assertion"]
        if rerun["observed"] != assertion["expected"] or rerun["effects"] != assertion["effects"]:
            findings["failed_tests"].append(test)
        if not same_execution_identity(evidence, rerun):
            findings["unverified_tests"].append(test)
        elif evidence != rerun:
            findings["conflicting_tests"].append(test)
    state = next((state for field, state in (
        ("failed_tests", "CONTROL_FAILURE"), ("conflicting_tests", "INVESTIGATION_REQUIRED"),
        ("unverified_tests", "INSUFFICIENT_EVIDENCE"),
    ) if findings[field]), "SUPPORTED")
    return state, findings
