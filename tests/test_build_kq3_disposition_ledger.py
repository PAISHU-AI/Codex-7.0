import unittest

from scripts import build_kq3_disposition_ledger as subject


class Kq3DispositionLedgerTests(unittest.TestCase):
    def test_groups_are_mutually_exclusive(self):
        self.assertEqual("A_source_date_only", subject.classify(["source_date_missing"]))
        self.assertEqual("B_pending_marker", subject.classify(["pending_markers"]))
        self.assertEqual("C_title_scope", subject.classify(["normalized_title_duplicate"]))
        self.assertEqual(
            "D_pending_and_title_scope",
            subject.classify(["pending_markers", "normalized_title_duplicate"]),
        )

    def test_date_evidence_does_not_promote_candidates(self):
        self.assertEqual("none", subject.date_evidence({"candidate_count": 0, "remediation_status": "source_date_missing"}))
        self.assertEqual("candidate_only", subject.date_evidence({"candidate_count": 1, "remediation_status": "single_candidate_review"}))
        self.assertEqual("conflicting_candidates", subject.date_evidence({"candidate_count": 2, "remediation_status": "multiple_candidates_review"}))


if __name__ == "__main__":
    unittest.main()
