from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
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


def canonical_json(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def digest_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def digest_file(path: Path) -> str:
    return digest_bytes(path.read_bytes())


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        + "\n",
        encoding="utf-8",
    )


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
            "independent_integration_targets": [],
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
        with self.assertRaisesRegex(MODULE.EvolutionError, "external Rule Governor"):
            MODULE.transition(value, "PROMOTING", MODULE.AGENT, HASH_A)

    def test_caller_supplied_governor_actor_cannot_promote(self) -> None:
        value = candidate("WAITING_APPROVAL")
        with self.assertRaisesRegex(MODULE.EvolutionError, "external Rule Governor"):
            MODULE.transition(value, "PROMOTING", MODULE.GOVERNOR, HASH_A)

    def test_governor_promotion_requires_a3(self) -> None:
        value = candidate("WAITING_APPROVAL")
        value["promotion"]["approved"] = False
        with self.assertRaisesRegex(MODULE.EvolutionError, "external Rule Governor"):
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


class PromotionBundleFixture:
    PRODUCT = [
        "contracts/agent-self-evolution-contract.md",
        "scripts/evolution_engine.py",
    ]
    INTEGRATION = ["tests/test_evolution_engine.py"]

    def __init__(self, root: Path):
        self.project = (root / "project").resolve()
        self.canonical = self.project / "portable-runtime/.codex/agents/paishu-ceo-agent"
        self.transaction = self.project / "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/test-transaction"
        self.candidate_root = self.transaction / "staging/paishu-ceo-agent"
        self.integration_root = self.transaction / "integration-staging/paishu-ceo-agent"
        self.candidate_root.mkdir(parents=True)
        self.integration_root.mkdir(parents=True)
        self.canonical.mkdir(parents=True)
        self.promoter = self.project / "scripts/apply_agent_evolution_promotion.py"
        self.promoter.parent.mkdir(parents=True)
        self.promoter.write_text("# external fixture\n", encoding="utf-8")
        self.frozen_evaluator = self.transaction / "frozen/evaluator.py"
        self.frozen_cases = self.transaction / "frozen/cases.json"
        self.frozen_evaluator.parent.mkdir(parents=True)
        self.frozen_evaluator.write_text("# frozen evaluator\n", encoding="utf-8")
        write_json(self.frozen_cases, {"cases": ["negative", "adversarial"]})
        self.bindings = []
        for owner, source_root, targets in (
            ("candidate", self.candidate_root, self.PRODUCT),
            ("rule-governor-integration", self.integration_root, self.INTEGRATION),
        ):
            for relative in targets:
                target = self.canonical / relative
                source = source_root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                source.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(f"portable:{relative}\n", encoding="utf-8")
                source.write_text(f"candidate:{relative}\n", encoding="utf-8")
                self.bindings.append(
                    {
                        "owner": owner,
                        "relative_target": relative,
                        "portable_realpath": str(target.resolve(strict=True)),
                        "candidate_source_realpath": str(source.resolve(strict=True)),
                        "pre_sha256": digest_file(target),
                        "post_sha256": digest_file(source),
                    }
                )
        self.candidate_hash = digest_bytes(
            canonical_json(
                [
                    {
                        "owner": row["owner"],
                        "relative_target": row["relative_target"],
                        "post_sha256": row["post_sha256"],
                    }
                    for row in self.bindings
                ]
            )
        )
        self.target_digest = digest_bytes(canonical_json(self.bindings))
        self.evaluation_path = self.transaction / "EVALUATION-MANIFEST.json"
        self.evaluation = {
            "schema_version": "paishu-ceo-agent/evolution-evaluation-manifest-v1",
            "evaluation_id": "promotion-bundle-integrity-r4",
            "candidate_id": "candidate-20260718-001",
            "frozen_before_staging": True,
            "evaluator_owner": "rule-governor",
            "frozen_evaluator": {
                "path": str(self.frozen_evaluator.relative_to(self.transaction)),
                "sha256": digest_file(self.frozen_evaluator),
            },
            "frozen_cases": {
                "path": str(self.frozen_cases.relative_to(self.transaction)),
                "sha256": digest_file(self.frozen_cases),
            },
            "candidate_product_targets": list(self.PRODUCT),
            "independent_integration_targets": list(self.INTEGRATION),
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        write_json(self.evaluation_path, self.evaluation)
        evaluation_hash = digest_file(self.evaluation_path)
        self.ledger = candidate("SHADOW_PASS")
        self.ledger["proposal"] = {
            "owner": "rule-governor",
            "relative_targets": list(self.PRODUCT),
            "independent_integration_targets": list(self.INTEGRATION),
            "external_rule_governor_transaction": True,
        }
        self.ledger["evaluation"]["manifest_hash"] = evaluation_hash
        self.ledger["evaluation"]["candidate_hash"] = self.candidate_hash
        self.ledger["shadow"]["manifest_hash"] = evaluation_hash
        self.ledger["promotion"] = {}
        self.ledger_path = self.transaction / "candidate-ledger-shadow-pass.json"
        write_json(self.ledger_path, self.ledger)
        ledger_hash = digest_file(self.ledger_path)
        self.manifest_path = self.transaction / "CANDIDATE-MANIFEST.json"
        self.manifest = {
            "schema_version": "paishu-ceo-agent/evolution-candidate-manifest-v2",
            "candidate_id": self.ledger["candidate_id"],
            "source_ledger_sha256": ledger_hash,
            "evaluation_manifest_sha256": evaluation_hash,
            "candidate_hash": self.candidate_hash,
            "target_bindings_digest": self.target_digest,
            "candidate_root_realpath": str(self.candidate_root.resolve(strict=True)),
            "integration_root_realpath": str(self.integration_root.resolve(strict=True)),
            "proposal_targets": [
                {"relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
                for row in self.bindings
                if row["owner"] == "candidate"
            ],
            "integration_targets": [
                {"relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
                for row in self.bindings
                if row["owner"] == "rule-governor-integration"
            ],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        write_json(self.manifest_path, self.manifest)
        manifest_hash = digest_file(self.manifest_path)
        self.plan_path = self.transaction / "PROMOTION-PLAN.json"
        self.plan = {
            "schema_version": "paishu-ceo-agent/evolution-promotion-plan-v2",
            "candidate_id": self.ledger["candidate_id"],
            "source_ledger_sha256": ledger_hash,
            "candidate_manifest_sha256": manifest_hash,
            "evaluation_manifest_sha256": evaluation_hash,
            "candidate_hash": self.candidate_hash,
            "target_bindings_digest": self.target_digest,
            "target_bindings": copy.deepcopy(self.bindings),
            "action_class": "A3",
            "portable_first": True,
            "external_promoter_required": True,
            "approval_granted": False,
            "mutation_authority": False,
            "live_sync_authorized": False,
            "memory_write_authorized": False,
            "current_rebuild_authorized": False,
            "cleanup_authorized": False,
            "compensation_scope": "exact-temporary-preimages-only",
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        write_json(self.plan_path, self.plan)
        plan_hash = digest_file(self.plan_path)
        self.waiting_path = self.transaction / "WAITING-APPROVAL.json"
        self.waiting = {
            "schema_version": "paishu-ceo-agent/evolution-waiting-approval-v2",
            "candidate_id": self.ledger["candidate_id"],
            "state": "WAITING_APPROVAL",
            "source_ledger_sha256": ledger_hash,
            "promotion_plan_sha256": plan_hash,
            "candidate_manifest_sha256": manifest_hash,
            "evaluation_manifest_sha256": evaluation_hash,
            "candidate_hash": self.candidate_hash,
            "target_bindings_digest": self.target_digest,
            "reviewer_required": "rule-governor",
            "action_class": "A3",
            "external_promoter_required": True,
            "approval_granted": False,
            "mutation_authority": False,
            "self_promotion": False,
            "portable_mutated": False,
            "live_mutated": False,
            "memories_mutated": False,
            "current_mutated": False,
            "cleanup_authorized": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        write_json(self.waiting_path, self.waiting)
        self.bundle_path = self.transaction / "PROMOTION-BUNDLE.json"
        self.bundle = {
            "schema_version": MODULE.BUNDLE_SCHEMA,
            "candidate_id": self.ledger["candidate_id"],
            "project_root_realpath": str(self.project),
            "transaction_root_realpath": str(self.transaction.resolve(strict=True)),
            "portable_agent_root_realpath": str(self.canonical.resolve(strict=True)),
            "external_promoter": {
                "realpath": str(self.promoter.resolve(strict=True)),
                "sha256": digest_file(self.promoter),
            },
            "artifacts": {
                "source_ledger": {"realpath": str(self.ledger_path.resolve(strict=True)), "sha256": ledger_hash},
                "promotion_plan": {"realpath": str(self.plan_path.resolve(strict=True)), "sha256": plan_hash},
                "waiting_packet": {"realpath": str(self.waiting_path.resolve(strict=True)), "sha256": digest_file(self.waiting_path)},
                "candidate_manifest": {"realpath": str(self.manifest_path.resolve(strict=True)), "sha256": manifest_hash},
                "evaluation_manifest": {"realpath": str(self.evaluation_path.resolve(strict=True)), "sha256": evaluation_hash},
            },
            "target_bindings": copy.deepcopy(self.bindings),
            "target_bindings_digest": self.target_digest,
            "validation_set": {
                "id": self.evaluation["evaluation_id"],
                "sha256": self.evaluation["frozen_cases"]["sha256"],
            },
            "portable_only": True,
            "live_authorized": False,
            "memory_authorized": False,
            "current_authorized": False,
            "cleanup_authorized": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        write_json(self.bundle_path, self.bundle)

    def make_waiting(self) -> tuple[Path, dict]:
        bundle_hash = digest_file(self.bundle_path)
        waiting_ledger = MODULE.transition(
            self.ledger,
            "WAITING_APPROVAL",
            MODULE.AUTO_ACTOR,
            bundle_hash,
            bundle_path=self.bundle_path,
        )
        waiting_ledger_path = self.transaction / "candidate-ledger-waiting.json"
        write_json(waiting_ledger_path, waiting_ledger)
        return waiting_ledger_path, waiting_ledger


class PromotionBundleIntegrityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.fixture = PromotionBundleFixture(Path(self.temporary.name))

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_accepts_complete_live_canonical_bundle(self) -> None:
        result = MODULE.validate_promotion_bundle(
            self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
        )
        self.assertTrue(result["canonical_portable_fresh"])
        self.assertEqual(result["target_count"], 3)

    def test_rejects_format_correct_stale_prehash(self) -> None:
        self.fixture.bundle["target_bindings"][0]["pre_sha256"] = HASH_A
        write_json(self.fixture.bundle_path, self.fixture.bundle)
        with self.assertRaisesRegex(MODULE.EvolutionError, "pre-hash"):
            MODULE.validate_promotion_bundle(
                self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
            )

    def test_rejects_missing_target(self) -> None:
        self.fixture.bundle["target_bindings"].pop()
        write_json(self.fixture.bundle_path, self.fixture.bundle)
        with self.assertRaises(MODULE.EvolutionError):
            MODULE.validate_promotion_bundle(
                self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
            )

    def test_rejects_duplicate_target(self) -> None:
        self.fixture.bundle["target_bindings"].append(
            copy.deepcopy(self.fixture.bundle["target_bindings"][0])
        )
        write_json(self.fixture.bundle_path, self.fixture.bundle)
        with self.assertRaisesRegex(MODULE.EvolutionError, "duplicate"):
            MODULE.validate_promotion_bundle(
                self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
            )

    def test_rejects_portable_target_symlink(self) -> None:
        target = Path(self.fixture.bundle["target_bindings"][0]["portable_realpath"])
        outside = self.fixture.project / "outside.md"
        outside.write_bytes(target.read_bytes())
        target.unlink()
        target.symlink_to(outside)
        with self.assertRaisesRegex(MODULE.EvolutionError, "symlink"):
            MODULE.validate_promotion_bundle(
                self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
            )

    def test_rejects_artifact_digest_drift(self) -> None:
        self.fixture.plan["compensation_scope"] = "tampered"
        write_json(self.fixture.plan_path, self.fixture.plan)
        with self.assertRaisesRegex(MODULE.EvolutionError, "artifact digest"):
            MODULE.validate_promotion_bundle(
                self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
            )

    def test_waiting_transition_binds_bundle_without_authority(self) -> None:
        bundle_hash = digest_file(self.fixture.bundle_path)
        result = MODULE.transition(
            self.fixture.ledger,
            "WAITING_APPROVAL",
            MODULE.AUTO_ACTOR,
            bundle_hash,
            bundle_path=self.fixture.bundle_path,
        )
        self.assertEqual(result["state"], "WAITING_APPROVAL")
        self.assertEqual(result["promotion"]["bundle_sha256"], bundle_hash)
        self.assertFalse(result["promotion"]["approved"])
        self.assertFalse(result["promotion"]["mutation_authority"])

    def test_rejects_waiting_transition_before_invalid_bundle(self) -> None:
        self.fixture.bundle["target_bindings"][0]["pre_sha256"] = HASH_A
        write_json(self.fixture.bundle_path, self.fixture.bundle)
        with self.assertRaises(MODULE.EvolutionError):
            MODULE.transition(
                self.fixture.ledger,
                "WAITING_APPROVAL",
                MODULE.AUTO_ACTOR,
                digest_file(self.fixture.bundle_path),
                bundle_path=self.fixture.bundle_path,
            )

    def test_waiting_readiness_refresh_performs_no_write(self) -> None:
        waiting_path, _ = self.fixture.make_waiting()
        before = {
            path: path.read_bytes()
            for path in [waiting_path, self.fixture.bundle_path]
            + [Path(row["portable_realpath"]) for row in self.fixture.bindings]
        }
        result = MODULE.validate_waiting_readiness(
            waiting_path, self.fixture.bundle_path
        )
        self.assertTrue(result["ready_for_external_bundle"])
        self.assertFalse(result["mutation_authority"])
        self.assertTrue(all(path.read_bytes() == value for path, value in before.items()))

    def test_waiting_readiness_rechecks_live_portable(self) -> None:
        waiting_path, _ = self.fixture.make_waiting()
        target = Path(self.fixture.bindings[0]["portable_realpath"])
        target.write_text("external drift\n", encoding="utf-8")
        with self.assertRaisesRegex(MODULE.EvolutionError, "pre-hash"):
            MODULE.validate_waiting_readiness(
                waiting_path, self.fixture.bundle_path
            )

    def test_rejects_project_post_waiting_bundle_schema_as_alias(self) -> None:
        self.fixture.bundle["schema_version"] = (
            "paishu-rule-governor/evolution-promotion-bundle-v1"
        )
        write_json(self.fixture.bundle_path, self.fixture.bundle)
        with self.assertRaisesRegex(MODULE.EvolutionError, "waiting bundle schema"):
            MODULE.validate_promotion_bundle(
                self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
            )

    def test_validation_set_id_binds_evaluation_id(self) -> None:
        self.fixture.bundle["validation_set"]["id"] = "different-validation-set"
        write_json(self.fixture.bundle_path, self.fixture.bundle)
        with self.assertRaisesRegex(MODULE.EvolutionError, "validation set id"):
            MODULE.validate_promotion_bundle(
                self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
            )

    def test_validation_set_digest_binds_frozen_cases(self) -> None:
        self.fixture.bundle["validation_set"]["sha256"] = HASH_A
        write_json(self.fixture.bundle_path, self.fixture.bundle)
        with self.assertRaisesRegex(MODULE.EvolutionError, "validation set digest"):
            MODULE.validate_promotion_bundle(
                self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
            )

    def test_rejects_frozen_cases_live_drift(self) -> None:
        self.fixture.frozen_cases.write_text("drift\n", encoding="utf-8")
        with self.assertRaisesRegex(MODULE.EvolutionError, "frozen cases digest"):
            MODULE.validate_promotion_bundle(
                self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
            )

    def test_rejects_frozen_evaluator_live_drift(self) -> None:
        self.fixture.frozen_evaluator.write_text("drift\n", encoding="utf-8")
        with self.assertRaisesRegex(MODULE.EvolutionError, "frozen evaluator digest"):
            MODULE.validate_promotion_bundle(
                self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
            )

    def test_strict_json_rejects_duplicate_fields(self) -> None:
        text = self.fixture.bundle_path.read_text(encoding="utf-8")
        text = text.replace(
            '  "candidate_id":',
            '  "candidate_id": "candidate-duplicate",\n  "candidate_id":',
            1,
        )
        self.fixture.bundle_path.write_text(text, encoding="utf-8")
        with self.assertRaisesRegex(MODULE.EvolutionError, "duplicate"):
            MODULE.validate_promotion_bundle(
                self.fixture.ledger, self.fixture.bundle_path, phase="waiting"
            )

    def test_engine_exposes_no_apply_command(self) -> None:
        self.assertFalse(hasattr(MODULE, "apply_promotion"))
        self.assertFalse(hasattr(MODULE, "validate_promotion_readiness"))
        choices = set()
        for action in MODULE.parser()._actions:
            if hasattr(action, "choices") and isinstance(action.choices, dict):
                choices.update(action.choices)
        self.assertNotIn("apply", choices)
        self.assertNotIn("promote", choices)


if __name__ == "__main__":
    unittest.main()
