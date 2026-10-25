#!/usr/bin/env python3
"""Finish only pending health-corpus conversions with bounded parallelism.

The serial force run is resumable but slow.  This helper consumes its frozen
manifest, leaves completed/duplicate/excluded rows untouched, writes each
pending target atomically, and publishes manifest progress from the parent
process only.
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
MODULE_PATH = PROJECT / "scripts/ingest_health_industry_reports.py"
spec = importlib.util.spec_from_file_location("health_ingest", MODULE_PATH)
assert spec and spec.loader
health = importlib.util.module_from_spec(spec)
spec.loader.exec_module(health)


def atomic_write_text(path: Path, text: str) -> None:
    temp = path.with_name(f".{path.name}.parallel-{os.getpid()}.tmp")
    temp.write_text(text, encoding="utf-8")
    os.replace(temp, path)


def write_manifest(path: Path, rows: list[dict[str, str]]) -> None:
    temp = path.with_name(f".{path.name}.parallel-{os.getpid()}.tmp")
    with temp.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def process(index: int, row: dict[str, str], out: Path, ocr: Path, pdftoppm: Path, temp_dir: Path) -> tuple[int, str, str]:
    source = Path(row["source_path"])
    target = out / row["output_path"]
    try:
        content, stats = health.extract_text(source, ocr, pdftoppm, temp_dir)
        document = health.md_document(health.report_title(source), row["bucket"], source, row["sha256"], stats, content)
        atomic_write_text(target, document)
        return index, "converted", json.dumps(stats, ensure_ascii=False)
    except Exception as exc:  # preserve exact error class in the governed ledger
        return index, "failed", f"{type(exc).__name__}: {exc}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--ocr-binary", required=True, type=Path)
    parser.add_argument("--pdftoppm", required=True, type=Path)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    if not 1 <= args.workers <= 8:
        parser.error("--workers must be between 1 and 8")

    out = args.output.resolve()
    manifest = out / "source/conversion-manifest.csv"
    summary = out / "source/conversion-summary.json"
    temp_dir = out / "缓存/临时渲染/tmp"
    with manifest.open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    pending = [(index, dict(row)) for index, row in enumerate(rows) if not row["status"] or row["status"] == "failed"]
    canonical_pending = [(index, row) for index, row in pending if row["canonical_id"] and row["status"] not in {"duplicate", "excluded"}]
    print(json.dumps({"pending": len(canonical_pending), "workers": args.workers}, ensure_ascii=False), flush=True)

    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(process, index, row, out, args.ocr_binary, args.pdftoppm, temp_dir): index
            for index, row in canonical_pending
        }
        for future in as_completed(futures):
            index, status, note = future.result()
            rows[index]["status"] = status
            rows[index]["note"] = note
            done += 1
            write_manifest(manifest, rows)
            print(json.dumps({"completed": done, "total": len(canonical_pending), "status": status, "id": rows[index]["canonical_id"]}, ensure_ascii=False), flush=True)

    write_manifest(manifest, rows)
    counts = Counter(row["status"] or "unprocessed" for row in rows)
    canonical = len({row["sha256"] for row in rows if row["canonical_id"]})
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_files": len(rows), "status_counts": counts,
        "canonical_files": canonical, "processed_this_run": done,
        "execution": "bounded_parallel_pending_only_atomic_targets",
        "workers": args.workers,
    }
    atomic_write_text(summary, json.dumps(payload, ensure_ascii=False, indent=2))
    print(json.dumps(payload, ensure_ascii=False), flush=True)
    return 0 if not counts.get("unprocessed") else 2


if __name__ == "__main__":
    raise SystemExit(main())
