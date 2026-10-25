from __future__ import annotations

import unittest

from scripts import build_global_source_date_remediation as global_dates


class GlobalSourceDateRemediationTests(unittest.TestCase):
    def test_single_strong_candidate(self):
        status, proposed = global_dates.classify([
            {"value": "2026-07-29", "confidence": "strong"},
        ])
        self.assertEqual("single_strong_candidate", status)
        self.assertEqual("2026-07-29", proposed)

    def test_single_candidate_only_requires_review(self):
        status, proposed = global_dates.classify([
            {"value": "2026-07-29", "confidence": "candidate_only"},
        ])
        self.assertEqual("single_candidate_review", status)
        self.assertEqual("2026-07-29", proposed)

    def test_multiple_and_missing_never_propose(self):
        self.assertEqual(("multiple_candidates_review", None), global_dates.classify([
            {"value": "2026-07-28", "confidence": "strong"},
            {"value": "2026-07-29", "confidence": "strong"},
        ]))
        self.assertEqual(("source_date_missing", None), global_dates.classify([]))


if __name__ == "__main__":
    unittest.main()
