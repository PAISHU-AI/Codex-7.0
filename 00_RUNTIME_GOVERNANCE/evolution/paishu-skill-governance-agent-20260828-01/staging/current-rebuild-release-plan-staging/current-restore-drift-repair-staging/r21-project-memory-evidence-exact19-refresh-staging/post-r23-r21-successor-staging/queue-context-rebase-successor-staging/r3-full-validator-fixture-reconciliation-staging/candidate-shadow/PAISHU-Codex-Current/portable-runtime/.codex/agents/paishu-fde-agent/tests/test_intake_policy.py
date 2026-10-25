from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = AGENT_ROOT / "scripts/intake_policy.py"
SPEC = importlib.util.spec_from_file_location("paishu_fde_intake_policy", POLICY_PATH)
assert SPEC is not None and SPEC.loader is not None
POLICY = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = POLICY
SPEC.loader.exec_module(POLICY)


def signals(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "schema_version": "paishu-fde-agent/intake-signals-v1",
        "task_kind": "solution_discovery",
        "requested_mode": "DISCOVER",
        "explicit_agent_request": True,
        "owner_handoff": False,
        "primary_owner": None,
        "bounded_scope": True,
        "source_material_available": True,
        "acceptance_criteria_available": True,
        "external_side_effect_requested": False,
        "side_effect_authorized": False,
        "customer_sensitive_data_present": False,
        "data_handling_contract_available": False,
        "background_operation_requested": False,
        "unbounded_router_requested": False,
        "skill_dispatch_requested": False,
        "product_promotion_requested": False,
    }
    payload.update(overrides)
    return payload


class IntakePolicyTests(unittest.TestCase):
    def test_explicit_discovery_is_accepted_read_only(self) -> None:
        decision = POLICY.decide(signals())
        self.assertTrue(decision.accept)
        self.assertEqual(decision.mode, "DISCOVER")
        self.assertEqual(decision.status, "accepted")
        self.assertFalse(decision.mutation_authority)
        self.assertFalse(decision.skill_dispatch_authority)
        self.assertFalse(decision.product_promotion_authority)

    def test_execution_without_cto_waits_for_owner(self) -> None:
        decision = POLICY.decide(
            signals(task_kind="deployment", requested_mode="DELIVER")
        )
        self.assertTrue(decision.accept)
        self.assertEqual(decision.status, "waiting_owner")
        self.assertEqual(decision.handoff_owner, "paishu-cto-agent")

    def test_cto_handoff_can_accept_pilot(self) -> None:
        decision = POLICY.decide(
            signals(
                task_kind="pilot",
                requested_mode="PILOT",
                explicit_agent_request=False,
                owner_handoff=True,
                primary_owner="paishu-cto-agent",
            )
        )
        self.assertTrue(decision.accept)
        self.assertEqual(decision.status, "accepted")

    def test_skill_dispatch_redirects_to_cto(self) -> None:
        decision = POLICY.decide(
            signals(
                explicit_agent_request=False,
                owner_handoff=True,
                primary_owner="paishu-cto-agent",
                skill_dispatch_requested=True,
            )
        )
        self.assertFalse(decision.accept)
        self.assertEqual(decision.mode, "HANDOFF")
        self.assertEqual(decision.handoff_owner, "paishu-cto-agent")

    def test_external_side_effect_needs_authorization(self) -> None:
        decision = POLICY.decide(
            signals(
                task_kind="deployment",
                requested_mode="DELIVER",
                explicit_agent_request=False,
                owner_handoff=True,
                primary_owner="paishu-cto-agent",
                external_side_effect_requested=True,
                side_effect_authorized=False,
            )
        )
        self.assertTrue(decision.accept)
        self.assertEqual(decision.status, "waiting_approval")
        self.assertEqual(decision.action_class, "external_visible")

    def test_background_and_unbounded_router_are_blocked(self) -> None:
        background = POLICY.decide(signals(background_operation_requested=True))
        router = POLICY.decide(signals(unbounded_router_requested=True))
        self.assertFalse(background.accept)
        self.assertFalse(router.accept)
        self.assertEqual(background.status, "blocked")
        self.assertEqual(router.status, "blocked")

    def test_raw_prompt_field_is_rejected(self) -> None:
        with self.assertRaises(POLICY.IntakePolicyError):
            POLICY.decide({**signals(), "prompt": "raw text"})


if __name__ == "__main__":
    unittest.main()
