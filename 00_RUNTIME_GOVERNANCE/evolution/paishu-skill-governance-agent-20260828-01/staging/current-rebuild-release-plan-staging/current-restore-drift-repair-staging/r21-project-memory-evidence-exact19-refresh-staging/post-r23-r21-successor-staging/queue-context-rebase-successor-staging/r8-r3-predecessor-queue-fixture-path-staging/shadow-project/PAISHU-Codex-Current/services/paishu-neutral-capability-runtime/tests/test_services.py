from __future__ import annotations

import unittest

from neutral_runtime.services import BudgetLedger, EvaluationHarness, FeatureFlags, LifecycleMachine, LocalizationRegistry, SafeCache
from neutral_runtime.adapters import InMemoryObjectStore, DeterministicRelayAdapter


class ServiceTests(unittest.TestCase):
    def test_lifecycle_machine_allows_only_declared_transitions(self) -> None:
        machine = LifecycleMachine()
        state = "intake"
        for target in ("assessed", "planned", "waiting_approval", "authorized", "applying", "verifying", "complete"):
            state = machine.transition(state, target)
        self.assertEqual(state, "complete")
        with self.assertRaisesRegex(ValueError, "FORBIDDEN_TRANSITION"):
            machine.transition("intake", "applying")
    def test_budget_reserve_then_reconcile_all_dimensions(self) -> None:
        ledger = BudgetLedger(
            limits={
                "user:subject-a": {"request_count": 2, "input_units": 100, "output_units": 100},
                "tenant:tenant-a": {"request_count": 3, "input_units": 200, "output_units": 200},
                "global:*": {"request_count": 4, "input_units": 300, "output_units": 300},
            }
        )
        reservation = ledger.reserve("subject-a", "tenant-a", {"input_units": 40, "output_units": 20})
        ledger.reconcile(reservation, {"input_units": 35, "output_units": 15, "estimated_cost": 0})
        snapshot = ledger.snapshot("subject-a", "tenant-a")
        self.assertEqual(snapshot["user"]["request_count"], 1)
        self.assertEqual(snapshot["tenant"]["input_units"], 35)
        self.assertEqual(snapshot["global"]["output_units"], 15)

    def test_budget_rejects_before_any_usage_is_committed(self) -> None:
        ledger = BudgetLedger(limits={"global:*": {"request_count": 0}})
        with self.assertRaisesRegex(ValueError, "BUDGET_REJECTED"):
            ledger.reserve("subject-a", "tenant-a", {"input_units": 1, "output_units": 1})
        self.assertEqual(ledger.snapshot("subject-a", "tenant-a")["global"]["request_count"], 0)

    def test_cache_is_tenant_partitioned_and_sensitive_requests_bypass(self) -> None:
        cache = SafeCache(enabled=True)
        material = {
            "model_class": "local-deterministic",
            "system_input": "system",
            "user_input": "question",
            "locale": "en",
            "policy_version": "v1",
        }
        cache.put("tenant-a", material, {"content": "answer"}, eligible=True)
        self.assertEqual(cache.get("tenant-a", material, eligible=True)["content"], "answer")
        self.assertIsNone(cache.get("tenant-b", material, eligible=True))
        self.assertIsNone(cache.get("tenant-a", material, eligible=False))
        material_fr = dict(material, locale="fr")
        self.assertIsNone(cache.get("tenant-a", material_fr, eligible=True))

    def test_localization_parity_and_safe_substitutions(self) -> None:
        registry = LocalizationRegistry(fallback_locale="en")
        key = registry.register_canonical("Hello, {name}", version="1")
        registry.register_locale(key, "fr", "Bonjour, {name}", version="1")
        self.assertEqual(registry.render(key, "fr", {"name": "A"})["text"], "Bonjour, A")
        self.assertEqual(registry.parity(key), {"fr": "current"})
        with self.assertRaisesRegex(ValueError, "parameters"):
            registry.render(key, "fr", {})

    def test_feature_flag_defaults_safe_and_expires(self) -> None:
        flags = FeatureFlags()
        flags.define("new-path", owner="team-a", default=False, expires_at=200)
        self.assertFalse(flags.enabled("new-path", now=100))
        flags.set("new-path", True)
        self.assertTrue(flags.enabled("new-path", now=100))
        self.assertFalse(flags.enabled("new-path", now=201))

    def test_evaluation_harness_reports_design_not_fabricated_results(self) -> None:
        harness = EvaluationHarness()
        plan = harness.design(
            case_ids=["case-1", "case-2"],
            scorer_ids=["exact", "human-review"],
            calibration_case_ids=["cal-1"],
        )
        self.assertEqual(plan["status"], "specified")
        self.assertEqual(plan["model_results"], [])
        self.assertTrue(plan["requires_human_calibration"])

    def test_object_store_compare_exchange_and_relay_retry_are_idempotent(self) -> None:
        store = InMemoryObjectStore()
        self.assertEqual(store.put_if_absent("tenant-a", "key", {"v": 1})["version"], 1)
        self.assertEqual(store.put_if_absent("tenant-a", "key", {"v": 2})["status"], "conflict")
        self.assertEqual(store.compare_exchange("tenant-a", "key", 1, {"v": 2})["version"], 2)
        self.assertEqual(store.compare_exchange("tenant-a", "key", 1, {"v": 3})["status"], "conflict")
        self.assertIsNone(store.get("tenant-b", "key"))

        relay = DeterministicRelayAdapter()
        transaction = {"request_id": "relay-1", "payload_hash": "sha256:payload"}
        self.assertEqual(relay.submit(transaction), relay.submit(transaction))


if __name__ == "__main__":
    unittest.main()
