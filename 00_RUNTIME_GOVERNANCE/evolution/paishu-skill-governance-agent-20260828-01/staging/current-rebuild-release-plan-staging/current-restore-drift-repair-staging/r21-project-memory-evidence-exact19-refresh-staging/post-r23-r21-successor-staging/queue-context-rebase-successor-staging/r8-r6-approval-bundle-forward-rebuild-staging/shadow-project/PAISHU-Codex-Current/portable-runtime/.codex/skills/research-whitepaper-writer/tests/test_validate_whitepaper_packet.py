from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_whitepaper_packet.py"
SPEC = importlib.util.spec_from_file_location("validate_whitepaper_packet", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def packet() -> dict:
    return {
        "schema_version": "research-whitepaper/v1",
        "title": "Evidence-Led Operations",
        "research_question": "Which review practices reduce ambiguity?",
        "audience": "Operations leaders",
        "scope": "Bounded desk research",
        "status": "ready",
        "sources": [
            {"id": "S1", "reference": "official/report", "source_type": "official"},
            {"id": "S2", "reference": "internal/note", "source_type": "internal"},
        ],
        "claims": [
            {"id": "C1", "text": "Ownership reduces ambiguity.", "status": "supported", "source_ids": ["S1"], "section_id": "findings"},
            {"id": "C2", "text": "Controls should match risk.", "status": "supported", "source_ids": ["S1", "S2"], "section_id": "findings"},
            {"id": "C3", "text": "Guidance remains scoped.", "status": "qualified", "source_ids": ["S2"], "section_id": "conclusion"},
        ],
        "methodology": {
            "approach": "Desk-research synthesis",
            "inclusion_criteria": ["approved source"],
            "exclusion_criteria": ["unverifiable summary"],
            "limitations": ["Not a systematic review"],
        },
        "sections": [
            {"id": "executive-summary", "title": "Executive Summary"},
            {"id": "method", "title": "Method"},
            {"id": "findings", "title": "Findings"},
            {"id": "limitations", "title": "Limitations"},
            {"id": "conclusion", "title": "Conclusion"},
        ],
        "figures": [],
        "reviews": [
            {"gate": "evidence", "status": "passed", "evidence": "ledger reviewed"},
            {"gate": "subject-matter", "status": "passed", "evidence": "owner approved"},
            {"gate": "editorial", "status": "passed", "evidence": "copy approved"},
        ],
        "unknowns": [],
        "version": "1.0.0",
        "approval_owner": "research lead",
    }


class WhitepaperPacketTests(unittest.TestCase):
    def test_valid_ready_packet(self) -> None:
        self.assertEqual(MODULE.validate(packet()), [])

    def test_unknown_source_link_is_rejected(self) -> None:
        data = packet()
        data["claims"][0]["source_ids"] = ["S9"]
        self.assertIn("claims[0] references an unknown source id", MODULE.validate(data))

    def test_unresolved_claim_blocks_ready(self) -> None:
        data = packet()
        data["claims"][1]["status"] = "unresolved"
        self.assertIn("ready packets cannot contain unresolved or rejected claims", MODULE.validate(data))

    def test_missing_review_gate_blocks_ready(self) -> None:
        data = packet()
        data["reviews"] = data["reviews"][:-1]
        errors = MODULE.validate(data)
        self.assertTrue(any("missing passed review gates" in item for item in errors))


if __name__ == "__main__":
    unittest.main()

