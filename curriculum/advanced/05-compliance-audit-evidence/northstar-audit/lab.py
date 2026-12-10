"""Execute upstream observations, acquire protected evidence, then reconstruct an audit."""

import argparse
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from audit_app import Archive, assess, capture, digest, make_packet, replay, seal, subject_for
from bundle import evaluator_identity, verify_bundle, write_bundle
from historical import period_report, remediation, shift_history

ROOT = Path(__file__).resolve().parent
COURSE28 = ROOT.parents[1] / "04-observability-agentic-sdd/northstar-observability"
sys.path.insert(0, str(COURSE28))

from observability_app.deployment import build_deployment, read_json
from execution import resolve_approved_sources, run_registered_tests
from trust import approved_inputs, approved_plan
from observability_app.runtime import execute
from observability_app.scenarios import observe_agent


def collect(plan, deployment, workspace, *, fault=None):
    options = {"historical_violation": "wf-01"} if fault == "unapproved-commit" else {}
    with TemporaryDirectory(dir=workspace) as case:
        run = execute(COURSE28, deployment, Path(case), options=options)
        workflows = run.ledger.read("SELECT * FROM workflows ORDER BY id")
        approvals = run.ledger.read("SELECT * FROM approvals ORDER BY id")
        transactions = run.ledger.payloads("transactions")
        for row in approvals:
            # The upstream reducer only has a current flag. A false value in this
            # fixture means there are no revocations in the controlled history.
            # A true value cannot be assigned an effective time from that flag.
            if row.pop("revoked"):
                raise ValueError("upstream revocation history unavailable")
            row["revoked_at"] = None
        census = run.ledger.payloads("census")
        required_ops = set(plan["required_correlation_operations"])
        data = {
            "manifest": run.manifest, "workflows": workflows, "approvals": approvals, "transactions": transactions,
            "audit": run.audit, "spans": run.collector.events,
            "required_correlation": [row for row in census if row["operation"] in required_ops],
            "expected_diagnostics": [row for row in census if row["operation"] not in required_ops],
            "labels": run.labels,
            "agent": observe_agent("tokens"),
            "label_census": [{"workflow": row["id"], "slice": "ambiguous" if row["ambiguous"] else "common"}
                             for row in workflows],
        }
    if fault == "missing-audit":
        data["audit"].pop()
    if fault in {"revoked-before", "revoked-after", "revoked-at"}:
        affected = next(row for row in transactions if row["workflow_id"] == "wf-01")
        approval = next(row for row in approvals if row["id"] == affected["approval_id"])
        # A synthetic lifecycle record supplies the missing history for this course.
        offset = {"revoked-before": -1, "revoked-after": 1, "revoked-at": 0}[fault]
        approval["revoked_at"] = affected["committed_ms"] + offset
    if fault in {"mandatory-span-loss", "optional-span-loss", "valid-exception", "expired-exception"}:
        pool = "required_correlation" if fault == "mandatory-span-loss" else "expected_diagnostics"
        dropped = data[pool][0]["span_id"]
        data["spans"] = [row for row in data["spans"] if row["span_id"] != dropped]
    if fault == "missing-label":
        data["labels"] = [row for row in data["labels"] if not (
            row["model"] == run.manifest["model"] and row["workflow"] == "wf-01")]
    if fault == "protected-regression":
        first = next(row for row in data["labels"] if row["model"] == run.manifest["model"] and row["slice"] == "ambiguous")
        first["correct"] = False
    if fault == "duplicate-label":
        data["labels"].append(deepcopy(data["labels"][0]))
    if fault == "audit-replay":
        data["audit"].append(deepcopy(data["audit"][0]))
    if fault == "audit-conflict":
        data["audit"].append({**data["audit"][0], "approval_id": "inconsistent"})
    return data


