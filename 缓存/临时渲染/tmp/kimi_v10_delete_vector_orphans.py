#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import unquote, urlparse
from uuid import UUID, uuid4

from paishu_kb import db
from paishu_kb.config import DEFAULT_COLLECTION, get_settings, load_service_environment


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PLAN = PROJECT / "tmp/kimi-v9-g10-enabled-extra-docs.json"
REPORT = PROJECT / "tmp/kimi-v10-g10-delete-vector-orphans-report.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_path(source_uri: str) -> Path:
    parsed = urlparse(source_uri)
    if parsed.scheme != "file":
        raise ValueError(f"non_file_source_uri={source_uri}")
    return Path(unquote(parsed.path))


def parser() -> argparse.ArgumentParser:
    value = argparse.ArgumentParser()
    value.add_argument("--apply", action="store_true")
    value.add_argument("--backup", required=True)
    return value


def main() -> int:
    args = parser().parse_args()
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    expected = plan.get("enabled_extras", [])
    if len(expected) != 15:
        raise SystemExit(f"expected_15_orphans_got={len(expected)}")
    ids = [str(row["id"]) for row in expected]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate_ids_in_plan")
    for document_id in ids:
        UUID(document_id)
    missing_sources = []
    existing_sources = []
    for row in expected:
        path = source_path(str(row["source_uri"]))
        if path.exists():
            existing_sources.append(str(path))
        else:
            missing_sources.append(str(path))
    if existing_sources:
        raise SystemExit(json.dumps({"source_files_still_exist": existing_sources}, ensure_ascii=False))

    load_service_environment(None)
    settings = get_settings()
    db.open_pool(settings)
    deleted = {
        "chunks": 0,
        "revisions": 0,
        "documents": 0,
    }
    rows: list[dict] = []
    ok = False
    try:
        with db.connection() as conn, conn.transaction():
            collection = conn.execute(
                "SELECT id, slug FROM kb_collections WHERE slug = %s AND status = 'active'",
                (DEFAULT_COLLECTION,),
            ).fetchone()
            if collection is None:
                raise SystemExit("collection_missing")
            for item in expected:
                row = conn.execute(
                    """
                    SELECT id, collection_id, external_id, title, source_uri, content_hash,
                           status, enabled
                      FROM kb_documents
                     WHERE id = %s
                    """,
                    (item["id"],),
                ).fetchone()
                if row is None:
                    raise SystemExit(f"document_missing={item['id']}")
                checks = {
                    "collection_id": str(row["collection_id"]) == str(collection["id"]),
                    "external_id": row["external_id"] == item["external_id"],
                    "source_uri": row["source_uri"] == item["source_uri"],
                    "content_hash": row["content_hash"] == item["manifest_hash"],
                    "enabled": row["enabled"] is True,
                    "status_not_deprecated": row["status"] != "deprecated",
                }
                if not all(checks.values()):
                    raise SystemExit(
                        json.dumps(
                            {"binding_mismatch": item["id"], "checks": checks},
                            ensure_ascii=False,
                        )
                    )
                chunk_count = conn.execute(
                    "SELECT count(*) AS n FROM kb_chunks WHERE document_id = %s",
                    (item["id"],),
                ).fetchone()["n"]
                revision_count = conn.execute(
                    "SELECT count(*) AS n FROM kb_document_revisions WHERE document_id = %s",
                    (item["id"],),
                ).fetchone()["n"]
                rows.append(
                    {
                        "id": item["id"],
                        "external_id": item["external_id"],
                        "title": row["title"],
                        "chunk_count": int(chunk_count),
                        "revision_count": int(revision_count),
                        "source_path_missing": True,
                    }
                )

            if args.apply:
                for item in expected:
                    deleted["chunks"] += conn.execute(
                        "DELETE FROM kb_chunks WHERE document_id = %s",
                        (item["id"],),
                    ).rowcount
                    deleted["revisions"] += conn.execute(
                        "DELETE FROM kb_document_revisions WHERE document_id = %s",
                        (item["id"],),
                    ).rowcount
                    conn.execute(
                        """
                        INSERT INTO kb_audit_events (
                          id, event_type, actor, collection_id, document_id, details, created_at
                        ) VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s)
                        """,
                        (
                            uuid4(),
                            "document.deleted_orphan",
                            "kimi-v10-plan-bound-local-maintenance",
                            collection["id"],
                            item["id"],
                            json.dumps(
                                {
                                    "external_id": item["external_id"],
                                    "reason": "source_uri file missing and document is database-only enabled extra",
                                    "backup": args.backup,
                                },
                                ensure_ascii=False,
                            ),
                            db.utc_now(),
                        ),
                    )
                    deleted["documents"] += conn.execute(
                        "DELETE FROM kb_documents WHERE id = %s",
                        (item["id"],),
                    ).rowcount
            ok = True
    finally:
        db.close_pool()

    report = {
        "schema_version": "paishu/kimi-v10-vector-orphan-delete-report-v1",
        "mode": "apply" if args.apply else "dry-run",
        "ok": ok,
        "plan": str(PLAN.relative_to(PROJECT)),
        "plan_sha256": sha256_file(PLAN),
        "backup": args.backup,
        "source_files_missing_count": len(missing_sources),
        "bound_document_count": len(rows),
        "rows": rows,
        "deleted": deleted,
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
