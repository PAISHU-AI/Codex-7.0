#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


STATUSES = {"draft", "needs-review", "approved", "published", "blocked"}
CHECK_STATUSES = {"pending", "pass", "fail", "not-applicable"}
APPROVAL_STATUSES = {"pending", "approved", "rejected"}
REQUIRED_CHECKS = {"evidence", "rights", "legal", "accessibility", "metadata", "links", "preview"}
MODES = {"local-packet", "remote-provider"}


def non_empty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["packet must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "editorial-publish-packet/v1":
        errors.append("schema_version must be editorial-publish-packet/v1")
    for field in ("artifact_id", "version", "source_ref", "owner", "channel", "release_window"):
        if not non_empty_string(data.get(field)):
            errors.append(f"{field} must be a non-empty string")
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")

    checks = data.get("checks")
    check_states: dict[str, str] = {}
    if not isinstance(checks, dict):
        errors.append("checks must be an object")
        checks = {}
    missing = sorted(REQUIRED_CHECKS - set(checks))
    if missing:
        errors.append(f"missing required checks: {missing}")
    for name, check in checks.items():
        if not isinstance(check, dict):
            errors.append(f"checks.{name} must be an object")
            continue
        check_status = check.get("status")
        check_states[name] = check_status
        if check_status not in CHECK_STATUSES:
            errors.append(f"checks.{name}.status must be one of {sorted(CHECK_STATUSES)}")
        if not non_empty_string(check.get("evidence")):
            errors.append(f"checks.{name}.evidence must be a non-empty string")

    approvals = data.get("approvals")
    if not isinstance(approvals, list):
        errors.append("approvals must be an array")
        approvals = []
    for index, approval in enumerate(approvals):
        if not isinstance(approval, dict):
            errors.append(f"approvals[{index}] must be an object")
            continue
        for field in ("role", "approver", "at"):
            if not non_empty_string(approval.get(field)):
                errors.append(f"approvals[{index}].{field} must be a non-empty string")
        if approval.get("status") not in APPROVAL_STATUSES:
            errors.append(f"approvals[{index}].status must be one of {sorted(APPROVAL_STATUSES)}")

    if not isinstance(data.get("blocking_issues"), list):
        errors.append("blocking_issues must be an array")

    rollback = data.get("rollback")
    if not isinstance(rollback, dict):
        errors.append("rollback must be an object")
        rollback = {}
    for field in ("owner", "trigger", "action"):
        if not non_empty_string(rollback.get(field)):
            errors.append(f"rollback.{field} must be a non-empty string")

    action = data.get("publish_action")
    if not isinstance(action, dict):
        errors.append("publish_action must be an object")
        action = {}
    mode = action.get("mode")
    if mode not in MODES:
        errors.append(f"publish_action.mode must be one of {sorted(MODES)}")
    if not isinstance(action.get("authorized"), bool):
        errors.append("publish_action.authorized must be boolean")
    if mode == "remote-provider" and not non_empty_string(action.get("provider")):
        errors.append("remote-provider mode requires publish_action.provider")

    if status in {"approved", "published"}:
        if data.get("blocking_issues"):
            errors.append(f"{status} packets cannot contain blocking issues")
        if any(state not in {"pass", "not-applicable"} for state in check_states.values()) or set(check_states) != REQUIRED_CHECKS:
            errors.append(f"{status} packets require every check to pass or be not-applicable")
        if not approvals or any(item.get("status") != "approved" for item in approvals if isinstance(item, dict)):
            errors.append(f"{status} packets require completed approvals")
        if mode == "remote-provider" and action.get("authorized") is not True:
            errors.append(f"{status} remote-provider packets require explicit authorization")
    if status == "published":
        receipt = data.get("publication_receipt")
        if not isinstance(receipt, dict):
            errors.append("published packets require publication_receipt")
        else:
            for field in ("reference", "verified_at"):
                if not non_empty_string(receipt.get(field)):
                    errors.append(f"publication_receipt.{field} must be a non-empty string")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an Editorial Publish Packet v1 JSON file.")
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

