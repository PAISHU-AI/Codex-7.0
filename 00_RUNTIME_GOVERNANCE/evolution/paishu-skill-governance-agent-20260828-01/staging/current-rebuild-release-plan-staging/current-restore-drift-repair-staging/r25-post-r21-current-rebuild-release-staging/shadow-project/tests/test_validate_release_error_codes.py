#!/usr/bin/env python3
"""Regression tests for release-blocking error-code validation."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "validate_release_error_codes.py"
SPEC = importlib.util.spec_from_file_location("validate_release_error_codes", SCRIPT)
assert SPEC and SPEC.loader
ERROR_CODES = importlib.util.module_from_spec(SPEC)
sys.modules["validate_release_error_codes"] = ERROR_CODES
SPEC.loader.exec_module(ERROR_CODES)


class ReleaseErrorCodeTests(unittest.TestCase):
    def test_required_families_pass(self) -> None:
        report = ERROR_CODES.validate(ROOT)
        self.assertEqual(report["schema"], "paishu-release-error-code-validation/v1")
        self.assertIs(report["mutation_authority"], False)
        self.assertTrue(report["ok"], report["failures"])
        self.assertEqual({item["family"] for item in report["families"]}, set(ERROR_CODES.REQUIRED_FAMILIES))

    def test_cli_markdown_passes(self) -> None:
        completed = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--format", "markdown"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("# Release-Blocking Error Code Validation", completed.stdout)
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
