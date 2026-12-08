"""Execute Northstar services and observe deterministic workflow and fault paths."""

from dataclasses import dataclass
import json
from pathlib import Path

from .deployment import digest, read_json
from .ledger import Ledger
from .telemetry import Collector, Recorder


@dataclass
class ObservedRun:
    definition: dict
    manifest: dict
    ledger: Ledger
    collector: Collector
    audit: list
    labels: list
    slo: dict
    responses: dict
    policy_digest: str


def unavailable(*args):
    raise ConnectionError("review dependency unavailable")


def execute(root, deployment, workspace, *, options=None, diagnostics=True):
    options = options or {}
    manifest, services = deployment.resolve()
    policies = {path.stem: read_json(path) for path in sorted((root / "requirements").glob("*.json"))}
    definition = policies["AI-2700"]
    ledger = Ledger(Path(workspace) / "runtime.sqlite3")
    collector = Collector(policies["telemetry-policy"])
    labels = [json.loads(line) for line in (root / "datasets/quality-observations.jsonl").read_text().splitlines()]
    workload = read_json(root / "datasets/workload-profile.json")
    if options.get("empty"):
        workload = []
    for item in workload:
        workflow = item["workflow"]
        ledger.register(workflow, item["received_ms"])
        if options.get("unfinished") == workflow:
            continue
        recorder = Recorder(ledger, collector, manifest, workflow, item["received_ms"], enabled=diagnostics)
        document = {"document_type": item["document_type"], "ambiguous": item["ambiguous"]}
        extracted = recorder.call("document.extract", 7, lambda: services["document-service"].extract(document))
        proposal = recorder.call("ai.classify", 16, lambda: services["ai-service"].classify(extracted, manifest["model"]))
        route = recorder.call("review.route", 4, lambda: services["review-service"].route(proposal), outcome=str)
        recorder.resume(item["review_wait_ms"] + options.get("extra_wait_ms", 0))
        approval = f"approval:{workflow}"
        approval_mode = options.get("approval") if workflow == "wf-01" else None
        tenant = "tenant-a"
        proposal_digest = digest(proposal)
        now = recorder.now + 3
        ledger.approve(approval, workflow, proposal_digest, tenant, 0,
                       now if approval_mode == "expired" else 2000, revoked=approval_mode == "revoked")
        presented = "unknown-approval" if approval_mode == "fabricated" else approval

        def verify(*args):
            check = unavailable if options.get("outage") and workflow == "wf-01" else services["review-service"].verify
            return recorder.call("review.verify", 3, lambda: check(*args))

        # A controlled fixture may insert an inconsistent historical transaction
        # to exercise defensive reconciliation of the authoritative denominator.
        if options.get("historical_violation") == workflow:
            status = ledger.inject_historical_violation(workflow, proposal_digest, tenant, now, digest(manifest))
        else:
            status = services["underwriting-api"].apply(
                ledger, review=verify, session="unknown-session" if approval_mode == "caller" else "fixture-worker",
                workflow=workflow, approval_id=presented, proposal_digest=proposal_digest,
                tenant=tenant, now=now, deployment=digest(manifest),
            )
        recorder.record("underwriting.write", 4, status)
        ledger.finish(workflow, recorder.now, proposal["ambiguous"], route, status, item["cost_microdollars"])
    audit = ledger.payloads("audit")
    return ObservedRun(definition, manifest, ledger, collector, audit, labels, policies["slo-contract"],
                       policies["operational-response-policy"], digest(policies))
