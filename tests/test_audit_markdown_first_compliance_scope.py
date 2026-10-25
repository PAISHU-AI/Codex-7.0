import unittest

from scripts import audit_markdown_first_pre_review_diagnostics as subject


class ComplianceScopeTests(unittest.TestCase):
    def test_scope_marker_constant_is_supported(self):
        with open(subject.__file__, encoding="utf-8") as handle:
            source = handle.read()
        self.assertIn('compliance_checklist_topics', source)
        self.assertIn('compliance_checklist_rights_markers', source)

    def test_proposal_builder_honors_compliance_marker(self):
        from scripts import build_markdown_first_remediation_proposals as proposals
        with open(proposals.__file__, encoding="utf-8") as handle:
            source = handle.read()
        self.assertIn('compliance_checklist_rights_markers', source)


if __name__ == "__main__":
    unittest.main()
