#!/usr/bin/env python3
"""Validate the deterministic annotation invariants without third-party packages."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _region_errors(region: object, width: int, height: int, label: str) -> list[str]:
    if not isinstance(region, dict):
        return [f"{label} must be an object"]
    values = [region.get(key) for key in ("x", "y", "width", "height")]
    if not all(isinstance(value, int) and not isinstance(value, bool) for value in values):
        return [f"{label} coordinates must be integers"]
    x, y, rw, rh = values
    errors = []
    if x < 0 or y < 0 or rw <= 0 or rh <= 0:
        errors.append(f"{label} must be positive and non-negative at origin")
    if x + rw > width or y + rh > height:
        errors.append(f"{label} exceeds canvas")
    return errors


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["root must be an object"]
    errors: list[str] = []
    canvas = data.get("canvas")
    if not isinstance(canvas, dict) or not _positive_int(canvas.get("width")) or not _positive_int(canvas.get("height")):
        return ["canvas width and height must be positive integers"]
    width, height = canvas["width"], canvas["height"]
    duration = data.get("sceneDurationMs")
    if not _positive_int(duration):
        errors.append("sceneDurationMs must be a positive integer")
        duration = 0
    elements = data.get("elements")
    if not isinstance(elements, list) or not elements:
        return errors + ["elements must be a non-empty array"]
    ids: set[str] = set()
    prior_end = 0
    for index, element in enumerate(elements, 1):
        prefix = f"elements[{index - 1}]"
        if not isinstance(element, dict):
            errors.append(f"{prefix} must be an object")
            continue
        element_id = element.get("id")
        if not isinstance(element_id, str) or not element_id.strip():
            errors.append(f"{prefix}.id must be non-empty")
        elif element_id in ids:
            errors.append(f"{prefix}.id is duplicated")
        else:
            ids.add(element_id)
        if element.get("sequence") != index:
            errors.append(f"{prefix}.sequence must equal {index}")
        for field in ("narrativeRole", "subtitle"):
            if not isinstance(element.get(field), str) or not element[field].strip():
                errors.append(f"{prefix}.{field} must be non-empty")
        errors.extend(_region_errors(element.get("region"), width, height, f"{prefix}.region"))
        reveal = element.get("reveal")
        if not isinstance(reveal, dict):
            errors.append(f"{prefix}.reveal must be an object")
            continue
        start, span = reveal.get("startMs"), reveal.get("durationMs")
        if not isinstance(start, int) or isinstance(start, bool) or start < 0:
            errors.append(f"{prefix}.reveal.startMs must be a non-negative integer")
            continue
        if not _positive_int(span):
            errors.append(f"{prefix}.reveal.durationMs must be a positive integer")
            continue
        if start < prior_end:
            errors.append(f"{prefix}.reveal overlaps the previous reveal")
        prior_end = start + span
        if duration and prior_end > duration:
            errors.append(f"{prefix}.reveal ends after the scene")
        protected = reveal.get("protectedRegions", [])
        if not isinstance(protected, list):
            errors.append(f"{prefix}.reveal.protectedRegions must be an array")
        else:
            for protected_index, region in enumerate(protected):
                errors.extend(_region_errors(region, width, height, f"{prefix}.protectedRegions[{protected_index}]"))
    if duration and prior_end + 500 > duration:
        errors.append("scene must retain at least 500 ms after the final reveal")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("annotation")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.annotation).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    errors = validate(data)
    result = {"schema": "paihang-whiteboard-annotation-validation/v1", "valid": not errors, "errors": errors}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
