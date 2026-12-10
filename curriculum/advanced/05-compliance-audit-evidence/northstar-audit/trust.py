"""Resolve the Northstar assessment profile from the lab's trusted checkout."""

from copy import deepcopy
import json
from pathlib import Path

from audit_app import digest

ROOT = Path(__file__).resolve().parent / "requirements"


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def approved_inputs():
    anchor = read("profile-approval.json")
    if (anchor["authority"], anchor["approval"], anchor["catalog_revision"]) != (
        "Northstar Risk Governance", "PROFILE-APPROVAL-2800", "NORTHSTAR-CONTROLS@2"
    ):
        raise ValueError("APPROVED_PROFILE_AUTHORITY_UNRECOGNIZED")
    records = {name: read(name) for name in anchor["digests"]}
    if any(digest(value) != anchor["digests"][name] for name, value in records.items()):
        raise ValueError("APPROVED_PROFILE_INTEGRITY_FAILURE")
    if records["audit-plan.json"]["catalog_revision"] != anchor["catalog_revision"]:
        raise ValueError("APPROVED_CATALOG_REVISION_MISMATCH")
    return records


def _profile_for(records, segment):
    plan = deepcopy(records["audit-plan.json"])
    if segment is not None:
        plan["scope"]["window"] = [segment["start"], segment["end"]]
        plan.update(policy_revision=segment["policy"], allowed_reviewers=segment["allowed_reviewers"],
                    fresh_until=segment["fresh_until"], retain_until=segment["retain_until"])
    return plan


def approved_plan(segment=None):
    records = approved_inputs()
    entry = None
    if segment is not None:
        entry = next(row for row in records["deployment-history.json"]["segments"] if row["id"] == segment)
    return _profile_for(records, entry)


def approved_scope(plan):
    records = approved_inputs()
    return any(plan == _profile_for(records, segment)
               for segment in [None, *records["deployment-history.json"]["segments"]])


def approved_deployment(plan, manifest):
    return any(plan["scope"]["window"] == [row["start"], row["end"]]
               and plan["policy_revision"] == row["policy"]
               and all(manifest.get(key) == value for key, value in row["manifest"].items())
               for row in approved_inputs()["deployment-history.json"]["segments"])


def obligations():
    return approved_inputs()["verification-obligations.json"]
