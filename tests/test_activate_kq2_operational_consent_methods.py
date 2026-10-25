from __future__ import annotations

import unittest

from scripts import activate_kq2_operational_consent_methods as consent


class OperationalConsentActivationTests(unittest.TestCase):
    def test_forbidden_rights_terms_exclude_distribution_language(self):
        self.assertIsNotNone(consent.FORBIDDEN_RIGHTS.search("商业使用许可"))
        self.assertIsNone(consent.FORBIDDEN_RIGHTS.search("客户授权提醒与退出机制"))

    def test_exact_cohort_size(self):
        self.assertEqual(4,len(consent.IDS))


if __name__=="__main__": unittest.main()
