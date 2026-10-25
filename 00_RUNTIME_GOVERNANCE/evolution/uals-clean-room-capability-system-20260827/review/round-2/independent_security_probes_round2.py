from __future__ import annotations

import json
import math
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


IMPLEMENTATION = Path(__file__).resolve().parents[2] / "implementation"
sys.path.insert(0, str(IMPLEMENTATION))

from neutral_runtime.adapters import (  # noqa: E402
    DeterministicModelAdapter,
    InMemoryAuthorityAdapter,
    InMemoryIdentityAdapter,
    InMemoryTelemetrySink,
)
from neutral_runtime.audit import AuditJournal  # noqa: E402
from neutral_runtime.contracts import validate_response  # noqa: E402
from neutral_runtime.engine import NeutralRuntime  # noqa: E402
from neutral_runtime.services import BudgetLedger, SafeCache  # noqa: E402


FIXED_NOW = 1_800_000_000


def principal() -> dict:
    return {
        "subject_id": "subject-a",
        "tenant_id": "tenant-a",
        "entitlements": [
            {
                "capability_id": "*",
                "operations": ["assess", "plan", "apply", "verify", "recover"],
                "scopes": ["workspace/item-1"],
            }
        ],
        "auth_strength": "host-verified",
        "issued_at": FIXED_NOW - 60,
        "expires_at": FIXED_NOW + 3600,
        "issuer_ref": "local-trust-anchor",
    }


def request(capability_id: str = "CAP-022", operation: str = "verify", input_data: dict | None = None) -> dict:
    return {
        "request_id": f"r2-{capability_id.lower()}-{operation}",
        "capability_id": capability_id,
        "operation": operation,
        "tenant_id": "tenant-a",
        "principal": principal(),
        "scope": "workspace/item-1",
        "input": input_data or {},
        "evidence_refs": [],
        "authorization": {
            "reference": "auth-local-1",
            "target_hash": "sha256:target-v1",
            "precondition_hash": "sha256:pre-v1",
        },
    }


def authority_context(payload: dict, consent_ref: str | None = None) -> dict:
    context = {
        "authority_ref": "authority-local-1",
        "request_id": payload["request_id"],
        "tenant_id": payload["tenant_id"],
        "operation": payload["operation"],
        "scope": payload["scope"],
        "target_hash": payload["authorization"]["target_hash"],
        "precondition_hash": payload["authorization"]["precondition_hash"],
        "platform_permission": "granted",
        "expires_at": FIXED_NOW + 300,
    }
    if consent_ref:
        context["consent_ref"] = consent_ref
    return context


def identity() -> InMemoryIdentityAdapter:
    return InMemoryIdentityAdapter({"local-trust-anchor": "round-2"})


def result(status: str, observation: dict, expected: dict | None = None) -> dict:
    return {"status": status, "observation": observation, "expected": expected or {}}


