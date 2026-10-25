#!/usr/bin/env python3
"""Store redacted repeated-work fingerprints without retaining conversation text."""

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
from typing import Any


FINGERPRINT_SCHEMA = "paishu-ceo-agent/task-fingerprint-v1"
DATABASE_SCHEMA = "paishu-ceo-agent/repetition-db-v1"
DIRECT_REQUEST_SCHEMA = "paishu-ceo-agent/user-sponsored-direct-skill-request-v1"
ALLOWED_FIELDS = {
    "schema_version",
    "event_id",
    "run_id",
    "observed_at",
    "goal_class",
    "output_type",
    "workflow_steps",
    "owner_capabilities",
    "validation_status",
    "failure_category",
    "source_ref_hash",
    "sensitive_data_included",
}
REQUIRED_FIELDS = ALLOWED_FIELDS.difference({"failure_category"})
SLUG = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")
OPAQUE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{7,127}")
SHA256 = re.compile(r"sha256:[0-9a-f]{64}")
VALIDATION_STATUSES = {"pass", "fail", "partial", "manual_check", "unavailable"}
MAX_LIST_ITEMS = 24
DIRECT_REQUEST_FIELDS = {
    "schema",
    "qualification_path",
    "request_id",
    "run_id",
    "owner_role",
    "explicit_owner_intent",
    "skill_name",
    "scope_binding",
    "automatic_route_boundary",
    "safety_and_release_gates",
    "privacy",
    "source_ref_hash",
}
DIRECT_SCOPE_FIELDS = {"scope_id", "skill_name", "portable_target"}
DIRECT_AUTOMATIC_BOUNDARY_FIELDS = {
    "qualification_used",
    "minimum_occurrences",
    "minimum_independent_run_ids",
    "thresholds_unchanged",
    "fabricated_evidence",
}
DIRECT_GATE_FIELDS = {
    "isolated_staging_only",
    "deterministic_evaluation_required",
    "shadow_evaluation_required",
    "portable_first_required",
    "separate_a3_portable_approval_required",
    "separate_a4_live_approval_required",
    "separate_a4_current_approval_required",
    "fresh_session_verification_required",
    "full_release_gate_required",
    "implicit_promotion_authority",
    "runtime_skill_dispatch",
}
DIRECT_PRIVACY_FIELDS = {
    "raw_user_text_retained",
    "session_content_retained",
    "contains_sensitive_data",
}


class StoreError(RuntimeError):
    """Raised when repetition evidence cannot be stored safely."""


def clean_database_path(database: Path, must_exist: bool) -> Path:
    if not database.is_absolute():
        raise StoreError("database path must be absolute")
    parent = database.parent
    if not parent.is_dir() or parent.is_symlink():
        raise StoreError("database parent must be an existing non-symlink directory")
    resolved = parent.resolve(strict=True) / database.name
    parts = resolved.parts
    for index in range(len(parts) - 1):
        if parts[index] == ".codex" and parts[index + 1] in {"sessions", "archived_sessions"}:
            raise StoreError("repetition database may not be stored in a raw session directory")
    if database.is_symlink() or resolved.is_symlink():
        raise StoreError("database may not be a symlink")
    if must_exist:
        if not resolved.is_file():
            raise StoreError("database does not exist")
        mode = stat.S_IMODE(resolved.stat().st_mode)
        if mode & 0o077:
            raise StoreError(f"database permissions are too broad: {oct(mode)}")
    elif resolved.exists():
        raise StoreError("database already exists")
    return resolved


def validate_slug_list(value: Any, field: str) -> list[str]:
    if not isinstance(value, list) or not value or len(value) > MAX_LIST_ITEMS:
        raise StoreError(f"{field} must contain 1-{MAX_LIST_ITEMS} values")
    if any(not isinstance(item, str) or not SLUG.fullmatch(item) for item in value):
        raise StoreError(f"{field} values must be lowercase non-sensitive slugs")
    return value


