#!/usr/bin/env python3
"""Frozen source-contract evaluator for exact no-op promotion finalization."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--implementation", type=Path, required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    source = args.implementation.read_text(encoding="utf-8")
    ast.parse(source)
    checks = {
        "P01": "_consume_bound_noop_temp(row, allow_absent=False)" in source,
        "P02": "def finalize_terminal_noop_temps(" in source and "ALREADY_FINALIZED" in source,
        "N01": "TERMINAL_NOOP_TEMP_REMAINS" in source,
        "N02": "FINALIZATION_AUTHORIZATION_INVALID" in source and "approved\"] is True" in source,
        "A01": "st_nlink != 1" in source and "O_NOFOLLOW" in source,
        "A02": "FINALIZATION_CONTROL_DRIFT" in source and "assert_lock()" in source,
        "A03": "exact_noop_temps" in source and "os.unlink(temp)" in source,
        "B01": "arbitrary_argv_executed" in source and "cleanup_mutated" in source,
    }
    result = {
        "schema_version": "paishu-rule-governor/frozen-evaluation-result-v1",
        "label": args.label,
        "implementation": str(args.implementation.resolve()),
        "implementation_sha256": sha(args.implementation),
        "passed": sum(checks.values()),
        "total": len(checks),
        "score": sum(checks.values()) / len(checks),
        "cases": checks,
        "mutation_authority": False,
    }
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
