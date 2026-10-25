#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


STATUSES = {"needs-input", "needs-review", "ready"}
TREATMENTS = {"locked", "adapted", "recreated"}
CLAIM_STATUSES = {"equivalent", "qualified", "blocked"}
TERM_STATUSES = {"approved", "pending"}
DELTA_KINDS = {"intentional", "unresolved"}
REVIEW_STATUSES = {"passed", "pending", "not-applicable"}
REQUIRED_READY_GATES = {"language", "brand"}


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["packet must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "transcreation-governance/v1":
        errors.append("schema_version must be transcreation-governance/v1")
    for field in ("project_id", "source_locale", "target_locale", "market", "channel", "version", "approval_owner"):
        if not nonempty(data.get(field)):
            errors.append(f"{field} must be a non-empty string")
    if data.get("source_locale") == data.get("target_locale") and nonempty(data.get("source_locale")):
        errors.append("source_locale and target_locale must differ")
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")

    sources = data.get("approved_sources")
    source_ids: set[str] = set()
    if not isinstance(sources, list):
        errors.append("approved_sources must be an array")
        sources = []
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            errors.append(f"approved_sources[{index}] must be an object")
            continue
        source_id = source.get("id")
        if not nonempty(source_id):
            errors.append(f"approved_sources[{index}].id must be a non-empty string")
        elif source_id in source_ids:
            errors.append(f"duplicate source id: {source_id}")
        else:
            source_ids.add(source_id)
        if not nonempty(source.get("reference")):
            errors.append(f"approved_sources[{index}].reference must be a non-empty string")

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
        for field in ("source_wording", "target_wording"):
            if not nonempty(claim.get(field)):
                errors.append(f"claims[{index}].{field} must be a non-empty string")
        claim_status = claim.get("status")
        if claim_status not in CLAIM_STATUSES:
            errors.append(f"claims[{index}].status must be one of {sorted(CLAIM_STATUSES)}")
        else:
            claim_states.append(claim_status)
        linked = claim.get("source_ids")
        if not isinstance(linked, list) or not linked or any(source not in source_ids for source in linked):
            errors.append(f"claims[{index}].source_ids must reference registered sources")

    units = data.get("units")
    unit_ids: set[str] = set()
    if not isinstance(units, list):
        errors.append("units must be an array")
        units = []
    for index, unit in enumerate(units):
        if not isinstance(unit, dict):
            errors.append(f"units[{index}] must be an object")
            continue
        unit_id = unit.get("id")
        if not nonempty(unit_id):
            errors.append(f"units[{index}].id must be a non-empty string")
        elif unit_id in unit_ids:
            errors.append(f"duplicate unit id: {unit_id}")
        else:
            unit_ids.add(unit_id)
        for field in ("source_text", "target_text"):
            if not nonempty(unit.get(field)):
                errors.append(f"units[{index}].{field} must be a non-empty string")
        if unit.get("treatment") not in TREATMENTS:
            errors.append(f"units[{index}].treatment must be one of {sorted(TREATMENTS)}")
        linked_claims = unit.get("claim_ids")
        if not isinstance(linked_claims, list):
            errors.append(f"units[{index}].claim_ids must be an array")
        elif any(claim not in claim_ids for claim in linked_claims):
            errors.append(f"units[{index}] references an unknown claim id")

    glossary = data.get("glossary")
    term_states: list[str] = []
    if not isinstance(glossary, list):
        errors.append("glossary must be an array")
        glossary = []
    for index, term in enumerate(glossary):
        if not isinstance(term, dict):
            errors.append(f"glossary[{index}] must be an object")
            continue
        for field in ("source_term", "target_term"):
            if not nonempty(term.get(field)):
                errors.append(f"glossary[{index}].{field} must be a non-empty string")
        term_status = term.get("status")
        if term_status not in TERM_STATUSES:
            errors.append(f"glossary[{index}].status must be one of {sorted(TERM_STATUSES)}")
        else:
            term_states.append(term_status)

    deltas = data.get("deltas")
    delta_states: list[str] = []
    if not isinstance(deltas, list):
        errors.append("deltas must be an array")
        deltas = []
    for index, delta in enumerate(deltas):
        if not isinstance(delta, dict):
            errors.append(f"deltas[{index}] must be an object")
            continue
        if delta.get("unit_id") not in unit_ids:
            errors.append(f"deltas[{index}].unit_id must reference a registered unit")
        kind = delta.get("kind")
        if kind not in DELTA_KINDS:
            errors.append(f"deltas[{index}].kind must be one of {sorted(DELTA_KINDS)}")
        else:
            delta_states.append(kind)
        if not nonempty(delta.get("rationale")):
            errors.append(f"deltas[{index}].rationale must be a non-empty string")
        if kind == "intentional" and not nonempty(delta.get("approved_by")):
            errors.append(f"deltas[{index}].approved_by is required for intentional deltas")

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
        if not sources or not units or not glossary:
            errors.append("ready packets require approved sources, units, and glossary entries")
        if "blocked" in claim_states:
            errors.append("ready packets cannot contain blocked claims")
        if "pending" in term_states:
            errors.append("ready packets cannot contain pending glossary entries")
        if "unresolved" in delta_states:
            errors.append("ready packets cannot contain unresolved semantic deltas")
        missing_gates = REQUIRED_READY_GATES - passed_gates
        if missing_gates:
            errors.append(f"ready packets are missing passed review gates: {sorted(missing_gates)}")
        if unknowns:
            errors.append("ready packets cannot contain unresolved unknowns")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Multilingual Transcreation Packet v1 JSON file.")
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