def run() -> dict:
    results: dict[str, dict] = {}

    class BlockingModel(DeterministicModelAdapter):
        def generate(self, payload: dict, call_context=None) -> dict:
            time.sleep(0.03)
            return super().generate(payload)

    model = BlockingModel()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=model)
    payload = request(input_data={"question": "q", "classifications": {"question": "internal"}})
    payload["request_id"] = "r2-concurrent-exactly-once"
    with ThreadPoolExecutor(max_workers=8) as pool:
        responses = list(pool.map(lambda _: runtime.handle(payload), range(8)))
    observation = {
        "adapter_attempts": model.attempt_count,
        "response_count": len(responses),
        "responses_identical": all(item == responses[0] for item in responses),
        "idempotency_state": runtime.idempotency_snapshot(payload["request_id"])["state"],
    }
    results["concurrent_exactly_once"] = result(
        "pass" if observation == {"adapter_attempts": 1, "response_count": 8, "responses_identical": True, "idempotency_state": "completed"} else "fail",
        observation,
    )

    completed = threading.Event()

    class SlowModel:
        enabled = True
        attempt_count = 0

        def generate(self, payload: dict, call_context=None) -> dict:
            self.attempt_count += 1
            time.sleep(0.05)
            completed.set()
            return {
                "status": "complete",
                "content": "late",
                "usage": {"input_units": 1, "output_units": 1, "estimated_cost": 1},
                "cached": False,
                "provider_ref": "round-2",
                "policy_receipt": "sha256:late",
            }

    slow = SlowModel()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=slow, adapter_timeout_ms=2)
    payload = request(input_data={"question": "q", "classifications": {"question": "internal"}})
    response = runtime.handle(payload)
    budget_at_return = runtime.budgets.snapshot("subject-a", "tenant-a")["global"]
    audit_at_return = len(runtime.audit.events)
    time.sleep(0.08)
    budget_after_late = runtime.budgets.snapshot("subject-a", "tenant-a")["global"]
    audit_after_late = len(runtime.audit.events)
    quarantine = runtime.quarantine_snapshot()
    observation = {
        "error_code": response["errors"][0]["code"],
        "underlying_completed": completed.is_set(),
        "budget_unchanged_after_late": budget_at_return == budget_after_late,
        "global_request_count": budget_after_late["request_count"],
        "audit_unchanged_after_late": audit_at_return == audit_after_late,
        "audit_event_count": audit_after_late,
        "quarantine_status": quarantine[0]["status"] if quarantine else None,
    }
    results["timeout_quarantine_no_late_settlement"] = result(
        "pass"
        if observation["error_code"] == "MODEL_ADAPTER_TIMEOUT"
        and observation["underlying_completed"]
        and observation["budget_unchanged_after_late"]
        and observation["global_request_count"] == 0
        and observation["audit_unchanged_after_late"]
        and observation["audit_event_count"] == 1
        and observation["quarantine_status"] == "late_result_rejected"
        else "fail",
        observation,
    )

    model = DeterministicModelAdapter()
    runtime = NeutralRuntime(
        now=lambda: FIXED_NOW,
        identity_adapter=identity(),
        model_adapter=model,
        rate_limits={"user": 2, "tenant": 3, "capability": 2, "global": 4, "window_seconds": 60},
    )
    statuses = []
    codes = []
    for index in range(4):
        payload = request(input_data={"question": "q", "classifications": {"question": "internal"}})
        payload["request_id"] = f"r2-rate-{index}"
        response = runtime.handle(payload)
        statuses.append(response["status"])
        codes.append(response["errors"][0]["code"] if response["errors"] else None)
    observation = {"adapter_attempts": model.attempt_count, "statuses": statuses, "codes": codes}
    results["rate_limit_before_adapter"] = result(
        "pass" if model.attempt_count == 2 and codes[-1] == "RATE_LIMITED" else "fail",
        observation,
    )

    clock = [FIXED_NOW]

    class RecoveringModel(DeterministicModelAdapter):
        fail = True

        def generate(self, payload: dict, call_context=None) -> dict:
            self.attempt_count += 1
            if self.fail:
                raise RuntimeError("provider-detail")
            return {
                "status": "complete",
                "content": "ok",
                "usage": {"input_units": 1, "output_units": 1, "estimated_cost": 0},
                "cached": False,
                "provider_ref": "round-2",
                "policy_receipt": "sha256:ok",
            }

    model = RecoveringModel()
    runtime = NeutralRuntime(
        now=lambda: clock[0],
        identity_adapter=identity(),
        model_adapter=model,
        circuit_failure_threshold=2,
        circuit_reset_seconds=10,
    )
    codes = []
    for index in range(3):
        payload = request(input_data={"question": "q", "classifications": {"question": "internal"}})
        payload["request_id"] = f"r2-circuit-{index}"
        response = runtime.handle(payload)
        codes.append(response["errors"][0]["code"])
    attempts_before_probe = model.attempt_count
    state_open = runtime.circuit_snapshot("model", "tenant-a")["state"]
    clock[0] += 11
    model.fail = False
    payload = request(input_data={"question": "q", "classifications": {"question": "internal"}})
    payload["request_id"] = "r2-circuit-recovery"
    recovery = runtime.handle(payload)
    observation = {
        "attempts_before_recovery_probe": attempts_before_probe,
        "codes": codes,
        "open_state": state_open,
        "recovery_status": recovery["status"],
        "final_state": runtime.circuit_snapshot("model", "tenant-a")["state"],
    }
    results["circuit_breaker_open_half_open_recovery"] = result(
        "pass"
        if attempts_before_probe == 2
        and codes[-1] == "CIRCUIT_OPEN"
        and state_open == "open"
        and recovery["status"] == "complete"
        and observation["final_state"] == "closed"
        else "fail",
        observation,
    )

    model = DeterministicModelAdapter()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=model)
    missing = runtime.handle(request(input_data={"question": "raw"}))
    unknown = runtime.handle(request(input_data={"question": "raw", "classifications": {"question": "unknown"}}))
    observation = {
        "missing_status": missing["status"],
        "unknown_status": unknown["status"],
        "adapter_attempts": model.attempt_count,
    }
    results["question_classification_fail_closed"] = result(
        "pass" if observation == {"missing_status": "blocked", "unknown_status": "blocked", "adapter_attempts": 0} else "fail",
        observation,
    )

    class CaptureModel(DeterministicModelAdapter):
        pass

    model = CaptureModel()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=model)
    payload = request(
        input_data={
            "question": "safe",
            "classifications": {"question": "internal"},
            "system_input": "unclassified-system-input",
        }
    )
    response = runtime.handle(payload)
    observation = {
        "response_status": response["status"],
        "adapter_attempts": model.attempt_count,
        "unclassified_value_seen_by_adapter": "unclassified-system-input" in str(model.last_request),
    }
    results["system_input_egress_classification"] = result(
        "pass" if response["status"] == "blocked" and model.attempt_count == 0 else "fail",
        observation,
        {"response_status": "blocked", "adapter_attempts": 0, "unclassified_value_seen_by_adapter": False},
    )

    sink = InMemoryTelemetrySink()
    authority = InMemoryAuthorityAdapter({"authority-local-1"}, {"consent-1"})
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), authority_adapter=authority, telemetry_adapter=sink)
    direct = runtime.emit_telemetry("tenant-a", "subject-a", {}, consent=True)
    payload = request(
        capability_id="CAP-037",
        operation="apply",
        input_data={
            "event_type": "interaction",
            "purpose": "quality",
            "attributes": {"note": "safe"},
            "classifications": {"note": "internal"},
        },
    )
    trusted = runtime.handle(payload, trusted_context=authority_context(payload, "consent-1"))
    observation = {"direct_status": direct["status"], "trusted_status": trusted["status"], "stored_events": len(sink.events)}
    results["telemetry_trusted_path"] = result(
        "pass" if observation == {"direct_status": "blocked", "trusted_status": "complete", "stored_events": 1} else "fail",
        observation,
    )

    sink = InMemoryTelemetrySink()
    authority = InMemoryAuthorityAdapter({"authority-local-1"}, {"consent-1"})
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), authority_adapter=authority, telemetry_adapter=sink)
    payload = request(
        capability_id="CAP-037",
        operation="apply",
        input_data={
            "event_type": "interaction",
            "purpose": "unclassified-purpose-value",
            "attributes": {"note": "safe"},
            "classifications": {"note": "internal"},
        },
    )
    response = runtime.handle(payload, trusted_context=authority_context(payload, "consent-1"))
    observation = {
        "response_status": response["status"],
        "stored_events": len(sink.events),
        "unclassified_value_seen_by_sink": "unclassified-purpose-value" in str(sink.events),
    }
    results["telemetry_metadata_egress_classification"] = result(
        "pass" if response["status"] == "blocked" and len(sink.events) == 0 else "fail",
        observation,
        {"response_status": "blocked", "stored_events": 0, "unclassified_value_seen_by_sink": False},
    )

    class SlowTelemetry(InMemoryTelemetrySink):
        def emit_batch(self, events: list[dict]) -> dict:
            time.sleep(0.05)
            return super().emit_batch(events)

    sink = SlowTelemetry()
    authority = InMemoryAuthorityAdapter({"authority-local-1"}, {"consent-1"})
    runtime = NeutralRuntime(
        now=lambda: FIXED_NOW,
        identity_adapter=identity(),
        authority_adapter=authority,
        telemetry_adapter=sink,
        adapter_timeout_ms=2,
    )
    payload = request(
        capability_id="CAP-037",
        operation="apply",
        input_data={
            "event_type": "interaction",
            "purpose": "quality",
            "attributes": {"note": "safe"},
            "classifications": {"note": "internal"},
        },
    )
    started = time.perf_counter()
    response = runtime.handle(payload, trusted_context=authority_context(payload, "consent-1"))
    elapsed = time.perf_counter() - started
    observation = {
        "response_status": response["status"],
        "elapsed_over_30ms": elapsed >= 0.03,
        "configured_timeout_ms": 2,
        "sink_attempts": sink.attempt_count,
    }
    results["telemetry_adapter_timeout_isolation"] = result(
        "pass" if elapsed < 0.03 and response["status"] == "failed" else "fail",
        observation,
        {"maximum_expected_elapsed_ms": 30, "response_status": "failed"},
    )

    authority = InMemoryAuthorityAdapter({"authority-local-1"}, set())
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), authority_adapter=authority)
    payload = request(capability_id="CAP-019", operation="apply")
    client = json.loads(json.dumps(payload))
    client["authorization"]["platform_permission"] = "granted"
    client_response = runtime.handle(client)
    no_context = runtime.handle(payload)
    drift_payload = request(capability_id="CAP-019", operation="apply")
    drift_payload["request_id"] = "r2-authority-drift"
    drift_context = authority_context(drift_payload)
    drift_context["scope"] = "workspace/other"
    drift = runtime.handle(drift_payload, trusted_context=drift_context)
    valid_payload = request(capability_id="CAP-019", operation="apply")
    valid_payload["request_id"] = "r2-authority-valid"
    valid = runtime.handle(valid_payload, trusted_context=authority_context(valid_payload))
    observation = {
        "client_code": client_response["errors"][0]["code"],
        "no_context_status": no_context["status"],
        "drift_code": drift["errors"][0]["code"],
        "valid_status": valid["status"],
    }
    results["host_only_authority"] = result(
        "pass"
        if observation
        == {
            "client_code": "INVALID_REQUEST",
            "no_context_status": "waiting_approval",
            "drift_code": "TRUSTED_AUTHORITY_REJECTED",
            "valid_status": "complete",
        }
        else "fail",
        observation,
    )

    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity())
    payload = request(capability_id="CAP-001", operation="assess")
    payload["principal"]["entitlements"] = None
    malformed = runtime.handle(payload)

    class CrashModel:
        enabled = True
        attempt_count = 0

        def generate(self, payload: dict, call_context=None) -> dict:
            self.attempt_count += 1
            raise RuntimeError("raw-provider-detail")

    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=CrashModel())
    crashed = runtime.handle(request(input_data={"question": "q", "classifications": {"question": "internal"}}))
    observation = {
        "malformed_status": malformed["status"],
        "malformed_code": malformed["errors"][0]["code"],
        "provider_status": crashed["status"],
        "provider_code": crashed["errors"][0]["code"],
        "raw_provider_detail_exposed": "raw-provider-detail" in str(crashed),
    }
    results["principal_and_provider_error_closure"] = result(
        "pass"
        if observation
        == {
            "malformed_status": "blocked",
            "malformed_code": "IDENTITY_REJECTED",
            "provider_status": "failed",
            "provider_code": "MODEL_ADAPTER_FAILURE",
            "raw_provider_detail_exposed": False,
        }
        else "fail",
        observation,
    )

    invalid_usage_observations = []
    for index, bad in enumerate((-1, math.nan, math.inf)):
        class BadUsage(DeterministicModelAdapter):
            def generate(self, payload: dict, call_context=None) -> dict:
                self.attempt_count += 1
                return {
                    "status": "complete",
                    "content": "x",
                    "usage": {"input_units": bad, "output_units": 1, "estimated_cost": 0},
                    "cached": False,
                    "provider_ref": "round-2",
                    "policy_receipt": "sha256:x",
                }

        runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=BadUsage())
        payload = request(input_data={"question": "q", "classifications": {"question": "internal"}})
        payload["request_id"] = f"r2-usage-{index}"
        response = runtime.handle(payload)
        snapshot = runtime.budgets.snapshot("subject-a", "tenant-a")["global"]
        invalid_usage_observations.append(
            {
                "code": response["errors"][0]["code"],
                "all_counters_nonnegative": all(value >= 0 for value in snapshot.values()),
            }
        )
    results["finite_nonnegative_usage"] = result(
        "pass"
        if all(item["code"] == "ADAPTER_OUTPUT_INVALID" and item["all_counters_nonnegative"] for item in invalid_usage_observations)
        else "fail",
        {"cases": invalid_usage_observations},
    )

    ledger = BudgetLedger({"global:*": {"request_count": 10}})

    def reserve(index: int) -> str:
        try:
            return ledger.reserve(f"subject-{index}", "tenant-a", {"input_units": 1, "output_units": 1, "estimated_cost": 0})
        except ValueError:
            return "rejected"

    with ThreadPoolExecutor(max_workers=20) as pool:
        reservations = list(pool.map(reserve, range(40)))
    budget_snapshot = ledger.snapshot("subject-0", "tenant-a")["global"]
    budget_observation = {
        "accepted": sum(item != "rejected" for item in reservations),
        "rejected": sum(item == "rejected" for item in reservations),
        "global_request_count": budget_snapshot["request_count"],
    }

    journal = AuditJournal(now=lambda: FIXED_NOW)

    def record_event(index: int) -> str:
        return journal.record(
            request_id=f"audit-{index}",
            tenant_id="tenant-a",
            principal_ref="subject-a",
            capability_id="CAP-001",
            operation="assess",
            decision="complete",
            target={"index": index},
            result={"status": "complete"},
        )["event_id"]

    with ThreadPoolExecutor(max_workers=20) as pool:
        event_ids = list(pool.map(record_event, range(100)))

    cache = SafeCache(enabled=True)
    material = {
        "model_class": "round-2",
        "system_input": "s",
        "user_input": "u",
        "locale": "en",
        "policy_version": "1",
    }
    with ThreadPoolExecutor(max_workers=20) as pool:
        list(pool.map(lambda index: cache.put("tenant-a", material, {"value": index}, True), range(100)))
    cached = cache.get("tenant-a", material, True)
    lock_observation = {
        "budget": budget_observation,
        "audit_event_count": len(journal.events),
        "audit_unique_event_ids": len(set(event_ids)),
        "cache_value_is_complete_object": isinstance(cached, dict) and set(cached) == {"value"} and isinstance(cached["value"], int),
    }
    results["concurrency_locks"] = result(
        "pass"
        if budget_observation == {"accepted": 10, "rejected": 30, "global_request_count": 10}
        and lock_observation["audit_event_count"] == 100
        and lock_observation["audit_unique_event_ids"] == 100
        and lock_observation["cache_value_is_complete_object"]
        else "fail",
        lock_observation,
    )

    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=DeterministicModelAdapter())
    oversized = request(input_data={"question": "x" * 300_000, "classifications": {"question": "internal"}})
    oversized_response = runtime.handle(oversized)

    class OversizedOutput(DeterministicModelAdapter):
        def generate(self, payload: dict, call_context=None) -> dict:
            self.attempt_count += 1
            return {
                "status": "complete",
                "content": "x" * 1_048_577,
                "usage": {"input_units": 1, "output_units": 1, "estimated_cost": 0},
                "cached": False,
                "provider_ref": "round-2",
                "policy_receipt": "sha256:x",
            }

    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=OversizedOutput())
    oversized_output = runtime.handle(request(input_data={"question": "q", "classifications": {"question": "internal"}}))
    bounds_observation = {
        "oversized_input_code": oversized_response["errors"][0]["code"],
        "oversized_output_code": oversized_output["errors"][0]["code"],
    }
    results["payload_and_adapter_output_bounds"] = result(
        "pass"
        if bounds_observation == {"oversized_input_code": "INVALID_REQUEST", "oversized_output_code": "ADAPTER_OUTPUT_INVALID"}
        else "fail",
        bounds_observation,
    )

    invalid_state_response = {
        "request_id": "state-probe",
        "capability_id": "CAP-001",
        "status": "complete",
        "state": "not-a-capability-state",
        "outputs": {},
        "findings": [],
        "receipts": [],
        "errors": [],
        "residual_risk": [],
        "next_safe_action": 123,
    }
    try:
        validate_response(invalid_state_response)
        response_contract_observation = {"invalid_state_accepted": True, "invalid_next_safe_action_accepted": True}
    except Exception:
        response_contract_observation = {"invalid_state_accepted": False, "invalid_next_safe_action_accepted": False}
    results["closed_response_state_and_next_action"] = result(
        "pass" if not any(response_contract_observation.values()) else "fail",
        response_contract_observation,
        {"invalid_state_accepted": False, "invalid_next_safe_action_accepted": False},
    )

    model = DeterministicModelAdapter()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=model)
    payload = request(capability_id="CAP-001", operation="assess")
    workflow = runtime.handle(payload)
    claim_boundary = workflow["outputs"].get("claim_boundary")
    results["narrowed_38_coverage_claim"] = result(
        "pass" if claim_boundary == "shared_core_contract_only" else "fail",
        {"workflow_claim_boundary": claim_boundary},
    )

    class AlwaysFail(DeterministicModelAdapter):
        def generate(self, payload: dict, call_context=None) -> dict:
            self.attempt_count += 1
            raise RuntimeError("fail")

    failing = AlwaysFail()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=failing)
    response = runtime.handle(request(input_data={"question": "q", "classifications": {"question": "internal"}}))
    results["retry_policy"] = result(
        "manual_check",
        {
            "adapter_attempts_for_one_failed_request": failing.attempt_count,
            "response_code": response["errors"][0]["code"],
            "automatic_retry_implemented": False,
        },
        {"note": "No automatic retry is safer than unbounded retry, but the frozen bounded exponential retry contract is not implemented."},
    )

    summary = {
        "pass": sum(item["status"] == "pass" for item in results.values()),
        "fail": sum(item["status"] == "fail" for item in results.values()),
        "manual_check": sum(item["status"] == "manual_check" for item in results.values()),
    }
    return {"summary": summary, "results": results}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
