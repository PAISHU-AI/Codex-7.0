#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


STATUSES = {"needs-input", "needs-review", "production-ready", "release-ready"}
GUEST_RELEASE = {"approved", "not-required", "pending", "denied"}
CLAIM_STATUSES = {"supported", "qualified", "unresolved", "rejected"}
RIGHTS = {"owned", "cleared", "pending", "denied"}
REVIEW_STATUSES = {"passed", "pending", "not-applicable"}
PRODUCTION_GATES = {"research", "rights"}
RELEASE_GATES = {"research", "rights", "editorial", "accessibility"}
RELEASE_ASSETS = {"transcript", "show-notes", "chapter-map"}


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["packet must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "podcast-production/v1":
        errors.append("schema_version must be podcast-production/v1")
    for field in ("show", "episode_id", "title", "objective", "audience", "format", "version", "approval_owner"):
        if not nonempty(data.get(field)):
            errors.append(f"{field} must be a non-empty string")
    duration = data.get("duration_minutes")
    if not number(duration) or duration <= 0:
        errors.append("duration_minutes must be a positive number")
        duration = 0
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")
    guest_release = data.get("guest_release")
    if guest_release not in GUEST_RELEASE:
        errors.append(f"guest_release must be one of {sorted(GUEST_RELEASE)}")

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

    claims = data.get("claims")
    claim_states: list[str] = []
    if not isinstance(claims, list):
        errors.append("claims must be an array")
        claims = []
    for index, claim in enumerate(claims):
        if not isinstance(claim, dict):
            errors.append(f"claims[{index}] must be an object")
            continue
        for field in ("id", "text"):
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

    segments = data.get("segments")
    previous_end = 0.0
    if not isinstance(segments, list):
        errors.append("segments must be an array")
        segments = []
    for index, segment in enumerate(segments):
        if not isinstance(segment, dict):
            errors.append(f"segments[{index}] must be an object")
            continue
        for field in ("id", "title", "owner"):
            if not nonempty(segment.get(field)):
                errors.append(f"segments[{index}].{field} must be a non-empty string")
        start = segment.get("start_min")
        end = segment.get("end_min")
        if not number(start) or not number(end) or start < 0 or end <= start or end > duration:
            errors.append(f"segments[{index}] must have 0 <= start_min < end_min <= duration_minutes")
            continue
        if float(start) < previous_end:
            errors.append(f"segments[{index}] overlaps the previous segment")
        previous_end = float(end)

    rights_items = data.get("rights_items")
    rights_states: list[str] = []
    if not isinstance(rights_items, list):
        errors.append("rights_items must be an array")
        rights_items = []
    for index, item in enumerate(rights_items):
        if not isinstance(item, dict):
            errors.append(f"rights_items[{index}] must be an object")
            continue
        for field in ("id", "asset", "use"):
            if not nonempty(item.get(field)):
                errors.append(f"rights_items[{index}].{field} must be a non-empty string")
        item_status = item.get("status")
        if item_status not in RIGHTS:
            errors.append(f"rights_items[{index}].status must be one of {sorted(RIGHTS)}")
        else:
            rights_states.append(item_status)

    chapters = data.get("chapters")
    previous_start = -1.0
    if not isinstance(chapters, list):
        errors.append("chapters must be an array")
        chapters = []
    for index, chapter in enumerate(chapters):
        if not isinstance(chapter, dict) or not nonempty(chapter.get("title")):
            errors.append(f"chapters[{index}] must contain a non-empty title")
            continue
        start = chapter.get("start_min")
        if not number(start) or start < 0 or start >= duration:
            errors.append(f"chapters[{index}].start_min must be within the episode duration")
            continue
        if float(start) < previous_start:
            errors.append("chapters must be ordered by start_min")
        previous_start = float(start)

    assets = data.get("assets")
    if not isinstance(assets, list):
        errors.append("assets must be an array")
        assets = []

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

    if status in {"production-ready", "release-ready"}:
        if guest_release not in {"approved", "not-required"}:
            errors.append("ready production packets require approved or not-required guest release")
        if len(sources) < 1 or len(segments) < 3 or len(rights_items) < 1:
            errors.append("ready production packets require sources, at least three segments, and rights items")
        if any(item in {"unresolved", "rejected"} for item in claim_states):
            errors.append("ready production packets cannot contain unresolved or rejected claims")
        if any(item in {"pending", "denied"} for item in rights_states):
            errors.append("ready production packets cannot contain pending or denied rights")
        missing = PRODUCTION_GATES - passed_gates
        if missing:
            errors.append(f"ready production packets are missing passed gates: {sorted(missing)}")
        if unknowns:
            errors.append("ready production packets cannot contain unresolved unknowns")
    if status == "release-ready":
        if RELEASE_ASSETS - set(assets):
            errors.append(f"release-ready packets require assets: {sorted(RELEASE_ASSETS)}")
        if not chapters:
            errors.append("release-ready packets require chapters")
        missing = RELEASE_GATES - passed_gates
        if missing:
            errors.append(f"release-ready packets are missing passed gates: {sorted(missing)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Podcast Production Packet v1 JSON file.")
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

