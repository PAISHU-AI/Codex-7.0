import unittest

from scripts import build_health_report_title_collision_ledger as subject


class HealthReportTitleCollisionLedgerTests(unittest.TestCase):
    def test_asset_scope_is_exact(self):
        self.assertEqual(
            "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026",
            subject.ASSET,
        )

    def test_schema_does_not_claim_exact_duplicates(self):
        self.assertEqual("paishu/health-report-title-collision-ledger-v1", subject.SCHEMA)


if __name__ == "__main__":
    unittest.main()
