#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


AUDIT_STATUSES = {"needs-input", "complete"}
DECISIONS = {"pass", "revise", "block"}
SOURCE_CLASSES = {"primary", "official", "user-provided", "secondary", "commentary"}
CLAIM_TYPES = {"fact", "quote", "interpretation", "recommendation", "example"}
RISKS = {"low", "medium", "high"}
VERDICTS = {"supported", "qualified", "unsupported", "unverifiable", "not-applicable"}


def non_empty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["audit must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "content-evidence-audit/v1":
        errors.append("schema_version must be content-evidence-audit/v1")
    for field in ("artifact_id", "scope", "recheck_trigger"):
        if not non_empty_string(data.get(field)):
            errors.append(f"{field} must be a non-empty string")
    audit_status = data.get("audit_status")
    decision = data.get("release_decision")
    if audit_status not in AUDIT_STATUSES:
        errors.append(f"audit_status must be one of {sorted(AUDIT_STATUSES)}")
    if decision not in DECISIONS:
        errors.append(f"release_decision must be one of {sorted(DECISIONS)}")

    sources = data.get("sources")
    source_ids: set[str] = set()
    if not isinstance(sources, list):
        errors.append("sources must be an array")
        sources = []
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            errors.append(f"sources[{index}] must be an object")
            continue
        source_id = source.get("id")
        if not non_empty_string(source_id):
            errors.append(f"sources[{index}].id must be a non-empty string")
        elif source_id in source_ids:
            errors.append(f"duplicate source id: {source_id}")
        else:
            source_ids.add(source_id)
        if not non_empty_string(source.get("reference")):
            errors.append(f"sources[{index}].reference must be a non-empty string")
        if source.get("source_class") not in SOURCE_CLASSES:
            errors.append(f"sources[{index}].source_class must be one of {sorted(SOURCE_CLASSES)}")
        if not non_empty_string(source.get("last_checked")):
            errors.append(f"sources[{index}].last_checked must be a non-empty string")

    claims = data.get("claims")
    claim_ids: set[str] = set()
    material_nonpassing = False
    if not isinstance(claims, list):
        errors.append("claims must be an array")
        claims = []
    for index, claim in enumerate(claims):
        if not isinstance(claim, dict):
            errors.append(f"claims[{index}] must be an object")
            continue
        claim_id = claim.get("id")
        if not non_empty_string(claim_id):
            errors.append(f"claims[{index}].id must be a non-empty string")
        elif claim_id in claim_ids:
            errors.append(f"duplicate claim id: {claim_id}")
        else:
            claim_ids.add(claim_id)
        if not non_empty_string(claim.get("text")):
            errors.append(f"claims[{index}].text must be a non-empty string")
        if claim.get("claim_type") not in CLAIM_TYPES:
            errors.append(f"claims[{index}].claim_type must be one of {sorted(CLAIM_TYPES)}")
        if claim.get("risk") not in RISKS:
            errors.append(f"claims[{index}].risk must be one of {sorted(RISKS)}")
        verdict = claim.get("verdict")
        if verdict not in VERDICTS:
            errors.append(f"claims[{index}].verdict must be one of {sorted(VERDICTS)}")
        material_nonpassing = material_nonpassing or verdict in {"unsupported", "unverifiable"}
        linked = claim.get("source_ids")
        if not isinstance(linked, list):
            errors.append(f"claims[{index}].source_ids must be an array")
            linked = []
        if any(item not in source_ids for item in linked):
            errors.append(f"claims[{index}] references an unknown source id")
        if verdict in {"supported", "qualified"} and claim.get("claim_type") in {"fact", "quote"} and not linked:
            errors.append(f"claims[{index}] needs source_ids for a supported factual or quoted claim")
        if verdict == "qualified" and not non_empty_string(claim.get("replacement")):
            errors.append(f"claims[{index}].replacement is required for a qualified verdict")

    for field in ("blockers", "unresolved", "required_expert_reviews"):
        if not isinstance(data.get(field), list):
            errors.append(f"{field} must be an array")

    if audit_status == "complete" and not claims:
        errors.append("complete audits require at least one claim")
    if decision == "pass":
        if material_nonpassing:
            errors.append("pass decisions cannot contain unsupported or unverifiable claims")
        if data.get("blockers"):
            errors.append("pass decisions cannot contain blockers")
        if data.get("unresolved"):
            errors.append("pass decisions cannot contain unresolved items")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Content Evidence Audit v1 JSON file.")
    parser.add_argument("audit", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.audit.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    errors = validate(payload)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

