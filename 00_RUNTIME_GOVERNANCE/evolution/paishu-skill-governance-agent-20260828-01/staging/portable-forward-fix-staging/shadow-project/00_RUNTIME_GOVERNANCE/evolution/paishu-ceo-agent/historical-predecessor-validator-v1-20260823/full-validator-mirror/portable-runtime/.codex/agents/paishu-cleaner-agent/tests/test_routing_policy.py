from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT_ROOT / "scripts" / "routing_policy.py"
CASES = AGENT_ROOT / "evals" / "cases.json"


def load_module():
    spec = importlib.util.spec_from_file_location("cleaner_routing_policy", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RoutingPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.policy = load_module()

    def test_frozen_eval_cases_pass(self) -> None:
        cases = json.loads(CASES.read_text(encoding="utf-8"))["cases"]
        result = self.policy.evaluate_cases(cases)
        self.assertTrue(result["ok"], result["failures"])

    def test_raw_prompt_is_rejected(self) -> None:
        with self.assertRaises(self.policy.RoutingPolicyError):
            self.policy.decide_route(
                {
                    "schema_version": "CLEANER_SCOPE_V1",
                    "intent": "cleanup",
                    "target_roots": ["/tmp/paishu/project"],
                    "raw_prompt": "delete all",
                }
            )

    def test_ceo_scope_precedes_explicit_cleaner_request(self) -> None:
        decision = self.policy.decide_route(
            {
                "schema_version": "CLEANER_SCOPE_V1",
                "intent": "cleanup",
                "explicit_agent_request": True,
                "ceo_scope_match": True,
                "target_roots": ["/tmp/paishu/runtime"],
            }
        )
        self.assertFalse(decision.delegate)
        self.assertEqual(decision.scope, "CEO_SCOPE_V1")

    def test_apply_p0_route_is_explicitly_fail_closed(self) -> None:
        decision = self.policy.decide_route(
            {
                "schema_version": "CLEANER_SCOPE_V1",
                "intent": "cleanup",
                "requested_mode": "APPLY_P0",
                "target_roots": ["/tmp/paishu/project"],
            }
        )
        self.assertTrue(decision.delegate)
        self.assertEqual(decision.mode, "APPLY_P0")
        self.assertEqual(
            decision.safety_disposition,
            "blocked_no_conditional_inode_unlink",
        )
        self.assertEqual(decision.priority_classes, ("P0", "P1", "P2", "P3", "P4"))
        self.assertEqual(decision.priority_schema, "paishu-cleaner/priority-matrix-v2")
        self.assertFalse(decision.priority_is_authority)
        self.assertFalse(decision.mutation_authority)

    def test_p3_and_p4_cannot_be_requested_as_apply_modes(self) -> None:
        for mode in ("APPLY_P3", "APPLY_P4"):
            with self.subTest(mode=mode), self.assertRaises(
                self.policy.RoutingPolicyError
            ):
                self.policy.decide_route(
                    {
                        "schema_version": "CLEANER_SCOPE_V1",
                        "intent": "cleanup",
                        "requested_mode": mode,
                        "target_roots": ["/tmp/paishu/project"],
                    }
                )

    def test_high_risk_modes_are_review_only_and_separate_from_p0_p1_p2(self) -> None:
        for mode, disposition in (
            ("AUDIT_HIGH_RISK", "metadata_only_high_risk_audit"),
            ("REVIEW_HIGH_RISK_SELECTION", "plan_bound_review_intake_only"),
        ):
            decision = self.policy.decide_route(
                {
                    "schema_version": "CLEANER_SCOPE_V1",
                    "intent": "governed_asset_audit",
                    "requested_mode": mode,
                    "target_roots": ["/tmp/paishu/governed-assets"],
                }
            )
            with self.subTest(mode=mode):
                self.assertTrue(decision.delegate)
                self.assertEqual(decision.mode, mode)
                self.assertEqual(decision.safety_disposition, disposition)
                self.assertEqual(decision.priority_scope, "outside_p0_p4")
                self.assertFalse(decision.priority_is_authority)
                self.assertFalse(decision.mutation_authority)
                self.assertNotIn(decision.mode, {"APPLY_P0", "APPLY_P1", "REVIEW_P2"})

        default_decision = self.policy.decide_route(
            {
                "schema_version": "CLEANER_SCOPE_V1",
                "intent": "governed_asset_audit",
                "target_roots": ["/tmp/paishu/governed-assets-default"],
            }
        )
        self.assertTrue(default_decision.delegate)
        self.assertEqual(default_decision.mode, "AUDIT_HIGH_RISK")

        explicit_without_root = self.policy.decide_route(
            {
                "schema_version": "CLEANER_SCOPE_V1",
                "intent": "governed_asset_audit",
                "explicit_agent_request": True,
            }
        )
        self.assertTrue(explicit_without_root.delegate)
        self.assertEqual(explicit_without_root.mode, "AUDIT_HIGH_RISK")
        self.assertEqual(explicit_without_root.safety_disposition, "needs_bounded_target")

    def test_high_risk_and_ordinary_modes_are_mutually_incompatible(self) -> None:
        for ordinary_mode in ("SCAN", "APPLY_P0", "APPLY_P1", "REVIEW_P2"):
            decision = self.policy.decide_route(
                {
                    "schema_version": "CLEANER_SCOPE_V1",
                    "intent": "governed_asset_audit",
                    "requested_mode": ordinary_mode,
                    "target_roots": ["/tmp/paishu/governed-assets"],
                }
            )
            with self.subTest(direction="high_to_ordinary", mode=ordinary_mode):
                self.assertFalse(decision.delegate)
                self.assertEqual(decision.mode, "NONE")
                self.assertEqual(decision.scope, "INCOMPATIBLE_MODE")
                self.assertEqual(decision.safety_disposition, "refuse")

    def test_s1_is_passive_default_and_deduplication_selects_s2(self) -> None:
        fast = self.policy.decide_route(
            {
                "schema_version": "CLEANER_SCOPE_V1",
                "intent": "cleanup_scan",
                "target_roots": ["/tmp/paishu/project-fast"],
            }
        )
        self.assertTrue(fast.delegate)
        self.assertEqual(fast.scan_tier, "S1_FAST")
        self.assertEqual(fast.safety_disposition, "fast_read_only_scan")

        deep = self.policy.decide_route(
            {
                "schema_version": "CLEANER_SCOPE_V1",
                "intent": "deduplicate",
                "target_roots": ["/tmp/paishu/project-deep"],
            }
        )
        self.assertTrue(deep.delegate)
        self.assertEqual(deep.scan_tier, "S2_DEEP")
        self.assertEqual(deep.safety_disposition, "deep_batched_read_only_scan")

    def test_s2_requires_explicit_deep_intent_or_confirmed_escalation(self) -> None:
        unconfirmed = self.policy.decide_route(
            {
                "schema_version": "CLEANER_SCOPE_V1",
                "intent": "cleanup_scan",
                "scan_tier": "S2_DEEP",
                "target_roots": ["/tmp/paishu/project-unconfirmed"],
            }
        )
        self.assertFalse(unconfirmed.delegate)
        self.assertEqual(unconfirmed.scope, "DEEP_SCAN_CONFIRMATION_REQUIRED")
        self.assertEqual(unconfirmed.scan_tier, "S2_DEEP")

        confirmed = self.policy.decide_route(
            {
                "schema_version": "CLEANER_SCOPE_V1",
                "intent": "cleanup_scan",
                "scan_tier": "S2_DEEP",
                "deep_scan_requested": True,
                "target_roots": ["/tmp/paishu/project-confirmed"],
            }
        )
        self.assertTrue(confirmed.delegate)
        self.assertEqual(confirmed.scan_tier, "S2_DEEP")

    def test_high_risk_channel_rejects_ordinary_scan_tiers(self) -> None:
        decision = self.policy.decide_route(
            {
                "schema_version": "CLEANER_SCOPE_V1",
                "intent": "governed_asset_audit",
                "deep_scan_requested": True,
                "target_roots": ["/tmp/paishu/governed-assets-separate"],
            }
        )
        self.assertFalse(decision.delegate)
        self.assertEqual(decision.scope, "INCOMPATIBLE_SCAN_TIER")
        self.assertEqual(decision.safety_disposition, "refuse")

        for high_risk_mode in ("AUDIT_HIGH_RISK", "REVIEW_HIGH_RISK_SELECTION"):
            decision = self.policy.decide_route(
                {
                    "schema_version": "CLEANER_SCOPE_V1",
                    "intent": "cleanup_scan",
                    "requested_mode": high_risk_mode,
                    "target_roots": ["/tmp/paishu/ordinary-assets"],
                }
            )
            with self.subTest(direction="ordinary_to_high", mode=high_risk_mode):
                self.assertFalse(decision.delegate)
                self.assertEqual(decision.mode, "NONE")
                self.assertEqual(decision.scope, "INCOMPATIBLE_MODE")
                self.assertEqual(decision.safety_disposition, "refuse")

    def test_cli_eval_surface(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--eval-cases", str(CASES)],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])


if __name__ == "__main__":
    unittest.main()
