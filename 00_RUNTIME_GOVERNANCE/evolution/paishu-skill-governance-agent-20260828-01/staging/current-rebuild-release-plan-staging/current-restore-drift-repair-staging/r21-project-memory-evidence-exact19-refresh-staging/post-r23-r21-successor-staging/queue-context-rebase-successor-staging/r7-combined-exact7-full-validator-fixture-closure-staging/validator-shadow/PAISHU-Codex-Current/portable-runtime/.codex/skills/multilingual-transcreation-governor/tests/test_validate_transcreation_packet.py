from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_transcreation_packet.py"
SPEC = importlib.util.spec_from_file_location("validate_transcreation_packet", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def packet() -> dict:
    return {
        "schema_version": "transcreation-governance/v1",
        "project_id": "TR-1",
        "source_locale": "zh-CN",
        "target_locale": "en-US",
        "market": "United States",
        "channel": "product education page",
        "status": "ready",
        "approved_sources": [{"id": "S1", "reference": "approved/source-v1"}],
        "claims": [
            {"id": "C1", "source_wording": "A governed path reduces ambiguity.", "target_wording": "A governed path can reduce ambiguity.", "status": "qualified", "source_ids": ["S1"]}
        ],
        "units": [
            {"id": "U1", "source_text": "One owner, one path.", "target_text": "One accountable owner. One clear path.", "treatment": "adapted", "claim_ids": ["C1"]}
        ],
        "glossary": [{"source_term": "审核责任人", "target_term": "accountable review owner", "status": "approved"}],
        "deltas": [
            {"unit_id": "U1", "kind": "intentional", "rationale": "Clarified accountability.", "approved_by": "brand owner"}
        ],
        "reviews": [
            {"gate": "language", "status": "passed", "evidence": "native review"},
            {"gate": "brand", "status": "passed", "evidence": "voice review"},
        ],
        "unknowns": [],
        "version": "1.0.0",
        "approval_owner": "localization lead",
    }


class TranscreationPacketTests(unittest.TestCase):
    def test_valid_ready_packet(self) -> None:
        self.assertEqual(MODULE.validate(packet()), [])

    def test_same_locale_is_rejected(self) -> None:
        data = packet()
        data["target_locale"] = "zh-CN"
        self.assertIn("source_locale and target_locale must differ", MODULE.validate(data))

    def test_unknown_claim_link_is_rejected(self) -> None:
        data = packet()
        data["units"][0]["claim_ids"] = ["C9"]
        self.assertIn("units[0] references an unknown claim id", MODULE.validate(data))

    def test_unresolved_delta_blocks_ready(self) -> None:
        data = packet()
        data["deltas"][0]["kind"] = "unresolved"
        data["deltas"][0]["approved_by"] = ""
        self.assertIn("ready packets cannot contain unresolved semantic deltas", MODULE.validate(data))


if __name__ == "__main__":
    unittest.main()

