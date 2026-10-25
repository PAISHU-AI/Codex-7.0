#!/usr/bin/env python3
"""Regression tests for the prompt-slimming contract validator."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "validate_prompt_slimming_contract.py"
SPEC = importlib.util.spec_from_file_location("validate_prompt_slimming_contract", SCRIPT)
assert SPEC and SPEC.loader
PROMPT_SLIMMING = importlib.util.module_from_spec(SPEC)
sys.modules["validate_prompt_slimming_contract"] = PROMPT_SLIMMING
SPEC.loader.exec_module(PROMPT_SLIMMING)


class PromptSlimmingContractTests(unittest.TestCase):
    def test_contract_passes_and_has_no_mutation_authority(self) -> None:
        report = PROMPT_SLIMMING.validate(ROOT)
        self.assertEqual(report["schema"], "paishu-prompt-slimming-validation/v1")
        self.assertIs(report["mutation_authority"], False)
        self.assertIs(report["direct_dispatch"], False)
        self.assertTrue(report["ok"], report["failures"])
        self.assertGreaterEqual(report["required_contract_count"], 5)
        self.assertGreaterEqual(report["required_validator_count"], 5)

    def test_cli_markdown_passes(self) -> None:
        completed = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--format", "markdown"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("# Prompt Slimming Contract Validation", completed.stdout)
        self.assertIn("Status: PASS", completed.stdout)

    def test_source_does_not_expose_mutation_primitives(self) -> None:
        source = SCRIPT.read_text(encoding="utf-8")
        forbidden = [
            ".write_text(",
            ".write_bytes(",
            ".unlink(",
            ".rename(",
            ".replace(",
            "rmtree(",
            "subprocess.",
            "os.remove",
            "os.rename",
            "shutil.",
        ]
        for needle in forbidden:
            self.assertNotIn(needle, source)


if __name__ == "__main__":
    unittest.main()
