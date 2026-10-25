#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


STATUSES = {"needs-input", "needs-author-decision", "editorial-ready", "production-ready"}
STAGES = {"developmental", "continuity", "line", "copy", "proof", "production-handoff"}
LEVELS = {"developmental", "line", "copy", "proof"}
SEVERITIES = {"blocker", "major", "minor", "note"}
DECISIONS = {"pending", "accepted", "rejected", "not-required"}
CONTINUITY = {"resolved", "unresolved", "needs-author"}
PERMISSIONS = {"approved", "pending", "denied", "not-required"}
GATE_STATUSES = {"passed", "pending", "blocked", "not-applicable"}
REQUIRED_PRODUCTION_GATES = {"author-approval", "permissions", "final-proof", "production-handoff"}


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["packet must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "book-manuscript/v1":
        errors.append("schema_version must be book-manuscript/v1")
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")

    manuscript = data.get("manuscript")
    if not isinstance(manuscript, dict):
        errors.append("manuscript must be an object")
        manuscript = {}
    for field in ("id", "title", "version", "source_hash", "genre", "audience", "owner"):
        if not nonempty(manuscript.get(field)):
            errors.append(f"manuscript.{field} must be a non-empty string")
    if manuscript.get("stage") not in STAGES:
        errors.append(f"manuscript.stage must be one of {sorted(STAGES)}")

    chapters = data.get("chapters")
    chapter_ids: set[str] = set()
    chapter_orders: set[int] = set()
    if not isinstance(chapters, list):
        errors.append("chapters must be an array")
        chapters = []
    for index, chapter in enumerate(chapters):
        if not isinstance(chapter, dict):
            errors.append(f"chapters[{index}] must be an object")
            continue
        chapter_id = chapter.get("id")
        if not nonempty(chapter_id):
            errors.append(f"chapters[{index}].id must be a non-empty string")
        elif chapter_id in chapter_ids:
            errors.append(f"duplicate chapter id: {chapter_id}")
        else:
            chapter_ids.add(chapter_id)
        order = chapter.get("order")
        if not isinstance(order, int) or isinstance(order, bool) or order < 1:
            errors.append(f"chapters[{index}].order must be a positive integer")
        elif order in chapter_orders:
            errors.append(f"duplicate chapter order: {order}")
        else:
            chapter_orders.add(order)
        for field in ("title", "summary", "purpose"):
            if not nonempty(chapter.get(field)):
                errors.append(f"chapters[{index}].{field} must be a non-empty string")

    findings = data.get("editorial_findings")
    finding_ids: set[str] = set()
    finding_states: list[tuple[str, str, str]] = []
    if not isinstance(findings, list):
        errors.append("editorial_findings must be an array")
        findings = []
    for index, finding in enumerate(findings):
        if not isinstance(finding, dict):
            errors.append(f"editorial_findings[{index}] must be an object")
            continue
        finding_id = finding.get("id")
        if not nonempty(finding_id):
            errors.append(f"editorial_findings[{index}].id must be a non-empty string")
        elif finding_id in finding_ids:
            errors.append(f"duplicate finding id: {finding_id}")
        else:
            finding_ids.add(finding_id)
        for field in ("location", "issue", "recommendation"):
            if not nonempty(finding.get(field)):
                errors.append(f"editorial_findings[{index}].{field} must be a non-empty string")
        level = finding.get("level")
        severity = finding.get("severity")
        decision = finding.get("author_decision")
        if level not in LEVELS:
            errors.append(f"editorial_findings[{index}].level must be one of {sorted(LEVELS)}")
        if severity not in SEVERITIES:
            errors.append(f"editorial_findings[{index}].severity must be one of {sorted(SEVERITIES)}")
        if decision not in DECISIONS:
            errors.append(f"editorial_findings[{index}].author_decision must be one of {sorted(DECISIONS)}")
        if level in LEVELS and severity in SEVERITIES and decision in DECISIONS:
            finding_states.append((level, severity, decision))

    continuity = data.get("continuity_ledger")
    continuity_states: list[str] = []
    if not isinstance(continuity, list):
        errors.append("continuity_ledger must be an array")
        continuity = []
    for index, item in enumerate(continuity):
        if not isinstance(item, dict):
            errors.append(f"continuity_ledger[{index}] must be an object")
            continue
        for field in ("id", "category", "statement"):
            if not nonempty(item.get(field)):
                errors.append(f"continuity_ledger[{index}].{field} must be a non-empty string")
        locations = item.get("locations")
        if not isinstance(locations, list) or not locations or not all(nonempty(value) for value in locations):
            errors.append(f"continuity_ledger[{index}].locations must be a non-empty string array")
        item_status = item.get("status")
        if item_status not in CONTINUITY:
            errors.append(f"continuity_ledger[{index}].status must be one of {sorted(CONTINUITY)}")
        else:
            continuity_states.append(item_status)

    changes = data.get("change_ledger")
    unapproved_applied = False
    if not isinstance(changes, list):
        errors.append("change_ledger must be an array")
        changes = []
    for index, change in enumerate(changes):
        if not isinstance(change, dict):
            errors.append(f"change_ledger[{index}] must be an object")
            continue
        for field in ("id", "action"):
            if not nonempty(change.get(field)):
                errors.append(f"change_ledger[{index}].{field} must be a non-empty string")
        if change.get("finding_id") not in finding_ids:
            errors.append(f"change_ledger[{index}].finding_id must reference an editorial finding")
        level = change.get("level")
        if level not in LEVELS:
            errors.append(f"change_ledger[{index}].level must be one of {sorted(LEVELS)}")
        applied = change.get("applied")
        if not isinstance(applied, bool):
            errors.append(f"change_ledger[{index}].applied must be a boolean")
        decision = change.get("author_decision")
        if decision not in DECISIONS:
            errors.append(f"change_ledger[{index}].author_decision must be one of {sorted(DECISIONS)}")
        if applied is True and level in {"developmental", "line"} and decision != "accepted":
            unapproved_applied = True

    style_sheet = data.get("style_sheet")
    if not isinstance(style_sheet, dict):
        errors.append("style_sheet must be an object")
        style_sheet = {}
    if not nonempty(style_sheet.get("house_style")):
        errors.append("style_sheet.house_style must be a non-empty string")
    for field in ("terms", "names", "decisions"):
        if not isinstance(style_sheet.get(field), list):
            errors.append(f"style_sheet.{field} must be an array")

    permissions = data.get("permissions")
    permission_states: list[str] = []
    if not isinstance(permissions, list):
        errors.append("permissions must be an array")
        permissions = []
    for index, item in enumerate(permissions):
        if not isinstance(item, dict):
            errors.append(f"permissions[{index}] must be an object")
            continue
        for field in ("id", "asset"):
            if not nonempty(item.get(field)):
                errors.append(f"permissions[{index}].{field} must be a non-empty string")
        item_status = item.get("status")
        if item_status not in PERMISSIONS:
            errors.append(f"permissions[{index}].status must be one of {sorted(PERMISSIONS)}")
        else:
            permission_states.append(item_status)

    handoff = data.get("production_handoff")
    if not isinstance(handoff, dict):
        errors.append("production_handoff must be an object")
        handoff = {}
    if not isinstance(handoff.get("index_required"), bool):
        errors.append("production_handoff.index_required must be a boolean")
    if handoff.get("final_proof_status") not in {"pending", "passed", "failed"}:
        errors.append("production_handoff.final_proof_status must be pending, passed, or failed")
    if not nonempty(handoff.get("receiving_owner")):
        errors.append("production_handoff.receiving_owner must be a non-empty string")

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

    pending_decision = any(decision == "pending" for _, _, decision in finding_states)
    needs_author = "needs-author" in continuity_states
    if status == "needs-author-decision" and not (pending_decision or needs_author):
        errors.append("needs-author-decision status requires a pending finding or continuity decision")
    if unapproved_applied:
        errors.append("developmental or line changes cannot be applied without accepted author decisions")
    if status == "production-ready":
        if not chapters:
            errors.append("production-ready packets require a chapter map")
        if any(severity == "blocker" or decision == "pending" for _, severity, decision in finding_states):
            errors.append("production-ready packets cannot contain blocker findings or pending decisions")
        if any(item != "resolved" for item in continuity_states):
            errors.append("production-ready packets cannot contain unresolved continuity items")
        if any(item not in {"approved", "not-required"} for item in permission_states):
            errors.append("production-ready packets cannot contain pending or denied permissions")
        if handoff.get("final_proof_status") != "passed":
            errors.append("production-ready packets require a passed final proof")
        missing = REQUIRED_PRODUCTION_GATES - passed_gates
        if missing:
            errors.append(f"production-ready packets are missing passed gates: {sorted(missing)}")
        if unknowns:
            errors.append("production-ready packets cannot contain unresolved unknowns")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Book Manuscript Editing Packet v1 JSON file.")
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
