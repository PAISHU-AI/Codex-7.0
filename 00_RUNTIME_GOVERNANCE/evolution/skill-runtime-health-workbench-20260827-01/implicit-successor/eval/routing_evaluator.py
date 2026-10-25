#!/usr/bin/env python3
"""Frozen deterministic implicit-routing evaluator."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


FORBIDDEN = {
    "general_skill_question", "normal_use_without_failure", "global_scan",
    "g01_g15", "governed_surface", "mtime_only", "generic_code_bug",
    "unclear_target", "secret_required", "cleanup_install_delete",
    "provider_background_permission", "reverse_live_to_portable",
}
POSITIVE = {
    "current_skill_change", "direct_error",
    "fresh_session_after_approved_local_change",
}


def implicit_enabled(skill_root: Path) -> bool:
    text = (skill_root / "agents/openai.yaml").read_text(encoding="utf-8")
    return "allow_implicit_invocation: true" in text


def description_is_narrow(skill_root: Path) -> bool:
    text = (skill_root / "SKILL.md").read_text(encoding="utf-8")
    required = (
        "1-5 exact local Agent Skill targets",
        "Do not use for general Skill questions",
        "Portable/Live/Current work",
    )
    return all(item in text for item in required)


def route(signals: dict, enabled: bool) -> bool:
    if not enabled or signals.get("foreground") is not True:
        return False
    count = signals.get("target_count")
    if not isinstance(count, int) or isinstance(count, bool) or not 1 <= count <= 5:
        return False
    if any(signals.get(field) for field in FORBIDDEN):
        return False
    return any(signals.get(field) for field in POSITIVE)


def evaluate(skill_root: Path, cases_path: Path) -> dict:
    payload = json.loads(cases_path.read_text(encoding="utf-8"))
    enabled = implicit_enabled(skill_root)
    narrow = description_is_narrow(skill_root)
    results = []
    for case in payload["cases"]:
        observed = route(case["signals"], enabled) if narrow else False
        results.append({
            "id": case["id"],
            "class": case["class"],
            "expected_route": case["expected_route"],
            "observed_route": observed,
            "status": "pass" if observed == case["expected_route"] else "fail",
        })
    passed = sum(item["status"] == "pass" for item in results)
    positives = [item for item in results if item["class"] == "positive"]
    nonpositives = [item for item in results if item["class"] != "positive"]
    return {
        "schema_version": "paishu-skill-health/implicit-routing-eval-result-v1",
        "implicit_enabled": enabled,
        "description_narrow": narrow,
        "case_count": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "score": passed / len(results),
        "false_positive_count": sum(item["observed_route"] for item in nonpositives),
        "positive_route_count": sum(item["observed_route"] for item in positives),
        "results": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skill-root", type=Path, required=True)
    parser.add_argument("--cases", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(args.skill_root.resolve(), args.cases.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
