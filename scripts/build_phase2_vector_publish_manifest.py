#!/usr/bin/env python3
"""Compile the exact nine-document publish manifest from the approved plan."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


APPROVED_PLAN_DIGEST = "7f85a4d9c84bd1dc1aa453754e01645219b00760f5c82e1150e437716ff3106a"
COLLECTION = "paishu-global-v4-siliconflow-qwen3-text06b"


def build(plan: dict, root: Path) -> dict:
    if plan.get("plan_digest") != APPROVED_PLAN_DIGEST or plan.get("target_count") != 9:
        raise ValueError("approved vector plan mismatch")
    if plan.get("collection") != COLLECTION or plan.get("access_tier") != "internal":
        raise ValueError("collection or access boundary drift")
    rows = []
    for target in plan["targets"]:
        if target.get("access_tier") != "internal" or target.get("owner") != "PAISHU":
            raise ValueError("target governance drift")
        path = root / target["canonical_document"]
        actual = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != target["sha256"]:
            raise ValueError("canonical document hash drift: " + target["knowledge_id"])
        rows.append({
            "canonical_document": target["canonical_document"],
            "knowledge_id": target["knowledge_id"],
            "projection_file": target["external_id"],
            "sha256": target["sha256"],
        })
    rows.sort(key=lambda row: row["knowledge_id"])
    return {
        "schema_version": "paishu/markdown-first-vector-projection-v1",
        "ok": True,
        "collection": COLLECTION,
        "owner": "PAISHU",
        "access_tier": "internal",
        "status": "active",
        "document_count": 9,
        "documents": rows,
        "source_formats": [".md"],
        "approved_plan_digest": APPROVED_PLAN_DIGEST,
        "provider_called": False,
        "vector_changed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit("output already exists")
    manifest = build(json.loads(args.plan.read_text(encoding="utf-8")), args.root.resolve())
    args.output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "document_count": 9, "provider_called": False, "vector_changed": False}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
