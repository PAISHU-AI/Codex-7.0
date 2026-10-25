#!/usr/bin/env python3
"""Compile bounded reviewer work packets without changing knowledge state."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_markdown_first_refresh_candidate as common


SCHEMA = "paishu/markdown-first-review-batches-v1"
PRIORITIES = ("KR1", "KR2", "KR3", "KR4")


class ReviewBatchError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ReviewBatchError(message)


def load(path: Path) -> dict:
    require(path.is_file() and not path.is_symlink(), "catalog missing or symlinked")
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict), "catalog must be an object")
    return value


def partition(documents: list[dict], size: int) -> list[list[dict]]:
    require(type(size) is int and 1 <= size <= 50, "batch size must be 1-50")
    batches = []
    for priority in PRIORITIES:
        ordered = sorted((row for row in documents if row["review_priority"] == priority),
                         key=lambda row: (row["asset_path"].encode("utf-8"),
                                          row["knowledge_id"].encode("utf-8")))
        batches.extend(ordered[index:index + size] for index in range(0, len(ordered), size))
    return batches


def digest(value: object) -> str:
    return "sha256:" + hashlib.sha256(json.dumps(value, ensure_ascii=False,
        sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def render_packet(batch: dict) -> str:
    rows = [{"knowledge_id": row["knowledge_id"], "title": row["title"],
             "asset_path": row["asset_path"], "source_ref": row["source_ref"],
             "knowledge_types": ", ".join(row["knowledge_types"]),
             "review_due_at": row["review_due_at"], "owner": row["owner"]}
            for row in batch["documents"]]
    return "\n".join([
        "# Knowledge Review Packet " + batch["batch_id"], "",
        f"- Priority: `{batch['priority']}`", f"- Documents: `{len(rows)}`",
        "- State: `pending_reviewer`", "- Mutation authority: `false`", "",
        "## Review checklist", "",
        "- Confirm the referenced source is the correct evidence for the document.",
        "- Check source date, present applicability, jurisdiction/platform/version and scope.",
        "- Check factual claims, calculations, examples, rights, access tier and conflicts.",
        "- Decide: keep review / accept active / deprecate / split / request source.",
        "- Update `last_verified_at` only after source and applicability are both checked.", "",
        "## Documents", "", common.table(("knowledge_id", "title", "asset_path", "source_ref",
            "knowledge_types", "review_due_at", "owner"), rows).rstrip(), "",
        "## Reviewer receipt", "", "- reviewer: `null`", "- reviewed_at: `null`",
        "- decision: `pending`", "- evidence_notes: `pending`", "",
    ])


def build(catalog_path: Path, output: Path, batch_size: int) -> dict:
    catalog = load(catalog_path)
    require(catalog.get("schema_version") == "paishu/markdown-first-global-catalog-v1",
            "catalog schema mismatch")
    documents = catalog.get("documents")
    require(isinstance(documents, list) and len(documents) == catalog.get("document_count"),
            "catalog document count mismatch")
    require(all(row.get("review_priority") in PRIORITIES for row in documents),
            "catalog review priority invalid")
    output = output.resolve(strict=False)
    require(not output.exists() and output.parent.is_dir() and not output.parent.is_symlink(),
            "output must be a new path under an existing non-symlink parent")
    batches = partition(documents, batch_size)
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".review-", dir=output.parent))
    try:
        manifest_batches = []
        for index, rows in enumerate(batches, 1):
            priority = rows[0]["review_priority"]
            batch_id = f"KREV-20260917-{index:03d}-{priority}"
            require(all(row["review_priority"] == priority for row in rows),
                    "review batch mixes priorities")
            packet = {"batch_id": batch_id, "priority": priority, "status": "pending_reviewer",
                      "mutation_authority": False, "documents": rows}
            filename = batch_id + ".md"
            common.write_text(temporary, temporary / filename, render_packet(packet))
            manifest_batches.append({"batch_id": batch_id, "priority": priority,
                                     "document_count": len(rows), "packet": filename,
                                     "knowledge_ids": [row["knowledge_id"] for row in rows],
                                     "status": "pending_reviewer"})
        counts = Counter(row["review_priority"] for row in documents)
        manifest = {"schema_version": SCHEMA, "mutation_authority": False,
                    "source_catalog_sha256": "sha256:" + hashlib.sha256(catalog_path.read_bytes()).hexdigest(),
                    "document_count": len(documents), "batch_size": batch_size,
                    "batch_count": len(batches), "priority_counts": dict(counts),
                    "reviewer": None, "reviewed_at": None, "status": "pending_reviewer",
                    "batches": manifest_batches}
        common.write_text(temporary, temporary / "manifest.json", json.dumps(manifest,
                          ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        common.write_text(temporary, temporary / "README.md", "# Knowledge Review Batches\n\n"
            f"- Documents: {len(documents)}\n- Batches: {len(batches)}\n- Batch size: at most {batch_size}\n"
            "- These packets do not authorize status, last_verified_at, current selection or vector changes.\n")
        common.atomic_commit_no_replace(temporary, output)
        return {"ok": True, "output": str(output), "document_count": len(documents),
                "batch_count": len(batches), "priority_counts": dict(counts),
                "manifest_digest": digest(manifest), "mutation_authority": False}
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=25)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr)
        return 2
    try:
        print(json.dumps(build(args.catalog, args.output, args.batch_size), ensure_ascii=False, indent=2))
        return 0
    except (ReviewBatchError, common.CandidateError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("review batch build refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
