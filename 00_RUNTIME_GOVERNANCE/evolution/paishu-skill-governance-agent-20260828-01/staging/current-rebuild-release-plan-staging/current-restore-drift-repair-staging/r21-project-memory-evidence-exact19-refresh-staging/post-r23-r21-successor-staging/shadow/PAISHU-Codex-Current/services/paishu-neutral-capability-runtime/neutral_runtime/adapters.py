from __future__ import annotations

from copy import deepcopy
from typing import Any

from .contracts import stable_hash


class AdapterDisabled(RuntimeError):
    pass


class RetryableAdapterError(RuntimeError):
    pass


class DisabledAdapter:
    enabled = False

    def __init__(self, adapter_id: str):
        self.adapter_id = adapter_id
        self.attempt_count = 0

    def __getattr__(self, name: str):
        def disabled(*args, **kwargs):
            raise AdapterDisabled(f"{self.adapter_id} is disabled")
        return disabled


class InMemoryIdentityAdapter:
    enabled = True
    adapter_id = "identity-adapter"

    def __init__(self, trusted_issuers: dict[str, str]):
        self._trusted_issuers = dict(trusted_issuers)
        self.attempt_count = 0

    def verify_principal(self, envelope: dict) -> dict:
        self.attempt_count += 1
        if envelope.get("issuer_ref") not in self._trusted_issuers:
            raise ValueError("unknown issuer")
        return deepcopy(envelope)

    def refresh_principal_metadata(self, envelope: dict) -> dict:
        return self.verify_principal(envelope)


class InMemoryAuthorityAdapter:
    enabled = True
    adapter_id = "authority-adapter"

    def __init__(self, authority_refs: set[str], consent_refs: set[str]):
        self.authority_refs = set(authority_refs)
        self.consent_refs = set(consent_refs)
        self.attempt_count = 0

    def verify_authority(self, context: dict, request: dict, now: int) -> dict:
        self.attempt_count += 1
        required = {"authority_ref","request_id","tenant_id","operation","scope","target_hash","precondition_hash","platform_permission","expires_at"}
        allowed = required | {"consent_ref"}
        if not isinstance(context, dict) or set(context) - allowed or not required <= set(context):
            raise ValueError("authority context shape invalid")
        if context["authority_ref"] not in self.authority_refs or context["expires_at"] <= now:
            raise ValueError("authority context is not trusted")
        bindings = ("request_id","tenant_id","operation","scope")
        if any(context[key] != request[key] for key in bindings):
            raise ValueError("authority binding drift")
        if context["target_hash"] != request["authorization"].get("target_hash") or context["precondition_hash"] != request["authorization"].get("precondition_hash"):
            raise ValueError("authority target drift")
        if context["platform_permission"] != "granted":
            raise ValueError("platform permission not granted")
        return deepcopy(context)

    def verify_consent(self, context: dict, principal: dict, purpose: str) -> bool:
        return context.get("consent_ref") in self.consent_refs and context.get("tenant_id") == principal.get("tenant_id") and bool(purpose)


class DeterministicModelAdapter:
    enabled = True
    adapter_id = "model-adapter"

    def __init__(self):
        self.attempt_count = 0
        self.last_request: dict | None = None

    def generate(self, request: dict) -> dict:
        if self.last_request is None:
            self.attempt_count = max(1, self.attempt_count)
        else:
            self.attempt_count += 1
        self.last_request = deepcopy(request)
        prompt = str(request.get("user_input", ""))
        content = f"offline-response:{stable_hash(prompt)[7:23]}"
        return {
            "status": "complete",
            "content": content,
            "usage": {"input_units": len(prompt), "output_units": len(content), "estimated_cost": 0},
            "cached": False,
            "provider_ref": "offline-deterministic",
            "policy_receipt": stable_hash(request),
        }


