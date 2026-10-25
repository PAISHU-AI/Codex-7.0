#!/usr/bin/env python3
"""Select exactly the three authorized R02 vector repair documents."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


PLAN_DIGEST = "6056ede1ec9ec862a46f319fc55e0ece7f0029e9529b1dc89adf87529373902e"


def build(base: dict, receipt: dict) -> dict:
    if receipt.get("approved_plan_digest") != PLAN_DIGEST or receipt.get("documents_repaired") != 3:
        raise ValueError("repair receipt drift")
    selected = set(receipt["knowledge_ids"])
    rows = [row for row in base["documents"] if row["knowledge_id"] in selected]
    if len(rows) != 3 or {row["knowledge_id"] for row in rows} != selected:
        raise ValueError("repair manifest coverage drift")
    for row in rows:
        if row["sha256"] != receipt["post_hashes"][row["knowledge_id"]]:
            raise ValueError("repair post-hash mismatch")
    return {
        "schema_version": "paishu/markdown-first-vector-repair-projection-v1",
        "ok": True,
        "collection": base["collection"],
        "owner": "PAISHU",
        "access_tier": "internal",
        "status": "active",
        "document_count": 3,
        "documents": rows,
        "source_formats": [".md"],
        "approved_repair_plan_digest": PLAN_DIGEST,
        "provider_called": False,
        "vector_changed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-manifest", required=True, type=Path)
    parser.add_argument("--repair-receipt", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit("output already exists")
    manifest = build(
        json.loads(args.base_manifest.read_text(encoding="utf-8")),
        json.loads(args.repair_receipt.read_text(encoding="utf-8")),
    )
    args.output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "document_count": 3, "vector_changed": False}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
