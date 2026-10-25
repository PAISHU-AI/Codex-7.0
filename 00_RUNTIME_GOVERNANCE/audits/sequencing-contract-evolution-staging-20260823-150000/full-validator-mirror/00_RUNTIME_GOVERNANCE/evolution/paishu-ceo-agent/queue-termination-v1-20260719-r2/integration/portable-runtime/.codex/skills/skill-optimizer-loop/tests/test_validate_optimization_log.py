#!/usr/bin/env python3

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = SKILL_ROOT / "scripts/validate_optimization_log.py"
EXAMPLES = SKILL_ROOT / "examples"


class OptimizationLogValidatorTests(unittest.TestCase):
    def run_validator(self, fixture: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(VALIDATOR), str(EXAMPLES / fixture)],
            check=False,
            capture_output=True,
            text=True,
        )

    def test_valid_log_passes(self) -> None:
        result = self.run_validator("valid-optimization-log.json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])

    def test_flat_accepted_candidate_fails(self) -> None:
        result = self.run_validator("invalid-flat-accept-log.json")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["ok"])
        self.assertTrue(any("strictly greater" in error for error in payload["errors"]))


if __name__ == "__main__":
    unittest.main()
