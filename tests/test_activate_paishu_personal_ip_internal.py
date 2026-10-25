from __future__ import annotations
import unittest
from scripts import activate_paishu_personal_ip_internal as personal

class PersonalIPInternalActivationTests(unittest.TestCase):
    def test_exact_scope(self):
        self.assertEqual(3,len(personal.IDS)); self.assertEqual("SRC-20260921-002",personal.NEW_SOURCE_ID)
    def test_source_index_row_is_internal(self):
        row=personal.append_source_index("# Source\n","sha256:abc")
        self.assertIn("internal_only",row); self.assertIn("known_gaps_preserved",row)

if __name__=="__main__": unittest.main()
