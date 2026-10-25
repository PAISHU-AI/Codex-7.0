from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_semantic_packet.py"
SPEC = importlib.util.spec_from_file_location("validate_semantic_packet", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def valid_packet() -> dict:
    return {
        "schema_version": 1,
        "mode": "H2M",
        "domains": ["design"],
        "source_summary": "Make the interface feel more premium.",
        "target_audience": "design and coding agent",
        "translation": {
            "objective": "Refine the interface visual hierarchy and interaction states.",
            "context": [],
            "inputs": [],
            "constraints": [],
            "required_process": [],
            "output_contract": [],
            "acceptance_criteria": [],
            "non_goals": [],
        },
        "completion": {
            "explicit": [],
            "inferred": ["Use consistent spacing and restrained decoration."],
            "branches": [],
            "unknowns": [],
        },
        "risk": {"level": "low", "requires_confirmation": False, "reasons": []},
    }


class SemanticPacketTests(unittest.TestCase):
    def test_valid_packet(self) -> None:
        self.assertEqual(MODULE.validate(valid_packet()), [])

    def test_high_risk_requires_confirmation(self) -> None:
        packet = valid_packet()
        packet["risk"] = {"level": "high", "requires_confirmation": False, "reasons": ["contract filing"]}
        self.assertIn("high risk requires confirmation", MODULE.validate(packet))

    def test_missing_completion_fields_are_rejected(self) -> None:
        packet = valid_packet()
        packet["completion"].pop("unknowns")
        errors = MODULE.validate(packet)
        self.assertTrue(any("completion missing fields" in error for error in errors))

    def test_translation_lists_are_typed(self) -> None:
        packet = valid_packet()
        packet["translation"]["constraints"] = "no gradients"
        self.assertIn("translation.constraints must be an array", MODULE.validate(packet))


if __name__ == "__main__":
    unittest.main()

