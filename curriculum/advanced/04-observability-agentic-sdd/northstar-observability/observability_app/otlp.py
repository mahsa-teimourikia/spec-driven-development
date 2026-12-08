"""Translate accepted fixture diagnostics and calculated SLIs into OTLP/HTTP JSON."""

import json
import time
from urllib.request import Request, urlopen


def attribute(key, value):
    return {"key": key, "value": {"stringValue": value}}


def trace_payload(report, origin_ns):
    # OTLP/JSON represents trace and span IDs as hex, unlike generic protobuf bytes.
    groups = {}
    traces = {row["span_id"]: row["trace_id"] for row in report["diagnostic_events"]}
    for row in report["diagnostic_events"]:
        start = origin_ns + row["start_ms"] * 1_000_000
        span = {"traceId": row["trace_id"], "spanId": row["span_id"], "name": row["operation"],
                "startTimeUnixNano": str(start), "endTimeUnixNano": str(start + row["duration_ms"] * 1_000_000),
                "attributes": [attribute("northstar.workflow_id", row["workflow_id"]),
                               attribute("northstar.outcome", row["outcome"])]}
        if row["parent_id"] in traces:
            span["parentSpanId"] = row["parent_id"]
        if row["link_id"] in traces:
            span["links"] = [{"traceId": traces[row["link_id"]], "spanId": row["link_id"]}]
        groups.setdefault(row["service"], []).append(span)
    manifest = report["deployment"]
    return {"resourceSpans": [
        {"resource": {"attributes": [attribute("service.name", service),
                                     attribute("service.version", manifest["components"][service]["commit"]),
                                     attribute("northstar.model_revision", manifest["model"]),
                                     attribute("northstar.prompt_revision", manifest["prompt"]),
                                     attribute("northstar.contract_revision", manifest["contract"])]},
         "scopeSpans": [{"scope": {"name": "northstar.fixture"}, "spans": spans}]}
        for service, spans in groups.items()
    ]}


METRIC_FIELDS = {
    "northstar_workflow_technical_ratio": ("dashboard", "availability", "value"),
    "northstar_workflow_semantic_ratio": ("dashboard", "semantic_success", "value"),
    "northstar_workflow_compliant_ratio": ("dashboard", "compliant_success", "value"),
    "northstar_audit_coverage_ratio": ("audit", "coverage", "value"),
    "northstar_workflow_p95_ms": ("dashboard", "p95_ms"),
    "northstar_cost_per_compliant_microdollars": ("dashboard", "cost_per_compliant_success"),
    "northstar_authorization_violations": ("audit", "violations"),
    "northstar_agent_retries": ("agent", "retries"),
    "northstar_agent_model_calls": ("agent", "model_calls"),
    "northstar_agent_tool_calls": ("agent", "tool_calls"),
    "northstar_agent_terminated": ("agent", "terminated"),
}


def metric_payload(report, now_ns):
    metrics = []
    for name, path in METRIC_FIELDS.items():
        value = report
        for segment in path:
            value = value.get(segment) if isinstance(value, dict) else None
        if isinstance(value, list):
            value = len(value)
        if value is not None:
            metrics.append({"name": name, "gauge": {"dataPoints": [
                {"timeUnixNano": str(now_ns), "asDouble": float(value)}
            ]}})
    return {"resourceMetrics": [{
        "resource": {"attributes": [attribute("service.name", "northstar-training")]},
        "scopeMetrics": [{"scope": {"name": "northstar.fixture"}, "metrics": metrics}],
    }]}


def publish(report):
    now = time.time_ns()
    for endpoint, body in (("traces", trace_payload(report, now - 1_000_000_000)),
                           ("metrics", metric_payload(report, now))):
        request = Request(f"http://127.0.0.1:4318/v1/{endpoint}", data=json.dumps(body).encode(),
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=5) as response:
            payload = json.load(response)
            partial = payload.get("partialSuccess", {})
            if int(partial.get("rejectedSpans", 0)) or int(partial.get("rejectedDataPoints", 0)):
                raise RuntimeError(f"collector rejected {endpoint} records")
