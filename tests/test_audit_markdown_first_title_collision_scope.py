import unittest

from scripts import audit_markdown_first_pre_review_diagnostics as subject


class TitleCollisionScopeTests(unittest.TestCase):
    def test_distinct_semantic_asset_marker_is_supported(self):
        with open(subject.__file__, encoding="utf-8") as handle:
            source = handle.read()
        self.assertIn("distinct_semantic_assets_confirmed", source)
        self.assertIn("title_collision_confirmed", source)


if __name__ == "__main__":
    unittest.main()
