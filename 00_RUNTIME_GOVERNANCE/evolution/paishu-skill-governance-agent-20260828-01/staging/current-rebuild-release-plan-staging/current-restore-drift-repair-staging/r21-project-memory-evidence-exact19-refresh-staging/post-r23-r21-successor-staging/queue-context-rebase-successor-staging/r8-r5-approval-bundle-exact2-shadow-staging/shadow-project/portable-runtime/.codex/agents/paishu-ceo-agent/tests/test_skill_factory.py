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
        "validation_phase": "post-live-fresh",
        "validation_history": ["pre-portable", "post-portable", "post-live-fresh"],
    }


def direct_request(skill_name: str) -> dict:
    return {
        "schema": "paishu-ceo-agent/user-sponsored-direct-skill-request-v1",
        "qualification_path": "user-sponsored-direct",
        "request_id": "request-direct-test-0001",
        "run_id": "run-direct-test-0001",
        "owner_role": "paishu-owner",
        "explicit_owner_intent": "create-named-paishu-skill",
        "skill_name": skill_name,
        "scope_binding": {
            "scope_id": f"skill:{skill_name}",
            "skill_name": skill_name,
            "portable_target": f"portable-runtime/.codex/skills/{skill_name}",
        },
        "automatic_route_boundary": {
            "qualification_used": False,
            "minimum_occurrences": 3,
            "minimum_independent_run_ids": 2,
            "thresholds_unchanged": True,
            "fabricated_evidence": False,
        },
        "safety_and_release_gates": {
            "isolated_staging_only": True,
            "deterministic_evaluation_required": True,
            "shadow_evaluation_required": True,
            "portable_first_required": True,
            "separate_a3_portable_approval_required": True,
            "separate_a4_live_approval_required": True,
            "separate_a4_current_approval_required": True,
            "fresh_session_verification_required": True,
            "full_release_gate_required": True,
            "implicit_promotion_authority": False,
            "runtime_skill_dispatch": False,
        },
        "privacy": {
            "raw_user_text_retained": False,
            "session_content_retained": False,
            "contains_sensitive_data": False,
        },
        "source_ref_hash": sha(b"redacted-source"),
    }


def direct_candidate(skill_name: str, skill_bytes: bytes, request: dict) -> dict:
    value = candidate(skill_name, skill_bytes)
    value.pop("repetition")
    value["qualification_path"] = "user-sponsored-direct"
    value["direct_request_digest"] = MODULE.validate_direct_request(request)[1]
    return value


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

    def test_valid_user_sponsored_direct_candidate_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            folder, content = self.make_skill(Path(temporary))
            request = direct_request(folder.name)
            result = MODULE.validate_candidate(
                direct_candidate(folder.name, content, request), folder, request
            )
            self.assertTrue(result["ok"])
            self.assertEqual(result["qualification_path"], "user-sponsored-direct")

    def test_direct_candidate_requires_exact_validated_request(self) -> None:
        request = direct_request("demo-skill")
        value = direct_candidate("demo-skill", b"x", request)
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "requires"):
            MODULE.validate_candidate(value)
        value["direct_request_digest"] = sha(b"wrong")
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "digest"):
            MODULE.validate_candidate(value, direct_request=request)

    def test_direct_candidate_rejects_automatic_repetition_evidence(self) -> None:
        request = direct_request("demo-skill")
        value = direct_candidate("demo-skill", b"x", request)
        value["repetition"] = {
            "occurrences": 3,
            "independent_runs": 2,
            "sensitive_data_included": False,
        }
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "automatic repetition"):
            MODULE.validate_candidate(value, direct_request=request)

    def test_automatic_threshold_remains_three_two(self) -> None:
        value = candidate("demo-skill", b"x")
        value["repetition"]["occurrences"] = 2
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "three occurrences"):
            MODULE.validate_candidate(value)
        value = candidate("demo-skill", b"x")
        value["repetition"]["independent_runs"] = 1
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "two independent"):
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

    def test_phase_aware_gate_states(self) -> None:
        for phase, expected in MODULE.VALIDATION_PHASES.items():
            value = candidate("demo-skill", b"x")
            value["validation_phase"] = phase
            value["validation_history"] = MODULE.VALIDATION_HISTORIES[phase]
            value["promotion_gates"] = copy.deepcopy(expected)
            self.assertEqual(MODULE.validate_candidate(value)["validation_phase"], phase)

    def test_phase_mismatch_and_jump_are_rejected(self) -> None:
        value = candidate("demo-skill", b"x")
        value["validation_phase"] = "pre-portable"
        value["validation_history"] = ["pre-portable"]
        value["promotion_gates"] = copy.deepcopy(MODULE.VALIDATION_PHASES["pre-portable"])
        value["promotion_gates"]["portable_audit"] = "pass"
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "does not match"):
            MODULE.validate_candidate(value)
        value = candidate("demo-skill", b"x")
        value["validation_history"] = ["post-live-fresh"]
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "history"):
            MODULE.validate_candidate(value)

    def test_missing_unknown_and_extra_phase_data_are_rejected(self) -> None:
        value = candidate("demo-skill", b"x")
        value.pop("validation_phase")
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "validation_phase"):
            MODULE.validate_candidate(value)
        value = candidate("demo-skill", b"x")
        value["validation_phase"] = "unknown"
        with self.assertRaisesRegex(MODULE.SkillFactoryError, "validation_phase"):
            MODULE.validate_candidate(value)
        value = candidate("demo-skill", b"x")
        value["promotion_gates"]["extra"] = "pass"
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
