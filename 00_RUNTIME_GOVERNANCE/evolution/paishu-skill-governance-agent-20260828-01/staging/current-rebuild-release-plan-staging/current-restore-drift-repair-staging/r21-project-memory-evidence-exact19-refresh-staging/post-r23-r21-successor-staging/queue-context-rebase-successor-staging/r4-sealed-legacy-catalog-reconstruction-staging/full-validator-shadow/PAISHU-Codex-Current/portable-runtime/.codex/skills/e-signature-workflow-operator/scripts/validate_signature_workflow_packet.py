#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


STATUSES = {
    "needs-input",
    "needs-legal-review",
    "ready-for-confirmation",
    "submitted",
    "in-progress",
    "completed",
    "failed",
    "expired",
    "cancelled",
}
REMOTE_STATUSES = {"submitted", "in-progress", "completed", "failed", "expired", "cancelled"}
CAPABILITIES = {"available-authorized", "available-unauthorized", "missing", "unknown"}
SIGNER_ACTIONS = {"sign", "approve", "acknowledge", "witness", "notarize"}
CONSENT_STATES = {"pending", "confirmed", "declined", "not-required"}
FIELD_TYPES = {"signature", "initial", "date", "text", "checkbox", "witness", "acknowledgement"}
PROVIDER_STATES = {"not-submitted", "submitted", "in-progress", "completed", "failed", "expired", "cancelled"}
GATE_STATUSES = {"passed", "pending", "blocked", "not-applicable"}
PREFLIGHT_GATES = {"document-lock", "legal-review", "signer-order", "fields", "consent", "provider-authority"}


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["packet must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "e-signature-workflow/v1":
        errors.append("schema_version must be e-signature-workflow/v1")
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")

    workflow = data.get("workflow")
    if not isinstance(workflow, dict):
        errors.append("workflow must be an object")
        workflow = {}
    for field in ("id", "purpose", "jurisdiction", "owner", "provider"):
        if not nonempty(workflow.get(field)):
            errors.append(f"workflow.{field} must be a non-empty string")
    capability = workflow.get("provider_capability_status")
    if capability not in CAPABILITIES:
        errors.append(f"workflow.provider_capability_status must be one of {sorted(CAPABILITIES)}")

    documents = data.get("documents")
    document_ids: set[str] = set()
    documents_locked = True
    if not isinstance(documents, list):
        errors.append("documents must be an array")
        documents = []
    for index, document in enumerate(documents):
        if not isinstance(document, dict):
            errors.append(f"documents[{index}] must be an object")
            documents_locked = False
            continue
        document_id = document.get("id")
        if not nonempty(document_id):
            errors.append(f"documents[{index}].id must be a non-empty string")
        elif document_id in document_ids:
            errors.append(f"duplicate document id: {document_id}")
        else:
            document_ids.add(document_id)
        for field in ("version", "hash"):
            if not nonempty(document.get(field)):
                errors.append(f"documents[{index}].{field} must be a non-empty string")
        for field in ("authoritative", "locked"):
            if not isinstance(document.get(field), bool):
                errors.append(f"documents[{index}].{field} must be a boolean")
        if document.get("authoritative") is not True or document.get("locked") is not True:
            documents_locked = False

    signers = data.get("signers")
    signer_ids: set[str] = set()
    signer_orders: set[int] = set()
    consent_states: list[str] = []
    signer_actions: dict[str, str] = {}
    if not isinstance(signers, list):
        errors.append("signers must be an array")
        signers = []
    for index, signer in enumerate(signers):
        if not isinstance(signer, dict):
            errors.append(f"signers[{index}] must be an object")
            continue
        signer_id = signer.get("id")
        if not nonempty(signer_id):
            errors.append(f"signers[{index}].id must be a non-empty string")
        elif signer_id in signer_ids:
            errors.append(f"duplicate signer id: {signer_id}")
        else:
            signer_ids.add(signer_id)
        for field in ("role", "identity_method", "contact_reference"):
            if not nonempty(signer.get(field)):
                errors.append(f"signers[{index}].{field} must be a non-empty string")
        order = signer.get("order")
        if not isinstance(order, int) or isinstance(order, bool) or order < 1:
            errors.append(f"signers[{index}].order must be a positive integer")
        elif order in signer_orders:
            errors.append(f"duplicate signer order: {order}")
        else:
            signer_orders.add(order)
        action = signer.get("action")
        if action not in SIGNER_ACTIONS:
            errors.append(f"signers[{index}].action must be one of {sorted(SIGNER_ACTIONS)}")
        elif nonempty(signer_id):
            signer_actions[signer_id] = action
        consent = signer.get("consent_status")
        if consent not in CONSENT_STATES:
            errors.append(f"signers[{index}].consent_status must be one of {sorted(CONSENT_STATES)}")
        else:
            consent_states.append(consent)

    fields = data.get("fields")
    signature_field_signers: set[str] = set()
    if not isinstance(fields, list):
        errors.append("fields must be an array")
        fields = []
    for index, field in enumerate(fields):
        if not isinstance(field, dict):
            errors.append(f"fields[{index}] must be an object")
            continue
        if not nonempty(field.get("id")):
            errors.append(f"fields[{index}].id must be a non-empty string")
        if field.get("document_id") not in document_ids:
            errors.append(f"fields[{index}].document_id must reference a locked document")
        signer_id = field.get("signer_id")
        if signer_id not in signer_ids:
            errors.append(f"fields[{index}].signer_id must reference a registered signer")
        field_type = field.get("type")
        if field_type not in FIELD_TYPES:
            errors.append(f"fields[{index}].type must be one of {sorted(FIELD_TYPES)}")
        elif field_type in {"signature", "witness"} and signer_id in signer_ids:
            signature_field_signers.add(signer_id)
        page = field.get("page")
        if not isinstance(page, int) or isinstance(page, bool) or page < 1:
            errors.append(f"fields[{index}].page must be a positive integer")
        if not nonempty(field.get("anchor")):
            errors.append(f"fields[{index}].anchor must be a non-empty string")
        if not isinstance(field.get("required"), bool):
            errors.append(f"fields[{index}].required must be a boolean")
    for signer_id, action in signer_actions.items():
        if action in {"sign", "witness", "notarize"} and signer_id not in signature_field_signers:
            errors.append(f"signer {signer_id} requires a signature or witness field")

    execution = data.get("execution")
    if not isinstance(execution, dict):
        errors.append("execution must be an object")
        execution = {}
    mode = execution.get("mode")
    if mode not in {"plan-only", "authorized-provider-action"}:
        errors.append("execution.mode must be plan-only or authorized-provider-action")
    if not isinstance(execution.get("remote_action_performed"), bool):
        errors.append("execution.remote_action_performed must be a boolean")
    provider_state = execution.get("provider_status")
    if provider_state not in PROVIDER_STATES:
        errors.append(f"execution.provider_status must be one of {sorted(PROVIDER_STATES)}")
    if not isinstance(execution.get("receipt_verified"), bool):
        errors.append("execution.receipt_verified must be a boolean")

    events = data.get("audit_events")
    event_types: set[str] = set()
    if not isinstance(events, list):
        errors.append("audit_events must be an array")
        events = []
    for index, event in enumerate(events):
        if not isinstance(event, dict):
            errors.append(f"audit_events[{index}] must be an object")
            continue
        for field in ("id", "type", "timestamp", "evidence"):
            if not nonempty(event.get(field)):
                errors.append(f"audit_events[{index}].{field} must be a non-empty string")
        if nonempty(event.get("type")):
            event_types.add(event["type"])

    gates = data.get("gates")
    gate_states: dict[str, str] = {}
    if not isinstance(gates, list):
        errors.append("gates must be an array")
        gates = []
    for index, gate in enumerate(gates):
        if not isinstance(gate, dict):
            errors.append(f"gates[{index}] must be an object")
            continue
        name = gate.get("name")
        gate_status = gate.get("status")
        if not nonempty(name):
            errors.append(f"gates[{index}].name must be a non-empty string")
        if gate_status not in GATE_STATUSES:
            errors.append(f"gates[{index}].status must be one of {sorted(GATE_STATUSES)}")
        elif nonempty(name):
            gate_states[name] = gate_status
        if gate_status == "passed" and not nonempty(gate.get("evidence")):
            errors.append(f"gates[{index}].evidence is required for passed status")

    unknowns = data.get("unknowns")
    if not isinstance(unknowns, list):
        errors.append("unknowns must be an array")
        unknowns = []

    if status == "ready-for-confirmation":
        if not documents or not documents_locked:
            errors.append("ready-for-confirmation requires locked authoritative documents")
        if not signers or not fields:
            errors.append("ready-for-confirmation requires signers and fields")
        if capability != "available-authorized":
            errors.append("ready-for-confirmation requires an available authorized provider")
        if any(item not in {"confirmed", "not-required"} for item in consent_states):
            errors.append("ready-for-confirmation requires resolved signer consent")
        missing = sorted(name for name in PREFLIGHT_GATES if gate_states.get(name) != "passed")
        if missing:
            errors.append(f"ready-for-confirmation is missing passed preflight gates: {missing}")
        if mode != "plan-only" or execution.get("remote_action_performed") is not False:
            errors.append("ready-for-confirmation must remain plan-only without remote action")
        if nonempty(execution.get("confirmation_id")) or nonempty(execution.get("envelope_id")):
            errors.append("ready-for-confirmation cannot contain confirmation or envelope IDs")
        if provider_state != "not-submitted":
            errors.append("ready-for-confirmation provider status must be not-submitted")
        if unknowns:
            errors.append("ready-for-confirmation cannot contain unresolved unknowns")

    if status in REMOTE_STATUSES:
        if not documents or not documents_locked:
            errors.append("remote signature states require locked authoritative documents")
        if capability != "available-authorized":
            errors.append("remote signature states require an available authorized provider")
        if mode != "authorized-provider-action" or execution.get("remote_action_performed") is not True:
            errors.append("remote signature states require an authorized provider action")
        if not nonempty(execution.get("confirmation_id")):
            errors.append("remote signature states require an explicit confirmation ID")
        if not nonempty(execution.get("envelope_id")):
            errors.append("remote signature states require a provider envelope ID")
        if "submitted" not in event_types:
            errors.append("remote signature states require a submission audit event")
        if gate_states.get("legal-review") != "passed":
            errors.append("remote signature states require a passed legal-review gate")
        if provider_state != status:
            errors.append("packet status must match the independently read provider status")
    if status == "completed":
        if execution.get("receipt_verified") is not True:
            errors.append("completed workflows require a verified provider receipt")
        if "completed" not in event_types:
            errors.append("completed workflows require a completion audit event")
        if gate_states.get("completion") != "passed":
            errors.append("completed workflows require a passed completion gate")
        if any(item not in {"confirmed", "not-required"} for item in consent_states):
            errors.append("completed workflows cannot contain unresolved signer consent")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an E-Signature Workflow Packet v1 JSON file.")
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.packet.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    errors = validate(payload)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
