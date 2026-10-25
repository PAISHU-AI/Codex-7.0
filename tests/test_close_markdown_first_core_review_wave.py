from __future__ import annotations

import unittest

from scripts import close_markdown_first_core_review_wave as closeout


class CoreReviewCloseoutTests(unittest.TestCase):
    def test_missing_date_and_actions_keep_review(self):
        decision, reasons = closeout.decide({
            "source_date_candidates": [],
            "open_actions": ["confirm_rights_and_distribution_scope"],
        })
        self.assertEqual("keep_review", decision)
        self.assertIn("approved_source_date_missing", reasons)
        self.assertIn("confirm_rights_and_distribution_scope", reasons)

    def test_unresolved_date_candidate_still_keeps_review(self):
        decision, reasons = closeout.decide({
            "source_date_candidates": [{"value": "2026-01-01"}],
            "open_actions": ["review_source_date_candidate"],
        })
        self.assertEqual("keep_review", decision)
        self.assertEqual(["review_source_date_candidate"], reasons)

    def test_complete_evidence_requires_non_automatic_path(self):
        with self.assertRaises(closeout.CloseoutError):
            closeout.decide({"source_date_candidates": [{"value": "2026-01-01"}],
                             "open_actions": []})


if __name__ == "__main__":
    unittest.main()
