#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path


STATUSES = {"needs-input", "draft", "drill-ready", "approved", "operational-ready"}
RISK_LEVELS = {"low", "medium", "high", "critical"}
SOURCE_TYPES = {
    "oral",
    "transcript",
    "recording",
    "document",
    "screenshot",
    "observation",
    "system-log",
    "existing-sop",
    "other",
}
PREREQUISITE_STATUSES = {"unverified", "verified", "not-applicable"}
STEP_BASES = {"observed", "documented", "confirmed-oral", "inferred"}
DRILL_RESULTS = {"planned", "pass", "partial", "fail"}
APPROVAL_DECISIONS = {"pending", "approved", "rejected"}
SEVERITIES = {"info", "warning", "blocking"}
READY_STATUSES = {"drill-ready", "approved", "operational-ready"}


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def string_list(value: object, *, allow_empty: bool = True) -> bool:
    return (
        isinstance(value, list)
        and (allow_empty or bool(value))
        and all(nonempty(item) for item in value)
    )


def parse_timestamp(value: object) -> datetime | None:
    if not nonempty(value):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def object_list(data: dict, key: str, errors: list[str]) -> list[dict]:
    value = data.get(key)
    if not isinstance(value, list):
        errors.append(f"{key} must be an array")
        return []
    result: list[dict] = []
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            errors.append(f"{key}[{index}] must be an object")
        else:
            result.append(item)
    return result


