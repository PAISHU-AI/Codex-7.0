#!/usr/bin/env python3

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = SKILL_ROOT / "scripts/validate_packet.py"


def load_validator():
    spec = importlib.util.spec_from_file_location("validate_packet", VALIDATOR)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load validator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VALIDATE = load_validator().validate


class PacketValidatorTests(unittest.TestCase):
    def test_invalid_packet_is_rejected(self) -> None:
        errors = VALIDATE({"schema_version": "1.0", "mode": "slice", "risk_tier": "R2"})
        self.assertIn("source must be an object", errors)
        self.assertIn("R2 packets require red_blue controls", errors)


if __name__ == "__main__":
    unittest.main()
