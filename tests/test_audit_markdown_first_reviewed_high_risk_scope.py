import unittest

from scripts import audit_markdown_first_pre_review_diagnostics as subject


class ReviewedHighRiskScopeTests(unittest.TestCase):
    def test_reviewed_high_risk_scopes_are_explicit(self):
        with open(subject.__file__, encoding="utf-8") as handle:
            source = handle.read()
        self.assertIn("current_regulatory_checklist_only", source)
        self.assertIn("official_rule_entry_only", source)
        self.assertIn("reviewed_high_risk_scope", source)


if __name__ == "__main__":
    unittest.main()
