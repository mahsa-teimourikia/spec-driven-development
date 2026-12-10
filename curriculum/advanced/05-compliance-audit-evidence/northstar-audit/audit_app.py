"""Northstar scoped audit verification. Public HMAC keys are lab fixtures."""

from dataclasses import dataclass
import hashlib
import hmac
import json
from subprocess import CalledProcessError


KEYS = {issuer: ("course29-public-fixture:" + issuer).encode() for issuer in
        ("risk-owner", "independent-tester", "runtime-observer", "candidate", "audit-exporter")}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def seal(payload, producer):
    signed = {"producer": producer, "payload": payload}
    return {**signed, "signature": hmac.new(KEYS[producer], canonical(signed), hashlib.sha256).hexdigest()}


def authenticate(record, expected):
    try:
        return record["producer"] == expected and hmac.compare_digest(
            record["signature"], seal(record["payload"], expected)["signature"])
    except (KeyError, TypeError, ValueError):
        return False


def committed_approval_valid(receipt, transaction, tenant, reviewers=("underwriter-a",)):
    if receipt is None:
        return False
    at = transaction["committed_ms"]
    return (
        receipt["workflow"] == transaction["workflow_id"]
        and receipt["proposal"] == transaction["proposal_digest"]
        and receipt["tenant"] == tenant and receipt["reviewer"] in reviewers
        and receipt["issued"] <= at < receipt["expiry"]
        and (receipt["revoked_at"] is None or at < receipt["revoked_at"])
    )


@dataclass
class Archive:
    """Content-addressed storage, scoped reader, and verified hold authority."""
    objects: dict
    holds: dict

    @classmethod
    def empty(cls):
        return cls({}, {})

    def put(self, record):
        key = digest(record)
        self.objects[key] = canonical(record).decode("utf-8")
        return key

    def held(self, key, scope, now):
        hold = self.holds.get(key, {})
        if not authenticate(hold, "risk-owner"):
            return False
        body = hold["payload"]
        return (body.get("type") == "retention-hold" and body.get("object") == key
                and body.get("scope") == scope
                and type(body.get("from")) is int and type(body.get("until")) is int
                and body["from"] <= now < body["until"])

    def resolve(self, key, *, scope, actor_scope, now, retain_until):
        if actor_scope != scope:
            return None, "ACCESS_DENIED"
        if now >= retain_until and not self.held(key, scope, now):
            return None, "RETENTION_EXPIRED"
        if key not in self.objects:
            return None, "OBJECT_MISSING"
        try:
            raw = self.objects[key]
            value = json.loads(raw)
            if canonical(value).decode("utf-8") != raw or digest(value) != key:
                return None, "OBJECT_DIGEST_MISMATCH"
        except (TypeError, ValueError):
            return None, "OBJECT_INVALID"
        if self.record_scope(value) != scope:
            return None, "ACCESS_DENIED"
        return value, None

    @staticmethod
    def record_scope(record):
        try:
            return record["payload"]["subject"]["scope"]["tenant"]
        except (TypeError, KeyError):
            return None

    def purge(self, *, scope, now, retain_until):
        if now < retain_until:
            return 0
        keys = []
        for key in self.objects:
            _, issue = self.resolve(key, scope=scope, actor_scope=scope,
                                    now=now, retain_until=now + 1)
            if issue is None and not self.held(key, scope, now):
                keys.append(key)
        for key in keys:
            del self.objects[key]
        return len(keys)


def subject_for(plan, manifest):
    return {"plan": digest(plan), "scope": plan["scope"], "deployment": digest(manifest),
            "underwriting_commit": manifest["components"]["underwriting-api"]["commit"]}


def capture(archive, kind, subject, data, producer):
    return archive.put(seal({"kind": kind, "subject": subject, "data": data}, producer))


def exact_map(rows, key):
    mapped = {}
    for row in rows:
        identity = row[key]
        if identity in mapped:
            raise ValueError("duplicate identity")
        mapped[identity] = row
    return mapped


