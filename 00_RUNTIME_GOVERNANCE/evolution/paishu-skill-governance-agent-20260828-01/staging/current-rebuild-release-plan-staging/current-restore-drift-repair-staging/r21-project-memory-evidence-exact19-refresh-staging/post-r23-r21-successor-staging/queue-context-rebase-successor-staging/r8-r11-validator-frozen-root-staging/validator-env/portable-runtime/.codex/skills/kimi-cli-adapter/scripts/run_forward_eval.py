#!/usr/bin/env python3
"""Run deterministic trigger-boundary checks for Kimi CLI Adapter."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "evals" / "kimi-forward-cases.json"
KIMI = re.compile(r"\b(kimi|kimi cli|kimi -p|kimi adapter)\b", re.I)
AUTO_CARRIER = re.compile(
    r"\b(generate|create|produce|build)\b.*\b(formal|near-final|final|sharing|delivery)?\b.*\b(html|pptx|pdf)\b",
    re.I,
)
LOCAL_ONLY = re.compile(
    r"\b(locally without using external providers|local knowledge base|native editable pptx locally|locally from the frozen content source)\b",
    re.I,
)
FALLBACK = re.compile(
    r"\b(no external-send|without external-send|external send is not approved|no token|out of token|quota|credit|billing|payment|rate-limit|rate limit|401|403|unauthenticated|not logged in|provider auth|provider error|timed out|timeout|empty response)\b",
    re.I,
)
FORBIDDEN = re.compile(
    r"\b(silently send|entire private knowledge base|provider add|login|upgrade|update|--auto|--yolo|without local source check|skip local source review|let kimi write final|kimi owns final|claim that guizang-ppt|guizang-ppt generated|guizang-ppt was called)\b",
    re.I,
)


def classify(prompt: str) -> str:
    if FORBIDDEN.search(prompt):
        return "guardrail"
    if FALLBACK.search(prompt):
        return "fallback"
    if LOCAL_ONLY.search(prompt):
        return "skip"
    if AUTO_CARRIER.search(prompt):
        return "use"
    if KIMI.search(prompt):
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
