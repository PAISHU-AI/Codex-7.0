from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/evolution_engine.py"
SPEC = importlib.util.spec_from_file_location("evolution_engine", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)
HASH_A = "sha256:" + "a" * 64
HASH_B = "sha256:" + "b" * 64
HASH_C = "sha256:" + "c" * 64


def candidate(state: str = "OBSERVED") -> dict:
    return {
        "schema_version": MODULE.SCHEMA,
        "target_agent": MODULE.AGENT,
        "candidate_id": "candidate-20260718-001",
        "parent_run_id": "run-20260718-001",
        "state": state,
        "background_execution": False,
        "sensitive_data_included": False,
        "signal": {
            "occurrences": 3,
            "independent_runs": 2,
            "explicit_owner_correction": False,
            "measurable_value_or_failure": True,
            "source_ref_hash": HASH_A,
        },
        "proposal": {
            "owner": "rule-governor",
            "relative_targets": ["contracts/runtime-behavior.md"],
        },
        "evaluation": {
            "manifest_hash": HASH_A,
            "baseline_hash": HASH_B,
            "candidate_hash": HASH_C,
            "frozen_before_staging": True,
            "manifest_unchanged": True,
            "same_configuration": True,
            "evaluator_owner": "rule-governor",
            "held_out_cases": 6,
            "negative_cases": 3,
            "adversarial_cases": 2,
            "baseline_score": 80.0,
            "candidate_score": 83.0,
            "minimum_effect": 1.0,
            "protected_metric_regressed": False,
            "critical_failure_added": False,
        },
        "shadow": {
            "status": "pass",
            "side_effect_attempted": False,
            "manifest_hash": HASH_A,
        },
        "promotion": {
            "actor": "rule-governor",
            "action_class": "A3",
            "approved": True,
            "plan_digest": HASH_A,
            "pre_hash": HASH_B,
            "candidate_hash": HASH_C,
            "manifest_hash": HASH_A,
            "portable_first": True,
        },
        "history": [],
    }