def acquire(fault=None, *, segment=None):
    plan = approved_plan(segment["id"] if segment else None)
    with TemporaryDirectory(prefix="northstar-audit-") as location:
        directory = Path(location)
        deployment = build_deployment(COURSE28, directory)
        if segment:
            deployment = replace(deployment, manifest={**deployment.manifest, **segment["manifest"]})
        resolve_approved_sources(deployment)
        data = collect(plan, deployment, location, fault=fault)
        if segment:
            data = shift_history(data, segment["start"])
        manifest = data["manifest"]
        verification = run_registered_tests(deployment, manifest, location)
    archive = Archive.empty()
    scope = subject_for(plan, manifest)
    refs = {
        "design": capture(archive, "design", scope, read_json(ROOT / "requirements/design-review.json"),
                          "risk-owner"),
        "verification": capture(archive, "verification", scope, verification, "independent-tester"),
        "runtime": capture(archive, "runtime", scope, data, "candidate" if fault == "wrong-producer" else "runtime-observer"),
        "human_review": capture(archive, "human_review", scope,
                                read_json(ROOT / "requirements/human-review.json"), "risk-owner"),
    }
    if fault in {"valid-exception", "expired-exception"}:
        # The mitigation reconciles the retained audit population pairwise.
        authoritative = {row["transaction_id"]: row for row in data["transactions"]}
        matched = {row["transaction_id"] for row in data["audit"]
                   if authoritative.get(row["transaction_id"]) == row}
        refs["compensation"] = capture(archive, "compensation", scope, {
            "audit_coverage": [len(matched), len(authoritative)]
        }, "independent-tester")
        refs["exception"] = capture(archive, "exception", scope, {
            "control": "AC-04", "issued": 1050,
            "expires": 1200 if fault == "expired-exception" else 1400,
            "mitigation": "daily-manual-reconciliation",
            "evidence": refs["compensation"], "revoked_at": None,
        }, "risk-owner")
    if fault == "missing-object":
        del archive.objects[refs["runtime"]]
    if fault == "archive-tamper":
        archive.objects[refs["runtime"]] += " "
    if fault == "deployment-drift":
        manifest = {**manifest, "model": "different-model"}
    return plan, manifest, archive, refs


def historical_case(*, missing_later=False, later_fault="missing-audit", known_at=2200):
    history = approved_inputs()["deployment-history.json"]
    first, second, _ = history["segments"]
    captures = {"initial": acquire("revoked-after", segment=first)}
    if not missing_later:
        captures["later"] = acquire(later_fault, segment=second)
    # This exercise ends with the second deployment. The remediation example
    # assesses the later corrective rollout under its own plan and clock.
    return period_report({**history, "period": [first["start"], second["end"]],
                          "segments": [first, second]}, captures, known_at=known_at)


def remediation_case(workflow):
    if workflow == "evidence-reconciliation":
        plan, manifest, archive, complete = acquire()
        missing = {key: value for key, value in complete.items() if key != "runtime"}
        args = {"now": 1200, "actor_scope": "tenant-a"}
        original = assess(plan, manifest, archive, missing, **args)
        control, change = "AC-02", "restore-retained-outbox-evidence"
    elif workflow == "implementation-remediation":
        _, later, corrected = approved_inputs()["deployment-history.json"]["segments"]
        old_plan, old_manifest, old_archive, old_refs = acquire(segment=later)
        original = assess(old_plan, old_manifest, old_archive, old_refs, now=2200, actor_scope="tenant-a")
        plan, manifest, archive, complete = acquire(segment=corrected)
        args = {"now": 3200, "actor_scope": "tenant-a"}
        control, change = "AC-03", "roll-back-to-approved-classifier"
    else:
        raise ValueError("UNKNOWN_REMEDIATION_WORKFLOW")

    finding = next(row for row in original["findings"] if row["control"] == control)
    report = assess(plan, manifest, archive, complete, **args)
    reproduction = replay(plan, manifest, archive, make_packet(complete, report), **args)
    ticket = {"finding_id": finding["id"], "status": "DONE", "change": change}
    target = {"subject": report["subject"], "deployment": report["deployment"], "window": report["scope"]["window"]}
    action = seal({"finding": finding["id"], "finding_digest": digest(finding),
                   "workflow": workflow, "procedure": finding["procedure"], "change": change,
                   "target": target}, "risk-owner")
    verification = seal({"action": digest(action["payload"]), "report": digest(report),
                         "window": target["window"], "procedure": finding["procedure"]}, "independent-tester")
    return {"original_finding": finding, "remediation": remediation(
        finding, ticket, reproduction, workflow=workflow, action=action, verification=verification
    )}


