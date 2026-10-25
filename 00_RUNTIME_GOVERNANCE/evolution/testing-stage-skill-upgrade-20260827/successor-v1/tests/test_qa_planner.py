import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "candidate/portable-runtime/.codex/skills/40-qa-pro/scripts/qa_planner.py"
SPEC = importlib.util.spec_from_file_location("qa_planner", HELPER)
qa = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(qa)


class ImpactSelectionTests(unittest.TestCase):
    def setUp(self):
        self.catalog = [
            {"id": "test_api", "covers": ["api"], "kind": "focused"},
            {"id": "test_ui", "covers": ["ui"], "kind": "local"},
            {"id": "test_smoke", "covers": ["startup"], "kind": "smoke"},
        ]

    def test_graph_selection_traverses_to_test(self):
        result = qa.select_impact(["api"], self.catalog, {"api": ["test_api"]})
        self.assertEqual(result["selection_mode"], "dependency_graph")
        self.assertEqual(result["selected_test_ids"], ["test_api"])
        self.assertEqual(result["risk_gaps"], [])

    def test_absent_graph_selects_local_coverage(self):
        result = qa.select_impact(["ui"], self.catalog, None)
        self.assertEqual(result["selection_mode"], "absent_graph_fallback")
        self.assertEqual(result["selected_test_ids"], ["test_ui"])

    def test_absent_graph_deterministic_smoke_fallback_and_gap(self):
        result = qa.select_impact(["unknown"], self.catalog, {})
        self.assertEqual(result["selected_test_ids"], ["test_api"])
        self.assertEqual(result["risk_gaps"], ["unknown"])

    def test_nonempty_unusable_graph_enters_fallback(self):
        catalog = [{"id": "local_smoke", "covers": ["other"], "kind": "smoke"}]
        result = qa.select_impact(["changed_module"], catalog, {"unrelated": []})
        self.assertEqual(result["selection_mode"], "absent_graph_fallback")
        self.assertEqual(result["selected_test_ids"], ["local_smoke"])
        self.assertEqual(result["risk_gaps"], ["changed_module"])

    def test_nonempty_graph_with_catalog_relation_stays_graph_mode(self):
        catalog = [{"id": "contract_check", "covers": ["seam"], "kind": "focused"}]
        result = qa.select_impact(["changed_module"], catalog, {"changed_module": ["seam"]})
        self.assertEqual(result["selection_mode"], "dependency_graph")
        self.assertEqual(result["selected_test_ids"], ["contract_check"])


class DagBatchTests(unittest.TestCase):
    def test_cycle_rejected(self):
        tests = [
            {"id": "a", "depends_on": ["b"]},
            {"id": "b", "depends_on": ["a"]},
        ]
        with self.assertRaisesRegex(qa.PlanError, "cycle"):
            qa.build_batches(tests, 2, 2)

    def test_batches_are_stable_bounded_and_dependency_ordered(self):
        tests = [
            {"id": "c", "depends_on": ["a", "b"], "resources": {"cpu": 1}},
            {"id": "b", "depends_on": [], "resources": {"cpu": 1}},
            {"id": "a", "depends_on": [], "resources": {"cpu": 1}},
        ]
        batches = qa.build_batches(tests, max_parallel=3, max_batch_size=2, resource_budget={"cpu": 2})
        self.assertEqual(batches, [["a", "b"], ["c"]])
        self.assertTrue(all(len(batch) <= 2 for batch in batches))

    def test_oversized_resource_is_blocked(self):
        with self.assertRaisesRegex(qa.PlanError, "exceeds"):
            qa.build_batches([{"id": "a", "resources": {"gpu": 2}}], 1, 1, {"gpu": 1})


class FailureHandlingTests(unittest.TestCase):
    def test_only_eligible_idempotent_failure_retries_within_limit(self):
        self.assertTrue(qa.retry_decision("timeout", 0, 2, True)["retry_allowed"])
        self.assertFalse(qa.retry_decision("timeout", 2, 2, True)["retry_allowed"])
        self.assertFalse(qa.retry_decision("timeout", 0, 2, False)["retry_allowed"])
        for failure_class in qa.NEVER_RETRY:
            self.assertFalse(qa.retry_decision(failure_class, 0, 3, True)["retry_allowed"])

    def test_clusters_by_type_and_normalized_signature(self):
        results = [
            {"result_id": "r1", "status": "failed", "failure_class": "timeout", "error_code": "T", "message": "wait 123"},
            {"result_id": "r2", "status": "failed", "failure_class": "timeout", "error_code": "T", "message": "wait 456"},
            {"result_id": "r3", "status": "failed", "failure_class": "assertion", "error_code": "A", "message": "mismatch"},
            {"result_id": "r4", "status": "passed"},
        ]
        clusters = qa.cluster_failures(results)
        self.assertEqual(len(clusters), 2)
        timeout = next(item for item in clusters if item["failure_class"] == "timeout")
        self.assertEqual(timeout["result_ids"], ["r1", "r2"])


