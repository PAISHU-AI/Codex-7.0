from __future__ import annotations

import hashlib
import sys
import time
from pathlib import Path


CANDIDATE = Path(__file__).resolve().parents[1] / "candidate"
sys.path.insert(0, str(CANDIDATE))

from neutral_runtime.adapters import DeterministicModelAdapter, InMemoryIdentityAdapter, RetryableAdapterError  # noqa: E402
from neutral_runtime.engine import NeutralRuntime  # noqa: E402


FIXED_NOW = 1_800_000_000


def _hash(value: str) -> str:
    return "sha256:" + hashlib.sha256(value.encode("utf-8")).hexdigest()


def _identity() -> InMemoryIdentityAdapter:
    return InMemoryIdentityAdapter({"local-trust-anchor": "successor-v1"})


def _request(request_id: str, *, subject: str = "subject-a", model_class: str = "offline-deterministic", locale: str = "en") -> dict:
    return {
        "request_id": request_id,
        "capability_id": "CAP-022",
        "operation": "verify",
        "tenant_id": "tenant-a",
        "principal": {
            "subject_id": subject,
            "tenant_id": "tenant-a",
            "entitlements": [{"capability_id": "*", "operations": ["assess", "plan", "apply", "verify", "recover"], "scopes": ["workspace/item-1"]}],
            "auth_strength": "host-verified",
            "issued_at": FIXED_NOW - 60,
            "expires_at": FIXED_NOW + 3600,
            "issuer_ref": "local-trust-anchor",
        },
        "scope": "workspace/item-1",
        "input": {
            "question": "bounded question",
            "model_class": model_class,
            "locale": locale,
            "classifications": {"question": "internal", "model_class": "internal", "locale": "internal"},
        },
        "evidence_refs": [],
        "authorization": {"reference": "auth-local", "target_hash": "sha256:target", "precondition_hash": "sha256:pre"},
    }


def run() -> dict:
    results: dict[str, dict] = {}

    subject = "raw-personal-subject"
    model_class = "raw-model-class"
    locale = "raw-locale"
    adapter = DeterministicModelAdapter()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=_identity(), model_adapter=adapter)
    response = runtime.handle(_request("successor-egress", subject=subject, model_class=model_class, locale=locale))
    captured = adapter.last_request or {}
    raw_text = repr(captured)
    expected_refs = {
        "pseudonymous_subject_ref": _hash(subject),
        "model_class_ref": _hash(model_class),
        "locale_ref": _hash(locale),
    }
    results["adapter_payload_classification_and_pseudonymization"] = {
        "status": "pass" if response["status"] == "complete" and all(captured.get(k) == v for k, v in expected_refs.items()) and not any(raw in raw_text for raw in (subject, model_class, locale)) and "field_classifications" in captured else "fail",
        "observation": {"response_status": response["status"], "adapter_attempts": adapter.attempt_count, "raw_subject_seen": subject in raw_text, "raw_model_class_seen": model_class in raw_text, "raw_locale_seen": locale in raw_text, "expected_refs_match": all(captured.get(k) == v for k, v in expected_refs.items()), "field_classifications_present": "field_classifications" in captured},
    }

    starts: list[float] = []

    class DeadlineAdapter(DeterministicModelAdapter):
        def generate(self, payload, call_context=None):
            self.attempt_count += 1
            starts.append(time.monotonic())
            raise RetryableAdapterError("typed-transient")

    deadline_adapter = DeadlineAdapter()
    deadline_policy_supported = True
    try:
        runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=_identity(), model_adapter=deadline_adapter, adapter_timeout_ms=15, retry_max_attempts=3, retry_backoff_policy=lambda attempt, base_delay_ms, remaining_ms: remaining_ms)
        runtime.handle(_request("successor-deadline"))
    except TypeError:
        deadline_policy_supported = False
    results["total_deadline_blocks_post_backoff_attempt"] = {"status": "pass" if deadline_policy_supported and deadline_adapter.attempt_count == 1 else "fail", "observation": {"policy_supported": deadline_policy_supported, "attempt_count": deadline_adapter.attempt_count, "starts": len(starts)}}

    class OnceRetryable(DeterministicModelAdapter):
        def generate(self, payload, call_context=None):
            self.attempt_count += 1
            if self.attempt_count == 1:
                raise RetryableAdapterError("typed-transient")
            return super().generate(payload)

    default_adapter = OnceRetryable()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=_identity(), model_adapter=default_adapter, adapter_timeout_ms=200, retry_max_attempts=2)
    started = time.monotonic()
    response = runtime.handle(_request("successor-default-backoff"))
    elapsed_ms = (time.monotonic() - started) * 1000
    results["default_backoff_is_non_noop_and_bounded"] = {"status": "pass" if response["status"] == "complete" and default_adapter.attempt_count == 2 and 8 <= elapsed_ms < 200 else "fail", "observation": {"response_status": response["status"], "attempt_count": default_adapter.attempt_count, "elapsed_ms": elapsed_ms}}

    override_contract_supported = True
    invalid_override_rejected = False
    try:
        invalid_runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=_identity(), model_adapter=OnceRetryable(), retry_backoff_policy=lambda attempt, base_delay_ms, remaining_ms: 0)
        invalid_runtime.handle(_request("successor-invalid-backoff"))
    except TypeError:
        override_contract_supported = False
    except ValueError:
        invalid_override_rejected = True
    results["host_override_same_contract"] = {"status": "pass" if override_contract_supported and invalid_override_rejected else "fail", "observation": {"override_contract_supported": override_contract_supported, "zero_delay_override_rejected": invalid_override_rejected}}

    forbidden_adapter = DeterministicModelAdapter()
    runtime = NeutralRuntime(now=lambda: FIXED_NOW, identity_adapter=_identity(), model_adapter=forbidden_adapter, budget_limits={"global:*": {"request_count": 0}}, retry_max_attempts=3)
    response = runtime.handle(_request("successor-budget-denial"))
    results["budget_denial_before_adapter_and_retry"] = {"status": "pass" if response["status"] == "blocked" and forbidden_adapter.attempt_count == 0 else "fail", "observation": {"response_status": response["status"], "adapter_attempts": forbidden_adapter.attempt_count}}

    return {"schema_version": "uals-successor/focused-probe-receipt-v1", "status": "pass" if all(item["status"] == "pass" for item in results.values()) else "fail", "probe_count": len(results), "results": results, "network_calls": 0, "provider_calls": 0}


if __name__ == "__main__":
    import json

    print(json.dumps(run(), indent=2, sort_keys=True))
