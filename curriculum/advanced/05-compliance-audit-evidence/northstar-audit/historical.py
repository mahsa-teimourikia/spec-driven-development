"""Period-based policy and deployment resolution using independent history."""

from copy import deepcopy

from audit_app import assess, authenticate, digest


def effective_record(records, at, known_at):
    """Select by valid time and knowledge time, fail closed on gaps or overlaps."""
    matches = [row for row in records if row["start"] <= at < row["end"]
               and row.get("recorded_at", row["start"]) <= known_at]
    return matches[0] if len(matches) == 1 else None


def period_report(history, captures, *, known_at):
    start, end = history["period"]
    segments = sorted(history["segments"], key=lambda row: row["start"])
    boundaries = sorted({start, end, *(point for row in segments for point in (row["start"], row["end"])
                                       if start < point < end)})
    results = []
    for lower, upper in zip(boundaries, boundaries[1:]):
        entry = effective_record(segments, lower, known_at)
        if entry is None or (entry["start"], entry["end"]) != (lower, upper):
            results.append({"window": [lower, upper], "decision": "INSUFFICIENT_EVIDENCE",
                            "reason": "HISTORY_GAP_OR_CONFLICT"})
            continue
        context = captures.get(entry["id"])
        if context is None:
            results.append({"window": [lower, upper], "decision": "INSUFFICIENT_EVIDENCE",
                            "reason": "PERIOD_CAPTURE_MISSING"})
            continue
        plan, deployment, archive, refs = context
        if (plan["scope"]["window"] != [lower, upper] or plan["policy_revision"] != entry["policy"]
                or plan["allowed_reviewers"] != entry["allowed_reviewers"]
                or any(deployment.get(key) != value for key, value in entry["manifest"].items())):
            results.append({"window": [lower, upper], "decision": "INSUFFICIENT_EVIDENCE",
                            "reason": "HISTORICAL_SUBJECT_MISMATCH"})
            continue
        assessment = assess(plan, deployment, archive, refs, now=known_at, actor_scope=plan["scope"]["tenant"])
        results.append({"window": [lower, upper], "decision": assessment["decision"],
                        "policy": entry["policy"], "deployment": digest(deployment),
                        "findings": assessment["findings"]})
    return {"segments": results, "complete": bool(results) and all(
        result["decision"] in {"SUPPORTED_WITHIN_SCOPE", "SUPPORTED_WITH_EXCEPTION"} for result in results
    )}


def shift_history(data, start):
    """Map the executed local clock to the period clock without inventing timestamps."""
    result = deepcopy(data)
    for row in result["workflows"]:
        for key in ("received", "finished"):
            if row[key] is not None:
                row[key] += start
    for row in result["approvals"]:
        for key in ("issued", "expiry", "revoked_at"):
            if row[key] is not None:
                row[key] += start
    for collection in ("transactions", "audit"):
        for row in result[collection]:
            row["committed_ms"] += start
    for collection in ("spans", "required_correlation", "expected_diagnostics"):
        for row in result[collection]:
            row["start_ms"] += start
    return result


def remediation(finding, ticket, reproduction, *, workflow="evidence-reconciliation",
                action=None, verification=None):
    """Link a trusted replay result to an authorized action and independent receipt."""
    reassessment = reproduction.get("report", {})
    matched = next((row for row in reassessment.get("controls", [])
                    if row["control"] == finding["control"] and row["procedure"] == finding["procedure"]), None)
    approved = action["payload"] if authenticate(action, "risk-owner") else {}
    verified = verification["payload"] if authenticate(verification, "independent-tester") else {}
    original_scope = finding["scope"]
    target_scope = reassessment.get("scope", {})
    target = {"subject": reassessment.get("subject"), "deployment": reassessment.get("deployment"),
              "window": target_scope.get("window")}
    expected_action = {"finding": finding["id"], "finding_digest": digest(finding),
                       "workflow": workflow, "procedure": finding["procedure"],
                       "change": ticket.get("change"), "target": target}
    expected_verification = {"action": digest(approved), "report": digest(reassessment),
                             "window": target["window"],
                             "procedure": finding["procedure"]}
    same_scope = ({key: value for key, value in original_scope.items() if key != "window"}
                  == {key: value for key, value in target_scope.items() if key != "window"})
    if workflow == "evidence-reconciliation":
        eligible = (finding["state"] in {"INSUFFICIENT_EVIDENCE", "NOT_ASSESSED"}
                    and target["subject"] == finding["subject"]
                    and target["deployment"] == finding["deployment"]
                    and target["window"] == original_scope["window"])
        state = "HISTORICAL_EVIDENCE_RECONCILED"
    elif workflow == "implementation-remediation":
        window = target["window"]
        eligible = (finding["state"] == "CONTROL_FAILURE"
                    and target["subject"] != finding["subject"]
                    and target["deployment"] != finding["deployment"]
                    and isinstance(window, list) and len(window) == 2
                    and all(type(boundary) is int for boundary in window)
                    and original_scope["window"][1] <= window[0] < window[1])
        state = "VERIFIED_REMEDIATION"
    else:
        eligible = False

    closed = (
        eligible and same_scope and reproduction.get("matches") is True
        and reassessment.get("source_execution_verified") is True
        and ticket.get("finding_id") == finding["id"] and ticket.get("status") == "DONE"
        and bool(ticket.get("change")) and all(target.values())
        and approved == expected_action and verified == expected_verification
        and matched is not None and matched["state"] == "SUPPORTED"
    )
    if not closed:
        return {"finding": finding["id"], "state": "OPEN"}
    return {"finding": finding["id"], "state": state, "workflow": workflow,
            "reassessment": {**target, "report_digest": expected_verification["report"]}}
