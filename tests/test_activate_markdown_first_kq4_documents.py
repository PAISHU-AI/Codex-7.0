from __future__ import annotations
import unittest
from scripts import activate_markdown_first_kq4_documents as activation

class ActivationTests(unittest.TestCase):
    def test_rewrite_activates_without_touching_core_text(self):
        text='''---\nstatus: "review"\nfreshness_status: "pending_review"\nupdated_at: "2026-09-17"\nlast_verified_at: null\nlast_reviewed: null\nreview_due_at: "2026-09-17"\ntags: ["internal", "待复核"]\n---\n\n# T\n\n## Applicable scope\n\n- Mechanical candidate conversion only; owner review and acceptance are pending.\n\n## Core knowledge\n\nBody\n\n## Evidence and source mapping\n\n- x\n'''
        out=activation.rewrite_document(text,"2026-09-20","2026-12-20")
        self.assertIn('status: "active"',out); self.assertIn('freshness_status: "current"',out)
        self.assertIn('last_verified_at: "2026-09-20"',out); self.assertIn('"已核验"',out)
        self.assertNotIn('"待复核"',out); self.assertIn("Body",out)

if __name__=='__main__': unittest.main()