def unique_id(item: dict, prefix: str, index: int, seen: set[str], errors: list[str]) -> str | None:
    value = item.get("id")
    if not nonempty(value):
        errors.append(f"{prefix}[{index}].id must be a non-empty string")
        return None
    if value in seen:
        errors.append(f"duplicate {prefix} id: {value}")
        return None
    seen.add(value)
    return value


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["packet must be a JSON object"]

    errors: list[str] = []
    if data.get("schema_version") != "sop-runbook/v1":
        errors.append("schema_version must be sop-runbook/v1")
    for field in ("runbook_id", "title", "version"):
        if not nonempty(data.get(field)):
            errors.append(f"{field} must be a non-empty string")
    version = data.get("version")
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")

    scope = data.get("scope")
    if not isinstance(scope, dict):
        errors.append("scope must be an object")
        scope = {}
    for field in ("trigger", "start_state", "end_state", "environment"):
        if not nonempty(scope.get(field)):
            errors.append(f"scope.{field} must be a non-empty string")
    risk_level = scope.get("risk_level")
    if risk_level not in RISK_LEVELS:
        errors.append(f"scope.risk_level must be one of {sorted(RISK_LEVELS)}")
    if not string_list(scope.get("in_scope"), allow_empty=False):
        errors.append("scope.in_scope must be a non-empty string array")
    if not string_list(scope.get("out_of_scope")):
        errors.append("scope.out_of_scope must be a string array")

    execution = data.get("execution")
    if not isinstance(execution, dict):
        errors.append("execution must be an object")
        execution = {}
    if (
        execution.get("mode") != "documentation-only"
        or execution.get("live_action_performed_by_skill") is not False
    ):
        errors.append(
            "execution must remain documentation-only with live_action_performed_by_skill false"
        )

    sources = object_list(data, "sources", errors)
    source_ids: set[str] = set()
    for index, source in enumerate(sources):
        unique_id(source, "sources", index, source_ids, errors)
        if source.get("type") not in SOURCE_TYPES:
            errors.append(f"sources[{index}].type must be one of {sorted(SOURCE_TYPES)}")
        for field in ("locator", "captured_at", "authority"):
            if not nonempty(source.get(field)):
                errors.append(f"sources[{index}].{field} must be a non-empty string")
        if not isinstance(source.get("notes"), str):
            errors.append(f"sources[{index}].notes must be a string")

    roles = object_list(data, "roles", errors)
    role_ids: set[str] = set()
    for index, role in enumerate(roles):
        unique_id(role, "roles", index, role_ids, errors)
        for field in ("name", "responsibilities", "authority_limits"):
            if not nonempty(role.get(field)):
                errors.append(f"roles[{index}].{field} must be a non-empty string")

    prerequisites = object_list(data, "prerequisites", errors)
    prerequisite_ids: set[str] = set()
    prerequisite_states: list[str] = []
    for index, prerequisite in enumerate(prerequisites):
        unique_id(prerequisite, "prerequisites", index, prerequisite_ids, errors)
        if not nonempty(prerequisite.get("requirement")):
            errors.append(f"prerequisites[{index}].requirement must be a non-empty string")
        owner = prerequisite.get("owner_role")
        if owner not in role_ids:
            errors.append(f"prerequisites[{index}].owner_role must reference a registered role")
        if not nonempty(prerequisite.get("verification_method")):
            errors.append(f"prerequisites[{index}].verification_method must be a non-empty string")
        prerequisite_status = prerequisite.get("status")
        if prerequisite_status not in PREREQUISITE_STATUSES:
            errors.append(
                f"prerequisites[{index}].status must be one of {sorted(PREREQUISITE_STATUSES)}"
            )
        else:
            prerequisite_states.append(prerequisite_status)
        evidence_ref = prerequisite.get("evidence_ref")
        if prerequisite_status == "verified" and not nonempty(evidence_ref):
            errors.append(f"prerequisites[{index}].evidence_ref is required when verified")
        if prerequisite_status != "verified" and evidence_ref is not None and not isinstance(evidence_ref, str):
            errors.append(f"prerequisites[{index}].evidence_ref must be a string or null")

    steps = object_list(data, "steps", errors)
    step_ids: set[str] = set()
    step_orders: list[int] = []
    has_inferred_step = False
    for index, step in enumerate(steps):
        unique_id(step, "steps", index, step_ids, errors)
        order = step.get("order")
        if not isinstance(order, int) or isinstance(order, bool) or order < 1:
            errors.append(f"steps[{index}].order must be a positive integer")
        else:
            step_orders.append(order)
        if step.get("owner_role") not in role_ids:
            errors.append(f"steps[{index}].owner_role must reference a registered role")
        for field in ("action", "expected_result", "evidence_required", "checkpoint"):
            if not nonempty(step.get(field)):
                errors.append(f"steps[{index}].{field} must be a non-empty string")
        if not string_list(step.get("inputs")):
            errors.append(f"steps[{index}].inputs must be a string array")
        if not string_list(step.get("stop_conditions")):
            errors.append(f"steps[{index}].stop_conditions must be a string array")
        refs = step.get("prerequisite_ids")
        if not isinstance(refs, list) or any(ref not in prerequisite_ids for ref in refs):
            errors.append(f"steps[{index}].prerequisite_ids must reference registered prerequisites")
        basis = step.get("basis")
        if basis not in STEP_BASES:
            errors.append(f"steps[{index}].basis must be one of {sorted(STEP_BASES)}")
        has_inferred_step = has_inferred_step or basis == "inferred"
        basis_sources = step.get("source_ids")
        if not isinstance(basis_sources, list) or any(ref not in source_ids for ref in basis_sources):
            errors.append(f"steps[{index}].source_ids must reference registered sources")
        elif basis != "inferred" and not basis_sources:
            errors.append(f"steps[{index}].source_ids cannot be empty for {basis} basis")
    if step_orders and sorted(step_orders) != list(range(1, len(steps) + 1)):
        errors.append("steps.order must be unique and contiguous from 1")

    exceptions = object_list(data, "exceptions", errors)
    exception_ids: set[str] = set()
    for index, exception in enumerate(exceptions):
        unique_id(exception, "exceptions", index, exception_ids, errors)
        if not nonempty(exception.get("trigger_condition")):
            errors.append(f"exceptions[{index}].trigger_condition must be a non-empty string")
        if exception.get("detect_at_step") not in step_ids:
            errors.append(f"exceptions[{index}].detect_at_step must reference a registered step")
        if exception.get("owner_role") not in role_ids:
            errors.append(f"exceptions[{index}].owner_role must reference a registered role")
        if not string_list(exception.get("actions"), allow_empty=False):
            errors.append(f"exceptions[{index}].actions must be a non-empty string array")
        if not nonempty(exception.get("escalation")):
            errors.append(f"exceptions[{index}].escalation must be a non-empty string")
        terminal = exception.get("terminal_state")
        rejoin = exception.get("rejoin_step")
        if not nonempty(terminal) and rejoin not in step_ids:
            errors.append(f"exceptions[{index}] requires a terminal_state or registered rejoin_step")

    rollback = data.get("rollback")
    rollback_complete = True
    if not isinstance(rollback, dict):
        errors.append("rollback must be an object")
        rollback = {}
        rollback_complete = False
    required = rollback.get("required")
    if not isinstance(required, bool):
        errors.append("rollback.required must be a boolean")
        rollback_complete = False
    if not string_list(rollback.get("triggers")):
        errors.append("rollback.triggers must be a string array")
        rollback_complete = False
    if required is True:
        if rollback.get("authority_role") not in role_ids:
            errors.append("rollback.authority_role must reference a registered role")
            rollback_complete = False
        if not string_list(rollback.get("steps"), allow_empty=False):
            errors.append("rollback.steps must be a non-empty string array when rollback is required")
            rollback_complete = False
        if not nonempty(rollback.get("verification")):
            errors.append("rollback.verification is required when rollback is required")
            rollback_complete = False
    elif required is False and not nonempty(rollback.get("non_reversible_reason")):
        errors.append("rollback.non_reversible_reason is required when rollback is not provided")
        rollback_complete = False
    if risk_level in {"high", "critical"} and required is not True:
        errors.append("high or critical risk requires an executable rollback contract")
        rollback_complete = False

    drills = object_list(data, "drills", errors)
    drill_ids: set[str] = set()
    exact_version_pass_times: list[datetime] = []
    exact_version_issue_times: list[datetime] = []
    for index, drill in enumerate(drills):
        unique_id(drill, "drills", index, drill_ids, errors)
        if not nonempty(drill.get("scenario")):
            errors.append(f"drills[{index}].scenario must be a non-empty string")
        if not nonempty(drill.get("runbook_version")):
            errors.append(f"drills[{index}].runbook_version must be a non-empty string")
        participants = drill.get("participant_role_ids")
        if not isinstance(participants, list) or not participants or any(role not in role_ids for role in participants):
            errors.append(f"drills[{index}].participant_role_ids must reference registered roles")
        result = drill.get("result")
        if result not in DRILL_RESULTS:
            errors.append(f"drills[{index}].result must be one of {sorted(DRILL_RESULTS)}")
        if not string_list(drill.get("evidence_refs")):
            errors.append(f"drills[{index}].evidence_refs must be a string array")
        if not string_list(drill.get("findings")):
            errors.append(f"drills[{index}].findings must be a string array")
        if not string_list(drill.get("corrective_actions")):
            errors.append(f"drills[{index}].corrective_actions must be a string array")
        performed_at = parse_timestamp(drill.get("performed_at"))
        if result != "planned":
            if performed_at is None:
                errors.append(f"drills[{index}].performed_at must be an ISO timestamp with timezone")
            if not drill.get("evidence_refs"):
                errors.append(f"drills[{index}].evidence_refs cannot be empty for a completed drill")
        if result in {"partial", "fail"}:
            if not drill.get("findings"):
                errors.append(f"drills[{index}].findings cannot be empty for {result} result")
            if not drill.get("corrective_actions"):
                errors.append(f"drills[{index}].corrective_actions cannot be empty for {result} result")
        if drill.get("runbook_version") == version and performed_at is not None:
            if result == "pass" and drill.get("evidence_refs"):
                exact_version_pass_times.append(performed_at)
            elif result in {"partial", "fail"}:
                exact_version_issue_times.append(performed_at)

    exact_version_pass = bool(exact_version_pass_times)
    if exact_version_issue_times and (
        not exact_version_pass_times
        or max(exact_version_pass_times) <= max(exact_version_issue_times)
    ):
        exact_version_pass = False

    approvals = object_list(data, "approvals", errors)
    approval_ids: set[str] = set()
    exact_version_decisions: set[str] = set()
    for index, approval in enumerate(approvals):
        unique_id(approval, "approvals", index, approval_ids, errors)
        if not nonempty(approval.get("runbook_version")):
            errors.append(f"approvals[{index}].runbook_version must be a non-empty string")
        if approval.get("role_id") not in role_ids:
            errors.append(f"approvals[{index}].role_id must reference a registered role")
        decision = approval.get("decision")
        if decision not in APPROVAL_DECISIONS:
            errors.append(f"approvals[{index}].decision must be one of {sorted(APPROVAL_DECISIONS)}")
        if decision in {"approved", "rejected"}:
            if parse_timestamp(approval.get("timestamp")) is None or not nonempty(approval.get("evidence_ref")):
                errors.append(f"approvals[{index}] requires timestamp and evidence_ref for a decision")
        if approval.get("runbook_version") == version and decision in APPROVAL_DECISIONS:
            exact_version_decisions.add(decision)

    exact_version_approval = exact_version_decisions == {"approved"}

    unresolved = object_list(data, "unresolved_items", errors)
    unresolved_ids: set[str] = set()
    has_blocking = False
    for index, item in enumerate(unresolved):
        unique_id(item, "unresolved_items", index, unresolved_ids, errors)
        severity = item.get("severity")
        if severity not in SEVERITIES:
            errors.append(f"unresolved_items[{index}].severity must be one of {sorted(SEVERITIES)}")
        has_blocking = has_blocking or severity == "blocking"
        if not nonempty(item.get("question")):
            errors.append(f"unresolved_items[{index}].question must be a non-empty string")
        owner = item.get("owner_role")
        if owner is not None and owner not in role_ids:
            errors.append(f"unresolved_items[{index}].owner_role must be null or a registered role")

    change_control = data.get("change_control")
    if not isinstance(change_control, dict):
        errors.append("change_control must be an object")
        change_control = {}
    owner = change_control.get("owner_role")
    if owner is not None and owner not in role_ids:
        errors.append("change_control.owner_role must be null or a registered role")
    if not string_list(change_control.get("review_triggers"), allow_empty=False):
        errors.append("change_control.review_triggers must be a non-empty string array")
    if not isinstance(change_control.get("version_history"), list):
        errors.append("change_control.version_history must be an array")

    if status == "needs-input" and not has_blocking:
        errors.append("needs-input requires at least one blocking unresolved item")
    if status != "needs-input" and (not roles or not steps):
        errors.append(f"{status} requires at least one role and one step")
    if status in READY_STATUSES:
        if not sources:
            errors.append(f"{status} requires at least one source")
        if has_blocking:
            errors.append(f"{status} cannot contain blocking unresolved items")
        if has_inferred_step:
            errors.append(f"{status} cannot contain inferred steps")
        if any(item not in {"verified", "not-applicable"} for item in prerequisite_states):
            errors.append(f"{status} requires verified or not-applicable prerequisites")
        if not rollback_complete:
            errors.append(f"{status} requires a complete rollback contract")
    if status in {"approved", "operational-ready"} and not exact_version_approval:
        errors.append(
            f"{status} requires only approved decisions for the exact runbook version"
        )
    if status == "operational-ready" and not exact_version_pass:
        errors.append(
            "operational-ready requires a passed drill after the latest exact-version issue"
        )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a SOP Runbook Packet v1 JSON file.")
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
