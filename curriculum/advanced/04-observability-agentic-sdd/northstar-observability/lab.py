"""Run Course 28's baseline, governed observation path and failure portfolios."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from observability_app.deployment import build_deployment
from observability_app.scenarios import evaluate_portfolios, run_scenario

ROOT = Path(__file__).resolve().parent


def run(setup=None):
    with TemporaryDirectory(prefix="northstar-deployment-") as git_workspace:
        deployment = build_deployment(ROOT, Path(git_workspace))
        with TemporaryDirectory(prefix="northstar-runtime-") as database_workspace:
            return run_scenario(ROOT, deployment, Path(database_workspace), setup or {})


def reference():
    with TemporaryDirectory(prefix="northstar-deployment-") as git_workspace:
        deployment = build_deployment(ROOT, Path(git_workspace))
        with TemporaryDirectory(prefix="northstar-baseline-") as baseline:
            diagnostic_baseline = run_scenario(ROOT, deployment, Path(baseline), {"no_diagnostics": True})
        with TemporaryDirectory(prefix="northstar-runtime-") as workspace:
            result = run_scenario(ROOT, deployment, Path(workspace), {})
        return {"course": 28, "fixture": "deterministic local execution", "reference": result,
                "baseline_trace": diagnostic_baseline["trace"], **evaluate_portfolios(ROOT, deployment)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference-only", action="store_true", help="skip the case portfolios")
    parser.add_argument("--export-otel", action="store_true", help="export reference fixture to the loopback Collector")
    options = parser.parse_args()
    report = run() if options.reference_only else reference()
    if options.export_otel:
        from observability_app.otlp import publish
        from observability_app.scenarios import observe_agent

        snapshot = report if options.reference_only else report["reference"]
        publish({**snapshot, "agent": observe_agent("tokens")})
    print(json.dumps(report, indent=2))
