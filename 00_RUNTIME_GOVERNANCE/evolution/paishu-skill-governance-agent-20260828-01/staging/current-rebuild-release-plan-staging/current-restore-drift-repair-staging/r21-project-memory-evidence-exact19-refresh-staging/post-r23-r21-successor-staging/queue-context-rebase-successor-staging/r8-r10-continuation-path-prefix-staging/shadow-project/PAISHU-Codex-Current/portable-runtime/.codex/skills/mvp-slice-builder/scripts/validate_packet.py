#!/usr/bin/env python3
"""Validate an mvp-slice-builder JSON packet."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


SHA256 = re.compile(r"^[0-9a-f]{64}$")
MODES = {"frame", "slice", "build", "red-blue", "refresh"}
RISK_TIERS = {"R0", "R1", "R2"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    return parser.parse_args()


def validate(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["root must be an object"]
    if data.get("schema_version") != "1.0":
        errors.append("schema_version must be 1.0")
    if data.get("mode") not in MODES:
        errors.append("mode is invalid")
    if data.get("risk_tier") not in RISK_TIERS:
        errors.append("risk_tier is invalid")
    source = data.get("source")
    if not isinstance(source, dict):
        errors.append("source must be an object")
    else:
        if not isinstance(source.get("name"), str) or not source["name"]:
            errors.append("source.name is required")
        if not isinstance(source.get("sha256"), str) or not SHA256.fullmatch(source["sha256"]):
            errors.append("source.sha256 must be lowercase SHA-256")
        if not isinstance(source.get("redactions"), int) or source["redactions"] < 0:
            errors.append("source.redactions must be a non-negative integer")
    for key in ("brief", "slice", "evals", "scope", "decision"):
        if not isinstance(data.get(key), dict):
            errors.append(f"{key} must be an object")
    brief = data.get("brief") if isinstance(data.get("brief"), dict) else {}
    for key in ("project_name", "target_user", "job_to_be_done", "proof_of_value"):
        if not isinstance(brief.get(key), str) or not brief[key].strip():
            errors.append(f"brief.{key} is required")
    evals = data.get("evals") if isinstance(data.get("evals"), dict) else {}
    for group in ("success", "failure", "edge"):
        cases = evals.get(group)
        if not isinstance(cases, list) or not cases:
            errors.append(f"evals.{group} requires at least one case")
            continue
        for index, case in enumerate(cases):
            if not isinstance(case, dict):
                errors.append(f"evals.{group}[{index}] must be an object")
                continue
            for key in ("id", "scenario", "expected", "evidence"):
                if not isinstance(case.get(key), str) or not case[key].strip():
                    errors.append(f"evals.{group}[{index}].{key} is required")
    protected = evals.get("protected_constraints")
    if not isinstance(protected, list) or not protected:
        errors.append("evals.protected_constraints requires at least one item")
    scope = data.get("scope") if isinstance(data.get("scope"), dict) else {}
    for bucket in ("now", "next", "later", "not_now"):
        if not isinstance(scope.get(bucket), list):
            errors.append(f"scope.{bucket} must be an array")
    if data.get("risk_tier") == "R2" and not isinstance(data.get("red_blue"), dict):
        errors.append("R2 packets require red_blue controls")
    serialized = json.dumps(data, ensure_ascii=False).lower()
    if "-----begin" in serialized or re.search(r"\bsk-[a-z0-9_-]{12,}", serialized):
        errors.append("packet appears to contain an unredacted secret")
    return errors


def main() -> int:
    args = parse_args()
    try:
        data = json.loads(args.packet.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    errors = validate(data)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
