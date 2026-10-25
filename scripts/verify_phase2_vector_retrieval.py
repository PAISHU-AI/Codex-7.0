#!/usr/bin/env python3
"""Run compact exact, hybrid and semantic acceptance checks for Phase 2."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess


CASES = [
    {
        "name": "exact",
        "mode": "exact",
        "query": "KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6.md",
        "expected": "KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6.md",
    },
    {
        "name": "hybrid",
        "mode": "hybrid",
        "query": "AI内容工程化从需求到交付应该经过哪些步骤和验收门",
        "expected": "KB-52-AI-CONTENT-ENGINEERING-COURSE-EXECUTION-PLAYBOOK-D60FAEE4BC54.md",
    },
    {
        "name": "semantic",
        "mode": "semantic",
        "query": "客户提供图片视频品牌资料时要核验哪些版权肖像音乐字体授权和验收字段",
        "expected": "KB-25-CLIENT-MATERIALS-INTAKE-CHECKLIST-SCHEMA-DE9060083FBF.md",
    },
]
STALE = (
    "current selection is not changed",
    "No provider, vector, runtime, or CURRENT_SELECTION action is authorized",
    "`last_verified_at` remains null",
)


def run(cli: Path) -> dict:
    rows = []
    for case in CASES:
        process = subprocess.run(
            [str(cli), "search", case["query"], "--mode", case["mode"], "--top-k", "5"],
            check=True, capture_output=True, text=True,
        )
        value = json.loads(process.stdout)
        matches = [row for row in value.get("results", []) if row.get("external_id") == case["expected"]]
        stale_hits = sorted({token for row in matches for token in STALE if token in row.get("content", "")})
        passed = bool(matches) and value.get("fallback") is None and not stale_hits
        if case["mode"] == "semantic":
            passed = passed and value.get("query_route", {}).get("resolved_mode") == "semantic"
            passed = passed and any("semantic" in row.get("retrieval_channels", []) for row in matches)
        if case["mode"] == "hybrid":
            passed = passed and value.get("query_route", {}).get("resolved_mode") == "hybrid"
        if case["mode"] == "exact":
            passed = passed and value.get("query_route", {}).get("resolved_mode") == "exact"
        rows.append({
            "name": case["name"],
            "mode": case["mode"],
            "expected_external_id": case["expected"],
            "matched_chunks": len(matches),
            "fallback": value.get("fallback"),
            "source_uris": sorted({row.get("source_uri") for row in matches}),
            "stale_governance_markers": stale_hits,
            "passed": passed,
        })
    return {
        "schema_version": "paishu/phase2-vector-retrieval-acceptance-v1",
        "ok": all(row["passed"] for row in rows),
        "tests": rows,
        "mutation_authority": False,
        "provider_write_called": False,
        "vector_changed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit("output already exists")
    result = run(args.cli)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
