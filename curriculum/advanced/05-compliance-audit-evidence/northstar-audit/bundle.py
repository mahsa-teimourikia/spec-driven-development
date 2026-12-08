"""Signed bundle manifests and privacy-checked deterministic export."""

import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from audit_app import Archive, authenticate, canonical, digest, replay, seal

DIGEST = re.compile(r"[0-9a-f]{64}")
FORBIDDEN = {"raw_document", "document_text", "prompt_body", "authorization_token",
             "raw_payload", "customer_name", "completion_text", "password"}


def exportable(value):
    if isinstance(value, dict):
        return not (FORBIDDEN & {key.lower() for key in value}) and all(map(exportable, value.values()))
    if isinstance(value, list):
        return all(map(exportable, value))
    return not isinstance(value, str) or (len(value) <= 512 and "\n" not in value)


def evaluator_identity(root):
    return digest({name: (root / name).read_text(encoding="utf-8")
                   for name in ("audit_app.py", "bundle.py", "historical.py")})


def write_bundle(directory, plan, deployment, archive, packet, *, evaluator, as_of=1200):
    import json

    selected = {key: archive.objects[key] for key in set(packet["references"].values())
                if key in archive.objects}
    if (not exportable(packet)
            or not all(exportable(json.loads(raw)) for raw in selected.values())):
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
        return {"matches": False, "reason": reason}

    if actor_scope != plan["scope"]["tenant"]:
        return failure("ACCESS_DENIED")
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
        result = replay(plan, deployment, Archive(objects, {}), packet, now=as_of, actor_scope=actor_scope)
        return {**result, "reason": "REPRODUCED" if result["matches"] else "RECONSTRUCTION_MISMATCH"}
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