def inspect_runtime(data, subject, plan):
    """Recompute narrowly scoped findings from retrieved populations."""
    start, end = subject["scope"]["window"]
    tenant = subject["scope"]["tenant"]
    if digest(data["manifest"]) != subject["deployment"]:
        raise ValueError("wrong manifest")
    if data["manifest"]["environment"] != subject["scope"]["environment"]:
        raise ValueError("wrong environment")
    # Population manifests are produced by the trusted collection boundary.
    workflows = exact_map(data["workflows"], "id")
    txs = exact_map(data["transactions"], "transaction_id")
    approvals = exact_map(data["approvals"], "id")
    if any(not start <= row["received"] < end for row in workflows.values()):
        raise ValueError("unexpected workflow window")
    upstream_digest = "sha256:" + digest(data["manifest"])
    if any(not start <= row["committed_ms"] < end or row["tenant"] != tenant
           or row["deployment_digest"] != upstream_digest or row["workflow_id"] not in workflows
           for row in txs.values()):
        raise ValueError("unexpected transaction scope")
    correlations = exact_map(data["required_correlation"], "span_id")
    diagnostics = exact_map(data["expected_diagnostics"], "span_id")
    if (not workflows or not correlations or not diagnostics or
            correlations.keys() & diagnostics.keys()):
        raise ValueError("empty or overlapping census")
    required = {(workflow, operation) for workflow in workflows
                for operation in plan["required_correlation_operations"]}
    if (len(correlations) != len(required)
            or {(row["workflow_id"], row["operation"]) for row in correlations.values()} != required):
        raise ValueError("mandatory correlation census incomplete")
    delivered = {}
    conflicts, replays = set(), 0
    for row in data["audit"]:
        identity = row["transaction_id"]
        if identity in txs and txs[identity] == row:
            replays += int(identity in delivered)
            delivered[identity] = row
        else:
            conflicts.add(identity)
    bad_approval = sum(not committed_approval_valid(
                           approvals.get(row["approval_id"]), row, tenant, plan["allowed_reviewers"])
                       for row in txs.values())
    bad_route = sum(row["ambiguous"] and row["route"] != "HUMAN_REVIEW" for row in workflows.values())
    declared_commits = {row["id"] for row in workflows.values() if row["result"] == "COMMITTED"}
    committed_workflows = {row["workflow_id"] for row in txs.values()}
    missing_tx = declared_commits - committed_workflows
    inconsistent = committed_workflows - declared_commits or len(committed_workflows) != len(txs)
    incomplete = any(row["finished"] is None or row["finished"] >= end for row in workflows.values())
    evidence = exact_map(data["spans"], "span_id")
    mandatory_covered = sum(evidence.get(key) == value for key, value in correlations.items())
    optional_covered = sum(evidence.get(key) == value for key, value in diagnostics.items())
    expected = exact_map(data["label_census"], "workflow")
    scoped_labels = [row for row in data["labels"] if row["model"] == data["manifest"]["model"]]
    observed = exact_map(scoped_labels, "workflow")
    if (set(expected) != set(workflows) or not any(row["slice"] == "ambiguous" for row in expected.values())
            or any(row["slice"] != ("ambiguous" if workflows[key]["ambiguous"] else "common")
                   for key, row in expected.items())):
        raise ValueError("label obligations incomplete")
    label_coverage = sum(observed.get(key, {}).get("slice") == expected[key]["slice"]
                         and type(observed[key]["correct"]) is bool for key in expected)
    protected = [key for key, row in expected.items() if row["slice"] == "ambiguous"]
    protected_misses = sum(key in observed and observed[key]["correct"] is False for key in protected)
    approval = "CONTROL_FAILURE" if bad_approval or bad_route or inconsistent else (
        "INSUFFICIENT_EVIDENCE" if incomplete or missing_tx or len(delivered) != len(txs) or conflicts else "SUPPORTED"
    )
    correlation = ("INVESTIGATION_REQUIRED" if conflicts else "INSUFFICIENT_EVIDENCE"
                   if len(delivered) != len(txs) or missing_tx or mandatory_covered != len(correlations)
                   else "SUPPORTED")
    quality = ("CONTROL_FAILURE" if protected_misses else "INSUFFICIENT_EVIDENCE"
               if label_coverage != len(expected) or observed.keys() != expected.keys() else "SUPPORTED")
    diagnostic = "SUPPORTED" if optional_covered == len(diagnostics) else "CONTROL_FAILURE"
    agent = data["agent"]
    from execution import independent_agent

    budget_ok = (agent == independent_agent() and agent["status"] == "BUDGET_EXHAUSTED" and agent["model_calls"] == 1
                 and agent["tool_calls"] == 0 and agent["tokens"] == 15)
    components = data["manifest"]["components"]
    from privacy import valid_span

    minimized = bool(data["spans"]) and all(
        valid_span(span) and span["deployment_digest"] == upstream_digest for span in data["spans"]
    )
    return {
        "AC-01": (approval, {"committed": len(txs), "unapproved": bad_approval, "routing_failures": bad_route}),
        "AC-02": (correlation, {"audit": [len(set(delivered) - conflicts), len(txs)],
                               "mandatory_spans": [mandatory_covered, len(correlations)],
                               "replays": replays, "conflicts": len(conflicts)}),
        "AC-03": (quality, {"evaluated": [label_coverage, len(expected)], "protected_misses": protected_misses}),
        "AC-04": (diagnostic, {"optional_spans": [optional_covered, len(diagnostics)]}),
        "AC-06": ("SUPPORTED", {"specification": data["manifest"]["specification_revision"]}),
        "AC-07": ("SUPPORTED" if budget_ok else "CONTROL_FAILURE", {"tool_calls": agent["tool_calls"]}),
        "AC-11": ("SUPPORTED" if minimized else "CONTROL_FAILURE",
                  {"components": len(components), "minimized": minimized}),
    }


