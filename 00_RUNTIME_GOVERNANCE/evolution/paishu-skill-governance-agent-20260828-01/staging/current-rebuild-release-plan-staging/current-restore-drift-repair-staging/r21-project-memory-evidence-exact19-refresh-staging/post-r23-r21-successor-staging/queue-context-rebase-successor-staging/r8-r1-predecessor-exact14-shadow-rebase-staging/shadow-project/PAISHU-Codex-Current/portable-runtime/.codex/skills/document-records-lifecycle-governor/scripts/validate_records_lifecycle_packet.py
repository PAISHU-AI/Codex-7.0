#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


STATUSES = {"needs-input", "needs-policy-review", "proposal-ready", "authorized-handoff"}
ACCESS_TIERS = {"public", "internal", "confidential", "restricted"}
UNITS = {"days", "months", "years", "permanent"}
REVIEWS = {"pending", "approved", "rejected", "not-required"}
HOLD_STATUSES = {"active", "released"}
DISPOSITION_ACTIONS = {"retain", "archive", "transfer", "review-delete"}
GATE_STATUSES = {"passed", "pending", "blocked", "not-applicable"}
REQUIRED_HANDOFF_GATES = {"inventory", "retention", "holds", "owner-approval", "handoff"}


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["packet must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "records-lifecycle/v1":
        errors.append("schema_version must be records-lifecycle/v1")
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")

    scope = data.get("scope")
    if not isinstance(scope, dict):
        errors.append("scope must be an object")
        scope = {}
    for field in ("inventory_id", "owner", "jurisdiction", "effective_date"):
        if not nonempty(scope.get(field)):
            errors.append(f"scope.{field} must be a non-empty string")
    systems = scope.get("source_systems")
    if not isinstance(systems, list) or not systems or not all(nonempty(item) for item in systems):
        errors.append("scope.source_systems must be a non-empty string array")

    execution = data.get("execution")
    if not isinstance(execution, dict):
        errors.append("execution must be an object")
        execution = {}
    if execution.get("mode") != "proposal-only" or execution.get("remote_action_performed") is not False:
        errors.append("execution must remain proposal-only with remote_action_performed false")

    naming = data.get("naming_policy")
    if not isinstance(naming, dict):
        errors.append("naming_policy must be an object")
        naming = {}
    for field in ("pattern", "version_rule", "collision_rule"):
        if not nonempty(naming.get(field)):
            errors.append(f"naming_policy.{field} must be a non-empty string")

    classes = data.get("record_classes")
    class_ids: set[str] = set()
    retention_states: list[str] = []
    if not isinstance(classes, list):
        errors.append("record_classes must be an array")
        classes = []
    for index, record_class in enumerate(classes):
        if not isinstance(record_class, dict):
            errors.append(f"record_classes[{index}] must be an object")
            continue
        class_id = record_class.get("id")
        if not nonempty(class_id):
            errors.append(f"record_classes[{index}].id must be a non-empty string")
        elif class_id in class_ids:
            errors.append(f"duplicate record class id: {class_id}")
        else:
            class_ids.add(class_id)
        for field in ("name", "business_owner", "authoritative_copy"):
            if not nonempty(record_class.get(field)):
                errors.append(f"record_classes[{index}].{field} must be a non-empty string")
        if record_class.get("access_tier") not in ACCESS_TIERS:
            errors.append(f"record_classes[{index}].access_tier must be one of {sorted(ACCESS_TIERS)}")
        retention = record_class.get("retention")
        if not isinstance(retention, dict):
            errors.append(f"record_classes[{index}].retention must be an object")
            continue
        for field in ("trigger", "authority"):
            if not nonempty(retention.get(field)):
                errors.append(f"record_classes[{index}].retention.{field} must be a non-empty string")
        duration = retention.get("duration")
        unit = retention.get("unit")
        if unit not in UNITS:
            errors.append(f"record_classes[{index}].retention.unit must be one of {sorted(UNITS)}")
        if not isinstance(duration, int) or isinstance(duration, bool):
            errors.append(f"record_classes[{index}].retention.duration must be an integer")
        elif (unit == "permanent" and duration != 0) or (unit != "permanent" and duration < 1):
            errors.append(f"record_classes[{index}].retention duration and unit are inconsistent")
        review = retention.get("review_status")
        if review not in REVIEWS:
            errors.append(f"record_classes[{index}].retention.review_status must be one of {sorted(REVIEWS)}")
        else:
            retention_states.append(review)

    duplicates = data.get("duplicate_candidates")
    duplicate_states: list[str] = []
    if not isinstance(duplicates, list):
        errors.append("duplicate_candidates must be an array")
        duplicates = []
    for index, candidate in enumerate(duplicates):
        if not isinstance(candidate, dict):
            errors.append(f"duplicate_candidates[{index}] must be an object")
            continue
        if not nonempty(candidate.get("id")):
            errors.append(f"duplicate_candidates[{index}].id must be a non-empty string")
        record_ids = candidate.get("record_ids")
        if not isinstance(record_ids, list) or len(record_ids) < 2 or not all(nonempty(item) for item in record_ids):
            errors.append(f"duplicate_candidates[{index}].record_ids must contain at least two IDs")
            record_ids = []
        if candidate.get("authoritative_record") not in record_ids:
            errors.append(f"duplicate_candidates[{index}].authoritative_record must reference a candidate record")
        confidence = candidate.get("confidence")
        if not isinstance(confidence, (int, float)) or isinstance(confidence, bool) or not 0 <= confidence <= 1:
            errors.append(f"duplicate_candidates[{index}].confidence must be between 0 and 1")
        if candidate.get("action") != "proposal-only":
            errors.append(f"duplicate_candidates[{index}].action must be proposal-only")
        review = candidate.get("review_status")
        if review not in REVIEWS:
            errors.append(f"duplicate_candidates[{index}].review_status must be one of {sorted(REVIEWS)}")
        else:
            duplicate_states.append(review)

    holds = data.get("legal_holds")
    active_holds: list[tuple[str, set[str]]] = []
    if not isinstance(holds, list):
        errors.append("legal_holds must be an array")
        holds = []
    for index, hold in enumerate(holds):
        if not isinstance(hold, dict):
            errors.append(f"legal_holds[{index}] must be an object")
            continue
        hold_id = hold.get("id")
        for field in ("id", "authority", "evidence"):
            if not nonempty(hold.get(field)):
                errors.append(f"legal_holds[{index}].{field} must be a non-empty string")
        covered = hold.get("record_class_ids")
        if not isinstance(covered, list) or not covered or any(item not in class_ids for item in covered):
            errors.append(f"legal_holds[{index}].record_class_ids must reference registered classes")
            covered = []
        hold_status = hold.get("status")
        if hold_status not in HOLD_STATUSES:
            errors.append(f"legal_holds[{index}].status must be one of {sorted(HOLD_STATUSES)}")
        elif hold_status == "active" and nonempty(hold_id):
            active_holds.append((hold_id, set(covered)))

    proposals = data.get("disposition_proposals")
    proposal_states: list[str] = []
    if not isinstance(proposals, list):
        errors.append("disposition_proposals must be an array")
        proposals = []
    for index, proposal in enumerate(proposals):
        if not isinstance(proposal, dict):
            errors.append(f"disposition_proposals[{index}] must be an object")
            continue
        proposal_id = proposal.get("id")
        for field in ("id", "evidence"):
            if not nonempty(proposal.get(field)):
                errors.append(f"disposition_proposals[{index}].{field} must be a non-empty string")
        class_id = proposal.get("record_class_id")
        if class_id not in class_ids:
            errors.append(f"disposition_proposals[{index}].record_class_id must reference a registered class")
        action = proposal.get("action")
        if action not in DISPOSITION_ACTIONS:
            errors.append(f"disposition_proposals[{index}].action must be one of {sorted(DISPOSITION_ACTIONS)}")
        count = proposal.get("affected_count")
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            errors.append(f"disposition_proposals[{index}].affected_count must be a non-negative integer")
        if not isinstance(proposal.get("legal_hold_checked"), bool):
            errors.append(f"disposition_proposals[{index}].legal_hold_checked must be a boolean")
        approval = proposal.get("approval_status")
        if approval not in REVIEWS:
            errors.append(f"disposition_proposals[{index}].approval_status must be one of {sorted(REVIEWS)}")
        else:
            proposal_states.append(approval)
        if action != "retain":
            for hold_id, covered in active_holds:
                if class_id in covered:
                    errors.append(f"active legal hold {hold_id} blocks disposition proposal {proposal_id}")

    permissions = data.get("permissions_plan")
    permission_states: list[str] = []
    if not isinstance(permissions, list):
        errors.append("permissions_plan must be an array")
        permissions = []
    for index, item in enumerate(permissions):
        if not isinstance(item, dict):
            errors.append(f"permissions_plan[{index}] must be an object")
            continue
        for field in ("id", "principal", "scope", "current_access", "target_access"):
            if not nonempty(item.get(field)):
                errors.append(f"permissions_plan[{index}].{field} must be a non-empty string")
        approval = item.get("approval_status")
        if approval not in REVIEWS:
            errors.append(f"permissions_plan[{index}].approval_status must be one of {sorted(REVIEWS)}")
        else:
            permission_states.append(approval)

    gates = data.get("gates")
    passed_gates: set[str] = set()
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
        if gate_status == "passed":
            passed_gates.add(name)
            if not nonempty(gate.get("evidence")):
                errors.append(f"gates[{index}].evidence is required for passed status")

    unknowns = data.get("unknowns")
    if not isinstance(unknowns, list):
        errors.append("unknowns must be an array")
        unknowns = []

    if status == "authorized-handoff":
        if not classes:
            errors.append("authorized-handoff requires at least one record class")
        if any(item not in {"approved", "not-required"} for item in retention_states):
            errors.append("authorized-handoff requires reviewed retention rules")
        if any(item == "pending" for item in duplicate_states + proposal_states + permission_states):
            errors.append("authorized-handoff cannot contain pending review decisions")
        if any(item.get("legal_hold_checked") is not True for item in proposals if isinstance(item, dict)):
            errors.append("authorized-handoff requires completed legal-hold checks")
        missing = REQUIRED_HANDOFF_GATES - passed_gates
        if missing:
            errors.append(f"authorized-handoff is missing passed gates: {sorted(missing)}")
        if unknowns:
            errors.append("authorized-handoff cannot contain unresolved unknowns")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Records Lifecycle Packet v1 JSON file.")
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
