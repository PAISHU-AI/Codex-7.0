#!/usr/bin/env python3
"""Read-only parity audit for the 43 + 9 Phase-2 vector collection."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

COLLECTION = "paishu-global-v4-siliconflow-qwen3-text06b"


def audit(current_manifest: dict, phase2_manifest: dict) -> dict:
    import psycopg
    from psycopg.rows import dict_row
    expected = {}
    for manifest in (current_manifest, phase2_manifest):
        if manifest.get("collection") != COLLECTION:
            raise ValueError("manifest collection drift")
        for row in manifest["documents"]:
            external_id = row["projection_file"]
            if external_id in expected:
                raise ValueError("duplicate expected external ID")
            expected[external_id] = row
    if len(expected) != 52:
        raise ValueError("expected union must contain 52 documents")

    with psycopg.connect("dbname=paishu_knowledge", row_factory=dict_row) as conn:
        rows = conn.execute(
            """
            SELECT d.external_id, d.owner, d.status::text AS status,
                   d.access_tier::text AS access_tier, d.enabled, d.content_hash,
                   d.source_uri, d.metadata, d.last_reviewed_at::text AS last_reviewed_at,
                   d.current_revision
              FROM kb_documents d
              JOIN kb_collections c ON c.id = d.collection_id
             WHERE c.slug = %s AND d.enabled
             ORDER BY d.external_id
            """,
            (COLLECTION,),
        ).fetchall()
        collection = conn.execute(
            "SELECT slug, embedding_model, embedding_dimensions, default_access_tier::text AS access_tier, status::text AS status FROM kb_collections WHERE slug=%s",
            (COLLECTION,),
        ).fetchone()

    actual = {row["external_id"]: row for row in rows}
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    hash_mismatch = []
    metadata_mismatch = []
    for external_id in sorted(set(expected) & set(actual)):
        want = expected[external_id]
        got = actual[external_id]
        expected_hash = want["sha256"].removeprefix("sha256:")
        if got["content_hash"] != expected_hash:
            hash_mismatch.append(external_id)
        metadata = got["metadata"] or {}
        if not (
            got["owner"] == "PAISHU"
            and got["status"] == "active"
            and got["access_tier"] == "internal"
            and got["enabled"] is True
            and metadata.get("knowledge_id") == want["knowledge_id"]
            and metadata.get("status") == "active"
            and metadata.get("freshness_status") == "current"
            and metadata.get("access_tier") == "internal"
            and got["source_uri"].startswith("file://")
        ):
            metadata_mismatch.append(external_id)
    confidential_enabled = sorted(
        row["external_id"] for row in rows if row["access_tier"] == "confidential"
    )
    phase2_ids = {row["projection_file"] for row in phase2_manifest["documents"]}
    phase2_rows = [actual[key] for key in sorted(phase2_ids) if key in actual]
    result = {
        "schema_version": "paishu/phase2-vector-parity-audit-v1",
        "ok": not (missing or extra or hash_mismatch or metadata_mismatch or confidential_enabled),
        "collection": collection,
        "expected_enabled": 52,
        "actual_enabled": len(rows),
        "existing_expected": 43,
        "phase2_expected": 9,
        "phase2_present": len(phase2_rows),
        "missing": missing,
        "extra": extra,
        "hash_mismatch": hash_mismatch,
        "metadata_mismatch": metadata_mismatch,
        "confidential_enabled": confidential_enabled,
        "phase2_documents": [
            {
                "external_id": row["external_id"],
                "content_hash": row["content_hash"],
                "owner": row["owner"],
                "access_tier": row["access_tier"],
                "status": row["status"],
                "enabled": row["enabled"],
                "source_uri": row["source_uri"],
                "last_reviewed_at": row["last_reviewed_at"],
                "current_revision": row["current_revision"],
            }
            for row in phase2_rows
        ],
        "mutation_authority": False,
        "database_changed": False,
        "vector_changed": False,
    }
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--current-manifest", required=True, type=Path)
    parser.add_argument("--phase2-manifest", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = audit(
        json.loads(args.current_manifest.read_text(encoding="utf-8")),
        json.loads(args.phase2_manifest.read_text(encoding="utf-8")),
    )
    if args.output:
        if args.output.exists():
            raise SystemExit("output already exists")
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
