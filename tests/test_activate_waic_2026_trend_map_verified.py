import unittest

from scripts import activate_waic_2026_trend_map_verified as subject


class WaicTrendMapActivationTests(unittest.TestCase):
    def test_scope_is_single_document_and_prehash_bound(self):
        self.assertIn("TREND-MAP", subject.KNOWLEDGE_ID)
        self.assertEqual(len(subject.EXPECTED_PREHASHES), 5)
        self.assertEqual(subject.NEW_SOURCE_ID, "SRC-20260921-002")


if __name__ == "__main__":
    unittest.main()