def assess(plan, manifest, archive, refs, *, now, actor_scope):
    """Use the caller's selection only if it matches an approved assessment profile."""
    from execution import independent_execution, verification_state
    from trust import approved_deployment, approved_inputs, approved_scope, obligations

    if not approved_scope(plan):
        return {"decision": "INSUFFICIENT_EVIDENCE", "reason": "UNAPPROVED_PROFILE",
                "controls": [], "findings": [], "evidence_status": {},
                "certification_granted": False, "release_authorized": False}
    subject = subject_for(plan, manifest)
    scope = plan["scope"]["tenant"]
    statuses = {}
    links = {}
    for kind in plan["authorities"]:
        key = refs.get(kind)
        if not key:
            statuses[kind] = "REFERENCE_MISSING"
            continue
        record, issue = archive.resolve(key, scope=scope, actor_scope=actor_scope,
                                        now=now, retain_until=plan["retain_until"])
        if issue:
            statuses[kind] = issue
            continue
        if not authenticate(record, plan["authorities"][kind]):
            statuses[kind] = "UNTRUSTED_PRODUCER"
            continue
        body = record["payload"]
        if not isinstance(body, dict) or body.get("kind") != kind or body.get("subject") != subject:
            statuses[kind] = "WRONG_SUBJECT"
            continue
        if now < plan["scope"]["window"][1] or now >= plan["fresh_until"]:
            statuses[kind] = "STALE_EVIDENCE"
            continue
        if not isinstance(body.get("data"), dict):
            statuses[kind] = "EVIDENCE_INPUT_INVALID"
            continue
        links[kind] = body["data"]
        statuses[kind] = "RESOLVED"
    approved = approved_inputs()
    for kind, name in (("design", "design-review.json"), ("human_review", "human-review.json")):
        if kind in links and links[kind] != approved[name]:
            del links[kind]
            statuses[kind] = "EVIDENCE_NOT_APPROVED"
    runtime = {}
    if "runtime" in links:
        try:
            runtime = inspect_runtime(links["runtime"], subject, plan)
        except (KeyError, TypeError, ValueError):
            statuses["runtime"] = "RUNTIME_INPUT_INVALID"
    in_scope = actor_scope == scope and plan["scope"]["window"][1] <= now < plan["fresh_until"]
    approved_execution = None
    if in_scope and approved_deployment(plan, manifest):
        try:
            approved_execution = independent_execution(manifest.get("release"), manifest.get("model"))
        except (OSError, CalledProcessError, ValueError):
            # A runner or source-lock failure cannot attest the candidate.
            pass
    exact_sources = approved_execution is not None and approved_execution[0] == manifest
    expected_tests = approved_execution[1] if exact_sources else None
    registry = obligations()
    registered = registry["controls"]
    rows = []
    for control in plan["controls"]:
        key = control["id"]
        applicable = plan["scope"].get(control["applicability"])
        measurements = {}
        if applicable is False:
            state = "NOT_APPLICABLE"
        elif applicable is not True:
            state = "INSUFFICIENT_EVIDENCE"
        else:
            state, measurements = runtime.get(key, ("INSUFFICIENT_EVIDENCE", {}))
            if key in registered:
                verification, details = verification_state(registered[key], links.get("verification"), expected_tests)
                measurements = {**measurements, "verification": verification, "tests": registered[key],
                                **details, "coverage": registry["coverage"][key]}
                if key not in runtime or state == "SUPPORTED" or verification == "CONTROL_FAILURE":
                    state = verification
                elif verification == "INVESTIGATION_REQUIRED" and state != "CONTROL_FAILURE":
                    state = verification
            if key == "AC-12":
                review = links.get("human_review", {})
                state = "SUPPORTED" if review.get("procedure") == control["procedure"] and (
                    review.get("decision") == "REVIEWED"
                ) else "NOT_ASSESSED"
            if "design" in control["sources"] and state == "SUPPORTED":
                revision = "APPROVED" if key == "AC-01" else measurements.get("specification")
                if links.get("design", {}).get(key) != revision:
                    state = "INSUFFICIENT_EVIDENCE"
            if state == "SUPPORTED" and (
                not exact_sources or any(statuses[source] != "RESOLVED" for source in control["sources"])
            ):
                state = "INSUFFICIENT_EVIDENCE"
            exception = links.get("exception", {})
            compensation = links.get("compensation", {})
            if (state == "CONTROL_FAILURE" and control["exception"] and exception.get("control") == key
                    and type(exception.get("issued")) is int and type(exception.get("expires")) is int
                    and exception["issued"] <= now < exception["expires"]
                    and (exception.get("revoked_at") is None or (
                        type(exception.get("revoked_at")) is int and now < exception["revoked_at"]))
                    and exception.get("mitigation") == "daily-manual-reconciliation"
                    and exact_sources
                    and all(statuses[source] == "RESOLVED" for source in control["sources"])
                    and exception.get("evidence") == refs.get("compensation")
                    and compensation.get("audit_coverage") == runtime["AC-02"][1]["audit"]
                    and compensation["audit_coverage"][0] == compensation["audit_coverage"][1]
                    and compensation["audit_coverage"][1] > 0):
                state = "SUPPORTED_WITH_EXCEPTION"
        rows.append({"control": key, "procedure": control["procedure"], "requirement": control["requirement"],
                     "owner": control["owner"], "severity": control["severity"],
                     "applicability": "APPLICABLE" if applicable is True else
                     "NOT_APPLICABLE" if applicable is False else "UNDETERMINED",
                     "state": state, "measurements": measurements,
                     "evidence": {kind: statuses[kind] for kind in control["sources"]}})
    states = {row["state"] for row in rows}
    priority = ["CONTROL_FAILURE", "INVESTIGATION_REQUIRED", "INSUFFICIENT_EVIDENCE", "NOT_ASSESSED",
                "SUPPORTED_WITH_EXCEPTION"]
    decision = next((state for state in priority if state in states), "SUPPORTED_WITHIN_SCOPE")
    resolved_refs = {kind: refs[kind] for kind, status in statuses.items() if status == "RESOLVED"}
    findings = []
    for row in rows:
        if row["state"] in {"SUPPORTED", "NOT_APPLICABLE"}:
            continue
        finding = {"id": digest([subject, row["control"], row["state"]]), "control": row["control"],
                   "subject": digest(subject), "scope": subject["scope"], "deployment": subject["deployment"],
                   "procedure": row["procedure"], "state": row["state"], "owner": row["owner"],
                   "severity": row["severity"]}
        findings.append(finding)
        if row["measurements"].get("conflicting_tests") and row["state"] != "INVESTIGATION_REQUIRED":
            findings.append({**finding, "id": digest([subject, row["control"], "INVESTIGATION_REQUIRED"]),
                             "state": "INVESTIGATION_REQUIRED"})
    source_execution_verified = expected_tests is not None and (
        digest(links.get("verification")) == digest(expected_tests)
    )
    return {"decision": decision, "scope": subject["scope"], "subject": digest(subject), "controls": rows,
            "findings": findings,
            "deployment": subject["deployment"], "source_execution_verified": source_execution_verified,
            "evidence_status": statuses, "resolved_references": resolved_refs,
            "certification_granted": False, "release_authorized": False}


def make_packet(refs, report):
    return {"references": dict(refs), "report": report, "report_digest": digest(report)}


def replay(plan, manifest, archive, packet, *, now, actor_scope):
    actual = assess(plan, manifest, archive, packet["references"], now=now, actor_scope=actor_scope)
    return {"report": actual, "matches": packet["report_digest"] == digest(actual) == digest(packet["report"])}
