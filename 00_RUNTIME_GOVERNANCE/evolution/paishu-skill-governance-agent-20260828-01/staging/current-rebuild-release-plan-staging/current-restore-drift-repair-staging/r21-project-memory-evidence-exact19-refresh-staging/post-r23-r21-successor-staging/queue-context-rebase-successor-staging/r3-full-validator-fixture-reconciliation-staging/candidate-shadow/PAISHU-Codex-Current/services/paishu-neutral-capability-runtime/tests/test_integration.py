from __future__ import annotations

import unittest
import time

from common import FIXED_NOW, principal, request, trusted_context
from neutral_runtime.adapters import DeterministicModelAdapter, InMemoryAuthorityAdapter, InMemoryIdentityAdapter, InMemoryTelemetrySink
from neutral_runtime.engine import NeutralRuntime


class IntegrationTests(unittest.TestCase):
    def test_all_adapters_disabled_produces_zero_external_attempts(self) -> None:
        runtime = NeutralRuntime(now=lambda: FIXED_NOW)
        payload = request(capability_id="CAP-022", operation="verify", input_data={"question": "Help"})
        response = runtime.handle(payload)
        self.assertEqual(response["status"], "manual_check")
        self.assertEqual(response["errors"][0]["code"], "IDENTITY_ADAPTER_DISABLED")
        self.assertEqual(runtime.adapter_attempts(), {})

    def test_verified_identity_with_disabled_model_returns_unavailable(self) -> None:
        runtime = NeutralRuntime(
            now=lambda: FIXED_NOW,
            identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "material"}),
        )
        response = runtime.handle(request(capability_id="CAP-022", operation="verify", input_data={"question": "Help"}))
        self.assertEqual(response["status"], "manual_check")
        self.assertEqual(response["errors"][0]["code"], "ADAPTER_DISABLED")
        self.assertEqual(runtime.adapter_attempts(), {"identity": 1})

    def test_gateway_redacts_before_model_and_reconciles_budget(self) -> None:
        model = DeterministicModelAdapter()
        runtime = NeutralRuntime(
            now=lambda: FIXED_NOW,
            identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "material"}),
            model_adapter=model,
        )
        payload = request(
            capability_id="CAP-022",
            operation="verify",
            input_data={
                "question": "contact person@example.test",
                "classifications": {"question": "personal"},
                "locale": "en",
                "grounding_refs": [],
            },
        )
        response = runtime.handle(payload)
        self.assertEqual(response["status"], "complete")
        self.assertNotIn("person@example.test", str(model.last_request))
        accounting = runtime.budgets.snapshot("subject-a", "tenant-a")
        self.assertEqual(accounting["user"]["request_count"], 1)

    def test_telemetry_requires_opt_in_and_redacts_attributes(self) -> None:
        sink = InMemoryTelemetrySink()
        runtime = NeutralRuntime(
            now=lambda: FIXED_NOW,
            identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "material"}),
            telemetry_adapter=sink,
        )
        event = {"event_type": "interaction", "purpose": "quality", "attributes": {"email": "p@example.test"}}
        denied = runtime.emit_telemetry("tenant-a", "subject-a", event, consent=False)
        self.assertEqual(denied["status"], "blocked")
        self.assertEqual(sink.events, [])
        runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor":"material"}), authority_adapter=InMemoryAuthorityAdapter({"authority-local-1"},{"consent-1"}), telemetry_adapter=sink)
        payload = request(capability_id="CAP-037", operation="apply", input_data={**event,"classifications":{"email":"personal","event_type":"internal","purpose":"internal"}})
        accepted = runtime.handle(payload, trusted_context=trusted_context(payload,"consent-1"))
        self.assertEqual(accepted["status"], "complete")
        self.assertNotIn("p@example.test", str(sink.events))

    def test_cross_tenant_grounding_access_is_denied(self) -> None:
        runtime = NeutralRuntime(
            now=lambda: FIXED_NOW,
            identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "material"}),
            model_adapter=DeterministicModelAdapter(),
        )
        payload = request(
            capability_id="CAP-022",
            operation="verify",
            input_data={
                "question": "Help",
                "locale": "en",
                "grounding_refs": [{"tenant_id": "tenant-b", "ref": "doc-1"}],
            },
        )
        response = runtime.handle(payload)
        self.assertEqual(response["status"], "blocked")
        self.assertEqual(response["errors"][0]["code"], "GROUNDING_ACCESS_DENIED")

    def test_safe_warm_cache_avoids_duplicate_generation(self) -> None:
        model = DeterministicModelAdapter()
        runtime = NeutralRuntime(
            now=lambda: FIXED_NOW,
            identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "material"}),
            model_adapter=model,
            cache_enabled=True,
        )
        first_request = request(
            capability_id="CAP-022",
            operation="verify",
            input_data={"question": "public question", "locale": "en", "cache_policy": "eligible", "classifications":{"question":"internal"}},
        )
        first_request["request_id"] = "cache-first"
        second_request = request(
            capability_id="CAP-022",
            operation="verify",
            input_data={"question": "public question", "locale": "en", "cache_policy": "eligible", "classifications":{"question":"internal"}},
        )
        second_request["request_id"] = "cache-second"
        first = runtime.handle(first_request)
        second = runtime.handle(second_request)
        self.assertEqual(first["outputs"]["content"], second["outputs"]["content"])
        self.assertEqual(model.attempt_count, 1)
        self.assertTrue(any(receipt.get("cache_status") == "hit" for receipt in second["receipts"]))

    def test_model_adapter_timeout_is_bounded(self) -> None:
        class SlowAdapter:
            enabled = True
            attempt_count = 0

            def generate(self, payload):
                self.attempt_count += 1
                time.sleep(0.1)
                return {}

        runtime = NeutralRuntime(
            now=lambda: FIXED_NOW,
            identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "material"}),
            model_adapter=SlowAdapter(),
            adapter_timeout_ms=5,
        )
        started = time.perf_counter()
        response = runtime.handle(request(capability_id="CAP-022", operation="verify", input_data={"question": "Help", "classifications":{"question":"internal"}}))
        elapsed = time.perf_counter() - started
        self.assertEqual(response["errors"][0]["code"], "MODEL_ADAPTER_TIMEOUT")
        self.assertLess(elapsed, 0.08)

    def test_invalid_model_adapter_output_is_rejected(self) -> None:
        class InvalidAdapter:
            enabled = True
            attempt_count = 0

            def generate(self, payload):
                self.attempt_count += 1
                return {"content": "missing required fields"}

        runtime = NeutralRuntime(
            now=lambda: FIXED_NOW,
            identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "material"}),
            model_adapter=InvalidAdapter(),
        )
        response = runtime.handle(request(capability_id="CAP-022", operation="verify", input_data={"question": "Help", "classifications":{"question":"internal"}}))
        self.assertEqual(response["status"], "failed")
        self.assertEqual(response["errors"][0]["code"], "ADAPTER_OUTPUT_INVALID")

    def test_gateway_budget_rejection_happens_before_model_call(self) -> None:
        model = DeterministicModelAdapter()
        runtime = NeutralRuntime(
            now=lambda: FIXED_NOW,
            identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "material"}),
            model_adapter=model,
            budget_limits={"global:*": {"request_count": 0}},
        )
        response = runtime.handle(request(capability_id="CAP-022", operation="verify", input_data={"question": "Help", "classifications":{"question":"internal"}}))
        self.assertEqual(response["status"], "blocked")
        self.assertEqual(response["errors"][0]["code"], "BUDGET_REJECTED")
        self.assertEqual(model.attempt_count, 0)

    def test_personal_request_bypasses_cache(self) -> None:
        model = DeterministicModelAdapter()
        runtime = NeutralRuntime(
            now=lambda: FIXED_NOW,
            identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "material"}),
            model_adapter=model,
            cache_enabled=True,
        )
        for index in range(2):
            payload = request(
                capability_id="CAP-022",
                operation="verify",
                input_data={
                    "question": "person@example.test",
                    "classifications": {"question": "personal"},
                    "locale": "en",
                    "cache_policy": "eligible",
                },
            )
            payload["request_id"] = f"personal-cache-{index}"
            self.assertEqual(runtime.handle(payload)["status"], "complete")
        self.assertEqual(model.attempt_count, 2)


if __name__ == "__main__":
    unittest.main()
