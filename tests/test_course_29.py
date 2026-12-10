"""Course 29 tests on source evidence and independent audit replay."""

from copy import deepcopy
import importlib.util
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "curriculum/advanced/05-compliance-audit-evidence/northstar-audit"
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("course29_tests_lab", ROOT / "lab.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
from audit_app import assess, capture, digest, make_packet, replay, seal, subject_for


class Course29Tests(unittest.TestCase):
    def setUp(self):
        self.plan, self.manifest, self.archive, self.refs = lab.acquire()

    def audit(self, now=1200):
        return assess(self.plan, self.manifest, self.archive, self.refs, now=now, actor_scope="tenant-a")

    def change_runtime(self, change):
        record, error = self.archive.resolve(self.refs["runtime"], scope="tenant-a", actor_scope="tenant-a",
                                             now=1200, retain_until=2000)
        self.assertIsNone(error)
        data = record["payload"]["data"]
        change(data)
        self.refs["runtime"] = capture(self.archive, "runtime", subject_for(self.plan, self.manifest),
                                       data, "runtime-observer")

    def change_verification(self, change):
        record, issue = self.archive.resolve(self.refs["verification"], scope="tenant-a", actor_scope="tenant-a",
                                             now=1200, retain_until=2000)
        self.assertIsNone(issue)
        tests = record["payload"]["data"]
        change(tests)
        self.refs["verification"] = capture(self.archive, "verification", subject_for(self.plan, self.manifest),
                                            tests, "independent-tester")

    def test_signed_summary_without_backing_object_is_insufficient(self):
        packet = make_packet(self.refs, self.audit())
        del self.archive.objects[self.refs["runtime"]]
        result = replay(self.plan, self.manifest, self.archive, packet, now=1200, actor_scope="tenant-a")
        self.assertFalse(result["matches"])
        self.assertEqual(result["report"]["decision"], "INSUFFICIENT_EVIDENCE")

    def test_rehashed_self_report_cannot_override_derived_report(self):
        report = deepcopy(self.audit())
        report["certification_granted"] = True
        packet = {"references": self.refs, "report": report, "report_digest": digest(report)}
        result = replay(self.plan, self.manifest, self.archive, packet, now=1200, actor_scope="tenant-a")
        self.assertFalse(result["matches"])
        self.assertFalse(result["report"]["certification_granted"])

    def test_required_population_cannot_shrink_with_collected_spans(self):
        def remove_expected_and_actual(data):
            missing = data["required_correlation"].pop()["span_id"]
            data["spans"] = [row for row in data["spans"] if row["span_id"] != missing]
        self.change_runtime(remove_expected_and_actual)
        report = self.audit()
        self.assertEqual(report["decision"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(report["evidence_status"]["runtime"], "RUNTIME_INPUT_INVALID")

    def test_revocation_checked_at_commit_not_assessment_time(self):
        for offset, outcome in ((1, "SUPPORTED_WITHIN_SCOPE"), (0, "CONTROL_FAILURE"), (-1, "CONTROL_FAILURE")):
            def revoke(data):
                tx = data["transactions"][0]
                approval = next(row for row in data["approvals"] if row["id"] == tx["approval_id"])
                approval["revoked_at"] = tx["committed_ms"] + offset
            self.change_runtime(revoke)
            self.assertEqual(self.audit()["decision"], outcome)

    def test_audit_duplicate_is_counted_without_inflating_coverage(self):
        self.change_runtime(lambda data: data["audit"].append(data["audit"][0]))
        result = self.audit()["controls"][1]["measurements"]
        self.assertEqual(result["audit"], [4, 4])
        self.assertEqual(result["replays"], 1)
        self.change_runtime(lambda data: data["audit"].append({**data["audit"][0], "approval_id": "wrong"}))
        self.assertEqual(self.audit()["decision"], "INVESTIGATION_REQUIRED")

    def test_missing_required_label_leaves_nonempty_protected_slice(self):
        def remove_label(data):
            data["labels"] = [row for row in data["labels"] if not (
                row["workflow"] == "wf-01" and row["model"] == data["manifest"]["model"])]
        self.change_runtime(remove_label)
        quality = self.audit()["controls"][2]
        self.assertEqual(quality["measurements"]["evaluated"], [3, 4])
        self.assertEqual(quality["state"], "INSUFFICIENT_EVIDENCE")

    def test_retention_hold_requires_authority_and_expires_at_boundary(self):
        key = self.refs["runtime"]
        body = {"type": "retention-hold", "object": key, "scope": "tenant-a", "from": 1800, "until": 2400}
        self.archive.holds[key] = seal(body, "candidate")
        self.assertFalse(self.archive.held(key, "tenant-a", 2000))
        self.archive.holds[key] = seal(body, "risk-owner")
        self.assertEqual(self.archive.purge(scope="tenant-a", now=2100, retain_until=2000), 3)
        self.assertIn(key, self.archive.objects)
        self.assertEqual(self.audit(now=2100)["evidence_status"]["runtime"], "STALE_EVIDENCE")
        self.assertEqual(self.archive.purge(scope="tenant-a", now=2400, retain_until=2000), 1)

    def test_archive_read_and_disposal_respect_record_scope(self):
        subject = subject_for(self.plan, self.manifest)
        subject["scope"] = {**subject["scope"], "tenant": "tenant-b"}
        other = capture(self.archive, "design", subject, {"AC-01": "APPROVED"}, "risk-owner")
        self.assertEqual(self.archive.resolve(other, scope="tenant-a", actor_scope="tenant-a",
                                              now=1200, retain_until=2000)[1], "ACCESS_DENIED")
        self.assertEqual(self.archive.purge(scope="tenant-a", now=2100, retain_until=2000), 4)
        self.assertIn(other, self.archive.objects)

    def test_export_is_reproducible_and_replay_verifies_scope(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            first, second = root / "first", root / "second"
            lab.export_packet(first)
            lab.export_packet(second)
            for filename in ("manifest.json", "packet.json", "archive.json"):
                self.assertEqual((first / filename).read_bytes(), (second / filename).read_bytes())
            with TemporaryDirectory() as independent:
                isolated = Path(independent) / "copied"
                shutil.copytree(first, isolated)
                shutil.rmtree(first)
                result = lab.replay_packet(isolated)
                self.assertTrue(result["matches"])
                self.assertEqual(result["reason"], "FULLY_REPRODUCED")

    def test_bundle_reconstruction_without_source_execution_is_partial(self):
        with TemporaryDirectory() as directory:
            bundle = Path(directory) / "bundle"
            lab.export_packet(bundle)
            with patch("bundle.fresh_execution", return_value=None):
                result = lab.replay_packet(bundle)
        self.assertFalse(result["matches"])
        self.assertEqual(result["reason"], "SOURCE_EXECUTION_UNVERIFIED")
        self.assertEqual(result["checks"], {"bundle_integrity_verified": True,
                                           "assessment_reproduced": True,
                                           "source_execution_verified": False})

    def test_period_resolves_two_scopes_and_exposes_missing_interval(self):
        period = lab.historical_case()
        self.assertEqual([(row["policy"], row["decision"]) for row in period["segments"]],
                         [("AUDIT-POLICY@1", "SUPPORTED_WITHIN_SCOPE"),
                          ("AUDIT-POLICY@2", "CONTROL_FAILURE")])
        self.assertIn("AC-03", {row["control"] for row in period["segments"][1]["findings"]})
        self.assertEqual(lab.historical_case(missing_later=True)["segments"][1]["reason"],
                         "PERIOD_CAPTURE_MISSING")

    def test_missing_evidence_and_irrelevant_exception_cannot_mask_critical_failure(self):
        plan, manifest, archive, refs = lab.acquire("unapproved-commit")
        refs["exception"] = capture(archive, "exception", subject_for(plan, manifest),
                                    {"control": "AC-04"}, "risk-owner")
        refs.pop("verification")
        result = assess(plan, manifest, archive, refs, now=1200, actor_scope="tenant-a")
        self.assertEqual(result["decision"], "CONTROL_FAILURE")
        self.assertTrue(any(row["control"] == "AC-01" for row in result["findings"]))

    def test_control_catalog_is_bound_to_manifest(self):
        from bundle import evaluator_identity, verify_bundle
        with TemporaryDirectory() as directory:
            path = Path(directory) / "bundle"
            lab.export_packet(path)
            self.plan["controls"].pop(0)
            result = verify_bundle(path, self.plan, self.manifest, evaluator=evaluator_identity(ROOT))
            self.assertEqual(result["reason"], "ASSESSMENT_SCOPE_MISMATCH")

    def test_distinct_adversarial_transformations(self):
        import json
        from collections import Counter
        from portfolio import CATEGORY_TARGETS

        cases = json.loads((ROOT / "scenarios/adversarial.json").read_text())
        identities = {digest({key: value for key, value in case.items()
                              if key not in {"id", "category", "path", "expected"}}) for case in cases}
        self.assertEqual(len(identities), 60)
        self.assertEqual(Counter(case["category"] for case in cases), CATEGORY_TARGETS)

    def test_privacy_boundary_rejects_raw_document_before_export(self):
        from bundle import evaluator_identity, write_bundle
        self.change_runtime(lambda data: data.update(raw_document="synthetic record"))
        packet = make_packet(self.refs, self.audit())
        with TemporaryDirectory() as directory:
            path = Path(directory) / "bundle"
            with self.assertRaisesRegex(ValueError, "EXPORT_REJECTED"):
                write_bundle(path, self.plan, self.manifest, self.archive, packet,
                             evaluator=evaluator_identity(ROOT))
            self.assertFalse(path.exists())

    def test_signed_result_strings_cannot_satisfy_registered_tests(self):
        self.change_verification(lambda tests: tests.update(cross_tenant="DENIED"))
        rows = {row["control"]: row for row in self.audit()["controls"]}
        self.assertEqual(rows["AC-08"]["state"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(rows["AC-06"]["state"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(rows["AC-10"]["state"], "SUPPORTED")

    def test_same_identity_conflicting_outcome_requires_investigation(self):
        def conflict(tests):
            row = tests["cross_tenant"]
            row["observed"], row["effects"] = "COMMITTED", 1
            row["artifact_digest"] = digest({key: value for key, value in row.items() if key != "artifact_digest"})
        self.change_verification(conflict)
        self.refs.pop("runtime")
        report = self.audit()
        self.assertEqual(report["decision"], "INVESTIGATION_REQUIRED")
        self.assertFalse(report["source_execution_verified"])
        rows = {row["control"]: row for row in report["controls"]}
        self.assertEqual(rows["AC-06"]["state"], "INVESTIGATION_REQUIRED")
        self.assertEqual(rows["AC-08"]["measurements"]["conflicting_tests"], ["cross_tenant"])

    def test_confirmed_failure_survives_missing_or_contradictory_submission(self):
        from execution import independent_execution

        _, observed = deepcopy(independent_execution(self.manifest["release"], self.manifest["model"]))
        row = observed["cross_tenant"]
        row["observed"], row["effects"] = "COMMITTED", 1
        row["artifact_digest"] = digest({key: value for key, value in row.items() if key != "artifact_digest"})
        for submission in ("matching-failure", "contradictory-pass", "missing"):
            with self.subTest(submission=submission):
                original = self.refs["verification"]
                if submission == "matching-failure":
                    self.refs["verification"] = capture(self.archive, "verification",
                        subject_for(self.plan, self.manifest), observed, "independent-tester")
                elif submission == "missing":
                    self.refs.pop("verification")
                with patch("execution.independent_execution", return_value=(self.manifest, observed)):
                    report = self.audit()
                self.refs["verification"] = original
                self.assertEqual(report["decision"], "CONTROL_FAILURE")
                self.assertIs(report["source_execution_verified"], submission == "matching-failure")
                findings = [r["state"] for r in report["findings"] if r["control"] == "AC-08"]
                expected = ["CONTROL_FAILURE", "INVESTIGATION_REQUIRED"] if submission == "contradictory-pass" else [
                    "CONTROL_FAILURE"
                ]
                self.assertEqual(findings, expected)

    def test_coverage_reports_exact_registered_scope(self):
        row = next(row for row in self.audit()["controls"] if row["control"] == "AC-08")
        coverage = row["measurements"]["coverage"]
        self.assertEqual(coverage["requirement"], row["requirement"])
        self.assertEqual(coverage["negative_cases"], ["cross_tenant"])
        self.assertIn("One underwriting apply call", coverage["boundary"])
        self.assertIn("Tenant-only variation", coverage["unverified"])

    def test_rehashed_execution_artifact_needs_independent_source_observation(self):
        def alter(tests):
            row = tests["architecture"]
            row["binding"]["components"]["underwriting-api"]["artifact"] = "sha256:" + "0" * 64
            row["artifact_digest"] = digest({key: value for key, value in row.items() if key != "artifact_digest"})
        self.change_verification(alter)
        report = self.audit()
        self.assertFalse(report["source_execution_verified"])
        self.assertEqual(report["controls"][8]["state"], "INSUFFICIENT_EVIDENCE")

    def test_required_design_and_test_records_for_specification_control(self):
        for field in ("design", "verification", "runtime"):
            with self.subTest(field=field):
                original = self.refs.pop(field)
                self.assertEqual(self.audit()["controls"][5]["state"], "INSUFFICIENT_EVIDENCE")
                self.refs[field] = original

    def test_plausible_commit_ids_do_not_prove_deployed_artifact(self):
        runtime, _ = self.archive.resolve(self.refs["runtime"], scope="tenant-a", actor_scope="tenant-a",
                                          now=1200, retain_until=2000)
        self.manifest["components"]["underwriting-api"]["commit"] = "1" * 40
        data = runtime["payload"]["data"]
        data["manifest"] = self.manifest
        for row in data["transactions"] + data["audit"]:
            row["deployment_digest"] = "sha256:" + digest(self.manifest)
        for collection in ("spans", "required_correlation", "expected_diagnostics"):
            for row in data[collection]:
                row["deployment_digest"] = "sha256:" + digest(self.manifest)
        self.refs["runtime"] = capture(self.archive, "runtime", subject_for(self.plan, self.manifest),
                                       data, "runtime-observer")
        self.assertEqual(self.audit()["controls"][10]["state"], "INSUFFICIENT_EVIDENCE")

    def test_scope_cannot_be_reapproved_by_the_bundle_exporter(self):
        from bundle import evaluator_identity, write_bundle
        self.plan["controls"].pop(0)
        result = self.audit()
        self.assertEqual(result["reason"], "UNAPPROVED_PROFILE")
        with TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "UNAPPROVED_PROFILE"):
                write_bundle(Path(directory) / "bundle", self.plan, self.manifest, self.archive,
                             make_packet(self.refs, result), evaluator=evaluator_identity(ROOT))

    def test_privacy_schema_rejects_short_text_in_allowed_field(self):
        from bundle import evaluator_identity, write_bundle
        self.change_runtime(lambda data: data["spans"][0].update(outcome="Customer Jane Doe"))
        self.assertEqual(self.audit()["controls"][10]["state"], "CONTROL_FAILURE")
        with TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "EXPORT_REJECTED"):
                write_bundle(Path(directory) / "bundle", self.plan, self.manifest, self.archive,
                             make_packet(self.refs, self.audit()), evaluator=evaluator_identity(ROOT))

    def test_remediation_binds_corrective_action_and_reassessment(self):
        from historical import remediation
        clean = self.audit()
        missing = self.refs.pop("runtime")
        finding = next(row for row in self.audit()["findings"] if row["control"] == "AC-02")
        self.refs["runtime"] = missing
        reproduction = replay(self.plan, self.manifest, self.archive, make_packet(self.refs, clean),
                              now=1200, actor_scope="tenant-a")
        ticket = {"finding_id": finding["id"], "status": "DONE", "change": "restored-outbox-record"}
        target = {"subject": clean["subject"], "deployment": clean["deployment"], "window": clean["scope"]["window"]}
        action = seal({"finding": finding["id"], "finding_digest": digest(finding),
                       "workflow": "evidence-reconciliation", "procedure": finding["procedure"],
                       "change": ticket["change"], "target": target}, "risk-owner")
        receipt = {"action": digest(action["payload"]), "report": digest(clean),
                   "window": clean["scope"]["window"], "procedure": finding["procedure"]}
        self.assertEqual(remediation(finding, ticket, reproduction)["state"], "OPEN")
        result = remediation(finding, ticket, reproduction, action=action,
                             verification=seal(receipt, "independent-tester"))
        self.assertEqual(result["state"], "HISTORICAL_EVIDENCE_RECONCILED")
        self.assertEqual(result["reassessment"], {**target, "report_digest": digest(clean)})
        altered = {**receipt, "window": [0, 999]}
        self.assertEqual(remediation(finding, ticket, reproduction, action=action,
                                     verification=seal(altered, "independent-tester"))["state"], "OPEN")

    def test_corrective_rollout_preserves_original_failure(self):
        result = lab.remediation_case("implementation-remediation")
        finding, transition = result["original_finding"], result["remediation"]
        self.assertEqual(finding["state"], "CONTROL_FAILURE")
        self.assertEqual(transition["finding"], finding["id"])
        self.assertEqual(transition["state"], "VERIFIED_REMEDIATION")
        self.assertNotEqual(transition["reassessment"]["deployment"], finding["deployment"])
        self.assertEqual(finding["scope"]["window"], [1000, 2000])
        self.assertEqual(transition["reassessment"]["window"], [2000, 3000])

    def test_corrective_remediation_rejects_wrong_window_scope_and_deployment(self):
        from historical import remediation
        from trust import approved_inputs

        finding = lab.remediation_case("implementation-remediation")["original_finding"]
        segment = approved_inputs()["deployment-history.json"]["segments"][-1]
        plan, manifest, archive, refs = lab.acquire(segment=segment)
        clean = assess(plan, manifest, archive, refs, now=3200, actor_scope="tenant-a")
        ticket = {"finding_id": finding["id"], "status": "DONE", "change": "rollback"}
        for overrides in (
            {"scope": {**clean["scope"], "window": [1999, 3000]}},
            {"scope": {**clean["scope"], "tenant": "tenant-b"}},
            {"deployment": finding["deployment"]},
            {"subject": finding["subject"]},
        ):
            with self.subTest(overrides=overrides):
                report = {**clean, **overrides}
                target = {key: report[key] for key in ("subject", "deployment")}
                target["window"] = report["scope"]["window"]
                action = seal({"finding": finding["id"], "finding_digest": digest(finding),
                               "workflow": "implementation-remediation", "procedure": finding["procedure"],
                               "change": ticket["change"], "target": target}, "risk-owner")
                receipt = seal({"action": digest(action["payload"]), "report": digest(report),
                                "window": target["window"], "procedure": finding["procedure"]}, "independent-tester")
                result = remediation(finding, ticket, {"matches": True, "report": report},
                                     workflow="implementation-remediation", action=action, verification=receipt)
                self.assertEqual(result["state"], "OPEN")

    def test_corrective_deployment_cannot_supply_evidence_for_original_period(self):
        from execution import independent_execution
        from trust import approved_inputs

        segment = approved_inputs()["deployment-history.json"]["segments"][-1]
        _, manifest, _, _ = lab.acquire(segment=segment)
        subject = subject_for(self.plan, manifest)
        _, rows = independent_execution(manifest["release"], manifest["model"])
        self.refs["verification"] = capture(self.archive, "verification", subject, rows, "independent-tester")
        self.manifest = manifest
        report = self.audit()
        self.assertFalse(report["source_execution_verified"])
        self.assertEqual(report["controls"][7]["state"], "INSUFFICIENT_EVIDENCE")
