"""Fail-closed Host capability boundary. No RPC, filesystem or account access."""
from dataclasses import dataclass
from hashlib import sha256
import json

class CapabilityError(ValueError):
    pass

READ_TOOLS = frozenset({
    "mcp__computer_history__computer_history_status",
    "mcp__codex_apps__google_drive_get_profile",
    "mcp__codex_apps__google_contacts_get_profile",
    "mcp__codex_apps__hugging_face_hf_whoami",
    "mcp__codex_apps__figma_whoami",
})
PURPOSES = frozenset({"capture_status", "own_account_identity", "raw_memory_reconciliation"})

def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()

@dataclass(frozen=True)
class PreparedRead:
    tool_name: str
    arguments: dict
    descriptor_sha256: str
    purpose: str
    mutation_authority: bool = False
    host_memory_reconciled: bool = False

def assess_capability(descriptor, purpose):
    if purpose not in PURPOSES:
        raise CapabilityError("purpose_not_allowed")
    if purpose == "raw_memory_reconciliation":
        return {"status": "unavailable", "reason": "no_supported_raw_memory_transport_registered", "host_memory_reconciled": False}
    if not isinstance(descriptor, dict) or set(descriptor) != {"name", "description"}:
        raise CapabilityError("descriptor_shape")
    name = descriptor["name"]
    if name not in READ_TOOLS or not isinstance(descriptor["description"], str):
        raise CapabilityError("tool_not_allowlisted")
    if "exec tool declaration:" not in descriptor["description"]:
        raise CapabilityError("supported_schema_missing")
    if purpose == "capture_status" and name != "mcp__computer_history__computer_history_status":
        raise CapabilityError("purpose_tool_mismatch")
    if purpose == "own_account_identity" and name == "mcp__computer_history__computer_history_status":
        raise CapabilityError("purpose_tool_mismatch")
    return {"status": "prepare_only", "descriptor_sha256": digest(descriptor), "mutation_authority": False, "host_memory_reconciled": False}

def prepare_request(descriptor, purpose, arguments, approval, independently_bound_authorization_sha256):
    capability = assess_capability(descriptor, purpose)
    if capability["status"] == "unavailable":
        raise CapabilityError("no_supported_raw_memory_transport_registered")
    if type(arguments) is not dict or arguments != {}:
        raise CapabilityError("arguments_must_be_empty_own_account")
    if not isinstance(approval, dict) or set(approval) != {"tool_name", "arguments", "descriptor_sha256", "purpose", "decision", "mutation_authority"}:
        raise CapabilityError("approval_shape")
    if digest(approval) != independently_bound_authorization_sha256:
        raise CapabilityError("independent_authorization_hash_mismatch")
    expected = {"tool_name": descriptor["name"], "arguments": {}, "descriptor_sha256": capability["descriptor_sha256"], "purpose": purpose, "decision": "approved", "mutation_authority": False}
    if approval != expected:
        raise CapabilityError("approval_target_scope_mismatch")
    return PreparedRead(descriptor["name"], {}, capability["descriptor_sha256"], purpose)

def sanitize_capture_status(value):
    """Whitelist only explicit enum/booleans and capture/event counts; drop paths."""
    if not isinstance(value, dict):
        return {"status": "unknown", "response_type": type(value).__name__, "paths_retained": False}
    result = {"status": "unknown", "response_type": "object", "paths_retained": False}
    for key in ("status", "state"):
        if value.get(key) in {"running", "paused", "stopped"}:
            result["status"] = value[key]
            break
    for key in ("running", "paused", "capturing"):
        if type(value.get(key)) is bool:
            result[key] = value[key]
    for key in ("captureCount", "eventCount", "segmentCount"):
        count = value.get(key)
        if type(count) is int and 0 <= count <= 2**63 - 1:
            result[key] = count
    return result

def sanitize_identity_shape(value):
    """No identity values, raw lists, account IDs, email or grants are returned."""
    if not isinstance(value, dict):
        return {"response_type": type(value).__name__, "identity_present": None, "raw_retained": False, "oauth_scopes_verified": False}
    return {"response_type": "object", "identity_present": any(k in value for k in ("email", "handle", "login", "username", "user", "id")), "raw_retained": False, "oauth_scopes_verified": False}
