import unittest

from scripts import activate_ecommerce_platform_matrix_web_verified as subject


class EcommercePlatformMatrixWebActivationTests(unittest.TestCase):
    def test_exact_scope_and_new_source(self):
        self.assertEqual(len(subject.IDS), 2)
        self.assertEqual(subject.NEW_SOURCE_ID, "SRC-20260921-002")
        self.assertIn("official-web-verification.md", subject.NEW_SOURCE_REL)

    def test_source_index_records_qualified_internal_scope(self):
        row = subject.append_source_index("# Source Index\n", "sha256:abc")
        self.assertIn("qualified_use", row)
        self.assertIn("known_gaps_preserved", row)
        self.assertIn("internal", row)


if __name__ == "__main__":
    unittest.main()
