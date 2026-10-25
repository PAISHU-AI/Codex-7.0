from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass

from .adapters import DisabledAdapter
from .contracts import stable_hash


class IdentityError(ValueError):
    pass


PRINCIPAL_FIELDS = {
    "subject_id",
    "tenant_id",
    "entitlements",
    "auth_strength",
    "issued_at",
    "expires_at",
    "issuer_ref",
}


class IdentityVerifier:
    def __init__(self, adapter=None):
        self.adapter = adapter

    def verify(self, envelope: dict, request_tenant: str, now: int) -> dict:
        if not isinstance(envelope, dict):
            raise IdentityError("principal must be an object")
        if set(envelope) != PRINCIPAL_FIELDS:
            raise IdentityError("principal shape is invalid")
        for field in ("subject_id", "tenant_id", "auth_strength", "issuer_ref"):
            if not isinstance(envelope[field], str) or not envelope[field]:
                raise IdentityError(f"principal {field} is invalid")
        if not isinstance(envelope["entitlements"], list):
            raise IdentityError("principal entitlements must be an array")
        entitlement_fields = {"capability_id", "operations", "scopes"}
        for item in envelope["entitlements"]:
            if not isinstance(item, dict) or set(item) != entitlement_fields:
                raise IdentityError("principal entitlement shape is invalid")
            if not isinstance(item["capability_id"], str) or not isinstance(item["operations"], list) or not isinstance(item["scopes"], list):
                raise IdentityError("principal entitlement types are invalid")
            if not all(isinstance(value, str) and value for value in item["operations"] + item["scopes"]):
                raise IdentityError("principal entitlement values are invalid")
        if envelope["tenant_id"] != request_tenant:
            raise IdentityError("principal tenant does not match request tenant")
        if not isinstance(envelope["issued_at"], int) or not isinstance(envelope["expires_at"], int):
            raise IdentityError("principal time fields are invalid")
        if envelope["issued_at"] > now or envelope["expires_at"] <= now:
            raise IdentityError("principal is expired or not yet valid")
        if self.adapter is None or isinstance(self.adapter, DisabledAdapter):
            raise IdentityError("trusted identity adapter is disabled")
        try:
            return self.adapter.verify_principal(envelope)
        except ValueError as exc:
            raise IdentityError("issuer is not trusted") from exc


class AuthorizationEngine:
    def decide(self, principal: dict, request: dict, trusted_authority: dict | None = None) -> str:
        if principal["tenant_id"] != request["tenant_id"]:
            return "deny"
        allowed = False
        for entitlement in principal.get("entitlements", []):
            cap_ok = entitlement.get("capability_id") in {"*", request["capability_id"]}
            op_ok = request["operation"] in entitlement.get("operations", [])
            scope_ok = request["scope"] in entitlement.get("scopes", [])
            if cap_ok and op_ok and scope_ok:
                allowed = True
                break
        if not allowed:
            return "deny"
        if request["operation"] in {"apply", "recover"}:
            if trusted_authority is None:
                return "waiting_approval"
        return "allow"


@dataclass(frozen=True)
class EgressDecision:
    action: str
    payload: dict
    receipt: dict


class EgressGate:
    VALID_CLASSES = {"public", "internal", "personal", "sensitive", "secret"}

    def process(self, payload: dict, classifications: dict, sensitive_allowlist: set[str] | None = None) -> EgressDecision:
        allowlist = sensitive_allowlist or set()
        sanitized = {}
        actions = []
        removed_hashes = []
        for key, value in payload.items():
            if key not in classifications:
                return EgressDecision("block", {}, self._receipt(["block"], []))
            classification = classifications.get(key)
            if classification not in self.VALID_CLASSES:
                return EgressDecision("block", {}, self._receipt(["block"], []))
            if classification == "secret":
                removed_hashes.append(stable_hash({key: value}))
                return EgressDecision("block", {}, self._receipt(["block"], removed_hashes))
            if classification == "sensitive" and key not in allowlist:
                removed_hashes.append(stable_hash({key: value}))
                return EgressDecision("block", {}, self._receipt(["block"], removed_hashes))
            if classification == "personal":
                sanitized[key] = "[redacted:" + stable_hash(value)[7:19] + "]"
                actions.append("redact")
                removed_hashes.append(stable_hash({key: value}))
            else:
                sanitized[key] = deepcopy(value)
                actions.append("allow")
        action = "redact" if "redact" in actions else "allow"
        return EgressDecision(action, sanitized, self._receipt(actions, removed_hashes))

    @staticmethod
    def _receipt(actions: list[str], removed_hashes: list[str]) -> dict:
        return {
            "policy_action": "block" if "block" in actions else ("redact" if "redact" in actions else "allow"),
            "removed_field_hashes": removed_hashes,
            "raw_values_retained": False,
        }
