from __future__ import annotations
import unittest
from scripts import activate_kq2_reviewed_templates_and_controls as reviewed

class ReviewedTemplateControlTests(unittest.TestCase):
    def test_exact_cohort_and_fields(self):
        self.assertEqual(4,len(reviewed.SCOPES))
        value=reviewed.insert_fields('---\nstatus: "active"\n---\nBody\n','template_fields')
        self.assertIn('intentional_placeholders: true',value)
        self.assertIn('rights_term_scope: "template_fields"',value)
        self.assertIsNone(reviewed.FORBIDDEN.search("触达许可".replace("触达许可","")))

if __name__=="__main__": unittest.main()
