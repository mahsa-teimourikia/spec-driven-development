"""Execute upstream observations, acquire protected evidence, then reconstruct an audit."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from audit_app import Archive, assess, canonical, capture, digest, make_packet, replay, subject_for

ROOT = Path(__file__).resolve().parent
COURSE28 = ROOT.parents[1] / "04-observability-agentic-sdd/northstar-observability"
sys.path.insert(0, str(COURSE28))

from observability_app.deployment import build_deployment, read_json
from observability_app.runtime import execute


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


def acquire(fault=None):
    plan = read_json(ROOT / "requirements/audit-plan.json")
    with TemporaryDirectory(prefix="northstar-audit-") as location:
        directory = Path(location)
        deployment = build_deployment(COURSE28, directory)
        data = collect(plan, deployment, location, fault=fault)
        manifest = data["manifest"]
        verification = {}
        for name, option in (("authorized", {}), ("unknown_approval", {"approval": "fabricated"}),
                             ("expired", {"approval": "expired"})):
            with TemporaryDirectory(dir=location) as case:
                run = execute(COURSE28, deployment, Path(case), options=option)
                verification[name] = run.ledger.read("SELECT result FROM workflows WHERE id=?", ("wf-01",))[0]["result"]
    archive = Archive.empty()
    scope = subject_for(plan, manifest)
    refs = {
        "design": capture(archive, "design", scope, read_json(ROOT / "requirements/design-review.json"),
                          "risk-owner"),
        "verification": capture(archive, "verification", scope, {"AC-01": verification}, "independent-tester"),
        "runtime": capture(archive, "runtime", scope, data, "candidate" if fault == "wrong-producer" else "runtime-observer"),
    }
    if fault in {"valid-exception", "expired-exception"}:
        refs["exception"] = capture(archive, "exception", scope, {
            "control": "AC-04", "issued": 1050,
            "expires": 1200 if fault == "expired-exception" else 1400,
            "mitigation": "daily-manual-reconciliation",
        }, "risk-owner")
    if fault == "missing-object":
        del archive.objects[refs["runtime"]]
    if fault == "archive-tamper":
        archive.objects[refs["runtime"]] += " "
    if fault == "deployment-drift":
        manifest = {**manifest, "model": "different-model"}
    return plan, manifest, archive, refs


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
    outcomes = []
    for case in read_json(ROOT / "scenarios.json"):
        response = run(case.get("fault"), now=case.get("now", 1200), actor_scope=case.get("actor_scope", "tenant-a"))
        outcomes.append({"id": case["id"], "actual": response["decision"], "expected": case["expected"],
                         "passed": response["decision"] == case["expected"]})
    return {"course": 29, "reference": run(), "portfolio": outcomes,
            "passed": sum(item["passed"] for item in outcomes), "total": len(outcomes)}


def export_packet(directory):
    plan, manifest, archive, refs = acquire()
    report = assess(plan, manifest, archive, refs, now=1200, actor_scope="tenant-a")
    directory.mkdir()
    (directory / "packet.json").write_bytes(canonical(make_packet(refs, report)))
    (directory / "archive.json").write_bytes(canonical(archive.objects))
    return report


def replay_packet(directory):
    plan = read_json(ROOT / "requirements/audit-plan.json")
    with TemporaryDirectory(prefix="northstar-audit-replay-") as location:
        deployment = build_deployment(COURSE28, Path(location))
        manifest, _ = deployment.resolve()
    archive = Archive(read_json(directory / "archive.json"), {})
    return replay(plan, manifest, archive, read_json(directory / "packet.json"), now=1200, actor_scope="tenant-a")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--export-dir", type=Path, help="write the reference evidence and packet into a new directory")
    mode.add_argument("--replay-dir", type=Path, help="reconstruct the packet using the independently resolved deployment")
    arguments = parser.parse_args()
    report = (export_packet(arguments.export_dir) if arguments.export_dir else
              replay_packet(arguments.replay_dir) if arguments.replay_dir else reference())
    print(json.dumps(report, indent=2))
    if not report.get("matches", True) or report.get("passed") != report.get("total"):
        raise SystemExit(1)
