from __future__ import annotations

import ast
import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[3]
BASELINE = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/candidate/skill-runtime-health-workbench"
CANDIDATE = ROOT / "candidate/skill-runtime-health-workbench"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ImplicitPolicyTests(unittest.TestCase):
    def test_only_openai_yaml_changed(self) -> None:
        baseline = {str(path.relative_to(BASELINE)): digest(path) for path in BASELINE.rglob("*") if path.is_file()}
        candidate = {str(path.relative_to(CANDIDATE)): digest(path) for path in CANDIDATE.rglob("*") if path.is_file()}
        self.assertEqual(set(baseline), set(candidate))
        changed = sorted(path for path in baseline if baseline[path] != candidate[path])
        self.assertEqual(changed, ["agents/openai.yaml"])

    def test_implicit_policy_true_and_description_still_narrow(self) -> None:
        yaml = (CANDIDATE / "agents/openai.yaml").read_text(encoding="utf-8")
        skill = (CANDIDATE / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: true", yaml)
        self.assertNotIn("allow_implicit_invocation: false", yaml)
        self.assertIn("1-5 exact local Agent Skill targets", skill)
        self.assertIn("Do not use for general Skill questions", skill)
        self.assertIn("Portable/Live/Current work", skill)

    def test_schema_and_python_remain_valid(self) -> None:
        json.loads((CANDIDATE / "references/output-schema.json").read_text(encoding="utf-8"))
        ast.parse((CANDIDATE / "scripts/diagnose.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
