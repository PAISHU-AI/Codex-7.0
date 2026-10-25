#!/usr/bin/env python3
"""Offline structural validator for the frozen Knowledge OS 2.0 benchmark."""

from __future__ import annotations

import json
from pathlib import Path
import sys


DATASET = Path(__file__).resolve().parents[1] / "services/paishu-vector-knowledge-service/evals/knowledge-os-2-production-benchmark-v1.jsonl"
CATEGORIES = {"exact", "paraphrase", "relationship", "effective_time", "access", "no_result", "embedding_failure"}
MODES = {"auto", "exact", "lexical", "semantic", "relationship", "hybrid"}


def main() -> int:
    errors = []
    rows = []
    for number, line in enumerate(DATASET.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            errors.append(f"blank_line:{number}")
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            errors.append(f"invalid_json:{number}")
            continue
        rows.append(row)
    ids = [row.get("id") for row in rows]
    if len(rows) < 30:
        errors.append("fewer_than_30_cases")
    if len(ids) != len(set(ids)):
        errors.append("duplicate_ids")
    seen = set()
    for row in rows:
        seen.add(row.get("category"))
        if set(row) != {"id", "query", "category", "requested_mode", "expected_behavior", "ground_truth_status", "metrics_status"}:
            errors.append(f"fields:{row.get('id')}")
        if not isinstance(row.get("query"), str) or not row["query"].strip():
            errors.append(f"query:{row.get('id')}")
        if row.get("category") not in CATEGORIES or row.get("requested_mode") not in MODES:
            errors.append(f"routing:{row.get('id')}")
        if row.get("ground_truth_status") != "pending_human_label" or row.get("metrics_status") != "not_run":
            errors.append(f"truthfulness:{row.get('id')}")
    missing = sorted(CATEGORIES - seen)
    if missing:
        errors.append("missing_categories:" + ",".join(missing))
    result = {
        "ok": not errors,
        "validator": "knowledge-os-2-production-benchmark-offline-v1",
        "case_count": len(rows),
        "categories": sorted(seen),
        "external_embedding_called": False,
        "production_metrics_computed": False,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
