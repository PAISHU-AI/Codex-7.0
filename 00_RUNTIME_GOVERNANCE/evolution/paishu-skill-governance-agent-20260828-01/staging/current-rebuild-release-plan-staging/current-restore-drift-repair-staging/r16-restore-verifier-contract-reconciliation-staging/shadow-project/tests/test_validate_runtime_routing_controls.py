#!/usr/bin/env python3
"""Regression tests for PAISHU runtime routing control validation."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "validate_runtime_routing_controls.py"
SPEC = importlib.util.spec_from_file_location("validate_runtime_routing_controls", SCRIPT)
assert SPEC and SPEC.loader
ROUTING = importlib.util.module_from_spec(SPEC)
sys.modules["validate_runtime_routing_controls"] = ROUTING
SPEC.loader.exec_module(ROUTING)


class RuntimeRoutingControlsTests(unittest.TestCase):
    def test_report_covers_route_contracts_and_negative_cases(self) -> None:
        report = ROUTING.build_report(ROOT)
        self.assertEqual(report["schema"], "paishu-runtime-routing-controls/v1")
        self.assertIs(report["mutation_authority"], False)
        self.assertIs(report["direct_dispatch"], False)
        self.assertTrue(report["ok"], report["failures"])
        sections = {item["route_contract"]: item for item in report["sections"]}
        self.assertEqual(
            set(sections),
            {
                "CEO_SCOPE_V1",
                "CLEANER_SCOPE_V1",
                "GOVERNANCE_MASTER_SCOPE_V1",
                "CONTENT_DESIGN_SCOPE_V1",
                "EXECUTIVE_OWNER_DISPATCH_V1",
            },
        )
        for section in sections.values():
            self.assertGreaterEqual(section["positive_count"], 1)
            self.assertGreaterEqual(section["negative_count"], 2)
        executive = sections["EXECUTIVE_OWNER_DISPATCH_V1"]
        self.assertGreaterEqual(executive["positive_count"], 12)
        semantic_results = {
            item["id"]: item.get("owner")
            for item in executive["results"]
            if item["id"].startswith("executive-owner-") and "semantic-positive" in item["id"]
        }
        self.assertEqual(semantic_results["executive-owner-finance-semantic-positive"], "paishu-cfo-agent")
        self.assertEqual(semantic_results["executive-owner-cio-semantic-positive"], "paishu-cio-agent")
        self.assertEqual(semantic_results["executive-owner-cdo-semantic-positive"], "paishu-cdo-agent")

    def test_executive_owner_dispatch_requires_one_registered_owner(self) -> None:
        registered = {"paishu-cto-agent", "paishu-cfo-agent"}
        accepted = ROUTING.decide_executive_owner_dispatch(
            {
                "primary_owner_candidates": ["paishu-cto-agent"],
                "agent_discovered": True,
            },
            registered,
        )
        self.assertTrue(accepted["delegate"])
        self.assertEqual(accepted["owner"], "paishu-cto-agent")

        rejected = ROUTING.decide_executive_owner_dispatch(
            {
                "primary_owner_candidates": [
                    "paishu-cto-agent",
                    "paishu-cfo-agent",
                ],
                "agent_discovered": True,
            },
            registered,
        )
        self.assertFalse(rejected["delegate"])
        self.assertEqual(rejected["scope"], "MANUAL_CHECK")

    def test_host_project_control_discipline_is_static_reachable_and_honest(self) -> None:
        report = ROUTING.build_report(ROOT)
        self.assertTrue(report["ok"], report["failures"])
        host = report["host_project_control_discipline"]
        self.assertEqual(host["kind"], "static_host_coordination_discipline")
        self.assertIs(host["is_active_route"], False)
        self.assertIs(host["new_dispatch_authority"], False)
        self.assertEqual(host["static_failures"], [])
        results = {item["id"]: item for item in host["results"]}

        qualifying = results["host-project-control-dependent-work-positive"]
        self.assertTrue(qualifying["applies"])
        self.assertEqual(
            qualifying["next_pre_dispatch_step"],
            "create_concise_brief_before_new_dispatch",
        )
        self.assertEqual(qualifying["ledger_status"], "durable_record_required")

        reuse = results["host-project-control-reuse-before-dispatch-positive"]
        self.assertTrue(reuse["applies"])
        self.assertEqual(reuse["reuse_status"], "reused_before_new_dispatch")
        self.assertEqual(reuse["next_pre_dispatch_step"], "reuse_compatible_record")
        self.assertIs(reuse["new_dispatch_authority"], False)

        retained_reuse = results["host-project-control-retained-agent-reuse-positive"]
        self.assertFalse(retained_reuse["applies"])
        self.assertEqual(retained_reuse["reuse_status"], "reused_before_new_dispatch")

        simple = results["host-project-control-simple-single-owner-negative"]
        self.assertFalse(simple["applies"])
        self.assertEqual(simple["next_pre_dispatch_step"], "normal_single_owner_path")
        self.assertEqual(simple["brief_status"], "not_required")
        self.assertEqual(simple["ledger_status"], "none")

        honest_review = results["host-project-control-honest-independent-review-negative"]
        self.assertTrue(honest_review["applies"])
        self.assertEqual(honest_review["independent_review_status"], "not_performed")
        self.assertEqual(honest_review["final_acceptance_status"], "not_performed")

    def test_five_slot_budget_is_globally_reachable_and_non_routing(self) -> None:
        report = ROUTING.build_report(ROOT)
        self.assertTrue(report["ok"], report["failures"])
        host = report["host_project_control_discipline"]
        self.assertEqual(host["static_failures"], [])
        self.assertIs(host["is_active_route"], False)
        self.assertIs(host["new_dispatch_authority"], False)

        routing_core = (ROOT / ROUTING.ROUTING_CORE).read_text(encoding="utf-8")
        role_host = (ROOT / ROUTING.ROLE_HOST_STYLE).read_text(encoding="utf-8")
        self.assertIn("## Five-Slot Multi-Agent Budget Pre-Spawn Hook", routing_core)
        self.assertIn("Before every new subagent spawn", routing_core)
        self.assertIn("AgentLimitReached", routing_core)
        self.assertIn("## Five-Slot Multi-Agent Budget V1", role_host)
        self.assertIn("Bind at most one active writer", role_host)
        self.assertIn("queue the next bounded work item", role_host)
        self.assertIn("completed, failed, or interrupted Agent", role_host)
        self.assertIn("Root / Host authority thread", role_host)
        self.assertIn("current Primary Agent + subordinate child Agents", routing_core)
        self.assertIn("Root remains final authority and is not a second operational Primary", routing_core)
        self.assertIn("routine child-task derivation and assignment flow through", routing_core)
        self.assertIn("Child Agents may not self-assign", routing_core)
        self.assertIn("Free slots may remain idle", routing_core)
        self.assertIn("and new Primaries cannot overlap as decision owners", routing_core)
        self.assertIn("### Single-Primary And No-Competition Invariant", role_host)
        self.assertIn("Root / Host plus exactly one current", role_host)
        self.assertIn("Root is the final", role_host)
        self.assertIn("the current Primary alone owns routine", role_host)
        self.assertIn("remain idle whenever no bounded child task", role_host)
        self.assertIn("self-assign or claim unowned work", role_host)
        self.assertIn("Primary replacement is a sequential state transition", role_host)

    def test_executive_owner_dispatch_can_infer_semantic_owner(self) -> None:
        registered = {"paishu-cfo-agent", "paishu-cio-agent"}
        accepted = ROUTING.decide_executive_owner_dispatch(
            {
                "requires_owner_coordination": True,
                "final_artifact_domain": "enterprise-it",
                "agent_discovered": True,
            },
            registered,
        )
        self.assertTrue(accepted["delegate"])
        self.assertEqual(accepted["owner"], "paishu-cio-agent")

    def test_executive_owner_dispatch_derives_semantic_owner(self) -> None:
        registered = {"paishu-cfo-agent", "paishu-cio-agent", "paishu-cro-agent"}
        accepted = ROUTING.decide_executive_owner_dispatch(
            {
                "requires_owner_coordination": True,
                "final_artifact_domain": "finance-model",
                "agent_discovered": True,
            },
            registered,
        )
        self.assertTrue(accepted["delegate"])
        self.assertEqual(accepted["owner"], "paishu-cfo-agent")
        self.assertEqual(
            accepted["reason"],
            "semantic_primary_owner_selected:final_artifact_domain",
        )

        precedence = ROUTING.decide_executive_owner_dispatch(
            {
                "requires_owner_coordination": True,
                "final_artifact_domain": "risk-register",
                "decision_domain": "budget-cost",
                "task_domain": "enterprise-it-security-coordination",
                "agent_discovered": True,
            },
            registered,
        )
        self.assertTrue(precedence["delegate"])
        self.assertEqual(precedence["owner"], "paishu-cro-agent")

        ambiguous = ROUTING.decide_executive_owner_dispatch(
            {
                "requires_owner_coordination": True,
                "final_artifact_domain": ["finance-model", "risk-register"],
                "agent_discovered": True,
            },
            registered,
        )
        self.assertFalse(ambiguous["delegate"])
        self.assertEqual(ambiguous["scope"], "MANUAL_CHECK")
        self.assertEqual(ambiguous["reason"], "semantic_owner_ambiguous_or_missing")

        narrow = ROUTING.decide_executive_owner_dispatch(
            {
                "requires_owner_coordination": False,
                "task_domain": "general-question",
                "agent_discovered": True,
            },
            registered,
        )
        self.assertFalse(narrow["delegate"])
        self.assertEqual(narrow["scope"], "NARROW_OWNER")

    def test_cli_markdown_passes(self) -> None:
        completed = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--format", "markdown"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("# PAISHU Runtime Routing Controls", completed.stdout)
        self.assertIn("Status: PASS", completed.stdout)

    def test_source_does_not_expose_mutation_primitives(self) -> None:
        source = SCRIPT.read_text(encoding="utf-8")
        forbidden = [
            ".write_text(",
            ".write_bytes(",
            ".unlink(",
            ".rename(",
            ".replace(",
            "rmtree(",
            "os.remove",
            "os.rename",
            "shutil.",
        ]
        for needle in forbidden:
            self.assertNotIn(needle, source)


if __name__ == "__main__":
    unittest.main()
