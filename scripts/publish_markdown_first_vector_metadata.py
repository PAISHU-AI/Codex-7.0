#!/usr/bin/env python3
"""Refresh vector records from governed Markdown frontmatter without exposing credentials."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

COLLECTION = "paishu-global-v4-siliconflow-qwen3-text06b"
ALLOWED_TYPES = {"fact", "judgment", "action"}


def sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError("missing Markdown frontmatter: " + str(path))
    raw = text[4:].split("\n---\n", 1)[0]
    value = {}
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#") or line.startswith((" ", "\t")):
            continue
        if ":" not in line:
            raise ValueError("invalid Markdown frontmatter line: " + str(path))
        key, raw_value = line.split(":", 1)
        raw_value = raw_value.strip()
        if raw_value.casefold() in {"null", "none", "~", ""}:
            parsed = None
        elif raw_value.startswith("[") and raw_value.endswith("]"):
            try:
                parsed = json.loads(raw_value)
            except json.JSONDecodeError:
                parsed = [part.strip().strip("'\"") for part in raw_value[1:-1].split(",")
                          if part.strip()]
        else:
            parsed = raw_value.strip("'\"")
        value[key.strip()] = parsed
    return value


def prepare(root: Path, manifest_path: Path) -> list[dict]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest.get("document_count"), int) or manifest["document_count"] < 1 or manifest.get("owner") != "PAISHU":
        raise ValueError("projection manifest boundary mismatch")
    rows = []
    for item in manifest["documents"]:
        path = root / item["canonical_document"]
        if not path.is_file() or path.is_symlink() or sha256(path) != item["sha256"]:
            raise ValueError("canonical document hash drift: " + item["knowledge_id"])
        metadata = frontmatter(path)
        if metadata.get("knowledge_id") != item["knowledge_id"]:
            raise ValueError("knowledge identity mismatch: " + item["knowledge_id"])
        if metadata.get("status") != "active" or metadata.get("freshness_status") != "current":
            raise ValueError("document is no longer active/current: " + item["knowledge_id"])
        if metadata.get("owner") != "PAISHU" or metadata.get("access_tier") != "internal":
            raise ValueError("owner or access tier drift: " + item["knowledge_id"])
        types = metadata.get("knowledge_types") or []
        if not isinstance(types, list) or not types or set(types) - ALLOWED_TYPES:
            raise ValueError("invalid knowledge types: " + item["knowledge_id"])
        source_ref = metadata.get("source_ref")
        if not source_ref:
            raise ValueError("missing source_ref: " + item["knowledge_id"])
        structured = dict(metadata)
        structured.update({"relative_path": item["canonical_document"],
                           "source_extension": ".md",
                           "canonical_document": item["canonical_document"]})
        rows.append({"collection_slug": COLLECTION,
                     "external_id": item["projection_file"],
                     "title": metadata["title"],
                     "content": path.read_text(encoding="utf-8"),
                     "source_uri": path.as_uri(),
                     "metadata": structured,
                     "owner": "PAISHU", "status": "active",
                     "access_tier": "internal", "language": "zh-CN",
                     "last_reviewed_at": metadata.get("last_verified_at") or metadata.get("last_reviewed")})
    return rows


def publish(rows: list[dict]) -> dict:
    from paishu_kb.config import load_service_environment
    from paishu_kb.cli import _request
    load_service_environment()
    results = [_request("POST", "/v1/documents/upsert", row) for row in rows]
    return {"ok": True, "collection": COLLECTION, "documents": len(results),
            "content_changed": sum(bool(row.get("content_changed")) for row in results),
            "metadata_refreshed": sum(not bool(row.get("content_changed")) for row in results),
            "failed": 0}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    rows = prepare(args.root.resolve(), args.manifest.resolve())
    if not args.apply:
        print(json.dumps({"ok": True, "documents": len(rows), "apply": False}, indent=2))
        return 0
    try:
        result = publish(rows)
    except ModuleNotFoundError as exc:
        print("run with the deployed PAISHU service Python: " + str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
