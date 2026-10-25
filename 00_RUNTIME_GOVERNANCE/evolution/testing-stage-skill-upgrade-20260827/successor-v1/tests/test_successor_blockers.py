import copy
import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "candidate/portable-runtime/.codex/skills/40-qa-pro"
HELPER = QA / "scripts/qa_planner.py"
SCHEMA = QA / "references/test-execution-receipt.schema.json"
SPEC = importlib.util.spec_from_file_location("successor_qa_planner", HELPER)
qa = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(qa)


def minimal_receipt():
    return {
        "schema_version": "paishu-qa/test-execution-receipt-v1",
        "receipt_id": "receipt-successor",
        "scope": {"targets": ["module"]},
        "selection": {
            "selection_mode": "explicit",
            "reason": "frozen focused selection",
            "selected_test_ids": ["focused"],
            "risk_gaps": [],
        },
        "dag": {"nodes": ["focused"], "edges": [], "acyclic": True},
        "batches": [],
        "commands": {"focused": ["python3", "-m", "unittest"]},
        "results": [],
        "failure_clusters": [],
        "retries": [],
        "coverage_delta": {"status": "unavailable", "evidence_refs": []},
        "risk_gaps": [],
        "handoffs": [],
        "status": "partial",
        "residual_risk": [],
    }


def valid_model_evaluation():
    return {
        "golden_set_id": "golden-1",
        "golden_set_sha256": "sha256:golden",
        "baseline_id": "baseline-1",
        "baseline_result_sha256": "sha256:baseline",
        "scorer_versions": {"quality": "1", "regression": "1", "drift": "1"},
        "calibration_evidence_refs": ["evidence:calibration"],
        "thresholds": {
            "minimum_quality": 0.8,
            "maximum_regression": 0.1,
            "maximum_drift": 0.2,
            "maximum_latency_ms": 1000,
            "maximum_usage": 100,
            "maximum_estimated_cost": 1.0,
        },
        "supplied_results": [{
            "result_id": "model-result-1",
            "case_id": "case-1",
            "quality": 0.9,
            "regression": 0.05,
            "drift": 0.1,
            "latency_ms": 500,
            "usage": 50,
            "estimated_cost": 0.5,
            "source_refs": ["evidence:result-1"],
            "gate": "pass",
        }],
        "provider_invocation_count": 0,
    }


class SuccessorGraphRegressionTests(unittest.TestCase):
    def test_unrelated_graph_with_direct_catalog_coverage_uses_fallback(self):
        result = qa.select_impact(
            ["changed_module"],
            [{"id": "direct", "covers": ["changed_module"], "kind": "local"}],
            {"unrelated": []},
        )
        self.assertEqual(result["selection_mode"], "absent_graph_fallback")
        self.assertEqual(result["selected_test_ids"], ["direct"])
        self.assertEqual(result["risk_gaps"], [])

    def test_reachable_graph_relation_contributing_to_selection_uses_graph(self):
        result = qa.select_impact(
            ["changed_module"],
            [{"id": "contract", "covers": ["seam"], "kind": "focused"}],
            {"changed_module": ["seam"], "seam": []},
        )
        self.assertEqual(result["selection_mode"], "dependency_graph")
        self.assertEqual(result["selected_test_ids"], ["contract"])

    def test_reachable_but_noncontributing_graph_relation_uses_fallback(self):
        result = qa.select_impact(
            ["changed_module"],
            [{"id": "smoke", "covers": ["other"], "kind": "smoke"}],
            {"changed_module": ["uncovered_seam"]},
        )
        self.assertEqual(result["selection_mode"], "absent_graph_fallback")
        self.assertEqual(result["selected_test_ids"], ["smoke"])
        self.assertEqual(result["risk_gaps"], ["changed_module"])


