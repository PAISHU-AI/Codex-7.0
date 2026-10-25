#!/usr/bin/env python3
"""Merge deterministic report-worker manifests into one governed source index."""
from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path("knowledge-retrieval/06_RESEARCH/health-industry-reports-2026")
SOURCE = ROOT / "source"
MANIFESTS = [SOURCE / f"conversion-manifest-health-{index}.csv" for index in range(3)]
PRIORITY = {"converted": 5, "reused": 4, "failed": 3, "duplicate": 2, "excluded": 2, "": 0}


def main() -> int:
    worker_rows = []
    for path in MANIFESTS:
        with path.open(encoding="utf-8", newline="") as stream:
            worker_rows.append(list(csv.DictReader(stream)))
    merged = []
    for group in zip(*worker_rows):
        best = max(group, key=lambda row: PRIORITY.get(row["status"], 0)).copy()
        merged.append(best)
    fieldnames = worker_rows[0][0].keys()
    with (SOURCE / "conversion-manifest.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader(); writer.writerows(merged)
    aliases = [row for row in merged if row["status"] == "duplicate"]
    exceptions = [row for row in merged if row["status"] in {"excluded", "failed"}]
    for name, rows in (("dedupe-map.json", aliases), ("exception-register.json", exceptions)):
        (SOURCE / name).write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    count = Counter(row["status"] or "unprocessed" for row in merged)
    docs = list((ROOT / "kb" / "reports").glob("*.md"))
    expected = count["converted"] + count["reused"]
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_files": len(merged),
        "status_counts": dict(count),
        "canonical_files": len({row["sha256"] for row in merged if row["canonical_id"]}),
        "markdown_documents": len(docs),
        "expected_readable_canonical_documents": expected,
        "validation": {"markdown_count_matches_expected": len(docs) == expected},
    }
    (SOURCE / "conversion-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0 if summary["validation"]["markdown_count_matches_expected"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
