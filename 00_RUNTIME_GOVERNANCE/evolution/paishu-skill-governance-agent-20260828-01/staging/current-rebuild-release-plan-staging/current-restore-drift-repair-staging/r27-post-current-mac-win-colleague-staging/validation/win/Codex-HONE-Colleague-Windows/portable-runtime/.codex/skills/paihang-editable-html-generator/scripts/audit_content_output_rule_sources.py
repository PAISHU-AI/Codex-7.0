#!/usr/bin/env python3
"""Verify the consolidated content-output rule source map against a project root."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


SCHEMA = "paihang-editable-html-generator/content-output-rule-sources-v1"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument(
        "--source-map",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "references/content-output-rule-sources.json",
    )
    return parser.parse_args()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    args = parse_args()
    project_root = args.project_root.resolve()
    source_map = json.loads(args.source_map.read_text(encoding="utf-8"))
    if source_map.get("schema_version") != SCHEMA:
        raise SystemExit("SOURCE_MAP_SCHEMA_MISMATCH")
    authority = source_map.get("single_output_authority")
    rows = source_map.get("sources")
    if not isinstance(authority, str) or not isinstance(rows, list):
        raise SystemExit("SOURCE_MAP_INVALID")

    results: list[dict[str, object]] = []
    failures: list[str] = []
    authority_rows = 0
    for row in rows:
        relative = row.get("path") if isinstance(row, dict) else None
        expected = row.get("sha256") if isinstance(row, dict) else None
        if not isinstance(relative, str) or not isinstance(expected, str):
            failures.append("INVALID_SOURCE_ROW")
            continue
        path = (project_root / relative).resolve()
        try:
            path.relative_to(project_root)
        except ValueError:
            failures.append(f"OUT_OF_ROOT:{relative}")
            continue
        exists = path.is_file() and not path.is_symlink()
        actual = sha256(path) if exists else None
        matches = exists and actual == expected
        if relative == authority:
            authority_rows += 1
        if not matches:
            failures.append(f"SOURCE_DRIFT:{relative}")
        results.append({"path": relative, "exists": exists, "expected_sha256": expected, "actual_sha256": actual, "matches": matches})

    if authority_rows != 1:
        failures.append(f"AUTHORITY_ROW_COUNT:{authority_rows}")
    authority_path = project_root / authority
    if authority_path.is_file():
        text = authority_path.read_text(encoding="utf-8")
        if "90" not in text or "final-output" not in authority_path.name:
            failures.append("AUTHORITY_THRESHOLD_OR_IDENTITY_INVALID")

    print(
        json.dumps(
            {
                "ok": not failures,
                "schema_version": SCHEMA,
                "project_root": str(project_root),
                "single_output_authority": authority,
                "source_count": len(results),
                "results": results,
                "failures": failures,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    raise SystemExit(0 if not failures else 1)


if __name__ == "__main__":
    main()
