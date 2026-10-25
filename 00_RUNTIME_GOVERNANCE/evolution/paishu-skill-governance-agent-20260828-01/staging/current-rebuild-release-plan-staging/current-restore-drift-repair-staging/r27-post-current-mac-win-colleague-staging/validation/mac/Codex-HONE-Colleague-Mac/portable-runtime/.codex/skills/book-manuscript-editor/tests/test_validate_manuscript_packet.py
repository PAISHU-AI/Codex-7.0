from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_manuscript_packet.py"
SPEC = importlib.util.spec_from_file_location("validate_manuscript_packet", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def packet() -> dict:
    return {
        "schema_version": "book-manuscript/v1",
        "status": "production-ready",
        "manuscript": {
            "id": "BOOK-1",
            "title": "A Governed Manuscript",
            "version": "3.0.0",
            "source_hash": "sha256:manuscript-v3",
            "genre": "business nonfiction",
            "audience": "operations leaders",
            "owner": "author",
            "stage": "production-handoff",
        },
        "chapters": [
            {"id": "CH-1", "order": 1, "title": "The problem", "summary": "Defines the gap.", "purpose": "Set the reader promise."},
            {"id": "CH-2", "order": 2, "title": "The method", "summary": "Explains the method.", "purpose": "Deliver the core model."},
        ],
        "editorial_findings": [
            {"id": "F-1", "location": "CH-2", "level": "developmental", "severity": "major", "issue": "Method arrived late.", "recommendation": "Move the overview forward.", "author_decision": "accepted"}
        ],
        "continuity_ledger": [
            {"id": "C-1", "category": "term", "statement": "Use operating model consistently.", "locations": ["CH-1", "CH-2"], "status": "resolved"}
        ],
        "change_ledger": [
            {"id": "E-1", "finding_id": "F-1", "level": "developmental", "action": "Moved method overview.", "applied": True, "author_decision": "accepted"}
        ],
        "style_sheet": {"house_style": "<UserName> nonfiction", "terms": [], "names": [], "decisions": []},
        "permissions": [{"id": "P-1", "asset": "All third-party material", "status": "not-required"}],
        "production_handoff": {"index_required": True, "final_proof_status": "passed", "receiving_owner": "production editor"},
        "gates": [
            {"name": "author-approval", "status": "passed", "evidence": "decision log"},
            {"name": "permissions", "status": "passed", "evidence": "permissions register"},
            {"name": "final-proof", "status": "passed", "evidence": "proof report"},
            {"name": "production-handoff", "status": "passed", "evidence": "handoff receipt"},
        ],
        "unknowns": [],
    }


class ManuscriptPacketTests(unittest.TestCase):
    def test_valid_production_ready_packet(self) -> None:
        self.assertEqual(MODULE.validate(packet()), [])

    def test_duplicate_chapter_order_is_rejected(self) -> None:
        data = packet()
        data["chapters"][1]["order"] = 1
        self.assertIn("duplicate chapter order: 1", MODULE.validate(data))

    def test_unapproved_substantive_change_is_rejected(self) -> None:
        data = packet()
        data["change_ledger"][0]["author_decision"] = "pending"
        self.assertIn(
            "developmental or line changes cannot be applied without accepted author decisions",
            MODULE.validate(data),
        )

    def test_unresolved_continuity_blocks_production_ready(self) -> None:
        data = packet()
        data["continuity_ledger"][0]["status"] = "unresolved"
        data["production_handoff"]["final_proof_status"] = "pending"
        errors = MODULE.validate(data)
        self.assertIn("production-ready packets cannot contain unresolved continuity items", errors)
        self.assertIn("production-ready packets require a passed final proof", errors)


if __name__ == "__main__":
    unittest.main()
