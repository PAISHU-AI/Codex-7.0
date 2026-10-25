#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "evaluation/round3_shadow_contract_harness.py"
SPEC = importlib.util.spec_from_file_location("round3", PATH)
ROUND3 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(ROUND3)


class Round3SelectionBindingTests(unittest.TestCase):
    def test_canonical_serialization_is_exact(self) -> None:
        value = {"汉字": "值", "b": 2, "a": 1}
        self.assertEqual(ROUND3.canonical_json_bytes(value), '{"a":1,"b":2,"汉字":"值"}'.encode("utf-8"))
        self.assertTrue(ROUND3.selection_binding_digest(value).startswith("sha256:"))
        self.assertEqual(len(ROUND3.selection_binding_digest(value)), 71)

    def test_valid_receipt_functionally_binds_all_ids(self) -> None:
        receipt = ROUND3.valid_receipt()
        accepted, errors = ROUND3.validate_receipt(receipt)
        self.assertTrue(accepted, errors)
        binding = receipt["selection_binding"]
        self.assertEqual(binding["user_approval"]["selected_concept_id"], binding["selected_concept_id"])
        self.assertEqual(binding["user_approval"]["selected_artifact_id"], binding["selected_artifact_id"])
        self.assertTrue(all(row["artifact_id"] == binding["selected_artifact_id"] for row in binding["artifact_checks"]))

    def test_selected_artifact_switch_changes_only_selected_id_and_rejects(self) -> None:
        original = ROUND3.valid_receipt()
        switched = ROUND3.fixture("selected-artifact-switch-only")
        before = json.loads(json.dumps(original, ensure_ascii=False))
        after = json.loads(json.dumps(switched, ensure_ascii=False))
        before["selection_binding"]["selected_artifact_id"] = "ART-SWITCHED"
        self.assertEqual(before, after)
        accepted, errors = ROUND3.validate_receipt(switched)
        self.assertFalse(accepted)
        self.assertIn("approval_artifact_mismatch", errors)
        self.assertIn("check_artifact_mismatch", errors)
        self.assertIn("selection_binding_digest", errors)

    def test_every_negative_adversarial_and_overlap_fixture_rejects(self) -> None:
        names = (
            "unapproved", "approval-concept-mismatch", "approval-artifact-mismatch",
            "check-artifact-missing", "check-artifact-mismatch", "check-concept-mismatch",
            "digest-tamper", "selected-artifact-switch-only", "selected-concept-switch-only",
        )
        for name in names:
            accepted, errors = ROUND3.validate_receipt(ROUND3.fixture(name))
            self.assertFalse(accepted, name)
            self.assertTrue(errors, name)

    def test_frozen_round3_contract_cases_all_pass(self) -> None:
        result = ROUND3.run()
        self.assertEqual(result["passed"], result["total"])
        self.assertEqual(result["total"], 12)
        self.assertIn("not Skill or model behavior", result["label"])


if __name__ == "__main__":
    unittest.main()

