from __future__ import annotations

import unittest

from scripts import build_core_wave_source_date_candidates as dates


class SourceDateCandidateTests(unittest.TestCase):
    def test_extracts_whitelisted_context_without_raw_text(self):
        result = dates.extract_text_candidates("Captured: 2026-07-17\nordinary 2026-08-01")
        self.assertEqual([{"value": "2026-07-17", "evidence_type": "captured_at",
                           "confidence": "candidate_only"}], result)

    def test_extracts_chinese_organized_date(self):
        result = dates.extract_text_candidates("整理时间：2025年10月29日")
        self.assertEqual("2025-10-29", result[0]["value"])
        self.assertEqual("organized_at", result[0]["evidence_type"])

    def test_filename_candidate_and_invalid_date(self):
        self.assertEqual("2026-07-29", dates.extract_filename_candidates(
            "course-material-current-20260729.json")[0]["value"])
        self.assertEqual([], dates.extract_filename_candidates("bad-20260230.md"))


if __name__ == "__main__":
    unittest.main()
