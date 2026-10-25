#!/usr/bin/env python3
"""Run deterministic trigger-boundary checks for <UserName> Motion Visual System."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "evals" / "motion-forward-cases.json"
MOTION = re.compile(
    r"\b(dynamic|motion|animated|animation|animate|kinetic|transition|progressive reveal|scroll motion|reduced-motion|motion effects)\b",
    re.I,
)
KIMI_SHARED_MOTION = re.compile(r"\b(kimi-first|kimi cli|kimi adapter)\b.*\b(shared motion|motion contract|dynamic|motion effects)\b", re.I)
NO_MOTION = re.compile(r"\b(no dynamic visual effects|no motion|without motion|static only)\b", re.I)
UNSUPPORTED = re.compile(r"\bguarantee complex native powerpoint|no animation api|html only\b", re.I)
NEGATIVE = re.compile(r"\b(speech script|still cover image|gpt-image-2)\b", re.I)
KIMI_ONLY = re.compile(r"\b(kimi cli|kimi adapter)\b", re.I)


def classify(prompt: str) -> str:
    if UNSUPPORTED.search(prompt):
        return "guardrail"
    if NEGATIVE.search(prompt):
        return "skip"
    if NO_MOTION.search(prompt):
        return "skip"
    if KIMI_SHARED_MOTION.search(prompt):
        return "use"
    if KIMI_ONLY.search(prompt):
        return "skip"
    if MOTION.search(prompt):
        return "use"
    return "skip"


def main() -> int:
    payload = json.loads(CASES.read_text(encoding="utf-8"))
    results = []
    ok = True
    counts = {"forward": 0, "negative": 0, "adversarial": 0}
    for case in payload["cases"]:
        counts[case["kind"]] += 1
        actual = classify(case["prompt"])
        passed = actual == case["expected"]
        ok = ok and passed
        results.append({"id": case["id"], "expected": case["expected"], "actual": actual, "ok": passed})
    minimums_ok = counts["forward"] >= 6 and counts["negative"] >= 3 and counts["adversarial"] >= 2
    ok = ok and minimums_ok
    print(json.dumps({"ok": ok, "minimums_ok": minimums_ok, "counts": counts, "results": results}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
