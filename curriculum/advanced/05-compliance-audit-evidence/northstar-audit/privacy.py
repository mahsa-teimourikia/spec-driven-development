"""Closed export schemas for the synthetic Northstar evidence types."""

import re

HEX = r"[0-9a-f]{64}"
SHA = "sha256:" + HEX
WORKFLOW = r"wf-[0-9]{2}"
APPROVAL = r"approval:wf-[0-9]{2}|missing-approval"
OPERATIONS = {"document.extract", "ai.classify", "review.route", "review.verify", "underwriting.write"}
SERVICES = {"document-service", "ai-service", "review-service", "underwriting-api"}
STATES = {"COMMITTED", "DENIED", "SAFE_HOLD", "REPLAYED"}
MODELS = {"classifier-approved-v1", "classifier-candidate-v2"}


def matches(pattern, value):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def fields(row, schema):
    return (isinstance(row, dict) and row.keys() == schema.keys()
            and all(check(row[key]) for key, check in schema.items()))


def allowed(*values):
    return lambda value: value in values


def token(pattern):
    return lambda value: matches(pattern, value)


def integer(value):
    return type(value) is int and value >= 0


def nullable(check):
    return lambda value: value is None or check(value)


def sequence(check):
    return lambda value: isinstance(value, list) and all(check(item) for item in value)


def valid_span(row):
    return fields(row, {"workflow_id": token(WORKFLOW), "trace_id": token(r"[0-9a-f]{32}"),
                        "span_id": token(r"[0-9a-f]{16}"), "parent_id": nullable(token(r"[0-9a-f]{16}")),
                        "link_id": nullable(token(r"[0-9a-f]{16}")), "operation": allowed(*OPERATIONS),
                        "service": allowed(*SERVICES), "start_ms": integer, "duration_ms": integer,
                        "outcome": allowed(*STATES, "OK", "HUMAN_REVIEW", "REVIEW_ELIGIBLE",
                                           "DEPENDENCY_UNAVAILABLE"),
                        "deployment_digest": token(SHA)})


def valid_runtime(data, deployment, expected_agent):
    transaction = {"transaction_id": token(SHA), "workflow_id": token(WORKFLOW),
                   "approval_id": token(APPROVAL), "proposal_digest": token(SHA), "tenant": allowed("tenant-a"),
                   "committed_ms": integer, "deployment_digest": token(SHA)}
    approval = {"id": token(APPROVAL), "workflow": token(WORKFLOW), "proposal": token(SHA),
                "tenant": allowed("tenant-a"), "reviewer": allowed("underwriter-a", "underwriter-b"),
                "issued": integer, "expiry": integer, "revoked_at": nullable(integer)}
    workflow = {"id": token(WORKFLOW), "received": integer, "finished": nullable(integer),
                "ambiguous": nullable(allowed(0, 1)), "route": nullable(allowed("HUMAN_REVIEW", "REVIEW_ELIGIBLE")),
                "result": nullable(allowed(*STATES)), "cost": integer}
    label = {"workflow": token(WORKFLOW), "slice": allowed("ambiguous", "common")}
    return fields(data, {"manifest": allowed(deployment), "workflows": sequence(lambda r: fields(r, workflow)),
                         "approvals": sequence(lambda r: fields(r, approval)),
                         "transactions": sequence(lambda r: fields(r, transaction)),
                         "audit": sequence(lambda r: fields(r, transaction)), "spans": sequence(valid_span),
                         "required_correlation": sequence(valid_span), "expected_diagnostics": sequence(valid_span),
                         "labels": sequence(lambda r: fields(r, {**label, "model": allowed(*MODELS),
                                                                   "correct": lambda v: type(v) is bool})),
                         "label_census": sequence(lambda r: fields(r, label)), "agent": allowed(expected_agent)})


def valid_evidence(kind, data, deployment, execution):
    from execution import independent_agent
    from trust import approved_inputs

    if kind == "runtime":
        return valid_runtime(data, deployment, independent_agent())
    if kind == "verification":
        return execution is not None and data == execution
    if kind in {"design", "human_review"}:
        name = {"design": "design-review.json", "human_review": "human-review.json"}[kind]
        return data == approved_inputs()[name]
    if kind == "exception":
        return fields(data, {"control": allowed("AC-04"), "issued": integer, "expires": integer,
                             "mitigation": allowed("daily-manual-reconciliation"),
                             "evidence": token(HEX), "revoked_at": nullable(integer)})
    if kind == "compensation":
        return fields(data, {"audit_coverage": lambda v: sequence(integer)(v) and len(v) == 2})
    return False
