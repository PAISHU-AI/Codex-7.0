from __future__ import annotations

import unittest

from scripts import mark_kq2_operational_consent_scope as scope


class OperationalConsentScopeTests(unittest.TestCase):
    def test_insert_scope(self):
        value=scope.insert('---\nstatus: "active"\n---\nBody\n')
        self.assertIn('rights_term_scope: "operational_consent"\n---',value)


if __name__=="__main__": unittest.main()