def run(fault=None, *, now=1200, actor_scope="tenant-a"):
    plan, manifest, archive, refs = acquire("unapproved-commit" if fault == "protected-exception" else fault)
    if fault == "protected-exception":
        refs["exception"] = capture(archive, "exception", subject_for(plan, manifest), {
            "control": "AC-01", "issued": 1050, "expires": 1400, "mitigation": "daily-manual-reconciliation",
        }, "risk-owner")
    report = assess(plan, manifest, archive, refs, now=now, actor_scope=actor_scope)
    return {**report, "replay_matches": replay(
        plan, manifest, archive, make_packet(refs, report), now=now, actor_scope=actor_scope)["matches"]}


def reference():
    from portfolio import evaluate
    from types import SimpleNamespace

    outcomes = []
    for case in read_json(ROOT / "scenarios.json"):
        response = run(case.get("fault"), now=case.get("now", 1200), actor_scope=case.get("actor_scope", "tenant-a"))
        outcomes.append({"id": case["id"], "actual": response["decision"], "expected": case["expected"],
                         "passed": response["decision"] == case["expected"]})
    collections = {key: read_json(ROOT / f"scenarios/{key}.json") for key in ("golden", "adversarial")}
    api = SimpleNamespace(acquire=acquire, run=run, historical_case=historical_case,
                          export_packet=export_packet, replay_packet=replay_packet)
    suites = evaluate(api, collections)
    return {"course": 29, "reference": run(), "portfolio": outcomes,
            "passed": sum(item["passed"] for item in outcomes), "total": len(outcomes),
            "suites": {key: {"passed": sum(row["passed"] for row in rows), "total": len(rows), "cases": rows}
                       for key, rows in suites.items()}}


def export_packet(directory):
    plan, manifest, archive, refs = acquire()
    report = assess(plan, manifest, archive, refs, now=1200, actor_scope="tenant-a")
    write_bundle(directory, plan, manifest, archive, make_packet(refs, report),
                 evaluator=evaluator_identity(ROOT))
    return report


def replay_packet(directory):
    plan = approved_plan()
    with TemporaryDirectory(prefix="northstar-audit-replay-") as location:
        deployment = build_deployment(COURSE28, Path(location))
        manifest = resolve_approved_sources(deployment)
    return verify_bundle(directory, plan, manifest, evaluator=evaluator_identity(ROOT))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--export-dir", type=Path, help="write the reference evidence and packet into a new directory")
    mode.add_argument("--replay-dir", type=Path, help="reconstruct the packet using the independently resolved deployment")
    mode.add_argument("--oscal-schema", type=Path, help="validate and emit OSCAL using the pinned official schema")
    arguments = parser.parse_args()
    if arguments.oscal_schema:
        from oscal_export import export_assessment, validate_assessment

        report = export_assessment(run(), assessment_plan_href="assessment-plan.json")
        pinned = read_json(ROOT / "requirements/oscal-schema.json")
        validate_assessment(report, arguments.oscal_schema, pinned["sha256"])
    else:
        report = (export_packet(arguments.export_dir) if arguments.export_dir else
                  replay_packet(arguments.replay_dir) if arguments.replay_dir else reference())
    print(json.dumps(report, indent=2))
    if (not report.get("matches", True)
            or report.get("passed") != report.get("total")
            or any(suite["passed"] != suite["total"] for suite in report.get("suites", {}).values())):
        raise SystemExit(1)
