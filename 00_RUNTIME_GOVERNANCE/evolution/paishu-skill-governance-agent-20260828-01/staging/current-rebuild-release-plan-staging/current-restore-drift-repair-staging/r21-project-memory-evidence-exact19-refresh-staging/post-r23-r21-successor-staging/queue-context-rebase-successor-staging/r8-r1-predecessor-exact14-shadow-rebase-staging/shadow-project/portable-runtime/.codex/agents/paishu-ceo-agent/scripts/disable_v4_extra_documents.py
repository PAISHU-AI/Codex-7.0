#!/usr/bin/env python3
"""Disable non-allowlisted v4 knowledge documents without deleting data.

The script is intentionally narrower than the normal ingest path:

* derives the source allowlist from ``prepare_v4_ingest_preflight.py``;
* verifies the exact v4 collection and current drift counts;
* creates a PostgreSQL custom-format backup before mutation;
* sets ``enabled=false`` only for documents whose ``external_id`` is outside
  the allowlist;
* records local audit events for every disabled document;
* never deletes documents, chunks, revisions, source files, or service config;
* never calls an embedding provider or any remote network.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any
from uuid import uuid4


SCRIPT_DIR = Path(__file__).resolve().parent
PREFLIGHT_SCRIPT = SCRIPT_DIR / "prepare_v4_ingest_preflight.py"
V4_COLLECTION = "paishu-global-v4-siliconflow-qwen3-text06b"
DEFAULT_ENV_FILE = Path.home() / "Library/Application Support/PAISHU/knowledge-service/config/.env"
DEFAULT_BACKUP_DIR = Path.home() / "Library/Application Support/PAISHU/knowledge-service/backups"
DEFAULT_ALLOWLIST_DIGEST = "sha256:ee39201a71908b6084fd928613c89d9b54c91c753a96f168212af6a7d9252061"
DEFAULT_MARKER_SHA256 = "sha256:0adf8062726c65a7554df7affd0abc0ef5ce1bdde90e13e166589e9f3a5fa60d"
DEFAULT_MANIFEST_SHA256 = "sha256:9a903ee8b524966edfbea6519d02f588cf31711cf7a658c4ef16e854b2441493"


class DisableExtrasError(RuntimeError):
    """The disable transaction failed before a safe result could be produced."""


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def load_preflight_module() -> Any:
    spec = importlib.util.spec_from_file_location("prepare_v4_ingest_preflight", PREFLIGHT_SCRIPT)
    if spec is None or spec.loader is None:
        raise DisableExtrasError("preflight module is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parse_env_file(path: Path) -> dict[str, str]:
    if not path.is_file() or path.is_symlink():
        raise DisableExtrasError("knowledge service env file must be a regular non-symlink file")
    if path.stat().st_mode & 0o777 != 0o600:
        raise DisableExtrasError("knowledge service env file must be mode 0600")
    values: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        values[key.strip()] = value.strip().strip("'").strip('"')
    return values


def locate_postgres_tool(name: str) -> Path:
    for candidate in (
        Path("/opt/homebrew/opt/postgresql@17/bin") / name,
        Path("/usr/local/opt/postgresql@17/bin") / name,
        Path("/opt/homebrew/bin") / name,
        Path("/usr/local/bin") / name,
    ):
        if candidate.exists() and os.access(candidate, os.X_OK):
            return candidate
    resolved = shutil.which(name)
    if resolved:
        return Path(resolved)
    raise DisableExtrasError(f"{name} is unavailable")


def create_validated_backup(backup_dir: Path) -> Path:
    pg_dump = locate_postgres_tool("pg_dump")
    pg_restore = locate_postgres_tool("pg_restore")
    if backup_dir.exists() and backup_dir.is_symlink():
        raise DisableExtrasError("backup directory must not be a symlink")
    backup_dir.mkdir(parents=True, mode=0o700, exist_ok=True)
    backup_dir.chmod(0o700)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    target = backup_dir / f"paishu_knowledge-disable-v4-extras-{timestamp}.dump"
    with tempfile.NamedTemporaryFile(prefix=".paishu-disable-v4-extras-", suffix=".dump.partial", dir=backup_dir, delete=False) as tmp:
        temporary = Path(tmp.name)
    try:
        subprocess.run([str(pg_dump), "-d", "paishu_knowledge", "--format=custom", "--file", str(temporary)], check=True)
        subprocess.run([str(pg_restore), "--list", str(temporary)], stdout=subprocess.DEVNULL, check=True)
        temporary.replace(target)
        target.chmod(0o600)
        return target
    finally:
        if temporary.exists():
            temporary.unlink()


def validate_preflight(preflight: dict[str, Any], args: argparse.Namespace) -> set[str]:
    expected = {
        "collection": V4_COLLECTION,
        "allowlist_digest": args.expected_allowlist_digest,
        "marker_sha256": args.expected_marker_sha256,
        "manifest_sha256": args.expected_manifest_sha256,
        "entry_count": args.expected_entry_count,
    }
    for key, value in expected.items():
        if preflight.get(key) != value:
            raise DisableExtrasError(f"preflight {key} mismatch")
    entries = preflight.get("entries")
    if not isinstance(entries, list):
        raise DisableExtrasError("preflight entries are invalid")
    allowlist = {entry.get("relative_path") for entry in entries}
    if len(allowlist) != args.expected_entry_count or any(not isinstance(item, str) for item in allowlist):
        raise DisableExtrasError("preflight allowlist is invalid")
    return set(allowlist)


def verify_env(values: dict[str, str]) -> str:
    database_url = values.get("DATABASE_URL")
    if not database_url:
        raise DisableExtrasError("DATABASE_URL is missing")
    if values.get("KNOWLEDGE_DEFAULT_COLLECTION") != V4_COLLECTION:
        raise DisableExtrasError("knowledge service default collection is not v4")
    return database_url


def load_db_module() -> Any:
    try:
        from paishu_kb import db  # type: ignore
    except ImportError as exc:
        raise DisableExtrasError("paishu_kb.db is unavailable; run with the knowledge-service app on PYTHONPATH") from exc
    return db


def snapshot_documents(db: Any, collection: str) -> tuple[Any, list[dict[str, Any]]]:
    with db.connection() as conn:
        collection_row = conn.execute(
            "SELECT id, slug FROM kb_collections WHERE slug = %s AND status = 'active'",
            (collection,),
        ).fetchone()
        if collection_row is None:
            raise DisableExtrasError("active v4 collection is unavailable")
        rows = conn.execute(
            """
            SELECT id, collection_id, external_id, enabled, status
              FROM kb_documents
             WHERE collection_id = %s
               AND status != 'deprecated'
            """,
            (collection_row["id"],),
        ).fetchall()
    return collection_row, rows


def classify(rows: list[dict[str, Any]], allowlist: set[str]) -> dict[str, Any]:
    source = [row for row in rows if row["external_id"] in allowlist]
    extras = [row for row in rows if row["external_id"] not in allowlist]
    enabled_extras = [row for row in extras if bool(row["enabled"])]
    disabled_extras = [row for row in extras if not bool(row["enabled"])]
    missing = sorted(allowlist - {row["external_id"] for row in rows})
    return {
        "source": source,
        "extras": extras,
        "enabled_extras": enabled_extras,
        "disabled_extras": disabled_extras,
        "missing": missing,
    }


def assert_expected_state(state: dict[str, Any], args: argparse.Namespace) -> None:
    if len(state["source"]) != args.expected_entry_count:
        raise DisableExtrasError("source document count mismatch")
    if state["missing"]:
        raise DisableExtrasError("source allowlist documents are missing")
    if len(state["extras"]) != args.expected_extra_count:
        raise DisableExtrasError("extra document count mismatch")
    if len(state["enabled_extras"]) != args.expected_enabled_extra_count:
        raise DisableExtrasError("enabled extra document count mismatch")
    if len(state["disabled_extras"]) != args.expected_disabled_extra_count:
        raise DisableExtrasError("disabled extra document count mismatch")


def disable_enabled_extras(db: Any, collection_id: Any, enabled_extras: list[dict[str, Any]], *, actor: str) -> int:
    now = db.utc_now()
    with db.connection() as conn, conn.transaction():
        disabled = 0
        for row in enabled_extras:
            result = conn.execute(
                """
                UPDATE kb_documents
                   SET enabled = false, updated_at = %s
                 WHERE id = %s
                   AND collection_id = %s
                   AND status != 'deprecated'
                   AND enabled = true
             RETURNING id, collection_id, external_id
                """,
                (now, row["id"], collection_id),
            ).fetchone()
            if result is None:
                raise DisableExtrasError("extra document drifted during disable transaction")
            conn.execute(
                """
                INSERT INTO kb_audit_events (
                  id, event_type, actor, collection_id, document_id, details, created_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    uuid4(),
                    "knowledge.disabled",
                    actor,
                    result["collection_id"],
                    result["id"],
                    json.dumps({"external_id": result["external_id"], "enabled": False}, ensure_ascii=False),
                    now,
                ),
            )
            disabled += 1
    return disabled