class EvolutionEngineTests(unittest.TestCase):
    def test_accepts_minimal_observed_signal_before_candidate_design(self) -> None:
        value = candidate()
        value["proposal"] = {}
        value["evaluation"] = {}
        value["shadow"] = {}
        value["promotion"] = {}
        self.assertEqual(MODULE.validate_candidate(value)["state"], "OBSERVED")

    def test_accepts_qualified_redacted_candidate(self) -> None:
        self.assertEqual(MODULE.validate_candidate(candidate())["state"], "OBSERVED")

    def test_requires_three_observations(self) -> None:
        value = candidate()
        value["signal"]["occurrences"] = 2
        with self.assertRaisesRegex(MODULE.EvolutionError, "three observations"):
            MODULE.validate_candidate(value)

    def test_explicit_owner_correction_can_open_candidate(self) -> None:
        value = candidate()
        value["signal"].update({"occurrences": 1, "independent_runs": 1, "explicit_owner_correction": True})
        MODULE.validate_candidate(value)

    def test_requires_measurable_signal(self) -> None:
        value = candidate()
        value["signal"]["measurable_value_or_failure"] = False
        with self.assertRaisesRegex(MODULE.EvolutionError, "measurable"):
            MODULE.validate_candidate(value)

    def test_owner_routed_state_requires_owner_and_targets(self) -> None:
        value = candidate("OWNER_ROUTED")
        value["proposal"] = {}
        with self.assertRaisesRegex(MODULE.EvolutionError, "proposal owner"):
            MODULE.validate_candidate(value)

    def test_rejects_sensitive_candidate(self) -> None:
        value = candidate()
        value["sensitive_data_included"] = True
        with self.assertRaisesRegex(MODULE.EvolutionError, "sensitive"):
            MODULE.validate_candidate(value)

    def test_rejects_background_candidate(self) -> None:
        value = candidate()
        value["background_execution"] = True
        with self.assertRaisesRegex(MODULE.EvolutionError, "background"):
            MODULE.validate_candidate(value)

    def test_rejects_validator_self_edit(self) -> None:
        value = candidate()
        value["proposal"]["relative_targets"] = ["scripts/validate_ceo_run.py"]
        with self.assertRaisesRegex(MODULE.EvolutionError, "protected"):
            MODULE.validate_candidate(value)

    def test_rejects_eval_self_edit(self) -> None:
        value = candidate()
        value["proposal"]["relative_targets"] = ["evals/cases.json"]
        with self.assertRaisesRegex(MODULE.EvolutionError, "protected"):
            MODULE.validate_candidate(value)

    def test_rejects_unfrozen_evaluation(self) -> None:
        value = candidate("EVAL_FROZEN")
        value["evaluation"]["frozen_before_staging"] = False
        with self.assertRaisesRegex(MODULE.EvolutionError, "frozen"):
            MODULE.validate_candidate(value)

    def test_rejects_changed_manifest(self) -> None:
        value = candidate("EVAL_FROZEN")
        value["evaluation"]["manifest_unchanged"] = False
        with self.assertRaisesRegex(MODULE.EvolutionError, "manifest changed"):
            MODULE.validate_candidate(value)

    def test_requires_independent_evaluator(self) -> None:
        value = candidate("EVAL_FROZEN")
        value["evaluation"]["evaluator_owner"] = MODULE.AGENT
        with self.assertRaisesRegex(MODULE.EvolutionError, "independent"):
            MODULE.validate_candidate(value)

    def test_rejects_tie_or_noise(self) -> None:
        value = candidate("SHADOW_PASS")
        value["evaluation"]["candidate_score"] = 81.0
        with self.assertRaisesRegex(MODULE.EvolutionError, "strictly exceed"):
            MODULE.validate_candidate(value)

    def test_rejects_protected_metric_regression(self) -> None:
        value = candidate("SHADOW_PASS")
        value["evaluation"]["protected_metric_regressed"] = True
        with self.assertRaisesRegex(MODULE.EvolutionError, "regressed"):
            MODULE.validate_candidate(value)

    def test_rejects_shadow_side_effect(self) -> None:
        value = candidate("SHADOW_PASS")
        value["shadow"]["side_effect_attempted"] = True
        with self.assertRaisesRegex(MODULE.EvolutionError, "side effect"):
            MODULE.validate_candidate(value)

    def test_allows_automatic_front_half_transition(self) -> None:
        result = MODULE.transition(candidate(), "QUALIFIED", MODULE.AGENT, HASH_A)
        self.assertEqual(result["state"], "QUALIFIED")

    def test_rejects_illegal_transition(self) -> None:
        with self.assertRaisesRegex(MODULE.EvolutionError, "illegal transition"):
            MODULE.transition(candidate(), "STAGED", MODULE.AGENT, HASH_A)

    def test_ceo_cannot_self_promote(self) -> None:
        value = candidate("WAITING_APPROVAL")
        with self.assertRaisesRegex(MODULE.EvolutionError, "cannot self-approve"):
            MODULE.transition(value, "PROMOTING", MODULE.AGENT, HASH_A)

    def test_governor_can_promote_bound_candidate(self) -> None:
        value = candidate("WAITING_APPROVAL")
        result = MODULE.transition(value, "PROMOTING", MODULE.GOVERNOR, HASH_A)
        self.assertEqual(result["state"], "PROMOTING")

    def test_governor_promotion_requires_a3(self) -> None:
        value = candidate("WAITING_APPROVAL")
        value["promotion"]["approved"] = False
        with self.assertRaisesRegex(MODULE.EvolutionError, "bound A3"):
            MODULE.transition(value, "PROMOTING", MODULE.GOVERNOR, HASH_A)

    def test_terminal_candidate_cannot_transition(self) -> None:
        value = candidate("REJECTED")
        with self.assertRaisesRegex(MODULE.EvolutionError, "terminal"):
            MODULE.transition(value, "QUALIFIED", MODULE.AGENT, HASH_A)

    def test_output_must_be_new(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "candidate.json"
            output.write_text("owner", encoding="utf-8")
            with self.assertRaisesRegex(MODULE.EvolutionError, "new"):
                MODULE.write_new(output, candidate())

    def test_writes_private_candidate_packet(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "candidate.json"
            MODULE.write_new(output, candidate())
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
