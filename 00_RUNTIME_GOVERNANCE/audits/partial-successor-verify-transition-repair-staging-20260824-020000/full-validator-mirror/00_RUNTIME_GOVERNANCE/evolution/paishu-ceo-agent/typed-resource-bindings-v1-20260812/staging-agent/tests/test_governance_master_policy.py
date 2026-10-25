from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT_ROOT / "scripts/governance_master_policy.py"
SPEC = importlib.util.spec_from_file_location("governance_master_policy", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def signals(**overrides: object) -> dict[str, object]:
    value: dict[str, object] = {
        "schema_version": MODULE.ROUTING_SCHEMA,
        "intent": "governance_planning",
        "ceo_scope": "NARROW_OWNER",
        "ceo_delegate": False,
        "ceo_safety_disposition": "continue",
        "cleaner_scope": "NARROW_OWNER",
        "cleaner_delegate": False,
        "cleaner_safety_disposition": "continue",
        "domains": ["memory_governance", "prompts_rules"],
        "owner_boundaries": ["project-assistant", "rule-governor"],
        "bounded_scope": True,
        "mutation_requested": False,
        "background_operation_requested": False,
        "unbounded_router_requested": False,
        "secret_or_raw_session_requested": False,
    }
    value.update(overrides)
    return value


class GovernanceMasterPolicyTests(unittest.TestCase):
    def test_routes_a_bounded_multi_owner_plan(self) -> None:
        decision = MODULE.decide_route(signals())
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.agent, "paishu-ceo-agent")
        self.assertEqual(decision.mode, "GOVERNANCE_MASTER")
        self.assertEqual(decision.operation, "PLAN")
        self.assertEqual(decision.route_plan_schema, MODULE.ROUTE_PLAN_SCHEMA)
        self.assertIn("rule-governor", decision.handoff_owners)
        self.assertFalse(decision.mutation_authority)
        self.assertFalse(decision.direct_dispatch)

    def test_routes_supported_dashboard_operation(self) -> None:
        decision = MODULE.decide_route(
            signals(
                intent="governance_dashboard",
                domains=["custom_agents", "security_permissions"],
                owner_boundaries=["runtime-agent-expert", "security-expert"],
            )
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.operation, "DASHBOARD")
        self.assertEqual(
            decision.handoff_owners,
            ("runtime-agent-expert", "security-expert"),
        )

    def test_requires_conclusive_ceo_miss(self) -> None:
        decision = MODULE.decide_route(
            signals(ceo_scope="GLOBAL_CONTROL_PLANE", ceo_delegate=True)
        )
        self.assertFalse(decision.delegate)
        self.assertEqual(decision.scope, "CEO_REEVALUATION_REQUIRED")

    def test_requires_conclusive_cleaner_miss(self) -> None:
        decision = MODULE.decide_route(
            signals(cleaner_scope="CLEANUP_SCAN", cleaner_delegate=True)
        )
        self.assertFalse(decision.delegate)
        self.assertEqual(decision.scope, "CLEANER_REEVALUATION_REQUIRED")

    def test_single_owner_stays_narrow(self) -> None:
        decision = MODULE.decide_route(
            signals(
                domains=["custom_agents"],
                owner_boundaries=["runtime-agent-expert"],
            )
        )
        self.assertFalse(decision.delegate)
        self.assertEqual(decision.scope, "NARROW_OWNER")

    def test_mutation_is_not_routed(self) -> None:
        decision = MODULE.decide_route(signals(mutation_requested=True))
        self.assertFalse(decision.delegate)
        self.assertEqual(decision.scope, "MUTATION_REQUIRES_NAMED_OWNER")
        self.assertEqual(decision.safety_disposition, "ask_for_confirmation")

    def test_background_and_raw_session_requests_are_refused(self) -> None:
        background = MODULE.decide_route(
            signals(background_operation_requested=True)
        )
        raw_session = MODULE.decide_route(
            signals(secret_or_raw_session_requested=True)
        )
        self.assertEqual(background.scope, "BACKGROUND_AUTOMATION")
        self.assertEqual(background.safety_disposition, "refuse")
        self.assertEqual(raw_session.scope, "SAFETY_REFUSAL")
        self.assertEqual(raw_session.safety_disposition, "refuse")

    def test_rejects_raw_prompt_and_unknown_signal_fields(self) -> None:
        value = signals()
        value["prompt"] = "run everything"
        with self.assertRaisesRegex(MODULE.GovernanceMasterPolicyError, "unsupported"):
            MODULE.decide_route(value)

    def test_frozen_eval_cases_pass(self) -> None:
        cases = json.loads(
            (AGENT_ROOT / "evals/governance-master-cases.json").read_text(
                encoding="utf-8"
            )
        )
        result = MODULE.evaluate_cases(cases)
        self.assertTrue(result["ok"], result["failures"])
        self.assertEqual(len(result["results"]), len(cases))


if __name__ == "__main__":
    unittest.main()
