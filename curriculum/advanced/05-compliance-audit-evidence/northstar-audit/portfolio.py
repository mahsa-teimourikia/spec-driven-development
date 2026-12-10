"""Independent case definitions and fault transformations for Course 29."""

from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from audit_app import assess, capture, digest, make_packet, replay, seal, subject_for
from bundle import reproduce_copy
from historical import remediation


CATEGORY_TARGETS = {"scope": 8, "integrity": 12, "history": 10, "assessment": 10,
                    "exceptions": 8, "reproduction": 8, "privacy": 4}


def observe(lab, base, case):
    plan, manifest, archive, refs = deepcopy(base)
    action = case["action"]
    field = case.get("field")
    value = case.get("value")
    now = case.get("now", 1200)
    actor = case.get("actor", "tenant-a")
    if action == "history":
        options = value or {}
        return lab.historical_case(**options)
    if action == "fixture":
        return lab.run(value, now=now, actor_scope=actor)
    if action == "scope":
        if field in manifest:
            manifest[field] = value
        else:
            plan["scope"][field] = value
    if action == "drop":
        refs.pop(field, None)
    if action == "object":
        key = refs[field]
        if value == "delete":
            del archive.objects[key]
        else:
            archive.objects[key] = "{" if value == "malformed" else archive.objects[key] + " "
    if action == "substitute":
        record = json.loads(archive.objects[refs[field]])
        if value == "candidate":
            record = seal(record["payload"], "candidate")
        elif value == "forged":
            record["signature"] = "0" * 64
        else:
            record["payload"]["kind"] = "wrong-role"
            record = seal(record["payload"], plan["authorities"][field])
        refs[field] = archive.put(record)
    if action in {"runtime-drop", "runtime-replace", "runtime-reverse", "approve-boundary", "remediate"}:
        data = json.loads(archive.objects[refs["runtime"]])["payload"]["data"]
        if action == "runtime-drop":
            removed = data[field].pop()
            if field == "transactions":
                data["audit"] = [row for row in data["audit"]
                                 if row["transaction_id"] != removed["transaction_id"]]
        elif action == "runtime-reverse":
            data[field].reverse()
        elif action == "runtime-replace":
            data[field][0].update(value)
        elif action == "approve-boundary":
            tx = data["transactions"][0]
            row = next(row for row in data["approvals"] if row["id"] == tx["approval_id"])
            row[field] = tx["committed_ms"] + value
        elif action == "remediate":
            data["audit"].pop()
        refs["runtime"] = capture(archive, "runtime", subject_for(plan, manifest), data, "runtime-observer")
    if action.startswith("exception"):
        plan, manifest, archive, refs = lab.acquire("valid-exception")
        data = json.loads(archive.objects[refs["exception"]])["payload"]["data"]
        if action == "exception-delete":
            refs.pop(field)
        else:
            data[field] = value
            refs["exception"] = capture(archive, "exception", subject_for(plan, manifest), data, "risk-owner")
    if action == "privacy":
        from bundle import exportable
        return {"exportable": exportable(value)}
    if action == "bundle":
        with TemporaryDirectory(prefix="course29-case-export-") as directory:
            exported = Path(directory) / "evidence"
            lab.export_packet(exported)
            if field == "copy":
                return reproduce_copy(exported, lab.replay_packet)
            target = exported / field
            if value == "remove":
                target.unlink()
            else:
                body = json.loads(target.read_text())
                if field == "manifest.json":
                    if value == "policy":
                        body["payload"]["plan"] = "different-plan"
                        body = seal(body["payload"], "audit-exporter")
                    else:
                        body["signature"] = "0"
                elif field == "packet.json":
                    body["report"]["findings"] = [{"removed": True}]
                    if value == "resigned":
                        body["report_digest"] = digest(body["report"])
                        signed = json.loads((exported / "manifest.json").read_text())["payload"]
                        signed["files"]["packet.json"] = digest(body)
                        (exported / "manifest.json").write_text(json.dumps(seal(signed, "audit-exporter")))
                else:
                    body["unrecognized-object"] = "{}"
                target.write_text(json.dumps(body))
            return lab.replay_packet(exported)
    report = assess(plan, manifest, archive, refs, now=now, actor_scope=actor)
    if action == "remediate":
        finding = next(row for row in report["findings"] if row["control"] == "AC-02")
        return remediation(finding, {"finding_id": finding["id"], "status": "DONE"}, {})
    if action == "remove-finding":
        packet = make_packet(refs, report)
        packet["report"] = {**report, "findings": []}
        packet["report_digest"] = digest(packet["report"])
        return replay(plan, manifest, archive, packet, now=now, actor_scope=actor)
    return report


def evaluate(lab, collections):
    base = lab.acquire()
    results = {}
    for name, cases in collections.items():
        rows = []
        for case in cases:
            raw = observe(lab, base, case)
            actual = raw
            for part in case["path"].split("."):
                actual = actual[int(part)] if isinstance(actual, list) else actual.get(part, "MISSING")
            reason = raw
            for part in case.get("reason_path", case["path"]).split("."):
                reason = reason[int(part)] if isinstance(reason, list) else reason.get(part, "MISSING")
            rows.append({"id": case["id"], "actual": actual, "reason": reason,
                         "passed": actual == case["expected"] and reason == case.get("reason", case["expected"])})
        results[name] = rows
    return results
