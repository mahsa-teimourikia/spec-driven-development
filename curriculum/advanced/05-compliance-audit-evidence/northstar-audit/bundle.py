"""Signed bundle manifests and privacy-checked deterministic export."""

import re
import shutil
from pathlib import Path
from subprocess import CalledProcessError
from tempfile import TemporaryDirectory

from audit_app import Archive, authenticate, canonical, digest, replay, seal
from execution import fresh_execution, independent_execution
from privacy import valid_evidence
from trust import approved_deployment, approved_scope

DIGEST = re.compile(r"[0-9a-f]{64}")


def exportable(value):
    """The generic reference surface permits digest-only objects."""
    return isinstance(value, dict) and bool(value) and all(
        kind in {"design", "verification", "runtime", "exception", "compensation", "human_review"}
        and isinstance(key, str) and DIGEST.fullmatch(key) for kind, key in value.items()
    )


def evaluator_identity(root):
    return digest({name: (root / name).read_text(encoding="utf-8")
                   for name in ("audit_app.py", "bundle.py", "historical.py", "execution.py",
                                "privacy.py", "trust.py")})


def write_bundle(directory, plan, deployment, archive, packet, *, evaluator, as_of=1200):
    if not approved_scope(plan):
        raise ValueError("UNAPPROVED_PROFILE")
    refs = packet["references"]
    if not exportable(refs) or not approved_deployment(plan, deployment):
        raise ValueError("EXPORT_REJECTED")
    trusted_run = independent_execution(deployment.get("release"), deployment.get("model"))
    if trusted_run is None or trusted_run[0] != deployment:
        raise ValueError("EXPORT_REJECTED")
    selected = {}
    for kind, key in refs.items():
        record, issue = archive.resolve(key, scope=plan["scope"]["tenant"], actor_scope=plan["scope"]["tenant"],
                                        now=as_of, retain_until=plan["retain_until"])
        if (issue or not authenticate(record, plan["authorities"][kind])
                or set(record) != {"producer", "payload", "signature"}
                or not isinstance(record["payload"], dict)
                or set(record["payload"]) != {"kind", "subject", "data"}
                or record["payload"]["kind"] != kind
                or not valid_evidence(kind, record["payload"]["data"], deployment, trusted_run[1])):
            raise ValueError("EXPORT_REJECTED")
        selected[key] = archive.objects[key]
    # Export only an assessor-generated report. Free-text supplied in the
    # packet is never copied to the output.
    reconstructed = replay(plan, deployment, archive, packet, now=as_of, actor_scope=plan["scope"]["tenant"])
    if (not reconstructed["matches"] or set(packet) != {"references", "report", "report_digest"}
            or set(refs) - reconstructed["report"]["resolved_references"].keys()):
        raise ValueError("EXPORT_REJECTED")
    manifest = {"files": {"packet.json": digest(packet), "archive.json": digest(selected)},
                "plan": digest(plan), "deployment": digest(deployment),
                "evaluator": evaluator, "as_of": as_of}
    directory.mkdir()
    (directory / "packet.json").write_bytes(canonical(packet))
    (directory / "archive.json").write_bytes(canonical(selected))
    (directory / "manifest.json").write_bytes(canonical(seal(manifest, "audit-exporter")))


def verify_bundle(directory, plan, deployment, *, evaluator, as_of=1200, actor_scope="tenant-a"):
    import json

    def read(name):
        return json.loads((directory / name).read_bytes())

    def failure(reason):
        return {"matches": False, "reason": reason,
                "checks": {"bundle_integrity_verified": False, "assessment_reproduced": False,
                           "source_execution_verified": False}}

    if actor_scope != plan["scope"]["tenant"]:
        return failure("ACCESS_DENIED")
    if not approved_scope(plan):
        return failure("ASSESSMENT_SCOPE_MISMATCH")
    try:
        envelope = read("manifest.json")
        if not authenticate(envelope, "audit-exporter"):
            return failure("MANIFEST_UNTRUSTED")
        manifest = envelope["payload"]
        expected = {"plan": digest(plan), "deployment": digest(deployment),
                    "evaluator": evaluator, "as_of": as_of}
        if any(manifest.get(key) != value for key, value in expected.items()):
            return failure("ASSESSMENT_SCOPE_MISMATCH")
        packet, objects = read("packet.json"), read("archive.json")
        if {"packet.json": digest(packet), "archive.json": digest(objects)} != manifest["files"]:
            return failure("BUNDLE_FILE_DIGEST_MISMATCH")
        if not all(DIGEST.fullmatch(key) for key in packet["references"].values()):
            return failure("INVALID_REFERENCE")
        archive = Archive(objects, {})
        result = replay(plan, deployment, archive, packet, now=as_of, actor_scope=actor_scope)
        rerun_matches = False
        if result["matches"] and result["report"].get("source_execution_verified"):
            try:
                executed = fresh_execution(deployment["release"], deployment["model"])
            except (OSError, CalledProcessError, ValueError):
                executed = None
            record, issue = archive.resolve(packet["references"]["verification"],
                                            scope=plan["scope"]["tenant"], actor_scope=actor_scope,
                                            now=as_of, retain_until=plan["retain_until"])
            rerun_matches = (not issue and executed is not None and executed[0] == deployment
                             and digest(executed[1]) == digest(record["payload"]["data"]))
        checks = {"bundle_integrity_verified": True, "assessment_reproduced": result["matches"],
                  "source_execution_verified": bool(rerun_matches)}
        fully_reproduced = all(checks.values())
        reason = ("RECONSTRUCTION_MISMATCH" if not checks["assessment_reproduced"] else
                  "FULLY_REPRODUCED" if fully_reproduced else "SOURCE_EXECUTION_UNVERIFIED")
        return {**result, "matches": fully_reproduced, "checks": checks, "reason": reason}
    except (OSError, KeyError, TypeError, ValueError, AttributeError):
        return failure("BUNDLE_UNAVAILABLE_OR_INVALID")


def reproduce_copy(directory, verify):
    """Verify only the copied files in a fresh workspace."""
    with TemporaryDirectory(prefix="northstar-independent-replay-") as temporary:
        copied = Path(temporary) / "bundle"
        copied.mkdir()
        for name in ("manifest.json", "packet.json", "archive.json"):
            original = directory / name
            if original.is_file():
                shutil.copyfile(original, copied / name)
        return verify(copied)
