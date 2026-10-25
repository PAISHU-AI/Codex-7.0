from __future__ import annotations

import hashlib
import json
from typing import Any

from .capabilities import CAPABILITIES


class ContractError(ValueError):
    pass


REQUEST_FIELDS = {
    "request_id",
    "capability_id",
    "operation",
    "tenant_id",
    "principal",
    "scope",
    "input",
    "evidence_refs",
    "authorization",
}
RESPONSE_FIELDS = {
    "request_id",
    "capability_id",
    "status",
    "state",
    "outputs",
    "findings",
    "receipts",
    "errors",
    "residual_risk",
    "next_safe_action",
}
OPERATIONS = {"assess", "plan", "apply", "verify", "recover"}
STATUSES = {"complete", "partial", "waiting_input", "waiting_approval", "manual_check", "blocked", "failed"}
STATES = {"intake","assessed","planned","waiting_approval","authorized","applying","verifying","complete","partial","manual_check","blocked","failed","recovering"}


def stable_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def stable_hash(value: Any) -> str:
    return "sha256:" + hashlib.sha256(stable_json(value).encode("utf-8")).hexdigest()


def _closed_object(payload: Any, required: set[str], name: str) -> dict:
    if not isinstance(payload, dict):
        raise ContractError(f"{name} must be an object")
    missing = required - payload.keys()
    if missing:
        raise ContractError(f"{name} missing required fields: {sorted(missing)}")
    additional = payload.keys() - required
    if additional:
        raise ContractError(f"{name} additional fields are forbidden: {sorted(additional)}")
    return payload


def validate_request(payload: Any) -> dict:
    request = _closed_object(payload, REQUEST_FIELDS, "request")
    try:
        encoded_size = len(stable_json(request).encode("utf-8"))
    except (TypeError, ValueError) as exc:
        raise ContractError("request is not JSON serializable") from exc
    if encoded_size > 262_144:
        raise ContractError("request exceeds maximum byte size")
    for field in ("request_id", "tenant_id", "scope"):
        if not isinstance(request[field], str) or not request[field].strip():
            raise ContractError(f"{field} must be a nonempty string")
    if request["capability_id"] not in CAPABILITIES:
        raise ContractError("capability_id is not registered")
    if request["operation"] not in OPERATIONS:
        raise ContractError("operation is not allowed")
    if not isinstance(request["principal"], dict):
        raise ContractError("principal must be an object")
    if not isinstance(request["input"], dict):
        raise ContractError("input must be an object")
    if not isinstance(request["evidence_refs"], list):
        raise ContractError("evidence_refs must be an array")
    if not isinstance(request["authorization"], dict):
        raise ContractError("authorization must be an object")
    auth_fields = {"reference", "target_hash", "precondition_hash"}
    if set(request["authorization"]) != auth_fields:
        raise ContractError("authorization fields are closed; client platform permission is forbidden")
    if any(not isinstance(request["authorization"][field], str) or not request["authorization"][field] for field in auth_fields):
        raise ContractError("authorization bindings must be nonempty strings")
    return request


def validate_response(payload: Any) -> dict:
    response = _closed_object(payload, RESPONSE_FIELDS, "response")
    try:
        if len(stable_json(response).encode("utf-8")) > 1_048_576: raise ContractError("response exceeds maximum byte size")
    except (TypeError, ValueError) as exc: raise ContractError("response is not JSON serializable") from exc
    if not isinstance(response["request_id"],str) or not response["request_id"] or len(response["request_id"])>256: raise ContractError("response request_id is invalid")
    if response["capability_id"] not in CAPABILITIES:
        raise ContractError("response capability_id is not registered")
    if response["status"] not in STATUSES:
        raise ContractError("response status is not allowed")
    if response["state"] not in STATES: raise ContractError("response state is not allowed")
    if response["next_safe_action"] is not None and (not isinstance(response["next_safe_action"],str) or not response["next_safe_action"] or len(response["next_safe_action"])>512): raise ContractError("next_safe_action is invalid")
    for field in ("outputs",):
        if not isinstance(response[field], dict):
            raise ContractError(f"{field} must be an object")
    for field in ("findings", "receipts", "errors", "residual_risk"):
        if not isinstance(response[field], list):
            raise ContractError(f"{field} must be an array")
    return response


def safe_error(code: str, error_class: str, safe_message: str, evidence: Any = None) -> dict:
    return {
        "code": code,
        "class": error_class,
        "retryable": False,
        "safe_message": safe_message,
        "evidence_hash": stable_hash(evidence or {}),
        "occurred_at": 0,
    }
