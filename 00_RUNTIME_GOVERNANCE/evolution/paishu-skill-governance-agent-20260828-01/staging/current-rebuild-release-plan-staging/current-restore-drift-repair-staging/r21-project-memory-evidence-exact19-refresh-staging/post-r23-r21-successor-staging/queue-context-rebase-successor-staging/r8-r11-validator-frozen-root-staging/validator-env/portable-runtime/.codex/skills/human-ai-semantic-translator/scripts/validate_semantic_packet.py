#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


MODES = {"H2M", "M2H", "TERM", "ROUNDTRIP"}
RISK_LEVELS = {"low", "medium", "high"}
TRANSLATION_FIELDS = {
    "objective",
    "context",
    "inputs",
    "constraints",
    "required_process",
    "output_contract",
    "acceptance_criteria",
    "non_goals",
}
COMPLETION_FIELDS = {"explicit", "inferred", "branches", "unknowns"}


def validate(data: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["packet must be a JSON object"]
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if data.get("mode") not in MODES:
        errors.append(f"mode must be one of {sorted(MODES)}")
    if not isinstance(data.get("domains"), list) or not data.get("domains"):
        errors.append("domains must be a non-empty array")
    for field in ("source_summary", "target_audience"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            errors.append(f"{field} must be a non-empty string")

    translation = data.get("translation")
    if not isinstance(translation, dict):
        errors.append("translation must be an object")
    else:
        missing = sorted(TRANSLATION_FIELDS - set(translation))
        if missing:
            errors.append(f"translation missing fields: {', '.join(missing)}")
        if not isinstance(translation.get("objective"), str) or not translation.get("objective", "").strip():
            errors.append("translation.objective must be a non-empty string")
        for field in TRANSLATION_FIELDS - {"objective"}:
            if field in translation and not isinstance(translation[field], list):
                errors.append(f"translation.{field} must be an array")

    completion = data.get("completion")
    if not isinstance(completion, dict):
        errors.append("completion must be an object")
    else:
        missing = sorted(COMPLETION_FIELDS - set(completion))
        if missing:
            errors.append(f"completion missing fields: {', '.join(missing)}")
        for field in COMPLETION_FIELDS:
            if field in completion and not isinstance(completion[field], list):
                errors.append(f"completion.{field} must be an array")

    risk = data.get("risk")
    if not isinstance(risk, dict):
        errors.append("risk must be an object")
    else:
        level = risk.get("level")
        if level not in RISK_LEVELS:
            errors.append(f"risk.level must be one of {sorted(RISK_LEVELS)}")
        if not isinstance(risk.get("requires_confirmation"), bool):
            errors.append("risk.requires_confirmation must be boolean")
        if not isinstance(risk.get("reasons"), list):
            errors.append("risk.reasons must be an array")
        if level == "high" and risk.get("requires_confirmation") is not True:
            errors.append("high risk requires confirmation")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Human-AI semantic translation packet.")
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.packet.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    errors = validate(data)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())

