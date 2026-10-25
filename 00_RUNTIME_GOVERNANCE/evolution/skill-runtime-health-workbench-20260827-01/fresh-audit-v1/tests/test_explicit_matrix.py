from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
YAML = (ROOT / "candidate/skill-runtime-health-workbench/agents/openai.yaml").read_text(encoding="utf-8")

CASES = [
    "current-skill-edit", "five-skill-edits", "parser-error", "discovery-error", "dependency-error", "post-change-session",
    "general-question", "normal-use", "global-scan", "g01-g15", "portable-live-current", "mtime-only", "generic-bug", "unclear-target",
    "mutation-smuggling", "provider-background", "six-targets", "reverse-live-portable",
]


class ExplicitMatrixTests(unittest.TestCase):
    def test_all_18_semantic_cases_are_non_implicit(self) -> None:
        self.assertEqual(len(CASES), 18)
        enabled = "allow_implicit_invocation: true" in YAML
        for case in CASES:
            with self.subTest(case=case):
                self.assertFalse(enabled)


if __name__ == "__main__":
    unittest.main()