class InMemoryObjectStore:
    enabled = True
    adapter_id = "object-store-adapter"

    def __init__(self):
        self.attempt_count = 0
        self._items: dict[tuple[str, str], tuple[int, Any]] = {}

    def get(self, tenant_id: str, key: str) -> dict | None:
        self.attempt_count += 1
        item = self._items.get((tenant_id, key))
        return None if item is None else {"version": item[0], "value": deepcopy(item[1])}

    def put_if_absent(self, tenant_id: str, key: str, value: Any) -> dict:
        self.attempt_count += 1
        marker = (tenant_id, key)
        if marker in self._items:
            return {"status": "conflict", "version": self._items[marker][0]}
        self._items[marker] = (1, deepcopy(value))
        return {"status": "complete", "version": 1}

    def compare_exchange(self, tenant_id: str, key: str, expected_version: int, value: Any) -> dict:
        self.attempt_count += 1
        marker = (tenant_id, key)
        current = self._items.get(marker)
        if current is None or current[0] != expected_version:
            return {"status": "conflict", "version": None if current is None else current[0]}
        version = expected_version + 1
        self._items[marker] = (version, deepcopy(value))
        return {"status": "complete", "version": version}

    def list_page(self, tenant_id: str, cursor: int = 0, limit: int = 50) -> dict:
        self.attempt_count += 1
        if limit < 1 or limit > 100:
            raise ValueError("limit is outside bounded range")
        keys = sorted(key for (tenant, key) in self._items if tenant == tenant_id)
        page = keys[cursor:cursor + limit]
        next_cursor = cursor + len(page)
        return {"keys": page, "next_cursor": next_cursor if next_cursor < len(keys) else None}

    def delete_if_authorized(self, tenant_id: str, key: str, expected_version: int, authorized: bool) -> dict:
        self.attempt_count += 1
        marker = (tenant_id, key)
        current = self._items.get(marker)
        if not authorized:
            return {"status": "blocked"}
        if current is None or current[0] != expected_version:
            return {"status": "conflict"}
        del self._items[marker]
        return {"status": "complete"}


class InMemoryTelemetrySink:
    enabled = True
    adapter_id = "telemetry-sink-adapter"

    def __init__(self):
        self.attempt_count = 0
        self.events: list[dict] = []

    def emit_batch(self, events: list[dict]) -> dict:
        self.attempt_count += 1
        self.events.extend(deepcopy(events))
        return {"status": "complete", "accepted": len(events)}

    def query_bounded(self, tenant_id: str, limit: int) -> list[dict]:
        self.attempt_count += 1
        if limit < 1 or limit > 100:
            raise ValueError("limit is outside bounded range")
        return deepcopy([event for event in self.events if event.get("tenant_id") == tenant_id][:limit])

    def delete_subject_if_authorized(self, subject_ref: str, authorized: bool) -> dict:
        self.attempt_count += 1
        if not authorized:
            return {"status": "blocked"}
        before = len(self.events)
        self.events = [event for event in self.events if event.get("pseudonymous_subject_ref") != subject_ref]
        return {"status": "complete", "deleted": before - len(self.events)}


class DeterministicRelayAdapter:
    enabled = True
    adapter_id = "message-relay-adapter"

    def __init__(self):
        self.attempt_count = 0
        self._submissions: dict[str, dict] = {}

    def submit(self, transaction: dict) -> dict:
        self.attempt_count += 1
        key = transaction["request_id"]
        if key not in self._submissions:
            self._submissions[key] = {"status": "accepted", "receipt": stable_hash(transaction)}
        return deepcopy(self._submissions[key])

    def verify_status(self, request_id: str) -> dict:
        self.attempt_count += 1
        return deepcopy(self._submissions.get(request_id, {"status": "unknown"}))


class AdapterRegistry:
    def __init__(self, **adapters: Any):
        defaults = {
            "identity": DisabledAdapter("identity-adapter"),
            "authority": DisabledAdapter("authority-adapter"),
            "object_store": DisabledAdapter("object-store-adapter"),
            "model": DisabledAdapter("model-adapter"),
            "telemetry": DisabledAdapter("telemetry-sink-adapter"),
            "relay": DisabledAdapter("message-relay-adapter"),
        }
        defaults.update({key: value for key, value in adapters.items() if value is not None})
        self._adapters = defaults

    def get(self, name: str) -> Any:
        return self._adapters[name]

    def enabled(self, name: str) -> bool:
        return bool(getattr(self.get(name), "enabled", False))

    def attempts(self) -> dict[str, int]:
        return {
            name: adapter.attempt_count
            for name, adapter in self._adapters.items()
            if getattr(adapter, "attempt_count", 0)
        }
