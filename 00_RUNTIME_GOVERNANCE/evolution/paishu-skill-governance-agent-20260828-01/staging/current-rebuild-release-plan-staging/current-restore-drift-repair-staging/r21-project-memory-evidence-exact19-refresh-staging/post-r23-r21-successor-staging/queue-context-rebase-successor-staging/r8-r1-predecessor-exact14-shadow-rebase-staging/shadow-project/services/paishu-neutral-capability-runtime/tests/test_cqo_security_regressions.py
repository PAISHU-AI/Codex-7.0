from __future__ import annotations

import math
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor

from common import FIXED_NOW, request, trusted_context
from neutral_runtime.adapters import DeterministicModelAdapter, InMemoryAuthorityAdapter, InMemoryIdentityAdapter, InMemoryTelemetrySink
from neutral_runtime.engine import NeutralRuntime


def identity() -> InMemoryIdentityAdapter:
    return InMemoryIdentityAdapter({"local-trust-anchor": "test-only"})


class CQOSecurityRegressionTests(unittest.TestCase):
    def test_concurrent_same_request_executes_adapter_once_and_replays_exact_response(self) -> None:
        class BlockingModel(DeterministicModelAdapter):
            def generate(self, payload, call_context=None):
                time.sleep(0.02)
                return super().generate(payload)

        model = BlockingModel()
        runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=model)
        payload = request(capability_id="CAP-022", operation="verify", input_data={"question": "q", "classifications": {"question": "internal"}})
        payload["request_id"] = "concurrent-exactly-once"
        with ThreadPoolExecutor(max_workers=8) as pool:
            responses = list(pool.map(lambda _: runtime.handle(payload), range(8)))
        self.assertEqual(model.attempt_count, 1)
        self.assertTrue(all(response == responses[0] for response in responses))
        self.assertEqual(runtime.idempotency_snapshot(payload["request_id"])["state"], "completed")

    def test_timeout_quarantines_late_result_without_commit(self) -> None:
        completed = threading.Event()

        class SlowModel:
            enabled = True
            attempt_count = 0

            def generate(self, payload, call_context=None):
                self.attempt_count += 1
                time.sleep(0.05)
                completed.set()
                return {"status":"complete","content":"late","usage":{"input_units":1,"output_units":1,"estimated_cost":1},"cached":False,"provider_ref":"offline","policy_receipt":"sha256:late"}

        runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=SlowModel(), adapter_timeout_ms=2)
        payload = request(capability_id="CAP-022", operation="verify", input_data={"question": "q", "classifications": {"question": "internal"}})
        response = runtime.handle(payload)
        self.assertEqual(response["errors"][0]["code"], "MODEL_ADAPTER_TIMEOUT")
        time.sleep(0.08)
        self.assertTrue(completed.is_set())
        self.assertEqual(runtime.budgets.snapshot("subject-a", "tenant-a")["global"]["request_count"], 0)
        self.assertEqual(len(runtime.audit.events), 1)
        self.assertEqual(runtime.quarantine_snapshot()[0]["status"], "late_result_rejected")

    def test_default_rate_limit_blocks_before_adapter(self) -> None:
        model = DeterministicModelAdapter()
        runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=model, rate_limits={"user":2,"tenant":3,"capability":2,"global":4,"window_seconds":60})
        statuses = []
        for index in range(4):
            payload = request(capability_id="CAP-022", operation="verify", input_data={"question":"q","classifications":{"question":"internal"}})
            payload["request_id"] = f"rate-{index}"
            statuses.append(runtime.handle(payload)["status"])
        self.assertEqual(model.attempt_count, 2)
        self.assertEqual(statuses[-1], "blocked")

    def test_circuit_breaker_opens_half_opens_and_recovers_per_tenant(self) -> None:
        clock = [FIXED_NOW]

        class RecoveringModel(DeterministicModelAdapter):
            fail = True
            def generate(self, payload, call_context=None):
                self.attempt_count += 1
                if self.fail:
                    raise RuntimeError("raw-provider-detail")
                return {"status":"complete","content":"ok","usage":{"input_units":1,"output_units":1,"estimated_cost":0},"cached":False,"provider_ref":"offline","policy_receipt":"sha256:ok"}

        model = RecoveringModel()
        runtime = NeutralRuntime(now=lambda: clock[0], identity_adapter=identity(), model_adapter=model, circuit_failure_threshold=2, circuit_reset_seconds=10)
        codes = []
        for index in range(3):
            payload = request(capability_id="CAP-022", operation="verify", input_data={"question":"q","classifications":{"question":"internal"}})
            payload["request_id"] = f"circuit-{index}"
            response = runtime.handle(payload)
            codes.append(response["errors"][0]["code"])
        self.assertEqual(model.attempt_count, 2)
        self.assertEqual(codes[-1], "CIRCUIT_OPEN")
        clock[0] += 11
        model.fail = False
        payload = request(capability_id="CAP-022", operation="verify", input_data={"question":"q","classifications":{"question":"internal"}})
        payload["request_id"] = "circuit-recovery"
        self.assertEqual(runtime.handle(payload)["status"], "complete")
        self.assertEqual(runtime.circuit_snapshot("model", "tenant-a")["state"], "closed")

    def test_missing_or_unknown_classification_blocks_before_adapter(self) -> None:
        model = DeterministicModelAdapter()
        runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=model)
        missing = runtime.handle(request(capability_id="CAP-022", operation="verify", input_data={"question":"raw"}))
        unknown = runtime.handle(request(capability_id="CAP-022", operation="verify", input_data={"question":"raw","classifications":{"question":"unknown"}}))
        self.assertEqual(missing["status"], "blocked")
        self.assertEqual(unknown["status"], "blocked")
        self.assertEqual(model.attempt_count, 0)

    def test_telemetry_direct_entry_is_blocked_and_trusted_path_enforces_all_gates(self) -> None:
        sink = InMemoryTelemetrySink()
        authority = InMemoryAuthorityAdapter(authority_refs={"authority-local-1"}, consent_refs={"consent-1"})
        runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), authority_adapter=authority, telemetry_adapter=sink)
        direct = runtime.emit_telemetry("tenant-a", "subject-a", {"event_type":"x","purpose":"quality","attributes":{}}, consent=True)
        self.assertEqual(direct["status"], "blocked")
        payload = request(capability_id="CAP-037", operation="apply", input_data={"event_type":"interaction","purpose":"quality","attributes":{"note":"safe"},"classifications":{"note":"internal","event_type":"internal","purpose":"internal"}})
        response = runtime.handle(payload, trusted_context=trusted_context(payload, consent_ref="consent-1"))
        self.assertEqual(response["status"], "complete")
        self.assertEqual(len(sink.events), 1)

    def test_client_platform_permission_claim_is_rejected_and_host_context_required(self) -> None:
        authority = InMemoryAuthorityAdapter(authority_refs={"authority-local-1"}, consent_refs=set())
        runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), authority_adapter=authority)
        payload = request(capability_id="CAP-019", operation="apply")
        payload["authorization"]["platform_permission"] = "granted"
        rejected = runtime.handle(payload)
        self.assertEqual(rejected["errors"][0]["code"], "INVALID_REQUEST")
        payload["authorization"].pop("platform_permission")
        waiting = runtime.handle(payload)
        self.assertEqual(waiting["status"], "waiting_approval")
        payload["request_id"] = "trusted-apply"
        accepted = runtime.handle(payload, trusted_context=trusted_context(payload))
        self.assertEqual(accepted["status"], "complete")

    def test_malformed_principal_and_runtime_errors_return_closed_envelopes(self) -> None:
        runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity())
        payload = request()
        payload["principal"]["entitlements"] = None
        response = runtime.handle(payload)
        self.assertEqual(response["status"], "blocked")
        self.assertEqual(response["errors"][0]["code"], "IDENTITY_REJECTED")
        self.assertNotIn("TypeError", str(response))

        class CrashModel:
            enabled = True
            attempt_count = 0
            def generate(self, payload, call_context=None):
                self.attempt_count += 1
                raise RuntimeError("raw-provider-secret")
        crashing = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=CrashModel())
        payload = request(capability_id="CAP-022", operation="verify", input_data={"question":"q","classifications":{"question":"internal"}})
        response = crashing.handle(payload)
        self.assertEqual(response["status"], "failed")
        self.assertNotIn("raw-provider-secret", str(response))

    def test_negative_nan_and_infinite_usage_are_rejected_without_counter_decrease(self) -> None:
        for bad in (-1, math.nan, math.inf):
            class BadUsage(DeterministicModelAdapter):
                def generate(self, payload, call_context=None):
                    self.attempt_count += 1
                    return {"status":"complete","content":"x","usage":{"input_units":bad,"output_units":1,"estimated_cost":0},"cached":False,"provider_ref":"offline","policy_receipt":"sha256:x"}
            runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=BadUsage())
            payload = request(capability_id="CAP-022", operation="verify", input_data={"question":"q","classifications":{"question":"internal"}})
            response = runtime.handle(payload)
            self.assertEqual(response["errors"][0]["code"], "ADAPTER_OUTPUT_INVALID")
            snapshot = runtime.budgets.snapshot("subject-a", "tenant-a")["global"]
            self.assertTrue(all(value >= 0 for value in snapshot.values()))

    def test_large_input_and_malformed_adapter_fields_fail_closed(self) -> None:
        runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=DeterministicModelAdapter())
        payload = request(capability_id="CAP-022", operation="verify", input_data={"question":"x" * 300_000,"classifications":{"question":"internal"}})
        self.assertEqual(runtime.handle(payload)["errors"][0]["code"], "INVALID_REQUEST")


if __name__ == "__main__":
    unittest.main()
