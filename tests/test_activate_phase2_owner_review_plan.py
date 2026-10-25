import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "activate_phase2_owner_review_plan.py"
SPEC = importlib.util.spec_from_file_location("phase2_activate", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


class Phase2ActivationTests(unittest.TestCase):
    def test_rewrite_changes_only_governance_and_metadata(self):
        text = '''---
status: "review"
freshness_status: "pending_review"
updated_at: "2026-09-17"
last_verified_at: null
last_reviewed: null
review_due_at: "2026-09-17"
tags: ["internal", "待复核"]
---

## Applicable scope

- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

Immutable body.

## Evidence and source mapping

- evidence

## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.
'''
        rewritten = MODULE.rewrite_document(text, "2026-09-23", "2027-03-23")
        self.assertIn('status: "active"', rewritten)
        self.assertIn('freshness_status: "current"', rewritten)
        self.assertIn('last_verified_at: "2026-09-23"', rewritten)
        self.assertIn('review_due_at: "2027-03-23"', rewritten)
        self.assertIn('"已核验"', rewritten)
        self.assertNotIn("non-current review candidate", rewritten)
        self.assertEqual("Immutable body.", MODULE.fidelity.extract_core(rewritten))

    def test_approval_text_binds_exact_plan(self):
        self.assertIn(MODULE.APPROVED_PLAN_DIGEST, MODULE.APPROVAL_TEXT)
        self.assertIn("不包含向量写入", MODULE.APPROVAL_TEXT)


if __name__ == "__main__":
    unittest.main()
