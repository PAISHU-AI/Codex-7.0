#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


MODES = {"MICRO", "SHORT", "MEDIUM", "COMPRESS", "REWRITE", "DIAGNOSE"}
REQUIRED_STRINGS = {"topic", "central_proposition", "audience", "desired_effect"}


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["brief must be a JSON object"]
    errors: list[str] = []
    mode = data.get("mode")
    if mode not in MODES:
        errors.append(f"mode must be one of {sorted(MODES)}")
    for field in REQUIRED_STRINGS:
        if not isinstance(data.get(field), str) or not data[field].strip():
            errors.append(f"{field} must be a non-empty string")
    target = data.get("target_characters")
    if not isinstance(target, int) or target < 50:
        errors.append("target_characters must be an integer >= 50")
    elif mode in {"MICRO", "SHORT", "MEDIUM"} and target > 2500:
        errors.append("target above 2500 must route to master-voice-writer")
    for field in ("source_facts", "constraints", "prohibited_claims"):
        if not isinstance(data.get(field), list):
            errors.append(f"{field} must be an array")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a compact article brief.")
    parser.add_argument("brief", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.brief.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    errors = validate(data)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

