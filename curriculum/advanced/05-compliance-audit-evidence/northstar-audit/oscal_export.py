"""Optional OSCAL 1.1.3 assessment-results projection."""

from uuid import NAMESPACE_URL, uuid5

from audit_app import digest


SCHEMA_URL = ("https://github.com/usnistgov/OSCAL/releases/download/v1.1.3/"
              "oscal_assessment-results_schema.json")


def export_assessment(report, *, assessment_plan_href):
    if not assessment_plan_href:
        raise ValueError("An external OSCAL assessment-plan reference is required")

    def identifier(name):
        return str(uuid5(NAMESPACE_URL, f"northstar-audit:{digest(report)}:{name}"))

    collected = "2026-01-01T00:00:01Z"
    assessed = [row for row in report["controls"] if row["applicability"] == "APPLICABLE"]
    observations = []
    findings = []
    for row in assessed:
        key = row["control"].lower()
        observed = identifier(f"{key}:observation")
        observations.append({
            "uuid": observed, "description": f"{row['procedure']}: {row['state']}",
            "methods": ["INTERVIEW" if row["control"] == "AC-12" else "EXAMINE"],
            "collected": collected,
            "relevant-evidence": [
                {"href": f"urn:sha256:{report['resolved_references'][kind]}",
                 "description": f"Northstar {kind} evidence"}
                for kind, state in row["evidence"].items()
                if state == "RESOLVED" and kind in report["resolved_references"]
            ],
        })
        # OSCAL target status is coarse. Preserve the exact Northstar disposition.
        findings.append({"uuid": identifier(key), "title": key, "description": row["requirement"],
                         "target": {"type": "objective-id", "target-id": f"{key}-objective",
                                    "status": {"state": "satisfied" if row["state"] == "SUPPORTED"
                                               else "not-satisfied"}},
                         "props": [{"name": "northstar-disposition", "value": row["state"]}],
                         "related-observations": [{"observation-uuid": observed}]})
    return {"assessment-results": {
        "uuid": identifier("assessment-results"),
        "metadata": {"title": "Northstar internal training assessment", "last-modified": collected,
                     "version": "1", "oscal-version": "1.1.3"},
        "import-ap": {"href": assessment_plan_href},
        "results": [{"uuid": identifier("result"), "title": "Northstar period snapshot",
                     "description": "Training fixture projection", "start": "2026-01-01T00:00:00Z",
                     "end": collected, "reviewed-controls": {"control-selections": [{
                         "include-controls": [{"control-id": row["control"].lower()} for row in assessed]
                     }]}, "observations": observations, "findings": findings}],
    }}


def validate_assessment(document, schema, expected_digest):
    from hashlib import sha256
    import json
    from jsonschema import Draft7Validator, ValidationError, validators
    import regex

    content = schema.read_bytes()
    if sha256(content).hexdigest() != expected_digest:
        raise ValueError("OSCAL_SCHEMA_DIGEST_MISMATCH")
    # The official schema uses Unicode property escapes such as \p{L}.
    # Python's re module does not implement those JSON Schema regex patterns.
    def pattern(validator, expression, instance, definition):
        if isinstance(instance, str) and not regex.search(expression, instance):
            yield ValidationError(f"{instance!r} does not match {expression!r}")

    validator = validators.extend(Draft7Validator, {"pattern": pattern})
    validator(json.loads(content), format_checker=Draft7Validator.FORMAT_CHECKER).validate(document)
