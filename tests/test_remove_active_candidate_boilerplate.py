from __future__ import annotations

import unittest

from scripts import remove_active_candidate_boilerplate as cleanup


class ActiveCandidateBoilerplateTests(unittest.TestCase):
    def test_updates_only_requested_frontmatter_date(self):
        text = "---\nupdated_at: \"2026-09-20\"\nlast_verified_at: \"2026-09-20\"\n---\nBody\n"
        value = cleanup.set_frontmatter_date(text, "updated_at", "2026-09-21")
        self.assertIn('updated_at: "2026-09-21"', value)
        self.assertIn('last_verified_at: "2026-09-20"', value)


if __name__ == "__main__":
    unittest.main()
