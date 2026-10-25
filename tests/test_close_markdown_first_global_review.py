from __future__ import annotations

import unittest

from scripts import close_markdown_first_global_review as closeout


class GlobalReviewCloseoutTests(unittest.TestCase):
    def test_reason_codes_cover_date_diagnostics_and_resolutions(self):
        reasons = closeout.reason_codes(
            {"source_date": "null", "status": "review", "last_verified_at": "null"},
            {"diagnostic_class": "KQ2"},
            {"proposed_actions": ["confirm_rights_and_distribution_scope"]},
            {"required_resolutions": {"rights_review": False, "privacy_review": "not_required"}},
        )
        self.assertIn("source_date_missing", reasons)
        self.assertIn("diagnostic_review_open", reasons)
        self.assertIn("rights_review_unresolved", reasons)
        self.assertIn("applicability_not_verified", reasons)

    def test_set_source_date_removes_only_date_reason(self):
        reasons = closeout.reason_codes(
            {"source_date": "2026-07-29", "status": "review", "last_verified_at": "null"},
            {"diagnostic_class": "KQ4"},
            {"proposed_actions": ["ordinary_source_and_applicability_review"]},
            {"required_resolutions": {}},
        )
        self.assertNotIn("source_date_missing", reasons)
        self.assertIn("ordinary_source_and_applicability_review", reasons)

    def test_accepts_only_active_current_kq4_evidence_review(self):
        accepted = closeout.is_evidence_review_accepted(
            {"source_date": "2026-07-29", "status": "active",
             "freshness_status": "current", "last_verified_at": "2026-09-20"},
            {"diagnostic_class": "KQ4"},
            {"proposed_actions": ["ordinary_source_and_applicability_review"]},
            {"required_resolutions": {"rights_review": "not_required"}},
        )
        self.assertTrue(accepted)
        self.assertFalse(closeout.is_evidence_review_accepted(
            {"source_date": "2026-07-29", "status": "review",
             "freshness_status": "pending_review", "last_verified_at": "null"},
            {"diagnostic_class": "KQ4"},
            {"proposed_actions": ["ordinary_source_and_applicability_review"]},
            {"required_resolutions": {}},
        ))


if __name__ == "__main__":
    unittest.main()
