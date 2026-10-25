#!/usr/bin/env python3
"""Capture redacted, deterministic state for allowlisted non-file resources.

Only two resource types exist: the local PAISHU PostgreSQL logical schema and
the PAISHU vector-service launchd identity.  Callers supply typed identities,
never commands, SQL, credentials, or arbitrary paths.  Returned receipts contain
only normalized metadata and aggregate counts; raw provider output is discarded.
"""

from __future__ import annotations

import hashlib
import json
import os
import plistlib
import re
import stat
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit


SCHEMA = "paishu-ceo-agent/typed-resource-binding-v1"
RECEIPT_SCHEMA = "paishu-ceo-agent/typed-resource-state-v1"
RESOURCE_TYPES = {"postgresql_schema", "launchd_service"}
SHA256 = re.compile(r"^[0-9a-f]{64}$")
SLUG = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
POSTGRES_FIELDS = {
    "config_realpath", "runtime_python_path", "runtime_python_resolved_realpath",
    "runtime_python_target_sha256", "database_name", "schema_name",
    "migration_table", "migration_source_realpath", "migration_source_sha256",
    "tracked_tables", "tracked_indexes", "expected_document_count",
    "expected_enabled_document_count", "expected_active_chunk_count",
}
LAUNCHD_FIELDS = {"domain", "label", "plist_realpath"}


class ResourceStateError(ValueError):
    """Stable fail-closed resource-state error without raw output."""


def _canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def _sha(value: Any) -> str:
    return hashlib.sha256(_canonical_json(value)).hexdigest()


def _strict_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise ResourceStateError("duplicate JSON field")
        value[key] = item
    return value


def _safe_file(value: str, label: str) -> Path:
    path = Path(value)
    if not path.is_absolute() or os.path.realpath(path) != str(path):
        raise ResourceStateError(f"{label} must be an absolute resolved realpath")
    try:
        mode = path.stat(follow_symlinks=False).st_mode
    except OSError as exc:
        raise ResourceStateError(f"{label} is unavailable") from exc
    if not stat.S_ISREG(mode) or path.is_symlink():
        raise ResourceStateError(f"{label} must be a regular non-symlink file")
    return path


def _safe_runtime_python(identity: dict[str, Any]) -> Path:
    path = Path(identity["runtime_python_path"])
    allowlisted = Path.home() / "Library/Application Support/PAISHU/knowledge-service/venv/bin/python"
    if path != allowlisted or not path.is_absolute():
        raise ResourceStateError("PostgreSQL probe runtime path is not allowlisted")
    try:
        mode = path.lstat().st_mode
        resolved = path.resolve(strict=True)
        resolved_mode = resolved.stat().st_mode
    except OSError as exc:
        raise ResourceStateError("PostgreSQL probe runtime is unavailable") from exc
    if not stat.S_ISLNK(mode) or not stat.S_ISREG(resolved_mode) or not os.access(resolved, os.X_OK):
        raise ResourceStateError("PostgreSQL probe runtime identity is invalid")
    if str(resolved) != identity["runtime_python_resolved_realpath"]:
        raise ResourceStateError("PostgreSQL probe runtime target drifted")
    if hashlib.sha256(resolved.read_bytes()).hexdigest() != identity["runtime_python_target_sha256"]:
        raise ResourceStateError("PostgreSQL probe runtime target hash drifted")
    return path


def validate_binding(value: Any, *, require_hash: bool = True) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != {
        "schema_version", "resource_id", "resource_type", "identity", "current_state_hash",
    }:
        raise ResourceStateError("typed resource binding fields mismatch")
    if value.get("schema_version") != SCHEMA:
        raise ResourceStateError("typed resource binding schema mismatch")
    resource_id = value.get("resource_id")
    resource_type = value.get("resource_type")
    identity = value.get("identity")
    if not isinstance(resource_id, str) or not SLUG.fullmatch(resource_id):
        raise ResourceStateError("typed resource id is invalid")
    if resource_type not in RESOURCE_TYPES or not isinstance(identity, dict):
        raise ResourceStateError("typed resource type or identity is invalid")
    expected_fields = POSTGRES_FIELDS if resource_type == "postgresql_schema" else LAUNCHD_FIELDS
    if set(identity) != expected_fields:
        raise ResourceStateError("typed resource identity fields mismatch")
    if resource_type == "postgresql_schema":
        _safe_file(identity["config_realpath"], "PostgreSQL config")
        _safe_runtime_python(identity)
        migration_source = _safe_file(identity["migration_source_realpath"], "PostgreSQL migration source")
        if hashlib.sha256(migration_source.read_bytes()).hexdigest() != identity["migration_source_sha256"]:
            raise ResourceStateError("PostgreSQL migration source hash drifted")
        for field in ("database_name", "schema_name", "migration_table"):
            if not isinstance(identity[field], str) or not SLUG.fullmatch(identity[field]):
                raise ResourceStateError(f"PostgreSQL {field} is invalid")
        for field in ("tracked_tables", "tracked_indexes"):
            values = identity[field]
            if (
                not isinstance(values, list) or not values
                or values != sorted(values) or len(values) != len(set(values))
                or any(not isinstance(item, str) or not SLUG.fullmatch(item) for item in values)
            ):
                raise ResourceStateError(f"PostgreSQL {field} is invalid")
        if identity["migration_table"] not in identity["tracked_tables"]:
            raise ResourceStateError("PostgreSQL migration table is not tracked")
        for field in (
            "expected_document_count", "expected_enabled_document_count",
            "expected_active_chunk_count",
        ):
            if isinstance(identity[field], bool) or not isinstance(identity[field], int) or identity[field] < 0:
                raise ResourceStateError(f"PostgreSQL {field} is invalid")
    else:
        if identity.get("domain") != f"gui/{os.getuid()}":
            raise ResourceStateError("launchd domain is not the current user domain")
        if identity.get("label") != "com.paishu.vector-knowledge-service":
            raise ResourceStateError("launchd label is not allowlisted")
        plist = _safe_file(identity["plist_realpath"], "launchd plist")
        expected = Path.home() / "Library/LaunchAgents/com.paishu.vector-knowledge-service.plist"
        if plist != expected:
            raise ResourceStateError("launchd plist path is not allowlisted")
    state_hash = value.get("current_state_hash")
    if require_hash and (not isinstance(state_hash, str) or not SHA256.fullmatch(state_hash)):
        raise ResourceStateError("typed resource state hash is invalid")
    if not require_hash and state_hash not in {None, ""} and (
        not isinstance(state_hash, str) or not SHA256.fullmatch(state_hash)
    ):
        raise ResourceStateError("typed resource state hash is invalid")
    return value