def execute(args: argparse.Namespace) -> dict[str, Any]:
    project_root = args.project_root.resolve(strict=True)
    module = load_preflight_module()
    preflight = module.build_preflight(project_root)
    allowlist = validate_preflight(preflight, args)
    env_values = parse_env_file(args.env_file)
    database_url = verify_env(env_values)
    os.environ["DATABASE_URL"] = database_url
    db = load_db_module()
    db.open_pool()
    collection, rows = snapshot_documents(db, V4_COLLECTION)
    before = classify(rows, allowlist)
    assert_expected_state(before, args)
    extra_digest = sha256_bytes(("\n".join(sorted(row["external_id"] for row in before["extras"])) + "\n").encode("utf-8"))
    if extra_digest != args.expected_extra_digest:
        raise DisableExtrasError("extra document digest mismatch")
    if not args.apply:
        return {
            "schema_version": "paishu-ceo-agent/disable-v4-extra-documents-receipt-v1",
            "applied": False,
            "dry_run": True,
            "collection": V4_COLLECTION,
            "source_count": len(before["source"]),
            "extra_count": len(before["extras"]),
            "enabled_extra_count": len(before["enabled_extras"]),
            "disabled_extra_count": len(before["disabled_extras"]),
            "extra_digest": extra_digest,
            "allowlist_digest": preflight["allowlist_digest"],
            "marker_sha256": preflight["marker_sha256"],
            "manifest_sha256": preflight["manifest_sha256"],
        }
    backup = create_validated_backup(args.backup_dir)
    disabled = disable_enabled_extras(db, collection["id"], before["enabled_extras"], actor=args.actor)
    _, rows_after = snapshot_documents(db, V4_COLLECTION)
    after = classify(rows_after, allowlist)
    if after["missing"]:
        raise DisableExtrasError("source allowlist documents disappeared after apply")
    if len(after["enabled_extras"]) != 0:
        raise DisableExtrasError("enabled extras remain after apply")
    if len(after["extras"]) != args.expected_extra_count:
        raise DisableExtrasError("extra document count changed after apply")
    return {
        "schema_version": "paishu-ceo-agent/disable-v4-extra-documents-receipt-v1",
        "applied": True,
        "collection": V4_COLLECTION,
        "source_count": len(after["source"]),
        "extra_count": len(after["extras"]),
        "disabled_document_count": disabled,
        "enabled_extra_count_after": len(after["enabled_extras"]),
        "disabled_extra_count_after": len(after["disabled_extras"]),
        "extra_digest": extra_digest,
        "allowlist_digest": preflight["allowlist_digest"],
        "marker_sha256": preflight["marker_sha256"],
        "manifest_sha256": preflight["manifest_sha256"],
        "backup_path": str(backup),
        "backup_sha256": sha256_file(backup),
        "remote_provider_used": False,
        "documents_deleted": 0,
    }


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--project-root", type=Path, required=True)
    root.add_argument("--env-file", type=Path, default=DEFAULT_ENV_FILE)
    root.add_argument("--backup-dir", type=Path, default=DEFAULT_BACKUP_DIR)
    root.add_argument("--expected-allowlist-digest", default=DEFAULT_ALLOWLIST_DIGEST)
    root.add_argument("--expected-marker-sha256", default=DEFAULT_MARKER_SHA256)
    root.add_argument("--expected-manifest-sha256", default=DEFAULT_MANIFEST_SHA256)
    root.add_argument("--expected-entry-count", type=int, default=91)
    root.add_argument("--expected-extra-count", type=int, default=1232)
    root.add_argument("--expected-enabled-extra-count", type=int, default=1232)
    root.add_argument("--expected-disabled-extra-count", type=int, default=0)
    root.add_argument("--expected-extra-digest", default="sha256:22cf8f65ec94091224276b6c33fa3106d18fc09c2ea8bce50e57a68c8eb74e13")
    root.add_argument("--actor", default="paishu-governance-disable-v4-extras")
    root.add_argument("--apply", action="store_true")
    root.add_argument("--receipt", type=Path)
    return root


def main() -> int:
    args = parser().parse_args()
    try:
        result = execute(args)
    except (DisableExtrasError, OSError, UnicodeError, ValueError, subprocess.CalledProcessError) as exc:
        result = {
            "schema_version": "paishu-ceo-agent/disable-v4-extra-documents-receipt-v1",
            "applied": False,
            "error_class": type(exc).__name__,
            "error_code": "DISABLE_V4_EXTRAS_FAILED",
            "redacted_error_sha256": sha256_bytes(str(exc).encode("utf-8", errors="replace")),
        }
        if args.receipt:
            args.receipt.parent.mkdir(parents=True, exist_ok=True)
            args.receipt.write_bytes(json.dumps(result, ensure_ascii=True, indent=2, sort_keys=True).encode("utf-8") + b"\n")
            args.receipt.chmod(0o600)
        print(json.dumps(result, ensure_ascii=True, indent=2, sort_keys=True))
        return 1
    if args.receipt:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_bytes(json.dumps(result, ensure_ascii=True, indent=2, sort_keys=True).encode("utf-8") + b"\n")
        args.receipt.chmod(0o600)
    print(json.dumps(result, ensure_ascii=True, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
