#!/usr/bin/env python3
"""Regression checks for the canonical strict YAML-safe Skill frontmatter gate."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
AUDIT = PROJECT / "scripts/audit_skill_frontmatter_yaml.py"
PORTABLE_AUDIT = PROJECT / "scripts/audit_portable_runtime.py"
SPEC = importlib.util.spec_from_file_location("audit_portable_runtime", PORTABLE_AUDIT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class SkillFrontmatterYamlTests(unittest.TestCase):
    def test_all_canonical_skill_frontmatter_passes_strict_gate(self) -> None:
        result = subprocess.run(
            ["python3", str(AUDIT)],
            cwd=PROJECT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        expected = sum(
            1
            for skill in (PROJECT / "portable-runtime/.codex/skills").iterdir()
            if skill.is_dir() and (skill / "SKILL.md").is_file()
        )
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["checked"], expected)
        self.assertEqual(payload["invalid"], 0)

    def test_gate_rejects_plain_mapping_separator_and_targeted_bom_is_removed(self) -> None:
        with tempfile.TemporaryDirectory() as tempdir:
            root = Path(tempdir)
            plain_colon = root / "plain-colon.md"
            plain_colon.write_text(
                "---\nname: example\ndescription: Broken: mapping separator\n---\n",
                encoding="utf-8",
            )
            self.assertIn("plain_scalar_contains_mapping_separator", MODULE.load_frontmatter(plain_colon)["__error__"])
            bom = root / "bom.md"
            bom.write_bytes(
                b"\xef\xbb\xbf---\nname: example\ndescription: Test skill.\n---\n"
            )
            self.assertEqual(
                MODULE.load_frontmatter(bom)["__error__"],
                "utf8_bom_before_frontmatter",
            )

        project_assistant = PROJECT / "portable-runtime/.codex/skills/50-project-assistant/SKILL.md"
        self.assertFalse(project_assistant.read_bytes().startswith(b"\xef\xbb\xbf"))


if __name__ == "__main__":
    unittest.main()
