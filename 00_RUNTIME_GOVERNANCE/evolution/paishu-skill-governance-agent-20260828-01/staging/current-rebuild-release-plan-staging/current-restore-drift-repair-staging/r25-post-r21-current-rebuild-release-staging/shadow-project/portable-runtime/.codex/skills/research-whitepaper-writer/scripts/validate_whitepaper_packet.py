#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


STATUSES = {"needs-input", "needs-review", "ready"}
SOURCE_TYPES = {"primary", "official", "internal", "secondary", "commentary"}
CLAIM_STATUSES = {"supported", "qualified", "unresolved", "rejected"}
REVIEW_STATUSES = {"passed", "pending", "not-applicable"}
REQUIRED_SECTIONS = {"executive-summary", "method", "findings", "limitations", "conclusion"}
REQUIRED_READY_GATES = {"evidence", "subject-matter", "editorial"}


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["packet must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "research-whitepaper/v1":
        errors.append("schema_version must be research-whitepaper/v1")
    for field in ("title", "research_question", "audience", "scope", "version", "approval_owner"):
        if not nonempty(data.get(field)):
            errors.append(f"{field} must be a non-empty string")
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")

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
        if not nonempty(source_id):
            errors.append(f"sources[{index}].id must be a non-empty string")
        elif source_id in source_ids:
            errors.append(f"duplicate source id: {source_id}")
        else:
            source_ids.add(source_id)
        if not nonempty(source.get("reference")):
            errors.append(f"sources[{index}].reference must be a non-empty string")
        if source.get("source_type") not in SOURCE_TYPES:
            errors.append(f"sources[{index}].source_type must be one of {sorted(SOURCE_TYPES)}")

    claims = data.get("claims")
    claim_ids: set[str] = set()
    claim_states: list[str] = []
    if not isinstance(claims, list):
        errors.append("claims must be an array")
        claims = []
    for index, claim in enumerate(claims):
        if not isinstance(claim, dict):
            errors.append(f"claims[{index}] must be an object")
            continue
        claim_id = claim.get("id")
        if not nonempty(claim_id):
            errors.append(f"claims[{index}].id must be a non-empty string")
        elif claim_id in claim_ids:
            errors.append(f"duplicate claim id: {claim_id}")
        else:
            claim_ids.add(claim_id)
        for field in ("text", "section_id"):
            if not nonempty(claim.get(field)):
                errors.append(f"claims[{index}].{field} must be a non-empty string")
        claim_status = claim.get("status")
        if claim_status not in CLAIM_STATUSES:
            errors.append(f"claims[{index}].status must be one of {sorted(CLAIM_STATUSES)}")
        else:
            claim_states.append(claim_status)
        linked = claim.get("source_ids")
        if not isinstance(linked, list) or not linked:
            errors.append(f"claims[{index}].source_ids must be a non-empty array")
        elif any(item not in source_ids for item in linked):
            errors.append(f"claims[{index}] references an unknown source id")

    methodology = data.get("methodology")
    if not isinstance(methodology, dict):
        errors.append("methodology must be an object")
        methodology = {}
    if not nonempty(methodology.get("approach")):
        errors.append("methodology.approach must be a non-empty string")
    for field in ("inclusion_criteria", "exclusion_criteria", "limitations"):
        if not isinstance(methodology.get(field), list):
            errors.append(f"methodology.{field} must be an array")

    sections = data.get("sections")
    section_ids: set[str] = set()
    if not isinstance(sections, list):
        errors.append("sections must be an array")
        sections = []
    for index, section in enumerate(sections):
        if not isinstance(section, dict) or not nonempty(section.get("id")) or not nonempty(section.get("title")):
            errors.append(f"sections[{index}] must contain non-empty id and title")
            continue
        section_ids.add(section["id"])
    missing_sections = REQUIRED_SECTIONS - section_ids

    figures = data.get("figures")
    if not isinstance(figures, list):
        errors.append("figures must be an array")

    reviews = data.get("reviews")
    passed_gates: set[str] = set()
    if not isinstance(reviews, list):
        errors.append("reviews must be an array")
        reviews = []
    for index, review in enumerate(reviews):
        if not isinstance(review, dict):
            errors.append(f"reviews[{index}] must be an object")
            continue
        gate = review.get("gate")
        review_status = review.get("status")
        if not nonempty(gate):
            errors.append(f"reviews[{index}].gate must be a non-empty string")
        if review_status not in REVIEW_STATUSES:
            errors.append(f"reviews[{index}].status must be one of {sorted(REVIEW_STATUSES)}")
        if review_status == "passed":
            passed_gates.add(gate)
            if not nonempty(review.get("evidence")):
                errors.append(f"reviews[{index}].evidence is required for passed status")

    unknowns = data.get("unknowns")
    if not isinstance(unknowns, list):
        errors.append("unknowns must be an array")
        unknowns = []

    if status == "ready":
        if len(sources) < 2:
            errors.append("ready packets require at least two sources")
        if len(claims) < 3:
            errors.append("ready packets require at least three claims")
        if any(item in {"unresolved", "rejected"} for item in claim_states):
            errors.append("ready packets cannot contain unresolved or rejected claims")
        if missing_sections:
            errors.append(f"ready packets are missing required sections: {sorted(missing_sections)}")
        if not methodology.get("limitations"):
            errors.append("ready packets require at least one stated limitation")
        missing_gates = REQUIRED_READY_GATES - passed_gates
        if missing_gates:
            errors.append(f"ready packets are missing passed review gates: {sorted(missing_gates)}")
        if unknowns:
            errors.append("ready packets cannot contain unresolved unknowns")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Research Whitepaper Packet v1 JSON file.")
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

