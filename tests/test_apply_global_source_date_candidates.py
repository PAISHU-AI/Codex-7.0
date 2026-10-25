from __future__ import annotations

import unittest

from scripts import apply_global_source_date_candidates as apply_dates


class ApplyGlobalSourceDateTests(unittest.TestCase):
    def test_frontmatter_rewrite_changes_only_dates(self):
        original = "---\nsource_date: null\nupdated_at: \"2026-09-17\"\nlast_verified_at: null\n---\n\nBody\n"
        rewritten = apply_dates.rewrite_frontmatter(original, "2026-07-29", "2026-09-20")
        self.assertIn('source_date: "2026-07-29"', rewritten)
        self.assertIn('updated_at: "2026-09-20"', rewritten)
        self.assertIn("last_verified_at: null", rewritten)
        self.assertTrue(rewritten.endswith("\n\nBody\n"))

    def test_frontmatter_refuses_conflicting_source_date(self):
        with self.assertRaises(apply_dates.SourceDateApplyError):
            apply_dates.rewrite_frontmatter(
                "---\nsource_date: 2025-01-01\nupdated_at: 2026-09-17\n---\n",
                "2026-07-29", "2026-09-20")

    def test_table_rewrite_is_key_bounded(self):
        text = ("| source_id | relative_path | sha256 | source_date | registered_at | access_tier | linked_knowledge_ids | status |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
                "| SRC-1 | a | sha256:x | null | 2026-09-17 | internal | KB-1 | registered |\n")
        rewritten, changed = apply_dates.rewrite_table(
            text, ("source_id", "relative_path", "sha256", "source_date", "registered_at",
                   "access_tier", "linked_knowledge_ids", "status"),
            "source_id", {"SRC-1": {"source_date": "2026-07-29"}})
        self.assertEqual(1, changed)
        self.assertIn("| 2026-07-29 |", rewritten)


if __name__ == "__main__":
    unittest.main()