def validate_timestamp(value: Any) -> str:
    if not isinstance(value, str):
        raise StoreError("observed_at must be an ISO-8601 UTC timestamp")
    normalized = value.replace("Z", "+00:00")
    try:
        parsed = dt.datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise StoreError("observed_at must be an ISO-8601 UTC timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() != dt.timedelta(0):
        raise StoreError("observed_at must include UTC timezone")
    return parsed.astimezone(dt.timezone.utc).replace(microsecond=0).isoformat()


def validate_fingerprint(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise StoreError("fingerprint root must be an object")
    unknown = set(payload).difference(ALLOWED_FIELDS)
    missing = REQUIRED_FIELDS.difference(payload)
    if unknown:
        raise StoreError(f"fingerprint contains unsupported fields: {sorted(unknown)}")
    if missing:
        raise StoreError(f"fingerprint missing fields: {sorted(missing)}")
    if payload.get("schema_version") != FINGERPRINT_SCHEMA:
        raise StoreError("fingerprint schema mismatch")
    if payload.get("sensitive_data_included") is not False:
        raise StoreError("fingerprint must explicitly exclude sensitive data")
    for field in ("event_id", "run_id"):
        if not isinstance(payload.get(field), str) or not OPAQUE_ID.fullmatch(payload[field]):
            raise StoreError(f"{field} must be an opaque non-sensitive identifier")
    for field in ("goal_class", "output_type"):
        if not isinstance(payload.get(field), str) or not SLUG.fullmatch(payload[field]):
            raise StoreError(f"{field} must be a lowercase non-sensitive slug")
    workflow_steps = validate_slug_list(payload.get("workflow_steps"), "workflow_steps")
    owner_capabilities = validate_slug_list(payload.get("owner_capabilities"), "owner_capabilities")
    if len(set(owner_capabilities)) != len(owner_capabilities):
        raise StoreError("owner_capabilities must be unique")
    status = payload.get("validation_status")
    if status not in VALIDATION_STATUSES:
        raise StoreError("validation_status is invalid")
    failure = payload.get("failure_category")
    if failure is not None and (not isinstance(failure, str) or not SLUG.fullmatch(failure)):
        raise StoreError("failure_category must be null or a non-sensitive slug")
    source_ref = payload.get("source_ref_hash")
    if not isinstance(source_ref, str) or not SHA256.fullmatch(source_ref):
        raise StoreError("source_ref_hash must be a SHA-256 reference, never source text")

    return {
        "schema_version": FINGERPRINT_SCHEMA,
        "event_id": payload["event_id"],
        "run_id": payload["run_id"],
        "observed_at": validate_timestamp(payload["observed_at"]),
        "goal_class": payload["goal_class"],
        "output_type": payload["output_type"],
        "workflow_steps": workflow_steps,
        "owner_capabilities": sorted(owner_capabilities),
        "validation_status": status,
        "failure_category": failure,
        "source_ref_hash": source_ref,
        "sensitive_data_included": False,
    }


def require_exact_fields(value: Any, expected: set[str], field: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise StoreError(f"{field} must be an object")
    unknown = set(value).difference(expected)
    missing = expected.difference(value)
    if unknown:
        raise StoreError(f"{field} contains unsupported fields: {sorted(unknown)}")
    if missing:
        raise StoreError(f"{field} missing fields: {sorted(missing)}")
    return value


def validate_user_sponsored_direct_skill_request(payload: Any) -> dict[str, Any]:
    """Validate a direct owner sponsorship without reading or writing repetition state."""
    request = require_exact_fields(payload, DIRECT_REQUEST_FIELDS, "direct request")
    if request.get("schema") != DIRECT_REQUEST_SCHEMA:
        raise StoreError("direct request schema mismatch")
    if request.get("qualification_path") != "user-sponsored-direct":
        raise StoreError("direct request qualification path mismatch")
    for field in ("request_id", "run_id"):
        if not isinstance(request.get(field), str) or not OPAQUE_ID.fullmatch(request[field]):
            raise StoreError(f"{field} must be an opaque non-sensitive identifier")
    if request.get("owner_role") != "paishu-owner":
        raise StoreError("direct request must be sponsored by the PAISHU owner")
    if request.get("explicit_owner_intent") != "create-named-paishu-skill":
        raise StoreError("direct request must carry explicit creation intent")
    skill_name = request.get("skill_name")
    if not isinstance(skill_name, str) or not SLUG.fullmatch(skill_name):
        raise StoreError("direct request must name one exact Skill slug")

    scope = require_exact_fields(request.get("scope_binding"), DIRECT_SCOPE_FIELDS, "scope_binding")
    expected_target = f"portable-runtime/.codex/skills/{skill_name}"
    if scope != {
        "scope_id": f"skill:{skill_name}",
        "skill_name": skill_name,
        "portable_target": expected_target,
    }:
        raise StoreError("direct request scope must exactly bind the named Portable Skill target")

    automatic = require_exact_fields(
        request.get("automatic_route_boundary"),
        DIRECT_AUTOMATIC_BOUNDARY_FIELDS,
        "automatic_route_boundary",
    )
    if automatic != {
        "qualification_used": False,
        "minimum_occurrences": 3,
        "minimum_independent_run_ids": 2,
        "thresholds_unchanged": True,
        "fabricated_evidence": False,
    }:
        raise StoreError("automatic 3/2 semantics must remain exact and unused")

    gates = require_exact_fields(
        request.get("safety_and_release_gates"), DIRECT_GATE_FIELDS, "safety_and_release_gates"
    )
    required_true = DIRECT_GATE_FIELDS.difference(
        {"implicit_promotion_authority", "runtime_skill_dispatch"}
    )
    if any(gates.get(field) is not True for field in required_true):
        raise StoreError("all safety, evaluation, Portable-first, and release gates are required")
    if gates.get("implicit_promotion_authority") is not False:
        raise StoreError("direct request grants no implicit promotion authority")
    if gates.get("runtime_skill_dispatch") is not False:
        raise StoreError("direct request cannot dispatch a Skill as runtime owner")

    privacy = require_exact_fields(request.get("privacy"), DIRECT_PRIVACY_FIELDS, "privacy")
    if any(privacy.get(field) is not False for field in DIRECT_PRIVACY_FIELDS):
        raise StoreError("direct request may retain no raw, session, or sensitive content")
    source_ref = request.get("source_ref_hash")
    if not isinstance(source_ref, str) or not SHA256.fullmatch(source_ref):
        raise StoreError("source_ref_hash must be a SHA-256 reference")

    return {
        "schema": DIRECT_REQUEST_SCHEMA,
        "qualification_path": "user-sponsored-direct",
        "request_id": request["request_id"],
        "run_id": request["run_id"],
        "owner_role": "paishu-owner",
        "explicit_owner_intent": "create-named-paishu-skill",
        "skill_name": skill_name,
        "scope_binding": scope,
        "automatic_route_boundary": automatic,
        "safety_and_release_gates": gates,
        "privacy": privacy,
        "source_ref_hash": source_ref,
        "promotion_authorized": False,
    }


def signature(fingerprint: dict[str, Any]) -> str:
    reusable_shape = {
        "goal_class": fingerprint["goal_class"],
        "output_type": fingerprint["output_type"],
        "workflow_steps": fingerprint["workflow_steps"],
        "owner_capabilities": fingerprint["owner_capabilities"],
    }
    encoded = json.dumps(reusable_shape, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def configure(connection: sqlite3.Connection, query_only: bool = False) -> None:
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA trusted_schema = OFF")
    connection.execute("PRAGMA busy_timeout = 5000")
    if query_only:
        connection.execute("PRAGMA query_only = ON")


def verify_schema(connection: sqlite3.Connection) -> None:
    try:
        row = connection.execute("SELECT value FROM metadata WHERE key = 'schema_version'").fetchone()
        version = connection.execute("PRAGMA user_version").fetchone()
    except sqlite3.DatabaseError as exc:
        raise StoreError(f"invalid repetition database: {exc}") from exc
    if row is None or row[0] != DATABASE_SCHEMA or version is None or version[0] != 1:
        raise StoreError("repetition database schema mismatch")


def initialize_database(database: Path) -> None:
    path = clean_database_path(database, must_exist=False)
    descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(descriptor)
    try:
        connection = sqlite3.connect(path)
        try:
            configure(connection)
            with connection:
                connection.execute("PRAGMA user_version = 1")
                connection.execute(
                    "CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL) WITHOUT ROWID"
                )
                connection.execute(
                    "INSERT INTO metadata(key, value) VALUES ('schema_version', ?)",
                    (DATABASE_SCHEMA,),
                )
                connection.execute(
                    """
                    CREATE TABLE observations (
                        event_id TEXT PRIMARY KEY,
                        run_id TEXT NOT NULL,
                        observed_at TEXT NOT NULL,
                        signature TEXT NOT NULL,
                        goal_class TEXT NOT NULL,
                        output_type TEXT NOT NULL,
                        workflow_steps_json TEXT NOT NULL,
                        owner_capabilities_json TEXT NOT NULL,
                        validation_status TEXT NOT NULL,
                        failure_category TEXT,
                        source_ref_hash TEXT NOT NULL UNIQUE,
                        sensitive_data_included INTEGER NOT NULL DEFAULT 0
                            CHECK (sensitive_data_included = 0)
                    ) WITHOUT ROWID
                    """
                )
                connection.execute(
                    "CREATE INDEX observations_signature ON observations(signature, run_id)"
                )
        finally:
            connection.close()
        os.chmod(path, 0o600)
    except Exception:
        path.unlink(missing_ok=True)
        raise


def connect_existing(database: Path, query_only: bool = False) -> sqlite3.Connection:
    path = clean_database_path(database, must_exist=True)
    mode = "ro" if query_only else "rw"
    connection = sqlite3.connect(f"file:{path}?mode={mode}", uri=True)
    try:
        configure(connection, query_only=query_only)
        verify_schema(connection)
    except Exception:
        connection.close()
        raise
    return connection


def record_fingerprint(database: Path, fingerprint: dict[str, Any]) -> str:
    fingerprint = validate_fingerprint(fingerprint)
    fingerprint_signature = signature(fingerprint)
    connection = connect_existing(database)
    try:
        try:
            with connection:
                connection.execute(
                    """
                    INSERT INTO observations (
                        event_id, run_id, observed_at, signature, goal_class,
                        output_type, workflow_steps_json, owner_capabilities_json,
                        validation_status, failure_category, source_ref_hash,
                        sensitive_data_included
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
                    """,
                    (
                        fingerprint["event_id"],
                        fingerprint["run_id"],
                        fingerprint["observed_at"],
                        fingerprint_signature,
                        fingerprint["goal_class"],
                        fingerprint["output_type"],
                        json.dumps(fingerprint["workflow_steps"], separators=(",", ":")),
                        json.dumps(fingerprint["owner_capabilities"], separators=(",", ":")),
                        fingerprint["validation_status"],
                        fingerprint["failure_category"],
                        fingerprint["source_ref_hash"],
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise StoreError("duplicate or conflicting fingerprint evidence") from exc
    finally:
        connection.close()
    return fingerprint_signature


def candidates(database: Path, minimum_occurrences: int = 3, minimum_runs: int = 2) -> list[dict[str, Any]]:
    if not (3 <= minimum_occurrences <= 1000):
        raise StoreError("minimum_occurrences must be between 3 and 1000")
    if not (2 <= minimum_runs <= minimum_occurrences):
        raise StoreError("minimum_runs must be between 2 and minimum_occurrences")
    connection = connect_existing(database, query_only=True)
    try:
        rows = connection.execute(
            """
            SELECT signature, goal_class, output_type, workflow_steps_json,
                   owner_capabilities_json, COUNT(*) AS occurrences,
                   COUNT(DISTINCT run_id) AS independent_runs,
                   MIN(observed_at) AS first_observed_at,
                   MAX(observed_at) AS last_observed_at,
                   SUM(CASE WHEN validation_status = 'pass' THEN 1 ELSE 0 END) AS passes
            FROM observations
            GROUP BY signature, goal_class, output_type, workflow_steps_json,
                     owner_capabilities_json
            HAVING COUNT(*) >= ? AND COUNT(DISTINCT run_id) >= ?
            ORDER BY occurrences DESC, independent_runs DESC, signature ASC
            """,
            (minimum_occurrences, minimum_runs),
        ).fetchall()
    finally:
        connection.close()
    return [
        {
            "signature": row[0],
            "goal_class": row[1],
            "output_type": row[2],
            "workflow_steps": json.loads(row[3]),
            "owner_capabilities": json.loads(row[4]),
            "occurrences": row[5],
            "independent_runs": row[6],
            "first_observed_at": row[7],
            "last_observed_at": row[8],
            "passing_occurrences": row[9],
            "promotion_authorized": False,
        }
        for row in rows
    ]


def init_command(args: argparse.Namespace) -> int:
    initialize_database(Path(args.database))
    print(json.dumps({"ok": True, "database": str(Path(args.database)), "schema": DATABASE_SCHEMA}))
    return 0


def record_command(args: argparse.Namespace) -> int:
    if not args.confirm_redacted:
        raise StoreError("record requires --confirm-redacted")
    try:
        payload = json.loads(Path(args.fingerprint).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StoreError(f"cannot read fingerprint: {exc}") from exc
    fingerprint_signature = record_fingerprint(Path(args.database), payload)
    print(json.dumps({"ok": True, "signature": fingerprint_signature}))
    return 0


def candidates_command(args: argparse.Namespace) -> int:
    result = candidates(Path(args.database), args.minimum_occurrences, args.minimum_runs)
    print(
        json.dumps(
            {
                "ok": True,
                "candidate_count": len(result),
                "threshold": {
                    "minimum_occurrences": args.minimum_occurrences,
                    "minimum_independent_runs": args.minimum_runs,
                },
                "candidates": result,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def validate_direct_request_command(args: argparse.Namespace) -> int:
    try:
        payload = json.loads(Path(args.request).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StoreError(f"cannot read direct request: {exc}") from exc
    result = validate_user_sponsored_direct_skill_request(payload)
    digest = "sha256:" + hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    print(json.dumps({"ok": True, "request_digest": digest, "request": result}, indent=2))
    return 0


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    init_parser = commands.add_parser("init", help="create a new private repetition database")
    init_parser.add_argument("--database", required=True)
    init_parser.set_defaults(func=init_command)
    record_parser = commands.add_parser("record", help="record one validated redacted fingerprint")
    record_parser.add_argument("--database", required=True)
    record_parser.add_argument("--fingerprint", required=True)
    record_parser.add_argument("--confirm-redacted", action="store_true")
    record_parser.set_defaults(func=record_command)
    candidate_parser = commands.add_parser("candidates", help="query evidence-qualified repetition")
    candidate_parser.add_argument("--database", required=True)
    candidate_parser.add_argument("--minimum-occurrences", type=int, default=3)
    candidate_parser.add_argument("--minimum-runs", type=int, default=2)
    candidate_parser.set_defaults(func=candidates_command)
    direct_parser = commands.add_parser(
        "validate-direct-request",
        help="validate one redacted user-sponsored direct Skill request without database access",
    )
    direct_parser.add_argument("--request", required=True)
    direct_parser.set_defaults(func=validate_direct_request_command)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return int(args.func(args))
    except (StoreError, sqlite3.DatabaseError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
