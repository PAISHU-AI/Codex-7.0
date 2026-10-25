#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


STATUSES = {"needs-input", "needs-review", "ready"}
RIGHTS = {"approved", "limited", "unknown"}


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["contract must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "brand-voice-contract/v1":
        errors.append("schema_version must be brand-voice-contract/v1")
    for field in ("brand", "scope", "version", "approval_owner"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            errors.append(f"{field} must be a non-empty string")
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")

    sources = data.get("approved_sources")
    source_ids: set[str] = set()
    rights_unknown = False
    if not isinstance(sources, list):
        errors.append("approved_sources must be an array")
        sources = []
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            errors.append(f"approved_sources[{index}] must be an object")
            continue
        source_id = source.get("id")
        if not isinstance(source_id, str) or not source_id.strip():
            errors.append(f"approved_sources[{index}].id must be a non-empty string")
        elif source_id in source_ids:
            errors.append(f"duplicate source id: {source_id}")
        else:
            source_ids.add(source_id)
        if not isinstance(source.get("reference"), str) or not source["reference"].strip():
            errors.append(f"approved_sources[{index}].reference must be a non-empty string")
        rights = source.get("rights_status")
        if rights not in RIGHTS:
            errors.append(f"approved_sources[{index}].rights_status must be one of {sorted(RIGHTS)}")
        rights_unknown = rights_unknown or rights == "unknown"

    invariants = data.get("core_invariants")
    if not isinstance(invariants, list):
        errors.append("core_invariants must be an array")
        invariants = []
    for index, invariant in enumerate(invariants):
        if not isinstance(invariant, dict):
            errors.append(f"core_invariants[{index}] must be an object")
            continue
        for field in ("id", "rule"):
            if not isinstance(invariant.get(field), str) or not invariant[field].strip():
                errors.append(f"core_invariants[{index}].{field} must be a non-empty string")
        linked = invariant.get("source_ids")
        if not isinstance(linked, list) or not linked:
            errors.append(f"core_invariants[{index}].source_ids must be a non-empty array")
        elif any(item not in source_ids for item in linked):
            errors.append(f"core_invariants[{index}] references an unknown source id")

    for field in ("channel_overlays", "forbidden_patterns", "holdout_tests", "unknowns"):
        if not isinstance(data.get(field), list):
            errors.append(f"{field} must be an array")

    scorecard = data.get("scorecard")
    if not isinstance(scorecard, list):
        errors.append("scorecard must be an array")
        scorecard = []
    total = 0.0
    for index, item in enumerate(scorecard):
        if not isinstance(item, dict):
            errors.append(f"scorecard[{index}] must be an object")
            continue
        weight = item.get("weight")
        if not isinstance(weight, (int, float)) or isinstance(weight, bool) or not 0 < weight <= 1:
            errors.append(f"scorecard[{index}].weight must be a number in (0, 1]")
        else:
            total += float(weight)
    if scorecard and abs(total - 1.0) > 1e-6:
        errors.append("scorecard weights must sum to 1.0")

    if status == "ready":
        if len(sources) < 2:
            errors.append("ready contracts require at least two approved sources")
        if len(invariants) < 3:
            errors.append("ready contracts require at least three core invariants")
        if len(data.get("holdout_tests", [])) < 2:
            errors.append("ready contracts require at least two holdout tests")
        if rights_unknown:
            errors.append("ready contracts cannot contain rights_status unknown")
        if not scorecard:
            errors.append("ready contracts require a scorecard")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Brand Voice Contract v1 JSON file.")
    parser.add_argument("contract", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.contract.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    errors = validate(payload)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

