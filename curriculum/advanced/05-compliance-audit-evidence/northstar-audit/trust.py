"""Resolve the independently maintained Northstar assessment profile."""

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


def approved_plan(segment=None):
    records = approved_inputs()
    plan = deepcopy(records["audit-plan.json"])
    if segment is not None:
        entry = next(row for row in records["deployment-history.json"]["segments"] if row["id"] == segment)
        plan["scope"]["window"] = [entry["start"], entry["end"]]
        plan.update(policy_revision=entry["policy"], allowed_reviewers=entry["allowed_reviewers"],
                    fresh_until=2600, retain_until=3000)
    return plan


def approved_scope(plan):
    return any(plan == approved_plan(segment) for segment in (None, "initial", "later"))


def obligations():
    return approved_inputs()["verification-obligations.json"]
