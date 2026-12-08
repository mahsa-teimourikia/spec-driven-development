"""Course 28 runtime evidence regression tests."""

from copy import deepcopy
import importlib.util
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1] / "curriculum/advanced/04-observability-agentic-sdd/northstar-observability"
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("course28_lab", ROOT / "lab.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)

from observability_app.assurance import check_receipt
from observability_app.deployment import read_json
from observability_app.ledger import Ledger
from observability_app.metrics import objective
from observability_app.otlp import metric_payload, trace_payload
from observability_app.telemetry import TraceContext


class Course28Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = lab.reference()
        cls.normal = cls.results["reference"]

    def test_golden_and_distinct_adversarial_case_portfolios(self):
        for name, count in (("golden", 18), ("adversarial", 48)):
            cases = read_json(ROOT / f"scenarios/{name}.json")
            signatures = {(repr(case["setup"]), case["path"]) for case in cases}
            self.assertEqual(len(signatures), count)
            result = self.results[name]
            self.assertEqual(result["passed"], count, [r for r in result["results"] if not r["passed"]])
        adversarial = read_json(ROOT / "scenarios/adversarial.json")
        self.assertEqual(len({repr(case["setup"]) for case in adversarial}), 48)

    def test_independent_denominator_survives_audit_loss(self):
        audit_loss = lab.run({"audit_remove": 0})
        self.assertEqual(audit_loss["audit"]["coverage"], {"good": 3, "total": 4, "value": 0.75})
        self.assertEqual(audit_loss["decision"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(audit_loss["dashboard"]["availability"]["value"], 1.0)

    def test_known_mutation_violation_remains_visible_without_audit(self):
        result = lab.run({"historical_violation": "wf-01", "audit_all_missing": True})
        self.assertEqual(result["audit"]["coverage"]["total"], 4)
        self.assertEqual(len(result["audit"]["violations"]), 1)
        self.assertEqual(result["decision"], "CONTROL_VIOLATION")
        self.assertFalse(result["response"]["execution_authorized"])

    def test_background_review_uses_linked_trace(self):
        workflow = [row for row in self.normal["diagnostic_events"] if row["workflow_id"] == "wf-01"]
        self.assertEqual(len({row["trace_id"] for row in workflow}), 2)
        self.assertEqual(workflow[3]["link_id"], workflow[2]["span_id"])
        self.assertEqual(workflow[4]["parent_id"], workflow[3]["span_id"])

    def test_external_traceparent_rejects_zero_and_unsupported_version(self):
        for value in ("00-" + "0" * 32 + "-" + "1" * 16 + "-01",
                      "01-" + "1" * 32 + "-" + "1" * 16 + "-01"):
            with self.assertRaises(ValueError):
                TraceContext.parse(value)

    def test_receipt_binds_signature_policy_and_half_open_expiry(self):
        receipt = self.normal["receipt"]
        policy = receipt["payload"]["policy"]
        for moment, expected in ((999, "STALE_EVIDENCE"), (1000, self.normal["decision"]),
                                 (1499, self.normal["decision"]), (1500, "STALE_EVIDENCE")):
            self.assertEqual(check_receipt(receipt, manifest=self.normal["deployment"],
                                          policy_digest=policy, now_ms=moment), expected)
        modified = deepcopy(receipt)
        modified["payload"]["population"]["transactions"] = 0
        self.assertEqual(check_receipt(modified, manifest=self.normal["deployment"],
                                      policy_digest=policy, now_ms=1200), "INSUFFICIENT_EVIDENCE")

    def test_optional_payload_carries_async_link_and_measured_audit_ratio(self):
        exported = trace_payload(self.normal, 1)
        spans = [span for resource in exported["resourceSpans"]
                 for scope in resource["scopeSpans"] for span in scope["spans"]]
        self.assertEqual(sum(bool(span.get("links")) for span in spans), 4)
        result = lab.run({"audit_remove": 0})
        metrics = metric_payload(result, 1)["resourceMetrics"][0]["scopeMetrics"][0]["metrics"]
        values = {item["name"]: item["gauge"]["dataPoints"][0]["asDouble"] for item in metrics}
        self.assertEqual(values["northstar_audit_coverage_ratio"], 0.75)
        self.assertEqual(values["northstar_workflow_technical_ratio"], 1.0)

    def test_error_budget_rounds_up_required_successes(self):
        self.assertEqual(objective(3, 4, "0.95")["remaining_bad"], -1)
        self.assertEqual(objective(19, 20, "0.95")["allowed_bad"], 1)
        self.assertFalse(objective(18, 20, "0.95")["met"])
        self.assertIsNone(objective(0, 0, "0.95")["value"])

    def test_agent_accounts_for_model_use_before_tool_dispatch(self):
        result = lab.run({"agent": "tokens"})["agent"]
        self.assertEqual((result["model_calls"], result["tool_calls"], result["tokens"]), (1, 0, 15))
        self.assertEqual(result["status"], "BUDGET_EXHAUSTED")

    def test_write_revalidates_approval_and_commits_single_outbox_row(self):
        with TemporaryDirectory() as directory:
            ledger = Ledger(Path(directory) / "write.sqlite3")
            ledger.approve("approval", "wf-01", "proposal", "tenant-a", 0, 100)
            params = ("wf-01", "proposal", "tenant-a", "approval")
            self.assertTrue(ledger.valid_approval("approval", "wf-01", "proposal", "tenant-a", 99))
            self.assertEqual(ledger.commit_mutation(*params, 100, "deployment"), "DENIED")
            self.assertEqual(ledger.payloads("transactions"), [])
            self.assertEqual(ledger.commit_mutation(*params, 99, "deployment"), "COMMITTED")
            self.assertEqual(ledger.commit_mutation(*params, 99, "deployment"), "REPLAYED")
            self.assertEqual(len(ledger.payloads("transactions")), 1)
            self.assertEqual(ledger.payloads("transactions"), ledger.payloads("audit"))
