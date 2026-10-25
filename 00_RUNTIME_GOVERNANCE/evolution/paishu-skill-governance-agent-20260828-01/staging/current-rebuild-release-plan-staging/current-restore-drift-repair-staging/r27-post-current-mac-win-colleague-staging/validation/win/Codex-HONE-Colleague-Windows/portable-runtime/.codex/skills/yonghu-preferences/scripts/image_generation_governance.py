#!/usr/bin/env python3
"""Record redacted image-task occurrences and emit one foreground CEO handoff.

The store never accepts raw prompts, image bytes, attachments, customer identity,
or tool payloads. It records at most one semantic image-demand occurrence per
completed user task. Candidate creation is represented by a foreground
CEO_SCOPE_V1 packet; this script never promotes, installs, deletes, or syncs a
Skill.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sqlite3
import stat
import sys
from pathlib import Path
from typing import Any, Iterable


OCCURRENCE_SCHEMA = "paihang-image-generation/task-occurrence-v1"
DATABASE_SCHEMA = "paihang-image-generation/repetition-db-v1"
TRIGGER_SCHEMA = "paihang-image-generation/skill-factory-trigger-v1"
REGISTRY_SCHEMA = "image-generation-registry/v1"
MINIMUM_OCCURRENCES = 4
MINIMUM_RUNS = 2
OPAQUE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{7,127}")
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
SHA256 = re.compile(r"sha256:[0-9a-f]{64}")
ALLOWED_OCCURRENCE_FIELDS = {
    "schema_version",
    "task_id",
    "run_id",
    "observed_at",
    "semantic_demand_class",
    "completion_status",
    "support_status",
    "evidence_hash",
    "raw_prompt_included",
    "image_data_included",
    "sensitive_data_included",
}
TRIGGER_STATES = {"open", "accepted", "rejected", "closed"}


class GovernanceError(RuntimeError):
    """Raised when image-generation governance evidence is unsafe or invalid."""


def _utc_timestamp(value: Any) -> str:
    if not isinstance(value, str):
        raise GovernanceError("observed_at must be an ISO-8601 UTC timestamp")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise GovernanceError("observed_at must be an ISO-8601 UTC timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() != dt.timedelta(0):
        raise GovernanceError("observed_at must include the UTC timezone")
    return parsed.astimezone(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def validate_occurrence(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise GovernanceError("occurrence must be an object")
    unknown = sorted(set(payload) - ALLOWED_OCCURRENCE_FIELDS)
    missing = sorted(ALLOWED_OCCURRENCE_FIELDS - set(payload))
    if unknown:
        raise GovernanceError(f"occurrence contains unsupported fields: {unknown}")
    if missing:
        raise GovernanceError(f"occurrence is missing fields: {missing}")
    if payload["schema_version"] != OCCURRENCE_SCHEMA:
        raise GovernanceError("occurrence schema mismatch")
    for field in ("task_id", "run_id"):
        if not isinstance(payload[field], str) or not OPAQUE_ID.fullmatch(payload[field]):
            raise GovernanceError(f"{field} must be an opaque non-sensitive identifier")
    demand_class = payload["semantic_demand_class"]
    if not isinstance(demand_class, str) or not SLUG.fullmatch(demand_class):
        raise GovernanceError("semantic_demand_class must be a non-sensitive slug")
    if payload["completion_status"] not in {"completed", "partial", "unavailable"}:
        raise GovernanceError("invalid completion_status")
    if payload["support_status"] not in {"supported", "unsupported"}:
        raise GovernanceError("invalid support_status")
    if not isinstance(payload["evidence_hash"], str) or not SHA256.fullmatch(payload["evidence_hash"]):
        raise GovernanceError("evidence_hash must be a SHA-256 of redacted completion evidence")
    for field in ("raw_prompt_included", "image_data_included", "sensitive_data_included"):
        if payload[field] is not False:
            raise GovernanceError(f"{field} must be false")
    return {
        "schema_version": OCCURRENCE_SCHEMA,
        "task_id": payload["task_id"],
        "run_id": payload["run_id"],
        "observed_at": _utc_timestamp(payload["observed_at"]),
        "semantic_demand_class": demand_class,
        "completion_status": payload["completion_status"],
        "support_status": payload["support_status"],
        "evidence_hash": payload["evidence_hash"],
        "raw_prompt_included": False,
        "image_data_included": False,
        "sensitive_data_included": False,
    }


def _database_path(database: Path, must_exist: bool) -> Path:
    if not database.is_absolute():
        raise GovernanceError("database path must be absolute")
    parent = database.parent
    if not parent.is_dir() or parent.is_symlink():
        raise GovernanceError("database parent must be an existing non-symlink directory")
    resolved = parent.resolve(strict=True) / database.name
    for index, part in enumerate(resolved.parts[:-1]):
        if part == ".codex" and resolved.parts[index + 1] in {"sessions", "archived_sessions"}:
            raise GovernanceError("database cannot be stored in a conversation-session directory")
    if database.is_symlink() or resolved.is_symlink():
        raise GovernanceError("database cannot be a symlink")
    if must_exist:
        if not resolved.is_file():
            raise GovernanceError("database does not exist")
        if stat.S_IMODE(resolved.stat().st_mode) & 0o077:
            raise GovernanceError("database permissions must be 0600")
    elif resolved.exists():
        raise GovernanceError("database already exists")
    return resolved


def _configure(connection: sqlite3.Connection, query_only: bool = False) -> None:
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA trusted_schema = OFF")
    connection.execute("PRAGMA busy_timeout = 5000")
    if query_only:
        connection.execute("PRAGMA query_only = ON")


def initialize_database(database: Path) -> None:
    path = _database_path(database, must_exist=False)
    descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(descriptor)
    try:
        connection = sqlite3.connect(path)
        try:
            _configure(connection)
            with connection:
                connection.execute("PRAGMA user_version = 1")
                connection.execute("CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL) WITHOUT ROWID")
                connection.execute("INSERT INTO metadata(key, value) VALUES ('schema_version', ?)", (DATABASE_SCHEMA,))
                connection.execute(
                    """
                    CREATE TABLE occurrences (
                        occurrence_id TEXT PRIMARY KEY,
                        task_id TEXT NOT NULL UNIQUE,
                        run_id TEXT NOT NULL,
                        observed_at TEXT NOT NULL,
                        semantic_demand_class TEXT NOT NULL,
                        completion_status TEXT NOT NULL CHECK (completion_status = 'completed'),
                        support_status TEXT NOT NULL CHECK (support_status = 'supported'),
                        evidence_hash TEXT NOT NULL,
                        raw_prompt_included INTEGER NOT NULL DEFAULT 0 CHECK (raw_prompt_included = 0),
                        image_data_included INTEGER NOT NULL DEFAULT 0 CHECK (image_data_included = 0),
                        sensitive_data_included INTEGER NOT NULL DEFAULT 0 CHECK (sensitive_data_included = 0)
                    ) WITHOUT ROWID
                    """
                )
                connection.execute("CREATE INDEX occurrences_demand ON occurrences(semantic_demand_class, observed_at, occurrence_id)")
                connection.execute(
                    """
                    CREATE TABLE triggers (
                        trigger_id TEXT PRIMARY KEY,
                        semantic_demand_class TEXT NOT NULL,
                        evidence_set_hash TEXT NOT NULL UNIQUE,
                        occurrence_count INTEGER NOT NULL,
                        independent_runs INTEGER NOT NULL,
                        asset_decision TEXT NOT NULL,
                        existing_owner TEXT,
                        state TEXT NOT NULL CHECK (state IN ('open', 'accepted', 'rejected', 'closed')),
                        packet_json TEXT NOT NULL
                    ) WITHOUT ROWID
                    """
                )
        finally:
            connection.close()
        os.chmod(path, 0o600)
    except Exception:
        path.unlink(missing_ok=True)
        raise


def _connect(database: Path, query_only: bool = False) -> sqlite3.Connection:
    path = _database_path(database, must_exist=True)
    connection = sqlite3.connect(f"file:{path}?mode={'ro' if query_only else 'rw'}", uri=True)
    try:
        _configure(connection, query_only=query_only)
        metadata = connection.execute("SELECT value FROM metadata WHERE key = 'schema_version'").fetchone()
        user_version = connection.execute("PRAGMA user_version").fetchone()
        if metadata is None or metadata[0] != DATABASE_SCHEMA or user_version is None or user_version[0] != 1:
            raise GovernanceError("database schema mismatch")
    except Exception:
        connection.close()
        raise
    return connection


def _occurrence_id(occurrence: dict[str, Any]) -> str:
    stable = {
        "task_id": occurrence["task_id"],
        "run_id": occurrence["run_id"],
        "semantic_demand_class": occurrence["semantic_demand_class"],
        "evidence_hash": occurrence["evidence_hash"],
    }
    digest = hashlib.sha256(json.dumps(stable, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return f"occ-{digest[:32]}"


def _registry_owner(registry: Path, demand_class: str) -> str | None:
    try:
        data = json.loads(registry.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise GovernanceError(f"cannot read generated image registry: {exc}") from exc
    if data.get("schema_version") != REGISTRY_SCHEMA:
        raise GovernanceError("image registry schema mismatch")
    verticals = data.get("verticals")
    if not isinstance(verticals, list) or data.get("vertical_count") != len(verticals):
        raise GovernanceError("image registry vertical count mismatch")
    owners = [item.get("owner") for item in verticals if demand_class in item.get("demand_classes", [])]
    if len(owners) > 1:
        raise GovernanceError("semantic demand class has multiple registered owners")
    if not owners:
        return None
    owner = owners[0]
    if not isinstance(owner, str) or not SLUG.fullmatch(owner):
        raise GovernanceError("registered owner is invalid")
    return owner


def _qualification(connection: sqlite3.Connection, demand_class: str) -> tuple[int, int, str]:
    rows = connection.execute(
        """
        SELECT occurrence_id, run_id
        FROM occurrences
        WHERE semantic_demand_class = ?
        ORDER BY observed_at ASC, occurrence_id ASC
        """,
        (demand_class,),
    ).fetchall()
    occurrence_count = len(rows)
    independent_runs = len({row[1] for row in rows})
    evidence_payload = {"semantic_demand_class": demand_class, "occurrence_ids": sorted(row[0] for row in rows)}
    evidence_set_hash = "sha256:" + hashlib.sha256(
        json.dumps(evidence_payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return occurrence_count, independent_runs, evidence_set_hash


def _trigger_packet(
    demand_class: str,
    evidence_set_hash: str,
    occurrence_count: int,
    independent_runs: int,
    owner: str | None,
) -> dict[str, Any]:
    asset_decision = "extend-existing" if owner else "new-skill"
    trigger_digest = hashlib.sha256(f"{demand_class}|{evidence_set_hash}".encode()).hexdigest()
    return {
        "schema_version": TRIGGER_SCHEMA,
        "trigger_id": f"image-skill-{trigger_digest[:24]}",
        "route_contract": "CEO_SCOPE_V1",
        "mode": "SKILL_FACTORY",
        "match_reason": "image-generation-repetition-threshold",
        "scope": {
            "semantic_demand_class": demand_class,
            "occurrence_count": occurrence_count,
            "independent_runs": independent_runs,
            "evidence_set_hash": evidence_set_hash,
        },
        "asset_decision": asset_decision,
        "existing_owner": owner,
        "candidate_generation": "automatic-in-foreground-ceo-transaction",
        "candidate_evaluation": "automatic-in-foreground-ceo-transaction",
        "auto_promotion": False,
        "portable_promotion_authorized": False,
        "live_sync_authorized": False,
        "deletion_authorized": False,
        "current_rebuild_authorized": False,
        "raw_prompt_included": False,
        "image_data_included": False,
        "sensitive_data_included": False,
    }


def record_occurrence(database: Path, occurrence: dict[str, Any], registry: Path) -> dict[str, Any]:
    occurrence = validate_occurrence(occurrence)
    if occurrence["completion_status"] != "completed" or occurrence["support_status"] != "supported":
        return {"recorded": False, "reason": "not-a-supported-completed-task", "foreground_task": None}

    connection = _connect(database)
    try:
        connection.execute("BEGIN IMMEDIATE")
        try:
            occurrence_id = _occurrence_id(occurrence)
            try:
                connection.execute(
                    """
                    INSERT INTO occurrences (
                        occurrence_id, task_id, run_id, observed_at,
                        semantic_demand_class, completion_status, support_status,
                        evidence_hash, raw_prompt_included, image_data_included,
                        sensitive_data_included
                    ) VALUES (?, ?, ?, ?, ?, 'completed', 'supported', ?, 0, 0, 0)
                    """,
                    (
                        occurrence_id,
                        occurrence["task_id"],
                        occurrence["run_id"],
                        occurrence["observed_at"],
                        occurrence["semantic_demand_class"],
                        occurrence["evidence_hash"],
                    ),
                )
            except sqlite3.IntegrityError:
                connection.rollback()
                return {"recorded": False, "reason": "task-already-recorded", "foreground_task": None}

            count, run_count, evidence_set_hash = _qualification(connection, occurrence["semantic_demand_class"])
            packet = None
            if count >= MINIMUM_OCCURRENCES and run_count >= MINIMUM_RUNS:
                existing = connection.execute(
                    "SELECT packet_json FROM triggers WHERE semantic_demand_class = ? LIMIT 1",
                    (occurrence["semantic_demand_class"],),
                ).fetchone()
                if existing is None:
                    owner = _registry_owner(registry, occurrence["semantic_demand_class"])
                    packet = _trigger_packet(
                        occurrence["semantic_demand_class"], evidence_set_hash, count, run_count, owner
                    )
                    connection.execute(
                        """
                        INSERT INTO triggers (
                            trigger_id, semantic_demand_class, evidence_set_hash,
                            occurrence_count, independent_runs, asset_decision,
                            existing_owner, state, packet_json
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, 'open', ?)
                        """,
                        (
                            packet["trigger_id"],
                            occurrence["semantic_demand_class"],
                            evidence_set_hash,
                            count,
                            run_count,
                            packet["asset_decision"],
                            packet["existing_owner"],
                            json.dumps(packet, sort_keys=True, separators=(",", ":")),
                        ),
                    )
            connection.commit()
            return {
                "recorded": True,
                "occurrence_id": occurrence_id,
                "semantic_demand_class": occurrence["semantic_demand_class"],
                "occurrence_count": count,
                "independent_runs": run_count,
                "foreground_task": packet,
            }
        except Exception:
            connection.rollback()
            raise
    finally:
        connection.close()


def query_status(database: Path) -> dict[str, Any]:
    connection = _connect(database, query_only=True)
    try:
        counts = connection.execute(
            """
            SELECT semantic_demand_class, COUNT(*), COUNT(DISTINCT run_id)
            FROM occurrences
            GROUP BY semantic_demand_class
            ORDER BY semantic_demand_class
            """
        ).fetchall()
        triggers = connection.execute(
            """
            SELECT trigger_id, semantic_demand_class, evidence_set_hash,
                   occurrence_count, independent_runs, asset_decision,
                   existing_owner, state, packet_json
            FROM triggers
            ORDER BY trigger_id
            """
        ).fetchall()
    finally:
        connection.close()
    return {
        "schema_version": DATABASE_SCHEMA,
        "threshold": {"minimum_occurrences": MINIMUM_OCCURRENCES, "minimum_runs": MINIMUM_RUNS},
        "demand_classes": [
            {"semantic_demand_class": row[0], "occurrence_count": row[1], "independent_runs": row[2]}
            for row in counts
        ],
        "triggers": [
            {
                "trigger_id": row[0],
                "semantic_demand_class": row[1],
                "evidence_set_hash": row[2],
                "occurrence_count": row[3],
                "independent_runs": row[4],
                "asset_decision": row[5],
                "existing_owner": row[6],
                "state": row[7],
                "packet": json.loads(row[8]),
            }
            for row in triggers
        ],
    }


def resolve_trigger(database: Path, trigger_id: str, state: str) -> None:
    if not OPAQUE_ID.fullmatch(trigger_id):
        raise GovernanceError("trigger_id is invalid")
    if state not in TRIGGER_STATES - {"open"}:
        raise GovernanceError("state must be accepted, rejected, or closed")
    connection = _connect(database)
    try:
        with connection:
            cursor = connection.execute("UPDATE triggers SET state = ? WHERE trigger_id = ?", (state, trigger_id))
            if cursor.rowcount != 1:
                raise GovernanceError("trigger does not exist")
    finally:
        connection.close()


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("--database", type=Path, required=True)

    record_parser = subparsers.add_parser("record")
    record_parser.add_argument("--database", type=Path, required=True)
    record_parser.add_argument("--occurrence", type=Path, required=True)
    record_parser.add_argument("--registry", type=Path, required=True)
    record_parser.add_argument("--confirm-redacted", action="store_true")

    query_parser = subparsers.add_parser("query")
    query_parser.add_argument("--database", type=Path, required=True)

    resolve_parser = subparsers.add_parser("resolve")
    resolve_parser.add_argument("--database", type=Path, required=True)
    resolve_parser.add_argument("--trigger-id", required=True)
    resolve_parser.add_argument("--state", choices=sorted(TRIGGER_STATES - {"open"}), required=True)
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        if args.command == "init":
            initialize_database(args.database)
            result = {"status": "pass", "database": str(args.database), "schema_version": DATABASE_SCHEMA}
        elif args.command == "record":
            if not args.confirm_redacted:
                raise GovernanceError("record requires --confirm-redacted")
            payload = json.loads(args.occurrence.read_text(encoding="utf-8"))
            result = record_occurrence(args.database, payload, args.registry)
            result["status"] = "pass"
        elif args.command == "query":
            result = query_status(args.database)
            result["status"] = "pass"
        else:
            resolve_trigger(args.database, args.trigger_id, args.state)
            result = {"status": "pass", "trigger_id": args.trigger_id, "state": args.state}
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (GovernanceError, OSError, json.JSONDecodeError, sqlite3.DatabaseError) as exc:
        print(json.dumps({"status": "fail", "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
