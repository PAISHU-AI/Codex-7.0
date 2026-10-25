#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path, PurePosixPath


STATUSES = {"needs-input", "validated", "generated", "ready-to-send", "sent", "blocked"}
MODES = {"local-files", "remote-email"}


def non_empty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["plan must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "document-merge-plan/v1":
        errors.append("schema_version must be document-merge-plan/v1")
    if data.get("status") not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")
    for field in ("batch_id", "key_field", "output_pattern"):
        if not non_empty_string(data.get(field)):
            errors.append(f"{field} must be a non-empty string")
    record_count = data.get("record_count")
    if not isinstance(record_count, int) or isinstance(record_count, bool) or record_count < 1:
        errors.append("record_count must be an integer >= 1")
        record_count = 0

    for object_name in ("template", "data_source"):
        item = data.get(object_name)
        if not isinstance(item, dict):
            errors.append(f"{object_name} must be an object")
            continue
        for field in ("reference", "sha256", "format"):
            if not non_empty_string(item.get(field)):
                errors.append(f"{object_name}.{field} must be a non-empty string")

    arrays: dict[str, list] = {}
    for field in (
        "available_fields",
        "placeholders",
        "required_fields",
        "sample_ids",
        "duplicate_keys",
        "validation_errors",
        "outputs",
    ):
        value = data.get(field)
        if not isinstance(value, list):
            errors.append(f"{field} must be an array")
            value = []
        arrays[field] = value

    available = set(item for item in arrays["available_fields"] if isinstance(item, str))
    placeholders = set(item for item in arrays["placeholders"] if isinstance(item, str))
    required = set(item for item in arrays["required_fields"] if isinstance(item, str))
    if placeholders - available:
        errors.append("placeholders must be a subset of available_fields")
    if required - available:
        errors.append("required_fields must be a subset of available_fields")
    if data.get("key_field") not in available:
        errors.append("key_field must be present in available_fields")

    pattern = data.get("output_pattern", "")
    if non_empty_string(pattern):
        pure = PurePosixPath(pattern)
        if pure.is_absolute() or ".." in pure.parts:
            errors.append("output_pattern must be relative and traversal-safe")
        if "{key}" not in pattern:
            errors.append("output_pattern must contain {key}")

    privacy = data.get("privacy")
    if not isinstance(privacy, dict):
        errors.append("privacy must be an object")
        privacy = {}
    for field in ("classification", "retention"):
        if not non_empty_string(privacy.get(field)):
            errors.append(f"privacy.{field} must be a non-empty string")
    if not isinstance(privacy.get("allowed_fields"), list):
        errors.append("privacy.allowed_fields must be an array")
    elif not available.issubset(set(privacy["allowed_fields"])):
        errors.append("privacy.allowed_fields must cover every available field used by the plan")

    delivery = data.get("delivery")
    if not isinstance(delivery, dict):
        errors.append("delivery must be an object")
        delivery = {}
    mode = delivery.get("mode")
    if mode not in MODES:
        errors.append(f"delivery.mode must be one of {sorted(MODES)}")
    if not isinstance(delivery.get("authorized"), bool):
        errors.append("delivery.authorized must be boolean")
    if mode == "remote-email":
        for field in ("provider", "recipient_field", "idempotency_key"):
            if not non_empty_string(delivery.get(field)):
                errors.append(f"remote-email delivery requires delivery.{field}")
        if delivery.get("recipient_field") not in available:
            errors.append("delivery.recipient_field must be present in available_fields")

    status = data.get("status")
    if status in {"validated", "generated", "ready-to-send", "sent"}:
        if arrays["duplicate_keys"]:
            errors.append(f"{status} plans cannot contain duplicate_keys")
        if arrays["validation_errors"]:
            errors.append(f"{status} plans cannot contain validation_errors")
        if not arrays["sample_ids"]:
            errors.append(f"{status} plans require dry-run sample_ids")
    if status in {"generated", "ready-to-send", "sent"} and len(arrays["outputs"]) != record_count:
        errors.append(f"{status} plans require one output manifest entry per record")
    if status in {"ready-to-send", "sent"}:
        if mode != "remote-email":
            errors.append(f"{status} status requires remote-email delivery mode")
        if delivery.get("authorized") is not True:
            errors.append(f"{status} status requires explicit delivery authorization")
    receipt_count = data.get("receipt_count")
    if not isinstance(receipt_count, int) or isinstance(receipt_count, bool) or receipt_count < 0:
        errors.append("receipt_count must be an integer >= 0")
    elif status == "sent" and receipt_count != record_count:
        errors.append("sent plans require receipt_count to equal record_count")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Document Merge Plan v1 JSON file.")
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.plan.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    errors = validate(payload)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

