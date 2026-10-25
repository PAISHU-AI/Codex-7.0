#!/usr/bin/env python3
"""Build an exact Markdown-only projection for accepted active knowledge."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile


SCHEMA = "paishu/markdown-first-vector-projection-v1"


def sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def safe_name(knowledge_id: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "-", knowledge_id).strip("-")
    if not value:
        raise ValueError("empty safe knowledge ID")
    return value + ".md"


def build(root: Path, catalog_path: Path, activation_path: Path,
          output: Path, manifest_path: Path,
          additional_knowledge_ids: set[str] | None = None,
          select_all_active_current: bool = False) -> dict:
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    activation = json.loads(activation_path.read_text(encoding="utf-8"))
    if not activation.get("ok") or activation.get("activated_documents") != 21:
        raise ValueError("activation receipt is not the accepted 21-document cohort")
    documents = {row["knowledge_id"]: row for row in catalog["documents"]}
    selected = set(activation["knowledge_ids"]) | (additional_knowledge_ids or set())
    if select_all_active_current:
        selected = {knowledge_id for knowledge_id, row in documents.items()
                    if row.get("status") == "active"
                    and row.get("freshness_status") == "current"
                    and row.get("access_tier") == "internal"
                    and row.get("owner") == "PAISHU"}
    if selected - set(documents):
        raise ValueError("activation receipt contains unknown knowledge IDs")
    # This builder produces an internal-only manifest. Validate every entry
    # point before copying any source, including explicit activation/additions.
    for knowledge_id in sorted(selected):
        if documents[knowledge_id].get("access_tier") != "internal":
            raise ValueError("selected document is not internal: " + knowledge_id)
    if output.exists() or manifest_path.exists():
        raise ValueError("projection output and manifest must be new")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".", dir=output.parent))
    rows = []
    try:
        for knowledge_id in sorted(selected):
            row = documents[knowledge_id]
            if row.get("status") != "active" or row.get("freshness_status") != "current":
                raise ValueError("selected document is not active/current: " + knowledge_id)
            source = root / row["document_path"]
            if not source.is_file() or source.is_symlink() or source.suffix.lower() != ".md":
                raise ValueError("selected source is not a regular Markdown file: " + knowledge_id)
            if "10_知识文档_KB" not in source.parts:
                raise ValueError("selected source is outside 10_知识文档_KB: " + knowledge_id)
            destination = temporary / safe_name(knowledge_id)
            shutil.copyfile(source, destination)
            if sha256(source) != sha256(destination):
                raise ValueError("projection copy hash mismatch: " + knowledge_id)
            rows.append({"knowledge_id": knowledge_id,
                         "canonical_document": row["document_path"],
                         "projection_file": destination.name,
                         "sha256": sha256(destination)})
        files = list(temporary.iterdir())
        if len(files) != len(selected) or any(path.suffix.lower() != ".md" for path in files):
            raise ValueError("projection file count or format mismatch")
        temporary.rename(output)
        manifest = {"schema_version": SCHEMA, "ok": True,
                    "collection": "paishu-global-v4-siliconflow-qwen3-text06b",
                    "owner": "PAISHU", "access_tier": "internal", "status": "active",
                    "document_count": len(rows), "documents": rows,
                    "source_formats": [".md"], "provider_called": False,
                    "vector_changed": False}
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False,
                                            sort_keys=True, indent=2) + "\n", encoding="utf-8")
        return manifest
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        if output.exists():
            shutil.rmtree(output)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--activation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--additional-knowledge-id", action="append", default=[])
    parser.add_argument("--all-active-current", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.apply:
        raise SystemExit("--apply is required")
    result = build(args.root.resolve(), args.catalog.resolve(), args.activation.resolve(),
                   args.output.resolve(), args.manifest.resolve(),
                   set(args.additional_knowledge_id), args.all_active_current)
    print(json.dumps({key: result[key] for key in (
        "ok", "collection", "owner", "access_tier", "status", "document_count",
        "source_formats", "provider_called", "vector_changed")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
