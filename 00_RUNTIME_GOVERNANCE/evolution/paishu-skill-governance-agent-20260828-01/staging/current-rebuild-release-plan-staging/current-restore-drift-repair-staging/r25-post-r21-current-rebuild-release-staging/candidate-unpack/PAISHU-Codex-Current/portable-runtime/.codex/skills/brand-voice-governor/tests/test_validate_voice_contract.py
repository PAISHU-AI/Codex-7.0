from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_voice_contract.py"
SPEC = importlib.util.spec_from_file_location("validate_voice_contract", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def contract() -> dict:
    return {
        "schema_version": "brand-voice-contract/v1",
        "brand": "Example Brand",
        "scope": "Public product education",
        "status": "ready",
        "approved_sources": [
            {"id": "S1", "reference": "about-v3", "rights_status": "approved"},
            {"id": "S2", "reference": "newsletter-12", "rights_status": "approved"},
        ],
        "core_invariants": [
            {"id": "V1", "rule": "Lead with the situation.", "source_ids": ["S1"]},
            {"id": "V2", "rule": "Qualify claims.", "source_ids": ["S1", "S2"]},
            {"id": "V3", "rule": "Use direct verbs.", "source_ids": ["S2"]},
        ],
        "channel_overlays": [],
        "forbidden_patterns": ["unsupported superlatives"],
        "scorecard": [
            {"id": "C1", "criterion": "Evidence", "weight": 0.6, "blocker": True},
            {"id": "C2", "criterion": "Voice", "weight": 0.4, "blocker": False},
        ],
        "holdout_tests": [
            {"id": "H1", "result": "pass", "evidence": "match"},
            {"id": "H2", "result": "pass", "evidence": "rejection"},
        ],
        "unknowns": [],
        "version": "1.0.0",
        "approval_owner": "brand lead",
    }


class VoiceContractTests(unittest.TestCase):
    def test_valid_ready_contract(self) -> None:
        self.assertEqual(MODULE.validate(contract()), [])

    def test_unknown_rights_block_ready(self) -> None:
        data = contract()
        data["approved_sources"][0]["rights_status"] = "unknown"
        self.assertIn("ready contracts cannot contain rights_status unknown", MODULE.validate(data))

    def test_unknown_source_link_is_rejected(self) -> None:
        data = contract()
        data["core_invariants"][0]["source_ids"] = ["S9"]
        self.assertIn("core_invariants[0] references an unknown source id", MODULE.validate(data))

    def test_weights_must_sum_to_one(self) -> None:
        data = contract()
        data["scorecard"][1]["weight"] = 0.2
        self.assertIn("scorecard weights must sum to 1.0", MODULE.validate(data))


if __name__ == "__main__":
    unittest.main()

