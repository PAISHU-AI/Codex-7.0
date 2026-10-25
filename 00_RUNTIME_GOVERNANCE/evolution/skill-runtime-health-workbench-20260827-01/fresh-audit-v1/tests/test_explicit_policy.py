from __future__ import annotations

import ast
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "candidate/skill-runtime-health-workbench"


class ExplicitPolicyTests(unittest.TestCase):
    def test_only_explicit_invocation_is_enabled(self) -> None:
        text = (CANDIDATE / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: false", text)
        self.assertNotIn("allow_implicit_invocation: true", text)

    def test_narrow_trigger_language_remains(self) -> None:
        text = (CANDIDATE / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("1-5 exact local Agent Skill targets", text)
        self.assertIn("Do not use for general Skill questions", text)
        self.assertIn("Portable/Live/Current work", text)

    def test_schema_and_python_parse(self) -> None:
        json.loads((CANDIDATE / "references/output-schema.json").read_text())
        ast.parse((CANDIDATE / "scripts/diagnose.py").read_text())


if __name__ == "__main__":
    unittest.main()
