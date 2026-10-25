import unittest

from scripts import correct_ecommerce_platform_matrix_web_evidence as subject


class CorrectEcommercePlatformMatrixEvidenceTests(unittest.TestCase):
    def test_correction_uses_new_source_and_frozen_prehashes(self):
        self.assertEqual(subject.NEW_SOURCE_ID, "SRC-20260921-003")
        self.assertEqual(len(subject.EXPECTED_PREHASHES), 4)
        self.assertTrue(all(value.startswith("sha256:")
                            for value in subject.EXPECTED_PREHASHES.values()))

    def test_corrected_source_marks_old_record_superseded(self):
        row = subject.append_corrected_source("# Source Index\n", "sha256:abc")
        self.assertIn("supersedes_source_record_SRC-20260921-002", row)
        self.assertIn("mixed_read_status", row)


if __name__ == "__main__":
    unittest.main()
