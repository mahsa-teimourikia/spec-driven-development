"""Execute labelled scenarios with explicit, inspectable fault inputs."""

from collections import Counter
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from .agent import Budget, execute_agent
from .assurance import assess, check_receipt
from .deployment import build_deployment, git, read_json
from .runtime import execute
from .telemetry import Span


def observe_agent(mode):
    commands = {
        "retry": [("tool", 2)] * 5,
        "tokens": [("model:plan", 15), ("verify", 8)],
        "expiry": [("tool", 1)],
        "duplicate": [("tool", 1)] * 2,
        "terminal": [("tool", 1), ("verify", 1)],
        "invalid": [("tool", -1)],
        "incomplete": [("tool", 1)],
        "steps": [("read", 1), ("verify", 1)],
    }[mode]
    budget = Budget(steps=1 if mode == "steps" else 6)
    executed = []

    def tool(operation):
        executed.append(operation)
        if mode in {"retry", "incomplete"}:
            return "TRANSIENT"
        return "DENIED" if mode == "terminal" else "OK"

    result = execute_agent(commands, budget, budget.expires_ms if mode == "expiry" else 0,
                           execute_tool=tool, execute_model=tool)
    assert result["calls"] == len(executed)
    return result


def run_scenario(root, deployment, workspace, setup):
    candidate = deployment
    if setup.get("quality_model"):
        candidate = replace(deployment, manifest={**deployment.manifest, "model": "classifier-candidate-v2"})
    run = execute(root, candidate, workspace, options=setup, diagnostics=not setup.get("no_diagnostics"))
    spans = run.collector.events
    if "span_remove" in setup:
        spans.pop(setup["span_remove"])
    if "span_duplicate" in setup:
        spans.append(spans[setup["span_duplicate"]].copy())
    if "span_change" in setup:
        field = setup["span_change"]
        index = next(i for i, span in enumerate(spans) if span["link_id"]) if field == "link_id" else 0
        spans[index][field] = "wf-02" if field == "workflow_id" else 99 if field == "duration_ms" else "different"
    if setup.get("span_reverse"):
        spans.reverse()
    if "privacy" in setup:
        envelope = Span(**spans[0])
        raw = {**spans[0], setup["privacy"]: "synthetic confidential policy text"}
        run.collector.accept(raw, envelope)
    if "audit_remove" in setup:
        run.audit.pop(setup["audit_remove"])
    if setup.get("audit_all_missing"):
        run.audit.clear()
    if "audit_conflict" in setup:
        run.audit.append({**run.audit[0], setup["audit_conflict"]: "conflicting"})
    if setup.get("audit_duplicate"):
        run.audit.append(run.audit[0].copy())
    if setup.get("label_slice_missing"):
        run.labels = [row for row in run.labels if row["slice"] != setup["label_slice_missing"]]
    active = run.manifest
    drift = setup.get("drift")
    if drift == "git":
        repository = deployment.repositories["ai-service"]
        advanced = Path(workspace) / "advanced-ai"
        git(repository, "clone", "-q", "--local", str(repository), str(advanced))
        source = advanced / "service.py"
        source.write_bytes(source.read_bytes() + b"\n# revised deployment fixture\n")
        git(advanced, "add", "service.py")
        git(advanced, "-c", "commit.gpgsign=false", "commit", "-qm", "Advance deployment")
        active, _ = replace(deployment, repositories={**deployment.repositories, "ai-service": advanced}).resolve()
    elif drift:
        active = {**active, drift: "revision-next"}
    report = assess(run, active)
    disposition = check_receipt(
        report["receipt"], manifest=active,
        policy_digest="changed" if setup.get("receipt") == "policy" else run.policy_digest,
        now_ms=1500 if setup.get("receipt") == "expired" else 1000,
    )
    records = run.ledger.read("SELECT * FROM workflows")
    return {**report, "receipt_verdict": disposition,
            "workflow": {row["id"]: row["result"] for row in records},
            "routing": {row["id"]: row["route"] for row in records},
            "async_links": sum(bool(span["link_id"]) for span in spans),
            "agent": observe_agent(setup["agent"]) if setup.get("agent") else None,
            "deployment": run.manifest, "diagnostic_events": spans}


def lookup(result, path):
    for key in path.split("."):
        result = result[key]
    return result


def evaluate_portfolios(root, deployment):
    results = {}
    for name in ("golden", "adversarial"):
        cases = read_json(root / f"scenarios/{name}.json")
        measured = []
        for case in cases:
            with TemporaryDirectory(prefix="northstar-observation-") as workspace:
                report = run_scenario(root, deployment, Path(workspace), case["setup"])
                actual = lookup(report, case["path"])
                measured.append({"id": case["id"], "category": case["category"], "actual": actual,
                                 "expected": case["expected"], "passed": actual == case["expected"]})
        results[name] = {"passed": sum(item["passed"] for item in measured),
                         "total": len(measured), "categories": dict(Counter(c["category"] for c in measured)),
                         "results": measured}
    return results
