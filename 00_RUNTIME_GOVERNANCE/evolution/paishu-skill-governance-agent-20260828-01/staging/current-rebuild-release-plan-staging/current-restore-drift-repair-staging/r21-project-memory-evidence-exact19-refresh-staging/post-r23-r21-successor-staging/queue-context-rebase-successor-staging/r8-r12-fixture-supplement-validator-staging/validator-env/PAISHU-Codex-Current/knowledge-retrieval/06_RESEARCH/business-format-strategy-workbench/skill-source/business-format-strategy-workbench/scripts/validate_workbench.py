#!/usr/bin/env python3
"""Validate packaged workbench references without network or external dependencies."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path


EXPECTED = Counter({
    "retail": 2,
    "food-service": 2,
    "ecommerce": 2,
    "travel-and-experiences": 2,
    "services": 2,
    "health": 2,
})


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    refs = root / "references"
    registry = json.loads((refs / "source-registry.json").read_text(encoding="utf-8"))
    public = json.loads((refs / "public-case-corpus.json").read_text(encoding="utf-8"))
    synthetic = json.loads((refs / "synthetic-boundary-cases.json").read_text(encoding="utf-8"))
    errors: list[str] = []
    sources = {item["source_id"]: item for item in registry["sources"]}
    cases = public["cases"]
    if len(cases) != 12 or Counter(item["industry"] for item in cases) != EXPECTED:
        errors.append("public corpus must contain two cases for each of six industries")
    if len(synthetic["cases"]) != 12 or synthetic.get("evidence_level") != "E0":
        errors.append("synthetic corpus must contain twelve E0 cases")
    for case in cases:
        source = sources.get(case["source_id"])
        if not source or source.get("url") != case.get("url"):
            errors.append(f"source mapping failed: {case['case_id']}")
        if case.get("evidence_level") != "E2":
            errors.append(f"public case is not E2: {case['case_id']}")
    health = [item for item in cases if item["industry"] == "health"]
    if len(health) != 2 or any("个人健康数据" not in item["forbidden_inference"] for item in health):
        errors.append("health privacy boundary missing")
    skill = (root / "SKILL.md").read_text(encoding="utf-8")
    for token in ("PUBLIC_RESEARCH", "INTERNAL_DECISION", "WAITING_E4", "explicit-only"):
        if token not in skill:
            errors.append(f"missing Skill guardrail: {token}")
    print(json.dumps({"ok": not errors, "public_cases": len(cases), "synthetic_cases": len(synthetic["cases"]), "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
