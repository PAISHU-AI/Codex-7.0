import unittest

from scripts import activate_online_verified_governance_wave as subject


class OnlineVerifiedGovernanceWaveTests(unittest.TestCase):
    def test_wave_is_exact_and_internal(self):
        self.assertEqual(len(subject.WAVE), 3)
        self.assertTrue(all("verification_scope" in row["fields"]
                            for row in subject.WAVE.values()))
        self.assertEqual(len(subject.EXPECTED_PREHASHES), 11)

    def test_source_rows_are_qualified(self):
        row = subject.append_source_row("# Source\n", "SRC-X", "a.md",
                                        "sha256:abc", ["KB-X"])
        self.assertIn("qualified_internal_use", row)
        self.assertIn("point_in_time_recheck", row)


if __name__ == "__main__":
    unittest.main()
