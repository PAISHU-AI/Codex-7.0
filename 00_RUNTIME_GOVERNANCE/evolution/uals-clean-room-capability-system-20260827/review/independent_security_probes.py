from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


IMPLEMENTATION = Path(__file__).resolve().parents[1] / "implementation"
sys.path.insert(0, str(IMPLEMENTATION))

from neutral_runtime.adapters import InMemoryIdentityAdapter, InMemoryTelemetrySink  # noqa: E402
from neutral_runtime.engine import NeutralRuntime  # noqa: E402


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
        "request_id": f"probe-{capability_id.lower()}-{operation}",
        "capability_id": capability_id,
        "operation": operation,
        "tenant_id": "tenant-a",
        "principal": principal(),
        "scope": "workspace/item-1",
        "input": input_data or {},
        "evidence_refs": [],
        "authorization": {
            "reference": "client-asserted",
            "target_hash": "sha256:any",
            "precondition_hash": "sha256:any",
            "platform_permission": "granted",
        },
    }


class CaptureModel:
    enabled = True

    def __init__(self) -> None:
        self.attempt_count = 0
        self.last_request = None

    def generate(self, payload: dict) -> dict:
        self.attempt_count += 1
        self.last_request = payload
        return {
            "status": "complete",
            "content": "ok",
            "usage": {"input_units": 1, "output_units": 1, "estimated_cost": 0},
            "cached": False,
            "provider_ref": "probe",
            "policy_receipt": "sha256:probe",
        }


def runtime(**kwargs) -> NeutralRuntime:
    return NeutralRuntime(
        now=lambda: FIXED_NOW,
        identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "probe"}),
        **kwargs,
    )


def run() -> dict:
    results: dict[str, dict] = {}

    model = CaptureModel()
    instance = runtime(model_adapter=model)
    payload = request(input_data={"question": "classification-probe-value", "locale": "en"})
    response = instance.handle(payload)
    results["missing_classification_egresses_raw"] = {
        "status": response["status"],
        "raw_seen_by_adapter": "classification-probe-value" in str(model.last_request),
        "attempts": model.attempt_count,
    }

    sink = InMemoryTelemetrySink()
    instance = NeutralRuntime(now=lambda: FIXED_NOW, telemetry_adapter=sink)
    telemetry_response = instance.emit_telemetry(
        "unverified-tenant",
        "unverified-subject",
        {"event_type": "probe", "purpose": "quality", "attributes": {}},
        consent=True,
    )
    results["telemetry_bypasses_identity_authz"] = {
        "status": telemetry_response["status"],
        "stored_events": len(sink.events),
    }

    class SlowModel(CaptureModel):
        def __init__(self) -> None:
            super().__init__()
            self.completed = False

        def generate(self, payload: dict) -> dict:
            self.attempt_count += 1
            time.sleep(0.05)
            self.completed = True
            return {
                "status": "complete",
                "content": "late",
                "usage": {"input_units": 1, "output_units": 1, "estimated_cost": 1},
                "cached": False,
                "provider_ref": "probe",
                "policy_receipt": "sha256:probe",
            }

    slow = SlowModel()
    instance = runtime(model_adapter=slow, adapter_timeout_ms=2)
    response = instance.handle(request(input_data={"question": "q"}))
    immediate = slow.completed
    time.sleep(0.08)
    results["timeout_does_not_cancel_underlying_call"] = {
        "status": response["status"],
        "error": response["errors"][0]["code"],
        "completed_immediately": immediate,
        "completed_after_return": slow.completed,
        "attempts": slow.attempt_count,
    }

    class ValueFailModel:
        enabled = True

        def __init__(self) -> None:
            self.attempt_count = 0

        def generate(self, payload: dict) -> dict:
            self.attempt_count += 1
            raise ValueError("probe")

    failing = ValueFailModel()
    instance = runtime(model_adapter=failing)
    statuses = []
    for index in range(8):
        payload = request(input_data={"question": "q"})
        payload["request_id"] = f"circuit-{index}"
        statuses.append(instance.handle(payload)["status"])
    results["no_circuit_breaker"] = {
        "attempts": failing.attempt_count,
        "requests": 8,
        "statuses": statuses,
    }

    class CrashModel:
        enabled = True
        attempt_count = 0

        def generate(self, payload: dict) -> dict:
            self.attempt_count += 1
            raise RuntimeError("unexpected-provider-failure")

    crashing = CrashModel()
    instance = runtime(model_adapter=crashing)
    try:
        instance.handle(request(input_data={"question": "q"}))
        crash_result = {"raised": False}
    except Exception as exc:
        crash_result = {"raised": True, "exception_type": type(exc).__name__, "message": str(exc)}
    results["generic_provider_failure_escapes"] = crash_result

    class NegativeUsage(CaptureModel):
        def generate(self, payload: dict) -> dict:
            self.attempt_count += 1
            return {
                "status": "complete",
                "content": "ok",
                "usage": {"input_units": -100, "output_units": -100, "estimated_cost": -99},
                "cached": False,
                "provider_ref": "probe",
                "policy_receipt": "sha256:probe",
            }

    negative = NegativeUsage()
    instance = runtime(model_adapter=negative)
    instance.handle(request(input_data={"question": "q"}))
    results["negative_usage_accepted"] = instance.budgets.snapshot("subject-a", "tenant-a")["global"]

    instance = runtime()
    response = instance.handle(request(capability_id="CAP-019", operation="apply"))
    results["client_asserted_platform_permission_trusted"] = {
        "status": response["status"],
        "state": response["state"],
        "errors": response["errors"],
    }

    instance = runtime()
    payload = request(capability_id="CAP-001", operation="assess")
    payload["principal"]["entitlements"] = None
    try:
        instance.handle(payload)
        malformed_result = {"raised": False}
    except Exception as exc:
        malformed_result = {"raised": True, "exception_type": type(exc).__name__, "message": str(exc)}
    results["malformed_principal_escapes"] = malformed_result

    class ConcurrentModel(CaptureModel):
        def generate(self, payload: dict) -> dict:
            self.attempt_count += 1
            time.sleep(0.03)
            return {
                "status": "complete",
                "content": "ok",
                "usage": {"input_units": 1, "output_units": 1, "estimated_cost": 1},
                "cached": False,
                "provider_ref": "probe",
                "policy_receipt": "sha256:probe",
            }

    concurrent = ConcurrentModel()
    instance = runtime(model_adapter=concurrent)
    payload = request(input_data={"question": "q"})
    payload["request_id"] = "same-concurrent-request"
    with ThreadPoolExecutor(max_workers=8) as pool:
        responses = list(pool.map(lambda _: instance.handle(payload), range(8)))
    results["concurrent_idempotency_duplicates_adapter_calls"] = {
        "attempts": concurrent.attempt_count,
        "responses": len(responses),
        "all_complete": all(item["status"] == "complete" for item in responses),
    }

    model = CaptureModel()
    instance = runtime(model_adapter=model)
    statuses = []
    for index in range(30):
        payload = request(input_data={"question": "q"})
        payload["request_id"] = f"rate-{index}"
        statuses.append(instance.handle(payload)["status"])
    results["no_default_rate_limit"] = {
        "attempts": model.attempt_count,
        "complete": statuses.count("complete"),
        "total": len(statuses),
    }

    return results


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
