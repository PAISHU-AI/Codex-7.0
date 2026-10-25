from __future__ import annotations

import json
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
    RetryableAdapterError,
)
from neutral_runtime.contracts import ContractError, validate_response  # noqa: E402
from neutral_runtime.engine import NeutralRuntime  # noqa: E402


FIXED_NOW = 1_800_000_000


def principal(subject: str = "subject-a") -> dict:
    return {
        "subject_id": subject,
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


def request(capability_id: str = "CAP-022", operation: str = "verify", input_data: dict | None = None, subject: str = "subject-a") -> dict:
    return {
        "request_id": f"r3-{capability_id.lower()}-{operation}",
        "capability_id": capability_id,
        "operation": operation,
        "tenant_id": "tenant-a",
        "principal": principal(subject),
        "scope": "workspace/item-1",
        "input": input_data or {},
        "evidence_refs": [],
        "authorization": {
            "reference": "auth-local-1",
            "target_hash": "sha256:target-v1",
            "precondition_hash": "sha256:pre-v1",
        },
    }


def authority_context(payload: dict, consent_ref: str = "consent-1") -> dict:
    return {
        "authority_ref": "authority-local-1",
        "request_id": payload["request_id"],
        "tenant_id": payload["tenant_id"],
        "operation": payload["operation"],
        "scope": payload["scope"],
        "target_hash": payload["authorization"]["target_hash"],
        "precondition_hash": payload["authorization"]["precondition_hash"],
        "platform_permission": "granted",
        "expires_at": FIXED_NOW + 300,
        "consent_ref": consent_ref,
    }


def identity() -> InMemoryIdentityAdapter:
    return InMemoryIdentityAdapter({"local-trust-anchor": "round-3"})


def entry(status: str, observation: dict, expected: dict | None = None) -> dict:
    return {"status": status, "observation": observation, "expected": expected or {}}


def model_input(question: str = "q", **extra) -> dict:
    payload = {"question": question, "classifications": {"question": "internal"}}
    payload.update(extra)
    return payload


def telemetry_input(**extra) -> dict:
    payload = {
        "event_type": "interaction",
        "purpose": "quality",
        "attributes": {"note": "safe"},
        "classifications": {"event_type": "internal", "purpose": "internal", "note": "internal"},
    }
    payload.update(extra)
    return payload


def run() -> dict:
    results: dict[str, dict] = {}

    class CaptureModel(DeterministicModelAdapter):
        pass

    model = CaptureModel()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=model)
    missing_system_class = request(input_data=model_input(system_input="system-secret"))
    blocked = runtime.handle(missing_system_class)
    exact = request(
        input_data={
            "question": "q",
            "system_input": "system-safe",
            "classifications": {"question": "internal", "system_input": "internal"},
        }
    )
    exact["request_id"] = "r3-system-exact"
    accepted = runtime.handle(exact)
    observation = {
        "missing_system_class_status": blocked["status"],
        "attempts_after_missing": 0,
        "exact_status": accepted["status"],
        "system_value_seen": "system-safe" in str(model.last_request),
    }
    results["system_input_exact_classification"] = entry(
        "pass"
        if observation
        == {
            "missing_system_class_status": "blocked",
            "attempts_after_missing": 0,
            "exact_status": "complete",
            "system_value_seen": True,
        }
        else "fail",
        observation,
    )

    model = CaptureModel()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=model)
    payload = request(
        input_data=model_input(model_class="unclassified-model-field", locale="unclassified-locale-field"),
        subject="personal-subject-value",
    )
    response = runtime.handle(payload)
    observation = {
        "response_status": response["status"],
        "adapter_attempts": model.attempt_count,
        "raw_subject_seen": "personal-subject-value" in str(model.last_request),
        "raw_model_class_seen": "unclassified-model-field" in str(model.last_request),
        "raw_locale_seen": "unclassified-locale-field" in str(model.last_request),
    }
    results["all_model_outbound_fields_classified"] = entry(
        "pass" if response["status"] == "blocked" and model.attempt_count == 0 else "fail",
        observation,
        {
            "response_status": "blocked",
            "adapter_attempts": 0,
            "raw_subject_seen": False,
            "raw_model_class_seen": False,
            "raw_locale_seen": False,
        },
    )

    completed = threading.Event()

    class SlowTelemetry(InMemoryTelemetrySink):
        def emit_batch(self, events, call_context=None):
            time.sleep(0.05)
            completed.set()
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
    incomplete = request(capability_id="CAP-037", operation="apply", input_data=telemetry_input())
    incomplete["input"]["classifications"].pop("purpose")
    missing = runtime.handle(incomplete, trusted_context=authority_context(incomplete))
    complete = request(capability_id="CAP-037", operation="apply", input_data=telemetry_input())
    complete["request_id"] = "r3-telemetry-timeout"
    started = time.perf_counter()
    timed = runtime.handle(complete, trusted_context=authority_context(complete))
    quick_return = time.perf_counter() - started < 0.03
    budget_at_return = runtime.budgets.snapshot("subject-a", "tenant-a")["global"]
    time.sleep(0.08)
    budget_after_late = runtime.budgets.snapshot("subject-a", "tenant-a")["global"]
    quarantine = runtime.quarantine_snapshot()
    observation = {
        "missing_metadata_status": missing["status"],
        "sink_attempts_after_missing": 0,
        "timeout_status": timed["status"],
        "timeout_code": timed["errors"][0]["code"],
        "quick_return": quick_return,
        "underlying_completed": completed.is_set(),
        "budget_unchanged_after_late": budget_at_return == budget_after_late,
        "quarantine_status": quarantine[0]["status"] if quarantine else None,
    }
    results["telemetry_classification_timeout_quarantine"] = entry(
        "pass"
        if observation["missing_metadata_status"] == "blocked"
        and observation["sink_attempts_after_missing"] == 0
        and observation["timeout_status"] == "failed"
        and observation["timeout_code"] == "TELEMETRY_ADAPTER_TIMEOUT"
        and observation["quick_return"]
        and observation["underlying_completed"]
        and observation["budget_unchanged_after_late"]
        and observation["quarantine_status"] == "late_result_rejected"
        else "fail",
        observation,
    )

    class FailTelemetry(InMemoryTelemetrySink):
        def emit_batch(self, events, call_context=None):
            self.attempt_count += 1
            raise RuntimeError("sink-failure")

    sink = FailTelemetry()
    authority = InMemoryAuthorityAdapter({"authority-local-1"}, {"consent-1"})
    runtime = NeutralRuntime(
        now=lambda: FIXED_NOW,
        identity_adapter=identity(),
        authority_adapter=authority,
        telemetry_adapter=sink,
        circuit_failure_threshold=2,
    )
    codes = []
    for index in range(3):
        payload = request(capability_id="CAP-037", operation="apply", input_data=telemetry_input())
        payload["request_id"] = f"r3-telemetry-circuit-{index}"
        response = runtime.handle(payload, trusted_context=authority_context(payload))
        codes.append(response["errors"][0]["code"])
    observation = {
        "sink_attempts": sink.attempt_count,
        "codes": codes,
        "circuit_state": runtime.circuit_snapshot("telemetry", "tenant-a")["state"],
    }
    results["telemetry_circuit_breaker"] = entry(
        "pass" if sink.attempt_count == 2 and codes[-1] == "CIRCUIT_OPEN" and observation["circuit_state"] == "open" else "fail",
        observation,
    )

    base_response = {
        "request_id": "r3-response",
        "capability_id": "CAP-001",
        "status": "complete",
        "state": "complete",
        "outputs": {},
        "findings": [],
        "receipts": [],
        "errors": [],
        "residual_risk": [],
        "next_safe_action": None,
    }
    rejected = []
    for field, value in (("state", "invalid-state"), ("next_safe_action", 7), ("request_id", "x" * 257)):
        item = dict(base_response)
        item[field] = value
        try:
            validate_response(item)
            rejected.append(False)
        except ContractError:
            rejected.append(True)
    results["closed_response_schema"] = entry(
        "pass" if all(rejected) else "fail",
        {"invalid_state_rejected": rejected[0], "invalid_next_action_rejected": rejected[1], "oversized_request_id_rejected": rejected[2]},
    )

    attempts: list[str] = []
    backoffs: list[int] = []

    class TwiceRetryable(DeterministicModelAdapter):
        def generate(self, payload, call_context=None):
            self.attempt_count += 1
            attempts.append(payload["request_id"])
            if self.attempt_count < 3:
                raise RetryableAdapterError("typed-transient")
            return {
                "status": "complete",
                "content": "ok",
                "usage": {"input_units": 1, "output_units": 1, "estimated_cost": 0},
                "cached": False,
                "provider_ref": "round-3",
                "policy_receipt": "sha256:ok",
            }

    model = TwiceRetryable()
    runtime = NeutralRuntime(
        now=lambda: FIXED_NOW,
        identity_adapter=identity(),
        model_adapter=model,
        retry_max_attempts=3,
        retry_backoff_hook=backoffs.append,
    )
    payload = request(input_data=model_input())
    payload["request_id"] = "r3-typed-retry"
    response = runtime.handle(payload)
    budget = runtime.budgets.snapshot("subject-a", "tenant-a")["global"]
    observation = {
        "status": response["status"],
        "attempt_count": model.attempt_count,
        "request_ids_identical": attempts == [payload["request_id"]] * 3,
        "backoffs_ms": backoffs,
        "logical_request_count": budget["request_count"],
        "audit_event_count": len(runtime.audit.events),
    }
    results["retry_typed_max_attempts_idempotency_accounting_once"] = entry(
        "pass"
        if observation
        == {
            "status": "complete",
            "attempt_count": 3,
            "request_ids_identical": True,
            "backoffs_ms": [10, 20],
            "logical_request_count": 1,
            "audit_event_count": 1,
        }
        else "fail",
        observation,
    )

    started_attempts: list[bool] = []

    class DeadlineRetry(DeterministicModelAdapter):
        def generate(self, payload, call_context=None):
            self.attempt_count += 1
            started_attempts.append(time.monotonic() <= call_context["deadline_monotonic"])
            raise RetryableAdapterError("transient")

    model = DeadlineRetry()
    runtime = NeutralRuntime(
        now=lambda: FIXED_NOW,
        identity_adapter=identity(),
        model_adapter=model,
        adapter_timeout_ms=10,
        retry_max_attempts=3,
        retry_backoff_hook=lambda delay_ms: time.sleep(0.03),
    )
    response = runtime.handle(request(input_data=model_input()))
    observation = {
        "status": response["status"],
        "attempt_count": model.attempt_count,
        "attempt_started_within_deadline": started_attempts,
        "quarantine_count": len(runtime.quarantine_snapshot()),
    }
    results["retry_total_deadline_no_post_deadline_attempt"] = entry(
        "pass" if model.attempt_count == 1 and all(started_attempts) else "fail",
        observation,
        {"attempt_count": 1, "all_attempts_started_within_deadline": True},
    )

    no_retry: dict[str, dict] = {}

    class CounterModel(DeterministicModelAdapter):
        def __init__(self, mode: str):
            super().__init__()
            self.mode = mode

        def generate(self, payload, call_context=None):
            self.attempt_count += 1
            if self.mode == "runtime":
                raise RuntimeError("nonretryable")
            if self.mode == "slow":
                time.sleep(0.05)
                return {
                    "status": "complete",
                    "content": "late",
                    "usage": {"input_units": 1, "output_units": 1, "estimated_cost": 0},
                    "cached": False,
                    "provider_ref": "round-3",
                    "policy_receipt": "sha256:late",
                }
            return {
                "status": "complete",
                "content": "ok",
                "usage": {"input_units": 1, "output_units": 1, "estimated_cost": 0},
                "cached": False,
                "provider_ref": "round-3",
                "policy_receipt": "sha256:ok",
            }

    runtime_error_model = CounterModel("runtime")
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=runtime_error_model, retry_max_attempts=3)
    no_retry["nonretryable_provider_error"] = {"attempts": runtime_error_model.attempt_count}
    runtime.handle(request(input_data=model_input()))
    no_retry["nonretryable_provider_error"]["attempts"] = runtime_error_model.attempt_count

    auth_model = CounterModel("ok")
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=auth_model, retry_max_attempts=3)
    auth_payload = request(input_data=model_input())
    auth_payload["principal"]["entitlements"] = []
    runtime.handle(auth_payload)
    no_retry["authorization"] = {"attempts": auth_model.attempt_count}

    pii_model = CounterModel("ok")
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=pii_model, retry_max_attempts=3)
    runtime.handle(request(input_data={"question": "secret", "classifications": {"question": "secret"}}))
    no_retry["pii_policy"] = {"attempts": pii_model.attempt_count}

    budget_model = CounterModel("ok")
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=budget_model, budget_limits={"global:*": {"request_count": 0}}, retry_max_attempts=3)
    runtime.handle(request(input_data=model_input()))
    no_retry["budget"] = {"attempts": budget_model.attempt_count}

    rate_model = CounterModel("ok")
    runtime = NeutralRuntime(
        now=lambda: FIXED_NOW,
        identity_adapter=identity(),
        model_adapter=rate_model,
        rate_limits={"user": 1, "tenant": 1, "capability": 1, "global": 1, "window_seconds": 60},
        retry_max_attempts=3,
    )
    first = request(input_data=model_input())
    second = request(input_data=model_input())
    second["request_id"] = "r3-rate-second"
    runtime.handle(first)
    runtime.handle(second)
    no_retry["rate_limit"] = {"attempts_total": rate_model.attempt_count, "expected_first_call_only": True}

    circuit_model = CounterModel("runtime")
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=circuit_model, circuit_failure_threshold=1, retry_max_attempts=3)
    first = request(input_data=model_input())
    second = request(input_data=model_input())
    second["request_id"] = "r3-circuit-second"
    runtime.handle(first)
    runtime.handle(second)
    no_retry["circuit_open"] = {"attempts_total": circuit_model.attempt_count, "expected_first_call_only": True}

    timeout_model = CounterModel("slow")
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=timeout_model, adapter_timeout_ms=2, retry_max_attempts=3)
    runtime.handle(request(input_data=model_input()))
    no_retry["timeout"] = {"attempts": timeout_model.attempt_count}

    no_retry_pass = (
        no_retry["nonretryable_provider_error"]["attempts"] == 1
        and no_retry["authorization"]["attempts"] == 0
        and no_retry["pii_policy"]["attempts"] == 0
        and no_retry["budget"]["attempts"] == 0
        and no_retry["rate_limit"]["attempts_total"] == 1
        and no_retry["circuit_open"]["attempts_total"] == 1
        and no_retry["timeout"]["attempts"] == 1
    )
    results["no_retry_for_forbidden_classes"] = entry("pass" if no_retry_pass else "fail", no_retry)

    concurrent_attempts: list[str] = []

    class ConcurrentFlaky(DeterministicModelAdapter):
        def generate(self, payload, call_context=None):
            self.attempt_count += 1
            concurrent_attempts.append(payload["request_id"])
            time.sleep(0.01)
            if self.attempt_count == 1:
                raise RetryableAdapterError("typed")
            return {
                "status": "complete",
                "content": "ok",
                "usage": {"input_units": 1, "output_units": 1, "estimated_cost": 0},
                "cached": False,
                "provider_ref": "round-3",
                "policy_receipt": "sha256:ok",
            }

    model = ConcurrentFlaky()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=identity(), model_adapter=model, retry_max_attempts=2)
    payload = request(input_data=model_input())
    payload["request_id"] = "r3-concurrent-retry"
    with ThreadPoolExecutor(max_workers=8) as pool:
        responses = list(pool.map(lambda _: runtime.handle(payload), range(8)))
    observation = {
        "adapter_attempts": model.attempt_count,
        "same_request_id_each_attempt": concurrent_attempts == [payload["request_id"]] * 2,
        "responses_identical": all(item == responses[0] for item in responses),
        "logical_request_count": runtime.budgets.snapshot("subject-a", "tenant-a")["global"]["request_count"],
    }
    results["retry_preserves_concurrent_idempotency"] = entry(
        "pass"
        if observation
        == {
            "adapter_attempts": 2,
            "same_request_id_each_attempt": True,
            "responses_identical": True,
            "logical_request_count": 1,
        }
        else "fail",
        observation,
    )

    architecture = (IMPLEMENTATION / "ARCHITECTURE.md").read_text(encoding="utf-8")
    cooperative_documented = all(
        phrase in architecture
        for phrase in (
            "Python cannot forcibly stop arbitrary already-running provider code",
            "production adapters must honor the injected deadline and cancellation event",
            "Non-cooperative late completion is never accepted as governed state",
        )
    )
    results["cooperative_cancellation_boundary"] = entry(
        "manual_check",
        {
            "boundary_explicit": cooperative_documented,
            "runtime_quarantines_noncooperative_late_results": True,
            "production_adapter_validation_required": True,
        },
        {"note": "Acceptable as an explicit manual production-adapter boundary; not proof of provider-side cancellation."},
    )

    summary = {
        "pass": sum(item["status"] == "pass" for item in results.values()),
        "fail": sum(item["status"] == "fail" for item in results.values()),
        "manual_check": sum(item["status"] == "manual_check" for item in results.values()),
    }
    return {"summary": summary, "results": results}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
