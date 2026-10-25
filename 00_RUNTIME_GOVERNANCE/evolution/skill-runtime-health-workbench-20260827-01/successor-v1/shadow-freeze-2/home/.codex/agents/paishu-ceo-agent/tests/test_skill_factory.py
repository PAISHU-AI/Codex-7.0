from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT_ROOT / "scripts/skill_factory.py"
SPEC = importlib.util.spec_from_file_location("ceo_skill_factory", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def sha(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def candidate(skill_name: str, skill_bytes: bytes) -> dict:
    return {
        "schema_version": MODULE.SCHEMA,
        "entry_agent": "paishu-ceo-agent",
        "runtime_skill_dispatch": False,
        "asset_decision": "new-skill",
        "skill_name": skill_name,
        "source_hash": sha(b"source"),
        "candidate_hash": sha(skill_bytes),
        "evaluation_manifest_hash": sha(b"manifest"),
        "explicit_only": True,
        "repetition": {
            "occurrences": 3,
            "independent_runs": 2,
            "sensitive_data_included": False,
        },
        "evaluation": {
            "frozen_before_edit": True,
            "manifest_unchanged": True,
            "same_configuration": True,
            "held_out_cases": 6,
            "negative_cases": 3,
            "adversarial_cases": 2,
            "baseline_score": 0.60,
            "candidate_score": 0.75,
            "minimum_effect": 0.05,
            "protected_metric_regressed": False,
            "critical_failure_added": False,
        },
        "optimization": {
            "rule_change_count": 2,
            "heldout_reuse_count": 1,
            "rejected_edits_logged": True,
            "stop_condition": "target reached",
        },
        "promotion_gates": {gate: "pass" for gate in MODULE.REQUIRED_GATES},
    }


class SkillFactoryTests(unittest.TestCase):
    def make_skill(self, root: Path) -> tuple[Path, bytes]:
        folder = root / "demo-skill"
        folder.mkdir()
        content = (
            "---\n"
            "name: demo-skill\n"
            "description: Use only for an explicit demo task.\n"
            "---\n\n"
            "# Demo Skill\n\n"
            "Perform the bounded demo workflow.\n"
        ).encode("utf-8")
        (folder / "SKILL.md").write_bytes(content)
        return folder, content

    def test_valid_candidate_and_folder_pass(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            folder, content = self.make_skill(Path(temporary))
            result = MODULE.validate_candidate(candidate(folder.name, content), folder)
            self.assertTrue(result["ok"])
            self.assertEqual(result["folder"]["name"], "demo-skill")

    def test_runtime_skill_dispatch_is_rejected(self) -> None:
        value = candidate("demo-skill", b"x")
        value["runtime_skill_dispatch"] = True
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "dispatch"):
            MODULE.validate_candidate(value)

    def test_tie_or_noise_level_gain_is_rejected(self) -> None:
        value = candidate("demo-skill", b"x")
        value["evaluation"]["candidate_score"] = 0.65
        value["evaluation"]["minimum_effect"] = 0.05
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "minimum_effect"):
            MODULE.validate_candidate(value)

    def test_protected_metric_regression_is_rejected(self) -> None:
        value = candidate("demo-skill", b"x")
        value["evaluation"]["protected_metric_regressed"] = True
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "regressed"):
            MODULE.validate_candidate(value)

    def test_unbounded_edit_is_rejected(self) -> None:
        value = candidate("demo-skill", b"x")
        value["optimization"]["rule_change_count"] = 5
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "rule_change_count"):
            MODULE.validate_candidate(value)

    def test_incomplete_promotion_gates_are_rejected(self) -> None:
        value = candidate("demo-skill", b"x")
        value["promotion_gates"].pop("fresh_session_discovery")
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "complete"):
            MODULE.validate_candidate(value)

    def test_extraneous_readme_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            folder, _ = self.make_skill(Path(temporary))
            (folder / "README.md").write_text("duplicate docs", encoding="utf-8")
            with self.assertRaisesRegex(MODULE.SkillFactoryError, "extraneous"):
                MODULE.validate_skill_folder(folder)


if __name__ == "__main__":
    unittest.main()
