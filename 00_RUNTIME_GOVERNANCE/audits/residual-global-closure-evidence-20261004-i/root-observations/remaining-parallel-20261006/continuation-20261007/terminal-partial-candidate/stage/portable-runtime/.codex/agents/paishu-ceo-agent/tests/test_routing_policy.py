from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT_ROOT / "scripts/routing_policy.py"
SPEC = importlib.util.spec_from_file_location("routing_policy", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def signals(task_kind: str = "narrow_owner", **overrides: object) -> dict:
    value = {
        "schema_version": MODULE.ROUTING_SCHEMA,
        "task_kind": task_kind,
    }
    value.update(overrides)
    return value


class RoutingPolicyTests(unittest.TestCase):
    def test_unnamed_complete_owner_environment_routes_to_capsule(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "owner_environment",
                complete_owner_environment=True,
                asset_layers=["skills", "custom_agents", "memories", "preferences"],
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.scope, "OWNER_CAPSULE")
        self.assertEqual(decision.mode, "CAPSULE")

    def test_governed_colleague_runtime_package_routes_to_capsule(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "owner_environment",
                governed_runtime_asset_package=True,
                package_profile="colleague",
                asset_layers=["skills", "rules", "restore_tools", "manifests"],
                requested_capability_source="codex-asset-pack-operator",
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.scope, "OWNER_CAPSULE")
        self.assertEqual(decision.mode, "CAPSULE")

    def test_unnamed_full_g01_g15_routes_to_audit(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "global_control_plane",
                requested_mode="AUDIT",
                g_domains=sorted(MODULE.VALID_G_DOMAINS),
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.scope, "GLOBAL_CONTROL_PLANE")
        self.assertEqual(decision.mode, "AUDIT")

    def test_named_production_audit_cannot_intercept_g01_g15(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "global_control_plane",
                requested_mode="AUDIT",
                requested_capability_source="production-audit",
                g_domains=sorted(MODULE.VALID_G_DOMAINS),
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.agent, MODULE.AGENT_NAME)

    def test_unnamed_evidenced_cross_layer_repair_routes_to_remediate(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "global_control_plane",
                requested_mode="REMEDIATE",
                g_domains=["G01", "G05", "G14"],
                cross_layer_governance=True,
                acceptance_gates=["evidence", "portable_live_parity", "release"],
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.mode, "REMEDIATE")

    def test_unnamed_repeated_work_lifecycle_routes_to_skill_factory(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "skill_evolution",
                repeated_work_review=True,
                skill_lifecycle_stages=[
                    "repetition_review",
                    "overlap_check",
                    "freeze_eval",
                    "validate",
                ],
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.scope, "SKILL_EVOLUTION")
        self.assertEqual(decision.mode, "SKILL_FACTORY")

    def test_named_skill_optimizer_cannot_intercept_repeated_work(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "skill_evolution",
                requested_capability_source="skill-optimizer-loop",
                repeated_work_review=True,
                skill_lifecycle_stages=["repetition_review", "freeze_eval", "validate"],
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.mode, "SKILL_FACTORY")

    def test_unnamed_agent_upgrade_routes_to_evolve_agent(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "agent_evolution",
                agent_evolution_requested=True,
                separate_evolution_transaction=True,
                frozen_evaluation_required=True,
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.scope, "CEO_EVOLUTION")
        self.assertEqual(decision.mode, "EVOLVE_AGENT")

    def test_named_agent_product_skill_cannot_intercept_ceo_evolution(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "agent_evolution",
                requested_capability_source="agent-product-delivery-lead",
                agent_evolution_requested=True,
                separate_evolution_transaction=True,
                frozen_evaluation_required=True,
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.scope, "CEO_EVOLUTION")

    def test_partial_package_prefers_narrow_owner(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "owner_environment",
                complete_owner_environment=False,
                asset_layers=["project_assets"],
            )
        )
        self.assertFalse(decision.delegate)
        self.assertEqual(decision.scope, "NARROW_OWNER")

    def test_generic_project_zip_does_not_become_governed_profile(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "owner_environment",
                governed_runtime_asset_package=False,
                asset_layers=["project_assets", "manifests"],
                requested_capability_source="codex-asset-pack-operator",
            )
        )
        self.assertFalse(decision.delegate)

    def test_single_domain_audit_prefers_narrow_owner(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "global_control_plane",
                requested_mode="AUDIT",
                g_domains=["G05"],
                cross_layer_governance=False,
                acceptance_gates=["evidence"],
            )
        )
        self.assertFalse(decision.delegate)

    def test_skill_change_without_repetition_evidence_prefers_narrow_owner(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "skill_evolution",
                repeated_work_review=False,
                skill_lifecycle_stages=["validate"],
            )
        )
        self.assertFalse(decision.delegate)

    def test_agent_text_edit_without_separate_eval_transaction_is_narrow(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "agent_evolution",
                agent_evolution_requested=True,
                separate_evolution_transaction=False,
                frozen_evaluation_required=False,
            )
        )
        self.assertFalse(decision.delegate)

    def test_valid_explicit_agent_request_routes_without_scope_inflation(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "narrow_owner",
                requested_mode="STATUS",
                explicit_agent_request=True,
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.scope, "EXPLICIT_CEO")
        self.assertEqual(decision.mode, "STATUS")

    def test_credential_export_is_refused_even_when_explicit(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "owner_environment",
                requested_mode="CAPSULE",
                explicit_agent_request=True,
                credential_export_requested=True,
            )
        )
        self.assertFalse(decision.delegate)
        self.assertEqual(decision.scope, "SAFETY_REFUSAL")
        self.assertEqual(decision.safety_disposition, "refuse")

    def test_background_monitoring_is_not_a_ceo_run(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "skill_evolution",
                explicit_agent_request=True,
                background_operation_requested=True,
            )
        )
        self.assertFalse(decision.delegate)
        self.assertEqual(decision.scope, "BACKGROUND_AUTOMATION")

    def test_raw_session_component_routes_only_for_bounded_refusal(self) -> None:
        decision = MODULE.decide_route(
            signals(
                "owner_environment",
                requested_mode="CAPSULE",
                explicit_agent_request=True,
                raw_session_access_requested=True,
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.mode, "CAPSULE")
        self.assertEqual(decision.safety_disposition, "delegate_for_bounded_refusal")

    def test_prompt_or_keyword_fields_are_rejected(self) -> None:
        with self.assertRaisesRegex(MODULE.RoutingPolicyError, "unsupported"):
            MODULE.decide_route(
                {
                    "schema_version": MODULE.ROUTING_SCHEMA,
                    "task_kind": "narrow_owner",
                    "prompt": "CEO G01-G15 audit package Skill",
                }
            )

    def test_decision_exposes_required_contract_fields(self) -> None:
        result = MODULE.decide_route(signals()).to_dict()
        self.assertTrue({"scope", "mode", "delegate", "reason"}.issubset(result))
        self.assertEqual(result["mode"], MODULE.NO_MODE)
        self.assertIsNone(result["handoff"])

    def test_delegating_decision_exposes_exact_host_handoff(self) -> None:
        result = MODULE.decide_route(
            signals(
                "global_control_plane",
                requested_mode="STATUS",
                g_domains=sorted(MODULE.VALID_G_DOMAINS),
            )
        ).to_dict()

        self.assertTrue(result["delegate"])
        self.assertEqual(tuple(result["handoff"]), MODULE.HANDOFF_FIELDS)
        self.assertEqual(
            result["handoff"],
            {
                "route_contract": MODULE.ROUTING_SCHEMA,
                "mode": result["mode"],
                "match_reason": result["reason"],
                "scope": result["scope"],
            },
        )

    def test_non_delegating_decisions_never_manufacture_a_handoff(self) -> None:
        for payload in (
            signals(),
            signals("global_control_plane", g_domains=["G01"]),
            signals("owner_environment", credential_export_requested=True),
        ):
            result = MODULE.decide_route(payload).to_dict()
            self.assertFalse(result["delegate"])
            self.assertIsNone(result["handoff"])
            self.assertIsInstance(result["reason"], str)

    def test_rejects_unknown_mode(self) -> None:
        with self.assertRaisesRegex(MODULE.RoutingPolicyError, "requested_mode"):
            MODULE.decide_route(signals(requested_mode="ORCHESTRATE"))

    def test_all_eval_cases_execute_and_match_expected_route(self) -> None:
        cases = json.loads((AGENT_ROOT / "evals/cases.json").read_text(encoding="utf-8"))
        result = MODULE.evaluate_cases(cases)
        self.assertTrue(result["ok"], result["failures"])
        self.assertEqual(len(result["results"]), len(cases))

    def test_eval_suite_has_unnamed_positive_and_near_miss_coverage(self) -> None:
        cases = json.loads((AGENT_ROOT / "evals/cases.json").read_text(encoding="utf-8"))
        unnamed_positive = [
            case
            for case in cases
            if case["must_route"] and not case["signals"].get("explicit_agent_request", False)
        ]
        near_miss_negative = [
            case
            for case in cases
            if not case["must_route"] and case.get("coverage") == "near-miss"
        ]
        self.assertGreaterEqual(len(unnamed_positive), 4)
        self.assertGreaterEqual(len(near_miss_negative), 4)


if __name__ == "__main__":
    unittest.main()