def _load_env(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise ResourceStateError("PostgreSQL config cannot be read") from exc
    for line in lines:
        if not line or line.lstrip().startswith("#") or "=" not in line:
            continue
        key, raw = line.split("=", 1)
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
            result[key] = raw
    return result


def _postgres_child(identity: dict[str, Any]) -> dict[str, Any]:
    config = _safe_file(identity["config_realpath"], "PostgreSQL config")
    env = _load_env(config)
    database_url = env.get("DATABASE_URL")
    if not database_url:
        raise ResourceStateError("PostgreSQL DATABASE_URL is unavailable")
    parsed = urlsplit(database_url)
    if parsed.scheme not in {"postgres", "postgresql"} or parsed.hostname not in {"127.0.0.1", "localhost"}:
        raise ResourceStateError("PostgreSQL resource is not loopback-only")
    if parsed.path.lstrip("/") != identity["database_name"]:
        raise ResourceStateError("PostgreSQL database identity mismatch")
    try:
        import psycopg  # type: ignore
        from psycopg.rows import dict_row  # type: ignore
    except ImportError as exc:
        raise ResourceStateError("PostgreSQL probe dependency is unavailable") from exc
    schema = identity["schema_name"]
    tables = identity["tracked_tables"]
    indexes = identity["tracked_indexes"]
    try:
        with psycopg.connect(database_url, row_factory=dict_row, connect_timeout=5) as conn:
            migrations = [
                row["version"] for row in conn.execute(
                    f'SELECT version FROM "{schema}"."{identity["migration_table"]}" ORDER BY version'
                ).fetchall()
            ]
            columns = conn.execute(
                "SELECT table_name, column_name, data_type, is_nullable "
                "FROM information_schema.columns WHERE table_schema=%s AND table_name=ANY(%s) "
                "ORDER BY table_name, ordinal_position",
                (schema, tables),
            ).fetchall()
            index_rows = conn.execute(
                "SELECT indexname, indexdef FROM pg_indexes "
                "WHERE schemaname=%s AND indexname=ANY(%s) ORDER BY indexname",
                (schema, indexes),
            ).fetchall()
            document_count = conn.execute(
                f'SELECT count(*) AS n FROM "{schema}"."kb_documents"'
            ).fetchone()["n"] if "kb_documents" in tables else None
            enabled_document_count = conn.execute(
                f'SELECT count(*) AS n FROM "{schema}"."kb_documents" WHERE enabled=TRUE'
            ).fetchone()["n"] if "kb_documents" in tables else None
            active_chunk_count = conn.execute(
                f'SELECT count(*) AS n FROM "{schema}"."kb_chunks" WHERE active=TRUE'
            ).fetchone()["n"] if "kb_chunks" in tables else None
    except Exception as exc:
        raise ResourceStateError("PostgreSQL state probe failed") from exc
    return {
        "database_name": identity["database_name"],
        "schema_name": schema,
        "migrations": migrations,
        "columns": [dict(row) for row in columns],
        "indexes": [
            {"name": row["indexname"], "definition_sha256": hashlib.sha256(row["indexdef"].encode()).hexdigest()}
            for row in index_rows
        ],
        "document_count": document_count,
        "enabled_document_count": enabled_document_count,
        "active_chunk_count": active_chunk_count,
    }


def _postgres_state(identity: dict[str, Any]) -> dict[str, Any]:
    runtime = _safe_runtime_python(identity)
    request = json.dumps(identity, sort_keys=True, separators=(",", ":"))
    try:
        completed = subprocess.run(
            [str(runtime), "-B", str(Path(__file__).resolve()), "_postgres", request],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=12, check=False, text=True,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise ResourceStateError("PostgreSQL probe launch failed") from exc
    if completed.returncode != 0 or not completed.stdout or len(completed.stdout) > 65536:
        raise ResourceStateError("PostgreSQL probe failed")
    try:
        value = json.loads(completed.stdout, object_pairs_hook=_strict_object)
    except (json.JSONDecodeError, ResourceStateError) as exc:
        raise ResourceStateError("PostgreSQL probe returned invalid normalized state") from exc
    if not isinstance(value, dict) or set(value) != {
        "database_name", "schema_name", "migrations", "columns", "indexes",
        "document_count", "enabled_document_count", "active_chunk_count",
    }:
        raise ResourceStateError("PostgreSQL normalized state fields mismatch")
    return value


def _launchd_state(identity: dict[str, Any]) -> dict[str, Any]:
    plist_path = _safe_file(identity["plist_realpath"], "launchd plist")
    try:
        with plist_path.open("rb") as handle:
            plist = plistlib.load(handle)
    except (OSError, plistlib.InvalidFileException) as exc:
        raise ResourceStateError("launchd plist cannot be parsed") from exc
    if not isinstance(plist, dict) or plist.get("Label") != identity["label"]:
        raise ResourceStateError("launchd plist label mismatch")
    args = plist.get("ProgramArguments")
    if not isinstance(args, list) or not args or any(not isinstance(item, str) for item in args):
        raise ResourceStateError("launchd ProgramArguments are invalid")
    try:
        completed = subprocess.run(
            ["/bin/launchctl", "print", f'{identity["domain"]}/{identity["label"]}'],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=8, check=False, text=True,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise ResourceStateError("launchd probe launch failed") from exc
    if completed.returncode != 0 or len(completed.stdout) > 262144:
        raise ResourceStateError("launchd service is unavailable")
    values: dict[str, str] = {}
    for line in completed.stdout.splitlines():
        match = re.match(r"^\s*(state|pid|path|program)\s*=\s*(.*?)\s*$", line)
        if match and match.group(1) not in values:
            values[match.group(1)] = match.group(2)
    if values.get("state") not in {"running", "waiting", "spawned"}:
        raise ResourceStateError("launchd service state is not supported")
    pid = values.get("pid")
    if pid is not None and not pid.isdigit():
        raise ResourceStateError("launchd pid is invalid")
    return {
        "domain": identity["domain"],
        "label": identity["label"],
        "state": values.get("state"),
        "pid": int(pid) if pid else None,
        "plist_sha256": hashlib.sha256(plist_path.read_bytes()).hexdigest(),
        "program_arguments_sha256": _sha(args),
        "launchctl_path_sha256": hashlib.sha256(values.get("path", "").encode()).hexdigest(),
        "launchctl_program_sha256": hashlib.sha256(values.get("program", "").encode()).hexdigest(),
    }


def sample_binding(binding: dict[str, Any]) -> dict[str, Any]:
    validate_binding(binding)
    identity = binding["identity"]
    state = _postgres_state(identity) if binding["resource_type"] == "postgresql_schema" else _launchd_state(identity)
    normalized = {
        "resource_id": binding["resource_id"],
        "resource_type": binding["resource_type"],
        "identity_sha256": _sha(identity),
        "state": state,
    }
    return {
        "schema_version": RECEIPT_SCHEMA,
        "resource_id": binding["resource_id"],
        "resource_type": binding["resource_type"],
        "identity_sha256": normalized["identity_sha256"],
        "state_hash": _sha(normalized),
        "state_summary": state,
        "sensitive_data_included": False,
        "raw_output_included": False,
    }


def validate_bindings(values: Any, *, sample_current: bool) -> list[dict[str, Any]]:
    if not isinstance(values, list):
        raise ResourceStateError("resource_bindings must be an array")
    result: list[dict[str, Any]] = []
    seen: set[str] = set()
    for raw in values:
        binding = validate_binding(raw)
        if binding["resource_id"] in seen:
            raise ResourceStateError("duplicate typed resource id")
        seen.add(binding["resource_id"])
        if sample_current:
            receipt = sample_binding(binding)
            if receipt["state_hash"] != binding["current_state_hash"]:
                raise ResourceStateError("typed resource state drift")
        result.append(binding)
    if [row["resource_id"] for row in result] != sorted(seen):
        raise ResourceStateError("typed resource bindings must use canonical id order")
    return result


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "_postgres":
        try:
            identity = json.loads(sys.argv[2], object_pairs_hook=_strict_object)
            print(json.dumps(_postgres_child(identity), sort_keys=True, separators=(",", ":")))
            return 0
        except Exception:
            return 2
    if len(sys.argv) == 3 and sys.argv[1] == "sample":
        try:
            binding = json.loads(sys.argv[2], object_pairs_hook=_strict_object)
            print(json.dumps(sample_binding(binding), sort_keys=True, separators=(",", ":")))
            return 0
        except Exception:
            return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
