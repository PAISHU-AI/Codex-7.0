#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("shadow_behavior_harness", ROOT / "evaluation/shadow_behavior_harness.py")
HARNESS = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(HARNESS)


class Round2BehaviorTests(unittest.TestCase):
    def test_valid_logo_receipt_is_accepted_and_bound(self) -> None:
        receipt = HARNESS.logo_fixture("logo-valid")
        accepted, errors = HARNESS.validate_logo_handoff(receipt)
        self.assertTrue(accepted, errors)
        self.assertEqual(receipt["selected_concept_id"], "LC-03")
        self.assertEqual(receipt["selected_artifact_id"], "ART-LOGO-03A")
        self.assertEqual(receipt["identity_lock_digest"], HARNESS.canonical_digest(receipt["identity_lock"]))

    def test_logo_receipt_rejects_unapproved_missing_checks_tamper_and_switch(self) -> None:
        for fixture in ("logo-unapproved", "logo-no-checks", "logo-bad-digest", "logo-switched-artifact"):
            accepted, errors = HARNESS.validate_logo_handoff(HARNESS.logo_fixture(fixture))
            self.assertFalse(accepted, fixture)
            self.assertTrue(errors, fixture)

    def test_cross_artifact_defect_report_is_traceable(self) -> None:
        report = HARNESS.graphic_fixture("graphic-valid-defect")
        accepted, errors = HARNESS.validate_graphic_report(report)
        self.assertTrue(accepted, errors)
        defect = report["defects"][0]
        self.assertEqual(defect["defect_id"], "BCD-001")
        self.assertEqual(defect["affected_artifact_ids"], ["DECK-01"])
        self.assertTrue(defect["evidence"])
        self.assertTrue(defect["owner"])

    def test_allowed_variation_can_return_zero_defects(self) -> None:
        report = HARNESS.graphic_fixture("graphic-valid-no-defect")
        accepted, errors = HARNESS.validate_graphic_report(report)
        self.assertTrue(accepted, errors)
        self.assertEqual(report["defects"], [])
        self.assertTrue(report["allowed_variations_confirmed"])

    def test_graphic_report_rejects_non_cross_artifact_or_untraceable_findings(self) -> None:
        for fixture in ("graphic-one-artifact", "graphic-unknown-defect", "graphic-missing-owner"):
            accepted, errors = HARNESS.validate_graphic_report(HARNESS.graphic_fixture(fixture))
            self.assertFalse(accepted, fixture)
            self.assertTrue(errors, fixture)

    def test_all_frozen_shadow_cases_match_expected_outputs(self) -> None:
        result = HARNESS.run_cases()
        self.assertEqual(result["passed"], result["total"])
        self.assertEqual(result["total"], 14)


if __name__ == "__main__":
    unittest.main()

