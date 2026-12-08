"""Evaluate an operational window and sign an exactly bound training receipt."""

import hashlib
import hmac
from pathlib import Path

from .deployment import canonical, digest
from .metrics import dashboard, quality, ratio
from .telemetry import reconcile_traces


# Public fixture key. A real verifier would use independently managed key material.
TRAINING_KEY = b"northstar-course-28-public-training-key"


def reconcile_audit(ledger, transactions, events):
    authoritative = {row["transaction_id"]: row for row in transactions}
    matched, conflicts, violations = set(), set(), set()
    for event in events:
        key = event.get("transaction_id")
        if key not in authoritative or event != authoritative[key]:
            conflicts.add(str(key))
        else:
            matched.add(key)
    verified = set()
    for key, tx in authoritative.items():
        if not ledger.valid_approval(tx["approval_id"], tx["workflow_id"], tx["proposal_digest"],
                                     tx["tenant"], tx["committed_ms"]):
            violations.add(key)
        elif key in matched and key not in conflicts:
            verified.add(key)
    return matched, conflicts, violations, verified


def _signature(payload):
    return hmac.new(TRAINING_KEY, canonical(payload), hashlib.sha256).hexdigest()


def evaluator_digest():
    return digest({name: (Path(__file__).parent / name).read_text(encoding="utf-8")
                   for name in ("assurance.py", "metrics.py", "telemetry.py", "ledger.py")})


def check_receipt(receipt, *, manifest, policy_digest, now_ms):
    try:
        payload = receipt["payload"]
        signed = hmac.compare_digest(receipt["signature"], _signature(payload))
    except (KeyError, TypeError, ValueError):
        return "INSUFFICIENT_EVIDENCE"
    if not signed:
        return "INSUFFICIENT_EVIDENCE"
    if (payload.get("deployment") != digest(manifest) or payload.get("policy") != policy_digest
            or payload.get("evaluator") != evaluator_digest()):
        return "STALE_EVIDENCE"
    try:
        start, end = payload["window"]
        valid_window = start < end <= now_ms < payload["expires_ms"]
    except (KeyError, TypeError, ValueError):
        return "INSUFFICIENT_EVIDENCE"
    return payload["decision"] if valid_window else "STALE_EVIDENCE"


def assess(run, active_manifest=None):
    manifest = run.manifest
    active_manifest = active_manifest or manifest
    window = run.definition["window"]
    start, end = window["start_ms"], window["end_ms"]
    if type(start) is not int or type(end) is not int or start >= end:
        raise ValueError("invalid measurement window")
    ledger = run.ledger
    workflows = ledger.read("SELECT * FROM workflows WHERE received >= ? AND received < ? ORDER BY id", (start, end))
    scoped_ids = {row["id"] for row in workflows}
    workflows = [
        {**row, "finished": None, "result": None}
        if row["finished"] is not None and row["finished"] >= end else row
        for row in workflows
    ]
    txs = [row for row in ledger.payloads("transactions") if start <= row["committed_ms"] < end]
    tx_ids = {row["transaction_id"] for row in txs}
    events = [row for row in run.audit if row.get("transaction_id") in tx_ids
              or (type(row.get("committed_ms")) is int and start <= row["committed_ms"] < end)]
    matched, conflicts, violations, verified = reconcile_audit(ledger, txs, events)
    expected_spans = [r for r in ledger.payloads("census") if r["workflow_id"] in scoped_ids
                      and r["start_ms"] + r["duration_ms"] <= end]
    span_ids = {row["span_id"] for row in expected_spans}
    observed_spans = [r for r in run.collector.events if r.get("span_id") in span_ids
                      or start <= r["start_ms"] and r["start_ms"] + r["duration_ms"] <= end]
    trace = reconcile_traces(expected_spans, observed_spans)
    labels = [row for row in run.labels if row["workflow"] in scoped_ids]
    ai_quality = quality(labels, manifest["model"], run.slo)
    bypasses = sorted(row["id"] for row in workflows if row["ambiguous"] and row["route"] != "HUMAN_REVIEW")
    workflow_by_id = {row["id"]: row for row in workflows}
    inconsistent_outcomes = any(
        tx["workflow_id"] in workflow_by_id and workflow_by_id[tx["workflow_id"]]["result"] != "COMMITTED"
        and workflow_by_id[tx["workflow_id"]]["finished"] is not None for tx in txs
    )
    missing_transactions = {row["id"] for row in workflows if row["result"] == "COMMITTED"} - {
        tx["workflow_id"] for tx in txs
    }
    if (digest(active_manifest) != digest(manifest)
            or any(row["deployment_digest"] != digest(manifest) for row in txs)):
        decision = "STALE_EVIDENCE"
    elif violations or bypasses or inconsistent_outcomes:
        decision = "CONTROL_VIOLATION"
    elif conflicts:
        decision = "INVESTIGATION_REQUIRED"
    elif not workflows or missing_transactions or len(matched) != len(txs) or not ai_quality["sufficient"] or any(
        row["finished"] is None or row["finished"] >= end for row in workflows
    ):
        decision = "INSUFFICIENT_EVIDENCE"
    elif ai_quality["degraded"]:
        decision = "QUALITY_DEGRADATION"
    else:
        decision = "CONFORMANT_WITHIN_OBSERVED_SCOPE"
    measured = dashboard(workflows, txs, verified, labels, manifest["model"], run.slo)
    decision_owner, action = run.responses["routes"][decision]
    report = {
        "decision": decision, "trace": trace, "privacy_rejections": run.collector.rejected,
        "audit": {"coverage": ratio(len(matched - conflicts), len(txs)),
                  "authorization": ratio(len(verified), len(txs)), "conflicts": sorted(conflicts),
                  "violations": sorted(violations)},
        "review_bypasses": bypasses, "quality": ai_quality, "dashboard": measured,
        "response": {"owner": decision_owner, "recommendation": action, "execution_authorized": False},
        "slo_owner": run.slo["owner"],
    }
    payload = {
        "producer": "northstar-training-verifier", "deployment": digest(manifest),
        "policy": run.policy_digest, "window": [start, end], "expires_ms": end + 500,
        "ledger": digest({"transactions": txs, "workflows": workflows, "census": expected_spans,
                          "approvals": ledger.read(
            "SELECT * FROM approvals ORDER BY id")}),
        "observations": digest({"audit": events, "spans": observed_spans, "labels": labels}),
        "evaluator": evaluator_digest(),
        "population": {"workflows": len(workflows), "transactions": len(txs), "verified": len(verified)},
        "decision": decision, "report_digest": digest(report),
    }
    payload["evidence_id"] = digest(payload)
    return {**report, "receipt": {"payload": payload, "signature": _signature(payload)}}
