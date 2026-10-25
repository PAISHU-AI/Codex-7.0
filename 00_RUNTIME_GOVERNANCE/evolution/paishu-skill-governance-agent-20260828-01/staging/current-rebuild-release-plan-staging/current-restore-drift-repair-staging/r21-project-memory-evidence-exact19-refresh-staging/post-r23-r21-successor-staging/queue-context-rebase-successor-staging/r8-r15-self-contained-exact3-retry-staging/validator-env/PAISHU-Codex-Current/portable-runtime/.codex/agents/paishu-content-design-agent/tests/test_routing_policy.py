from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = AGENT_ROOT / "scripts/routing_policy.py"
EVAL_CASES = AGENT_ROOT / "evals/content-design-routing-cases.jsonl"


spec = importlib.util.spec_from_file_location("content_design_routing_policy", POLICY_PATH)
assert spec and spec.loader
routing_policy = importlib.util.module_from_spec(spec)
sys.modules["content_design_routing_policy"] = routing_policy
spec.loader.exec_module(routing_policy)


class RoutingPolicyTests(unittest.TestCase):
    def test_eval_cases_pass(self) -> None:
        cases = [json.loads(line) for line in EVAL_CASES.read_text(encoding="utf-8").splitlines() if line.strip()]
        result = routing_policy.evaluate_cases(cases)
        self.assertTrue(result["ok"], result["failures"])
        self.assertEqual(len(result["results"]), len(cases))

    def test_missing_source_for_final_content_waits(self) -> None:
        decision = routing_policy.decide({
            "schema_version": "paishu-content-design-agent/routing-signals-v1",
            "task_kind": "single_content",
            "requested_mode": "PRODUCE",
            "content_asset": True,
            "final_or_near_final": True,
            "carriers": ["text"],
            "cross_owner_package": False,
            "includes_still_image": False,
            "includes_office_file": False,
            "source_material_available": False,
            "asks_direct_image_generation": False,
            "asks_runtime_governance": False,
            "asks_cleanup": False,
            "asks_remote_provider": False,
            "asks_code_change": False,
        })
        self.assertTrue(decision.accept)
        self.assertEqual(decision.mode, "PLAN")
        self.assertEqual(decision.status, "waiting_input")
        self.assertTrue(decision.knowledge_gate_required)

    def test_web_deck_routes_to_the_office_owner(self) -> None:
        decision = routing_policy.decide({
            "schema_version": "paishu-content-design-agent/routing-signals-v1",
            "task_kind": "content_package",
            "requested_mode": "PRODUCE",
            "content_asset": True,
            "final_or_near_final": True,
            "carriers": ["web_deck"],
            "cross_owner_package": False,
            "includes_still_image": False,
            "includes_office_file": False,
            "source_material_available": True,
            "asks_direct_image_generation": False,
            "asks_runtime_governance": False,
            "asks_cleanup": False,
            "asks_remote_provider": False,
            "asks_code_change": False,
        })
        self.assertTrue(decision.accept)
        self.assertEqual(decision.final_owner, "office_owner")
        self.assertTrue(decision.handoff_required)


if __name__ == "__main__":
    unittest.main()
