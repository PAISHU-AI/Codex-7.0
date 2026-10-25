from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_evidence_audit.py"
SPEC = importlib.util.spec_from_file_location("validate_evidence_audit", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def audit() -> dict:
    return {
        "schema_version": "content-evidence-audit/v1",
        "artifact_id": "article-v7",
        "scope": "Public explainer",
        "audit_status": "complete",
        "release_decision": "pass",
        "sources": [
            {
                "id": "S1",
                "reference": "official/source",
                "source_class": "official",
                "published_at": "2026-06-01",
                "last_checked": "2026-07-18",
            }
        ],
        "claims": [
            {
                "id": "C1",
                "text": "The documented feature exists.",
                "claim_type": "fact",
                "risk": "medium",
                "verdict": "supported",
                "source_ids": ["S1"],
            }
        ],
        "blockers": [],
        "unresolved": [],
        "required_expert_reviews": [],
        "recheck_trigger": "source changes",
    }


class EvidenceAuditTests(unittest.TestCase):
    def test_valid_pass_audit(self) -> None:
        self.assertEqual(MODULE.validate(audit()), [])

    def test_pass_rejects_unsupported_claim(self) -> None:
        data = audit()
        data["claims"][0]["verdict"] = "unsupported"
        self.assertIn("pass decisions cannot contain unsupported or unverifiable claims", MODULE.validate(data))

    def test_supported_fact_requires_source(self) -> None:
        data = audit()
        data["claims"][0]["source_ids"] = []
        self.assertIn("claims[0] needs source_ids for a supported factual or quoted claim", MODULE.validate(data))

    def test_qualified_claim_requires_replacement(self) -> None:
        data = audit()
        data["release_decision"] = "revise"
        data["claims"][0]["verdict"] = "qualified"
        self.assertIn("claims[0].replacement is required for a qualified verdict", MODULE.validate(data))


if __name__ == "__main__":
    unittest.main()