class ReceiptAndCommandTests(unittest.TestCase):
    def complete_receipt(self):
        return {
            "schema_version": "paishu-qa/test-execution-receipt-v1",
            "receipt_id": "receipt-1",
            "scope": {"targets": ["api"]},
            "selection": {
                "selection_mode": "explicit",
                "reason": "focused test supplied",
                "selected_test_ids": ["test_api"],
                "risk_gaps": [],
            },
            "dag": {"nodes": ["test_api"], "edges": [], "acyclic": True},
            "batches": [],
            "commands": {"test_api": ["python3", "-m", "unittest"]},
            "results": [],
            "failure_clusters": [],
            "retries": [],
            "coverage_delta": {"status": "unavailable", "evidence_refs": []},
            "risk_gaps": [],
            "handoffs": [],
            "status": "partial",
            "residual_risk": [],
        }

    def test_complete_receipt_validates(self):
        self.assertEqual(qa.validate_receipt(self.complete_receipt()), {"valid": True, "missing": []})

    def test_missing_receipt_field_rejected(self):
        receipt = self.complete_receipt()
        del receipt["coverage_delta"]
        with self.assertRaisesRegex(qa.PlanError, "coverage_delta"):
            qa.validate_receipt(receipt)

    def test_extra_top_level_property_rejected(self):
        receipt = self.complete_receipt()
        receipt["unexpected"] = True
        with self.assertRaisesRegex(qa.PlanError, "extra properties"):
            qa.validate_receipt(receipt)

    def test_wrong_top_level_and_nested_types_rejected(self):
        mutations = [
            ("receipt_id", 7),
            ("scope", []),
            ("batches", "not-an-array"),
            ("results", {}),
            ("optional_model_evaluation", "not-an-object"),
        ]
        for field, value in mutations:
            with self.subTest(field=field):
                receipt = self.complete_receipt()
                receipt[field] = value
                with self.assertRaises(qa.PlanError):
                    qa.validate_receipt(receipt)

    def test_failed_result_requires_source_and_typed_failure(self):
        receipt = self.complete_receipt()
        receipt["results"] = [{"result_id": "r1", "test_id": "test_api", "status": "failed", "source_refs": []}]
        with self.assertRaises(qa.PlanError):
            qa.validate_receipt(receipt)

    def test_unsafe_retry_classes_are_rejected_when_marked_allowed(self):
        unsafe = qa.NEVER_RETRY | {"unknown"}
        for failure_class in unsafe:
            with self.subTest(failure_class=failure_class):
                receipt = self.complete_receipt()
                receipt["retries"] = [{
                    "result_id": "r1", "failure_class": failure_class, "attempt": 0,
                    "max_attempts": 2, "idempotent": True, "retry_allowed": True,
                    "source_refs": ["result:r1"],
                }]
                with self.assertRaisesRegex(qa.PlanError, "semantic mismatch"):
                    qa.validate_receipt(receipt)

    def test_retry_attempt_beyond_declared_max_rejected(self):
        receipt = self.complete_receipt()
        receipt["retries"] = [{
            "result_id": "r1", "failure_class": "timeout", "attempt": 3,
            "max_attempts": 2, "idempotent": True, "retry_allowed": False,
            "source_refs": ["result:r1"],
        }]
        with self.assertRaisesRegex(qa.PlanError, "beyond"):
            qa.validate_receipt(receipt)

    def test_retry_allowed_mismatch_and_missing_source_rejected(self):
        receipt = self.complete_receipt()
        receipt["retries"] = [{
            "result_id": "r1", "failure_class": "timeout", "attempt": 0,
            "max_attempts": 2, "idempotent": True, "retry_allowed": False,
            "source_refs": ["result:r1"],
        }]
        with self.assertRaisesRegex(qa.PlanError, "semantic mismatch"):
            qa.validate_receipt(receipt)
        receipt["retries"][0]["retry_allowed"] = True
        receipt["retries"][0]["source_refs"] = []
        with self.assertRaises(qa.PlanError):
            qa.validate_receipt(receipt)

    def test_safe_retry_record_validates(self):
        receipt = self.complete_receipt()
        receipt["retries"] = [{
            "result_id": "r1", "failure_class": "timeout", "attempt": 0,
            "max_attempts": 2, "idempotent": True, "retry_allowed": True,
            "source_refs": ["result:r1"],
        }]
        self.assertTrue(qa.validate_receipt(receipt)["valid"])

    def test_string_command_rejected(self):
        with self.assertRaises(qa.PlanError):
            qa.validate_command("python3 -m unittest")

    def test_control_character_command_rejected(self):
        with self.assertRaises(qa.PlanError):
            qa.validate_command(["python3", "bad\ninput"])

    def test_shell_like_token_remains_inert_data(self):
        token = "$(untrusted)"
        self.assertEqual(qa.validate_command(["tool", token]), ["tool", token])


if __name__ == "__main__":
    unittest.main()
