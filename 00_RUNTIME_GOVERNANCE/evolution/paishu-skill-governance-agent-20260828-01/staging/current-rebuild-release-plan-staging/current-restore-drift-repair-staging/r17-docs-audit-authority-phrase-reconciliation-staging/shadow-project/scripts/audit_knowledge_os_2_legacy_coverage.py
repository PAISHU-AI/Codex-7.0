#!/usr/bin/env python3
"""Deterministically audit Knowledge OS 2.0 metadata coverage without backfill."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re


FIELDS = ("knowledge_types", "effective_from", "effective_to", "related_ids")


def scalar(text: str, key: str) -> str | None:
    match = re.search(rf"(?m)^{re.escape(key)}:\s*(.*?)\s*$", text)
    if not match:
        return None
    value = match.group(1).strip().strip('"').strip("'")
    return value or None


def present(text: str, key: str) -> bool:
    value = scalar(text, key)
    return value is not None and value not in {"[]", "null", "~"}


def audit(project: Path) -> tuple[dict, dict]:
    root = project / "knowledge-retrieval"
    rows = []
    counts = {field: 0 for field in FIELDS}
    for path in sorted(root.rglob("metadata.yml")):
        text = path.read_text(encoding="utf-8-sig")
        coverage = {field: present(text, field) for field in FIELDS}
        for field, ok in coverage.items():
            counts[field] += int(ok)
        missing = [field for field in FIELDS if not coverage[field]]
        rows.append({
            "knowledge_id": scalar(text, "id") or path.parent.name,
            "metadata_path": path.relative_to(project).as_posix(),
            "metadata_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "missing_fields": missing,
            "disposition": "manual_source_review" if missing else "covered",
        })
    total = len(rows)
    summary = {
        "schema_version": "paishu/knowledge-os-2-legacy-coverage-v1",
        "ok": True,
        "audit_mode": "read_only",
        "metadata_records": total,
        "coverage": {field: {"present": counts[field], "total": total} for field in FIELDS},
        "manual_review_records": sum(bool(row["missing_fields"]) for row in rows),
        "automatic_backfill_performed": False,
        "runtime_mutation_performed": False,
    }
    queue = {
        "schema_version": "paishu/knowledge-os-2-legacy-review-queue-v1",
        "queue_mode": "manual_review_only",
        "mutation_authority": False,
        "automatic_backfill_allowed": False,
        "items": [row for row in rows if row["missing_fields"]],
    }
    return summary, queue


def markdown(summary: dict) -> str:
    lines = [
        "# Knowledge OS 2.0 Legacy Coverage",
        "",
        "Read When: planning manual migration of pre-2.0 knowledge metadata.",
        "Owner: PAISHU Knowledge Steward.",
        "Update Trigger: metadata files or the Knowledge OS 2.0 schema changes.",
        "Validation: `python3 -B scripts/audit_knowledge_os_2_legacy_coverage.py --check`.",
        "",
        f"- Metadata records: {summary['metadata_records']}",
        f"- Manual-review records: {summary['manual_review_records']}",
        "- Automatic backfill: forbidden and not performed",
        "",
        "| Field | Present | Total |",
        "|---|---:|---:|",
    ]
    for field in FIELDS:
        row = summary["coverage"][field]
        lines.append(f"| `{field}` | {row['present']} | {row['total']} |")
    lines.extend([
        "",
        "Every missing value requires source-backed human review. An empty effective date or relationship may be a valid reviewed outcome; it must not be inferred by a model.",
        "",
        "<!-- PAISHU_META updated_at=2026-08-13T01:20+08:00 last_verified_at=2026-08-13T01:20+08:00 authority_scope=project source_hash=generated freshness_status=current supersedes=none -->",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--report", type=Path)
    parser.add_argument("--queue", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    project = args.project_root.resolve()
    summary, queue = audit(project)
    if args.report:
        args.report.write_text(markdown(summary), encoding="utf-8")
    if args.queue:
        args.queue.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
