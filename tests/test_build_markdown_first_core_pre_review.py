from __future__ import annotations

import unittest

from scripts import build_markdown_first_core_pre_review as pre


class CorePreReviewTests(unittest.TestCase):
    def test_kq3_without_enhanced_flags_uses_standard_lane(self):
        lane, actions = pre.classify({
            "diagnostic_class": "KQ3",
            "flags": ["source_date_missing", "pending_markers"],
            "proposed_actions": ["resolve_or_preserve_pending_markers"],
            "source_date_candidates": [],
        })
        self.assertEqual("standard_source_applicability_review", lane)
        self.assertIn("request_or_confirm_source_date", actions)

    def test_claim_or_rights_flag_uses_enhanced_lane(self):
        lane, _ = pre.classify({
            "diagnostic_class": "KQ2",
            "flags": ["numeric_claim", "rights_terms"],
            "proposed_actions": ["verify_quantitative_claims_and_time_scope"],
            "source_date_candidates": [{"value": "2026-01-01"}],
        })
        self.assertEqual("enhanced_claim_rights_review", lane)

    def test_sensitive_flag_fails_closed(self):
        with self.assertRaises(pre.PreReviewError):
            pre.classify({
                "diagnostic_class": "KQ1",
                "flags": ["email_address"],
                "proposed_actions": [],
                "source_date_candidates": [],
            })


if __name__ == "__main__":
    unittest.main()