class SuccessorReceiptRegressionTests(unittest.TestCase):
    def receipt_with_model(self):
        receipt = minimal_receipt()
        receipt["optional_model_evaluation"] = valid_model_evaluation()
        return receipt

    def test_valid_minimal_and_model_receipts_are_preserved(self):
        self.assertTrue(qa.validate_receipt(minimal_receipt())["valid"])
        self.assertTrue(qa.validate_receipt(self.receipt_with_model())["valid"])

    def test_scope_is_closed_and_requires_typed_targets(self):
        mutations = [
            {"targets": ["module"], "nested": {"smuggled": True}},
            {},
            {"targets": "module"},
            {"targets": [""]},
        ]
        for scope in mutations:
            with self.subTest(scope=scope):
                receipt = minimal_receipt()
                receipt["scope"] = scope
                with self.assertRaises(qa.PlanError):
                    qa.validate_receipt(receipt)

    def test_model_nested_objects_and_results_are_closed(self):
        paths = [
            ("scorer_versions", "unknown"),
            ("thresholds", "unknown"),
            ("supplied_results", 0),
        ]
        for parent, child in paths:
            with self.subTest(parent=parent):
                receipt = self.receipt_with_model()
                if parent == "supplied_results":
                    receipt["optional_model_evaluation"][parent][child]["smuggled"] = True
                else:
                    receipt["optional_model_evaluation"][parent][child] = {"smuggled": True}
                with self.assertRaisesRegex(qa.PlanError, "extra properties"):
                    qa.validate_receipt(receipt)

    def test_model_missing_and_wrong_typed_fields_reject(self):
        receipt = self.receipt_with_model()
        del receipt["optional_model_evaluation"]["thresholds"]["maximum_usage"]
        with self.assertRaisesRegex(qa.PlanError, "missing"):
            qa.validate_receipt(receipt)
        receipt = self.receipt_with_model()
        receipt["optional_model_evaluation"]["supplied_results"][0]["usage"] = "50"
        with self.assertRaises(qa.PlanError):
            qa.validate_receipt(receipt)

    def test_nonfinite_negative_and_out_of_range_model_values_reject(self):
        mutations = [
            ("thresholds", "maximum_latency_ms", float("nan")),
            ("thresholds", "maximum_usage", float("inf")),
            ("thresholds", "maximum_estimated_cost", -0.01),
            ("supplied_results", "quality", 1.01),
            ("supplied_results", "latency_ms", -1),
        ]
        for area, field, value in mutations:
            with self.subTest(area=area, field=field, value=value):
                receipt = self.receipt_with_model()
                if area == "thresholds":
                    receipt["optional_model_evaluation"][area][field] = value
                else:
                    receipt["optional_model_evaluation"][area][0][field] = value
                with self.assertRaises(qa.PlanError):
                    qa.validate_receipt(receipt)

    def test_unknown_or_fabricated_model_gate_rejects(self):
        for gate in ("approved", "fail"):
            with self.subTest(gate=gate):
                receipt = self.receipt_with_model()
                receipt["optional_model_evaluation"]["supplied_results"][0]["gate"] = gate
                with self.assertRaises(qa.PlanError):
                    qa.validate_receipt(receipt)

    def test_model_result_requires_evidence_and_zero_integer_provider_count(self):
        receipt = self.receipt_with_model()
        receipt["optional_model_evaluation"]["supplied_results"][0]["source_refs"] = []
        with self.assertRaises(qa.PlanError):
            qa.validate_receipt(receipt)
        for value in (False, 0.0, 1):
            with self.subTest(provider_invocation_count=value):
                receipt = self.receipt_with_model()
                receipt["optional_model_evaluation"]["provider_invocation_count"] = value
                with self.assertRaises(qa.PlanError):
                    qa.validate_receipt(receipt)

    def test_retry_types_and_semantics_remain_closed(self):
        unsafe = [
            {"failure_class": "assertion", "attempt": 0, "max_attempts": 2, "idempotent": True, "retry_allowed": True},
            {"failure_class": "timeout", "attempt": 0, "max_attempts": 2, "idempotent": False, "retry_allowed": True},
            {"failure_class": "timeout", "attempt": 3, "max_attempts": 2, "idempotent": True, "retry_allowed": False},
            {"failure_class": "timeout", "attempt": True, "max_attempts": 2, "idempotent": True, "retry_allowed": False},
        ]
        for fields in unsafe:
            with self.subTest(fields=fields):
                receipt = minimal_receipt()
                receipt["retries"] = [{"result_id": "r1", "source_refs": ["result:r1"], **fields}]
                with self.assertRaises(qa.PlanError):
                    qa.validate_receipt(receipt)

    def test_helper_mirrors_schema_for_empty_arrays_types_and_nested_result_fields(self):
        mutations = [
            lambda receipt: receipt["scope"].update(targets=[]),
            lambda receipt: receipt["selection"].update(selected_test_ids=False),
            lambda receipt: receipt["selection"].update(risk_gaps=0),
            lambda receipt: receipt["dag"].update(nodes=False),
            lambda receipt: receipt.update(batches=[[]]),
            lambda receipt: receipt.update(commands={"focused": []}),
            lambda receipt: receipt.update(results=[{
                "result_id": "r1", "test_id": "focused", "status": "passed",
                "source_refs": ["result:r1"], "duration_ms": True,
            }]),
            lambda receipt: receipt.update(results=[{
                "result_id": "r1", "test_id": "focused", "status": "passed",
                "source_refs": ["result:r1"], "message": {"smuggled": True},
            }]),
            lambda receipt: receipt.update(failure_clusters=[{
                "failure_class": "timeout", "signature": "sig", "result_ids": [],
                "source_refs": ["result:r1"],
            }]),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(probe=index):
                receipt = minimal_receipt()
                mutate(receipt)
                with self.assertRaises(qa.PlanError):
                    qa.validate_receipt(receipt)

    def test_schema_closes_scope_model_objects_and_model_items(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertFalse(schema["properties"]["scope"]["additionalProperties"])
        model = schema["$defs"]["model_evaluation"]["properties"]
        self.assertFalse(model["scorer_versions"]["additionalProperties"])
        self.assertFalse(model["thresholds"]["additionalProperties"])
        self.assertEqual(model["supplied_results"]["items"], {"$ref": "#/$defs/model_result"})
        self.assertFalse(schema["$defs"]["model_result"]["additionalProperties"])


if __name__ == "__main__":
    unittest.main()
