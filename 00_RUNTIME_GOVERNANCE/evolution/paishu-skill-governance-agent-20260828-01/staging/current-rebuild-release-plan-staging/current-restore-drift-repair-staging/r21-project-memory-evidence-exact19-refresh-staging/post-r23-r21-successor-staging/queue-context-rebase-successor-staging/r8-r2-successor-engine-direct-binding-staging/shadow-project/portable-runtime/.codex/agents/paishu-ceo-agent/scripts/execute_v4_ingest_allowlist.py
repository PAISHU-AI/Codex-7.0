#!/usr/bin/env python3
"""Apply the source-bound v4 knowledge ingest allowlist.

This is the controlled counterpart to ``prepare_v4_ingest_preflight.py``.  It
only accepts the marker-bound publish manifest allowlist, writes a PostgreSQL
backup before mutation, and then upserts exactly those documents through the
local loopback service.  The service may call the configured embedding provider;
therefore real execution requires both ``--apply`` and
``--allow-remote-provider``.
"""

from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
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
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


SCRIPT_DIR = Path(__file__).resolve().parent
PREFLIGHT_SCRIPT = SCRIPT_DIR / "prepare_v4_ingest_preflight.py"
V4_COLLECTION = "paishu-global-v4-siliconflow-qwen3-text06b"
DEFAULT_ENV_FILE = Path.home() / "Library/Application Support/PAISHU/knowledge-service/config/.env"
DEFAULT_BACKUP_DIR = Path.home() / "Library/Application Support/PAISHU/knowledge-service/backups"
DEFAULT_SERVICE_URL = "http://127.0.0.1:8765"
DEFAULT_ALLOWLIST_DIGEST = "sha256:ee39201a71908b6084fd928613c89d9b54c91c753a96f168212af6a7d9252061"
DEFAULT_MARKER_SHA256 = "sha256:0adf8062726c65a7554df7affd0abc0ef5ce1bdde90e13e166589e9f3a5fa60d"
DEFAULT_MANIFEST_SHA256 = "sha256:9a903ee8b524966edfbea6519d02f588cf31711cf7a658c4ef16e854b2441493"


class IngestApplyError(RuntimeError):
    """The apply transaction failed before a safe result could be produced."""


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
        raise IngestApplyError("preflight module is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parse_env_file(path: Path) -> dict[str, str]:
    if not path.is_file() or path.is_symlink():
        raise IngestApplyError("knowledge service env file must be a regular non-symlink file")
    if path.stat().st_mode & 0o777 != 0o600:
        raise IngestApplyError("knowledge service env file must be mode 0600")
    values: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        values[key] = value
    return values


def api_token_from_env(values: dict[str, str]) -> str:
    token = values.get("KNOWLEDGE_SERVICE_API_TOKEN")
    if not token:
        raise IngestApplyError("knowledge service token is missing")
    return token


def request_json(
    method: str,
    service_url: str,
    path: str,
    *,
    token: str | None = None,
    payload: dict[str, Any] | None = None,
    timeout: int = 240,
) -> Any:
    body = json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8") if payload is not None else None
    headers = {"Accept": "application/json"}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    if token is not None:
        headers["X-PAISHU-KB-Token"] = token
    request = Request(service_url.rstrip("/") + path, data=body, method=method, headers=headers)
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:500]
        raise IngestApplyError(f"{method} {path} failed with HTTP {error.code}: {detail}") from error
    except URLError as error:
        raise IngestApplyError(f"knowledge service is unavailable: {error.reason}") from error


def parse_manifest_entries(module: Any, project_root: Path) -> dict[str, dict[str, str]]:
    marker, _, knowledge_root = module.load_marker(project_root)
    projection = module.active_v4_projection(marker)
    manifest_rel = module.clean_relative(projection.get("manifest"), "manifest")
    manifest = knowledge_root / manifest_rel
    entries = module.parse_manifest(manifest)
    by_file: dict[str, dict[str, str]] = {}
    for item in entries:
        file_key = module.clean_relative(item.get("file"), "manifest file").as_posix()
        by_file[file_key] = item
    return by_file


def document_payload(
    *,
    project_root: Path,
    knowledge_root: Path,
    preflight_entry: dict[str, Any],
    manifest_entry: dict[str, str],
    preflight: dict[str, Any],
) -> dict[str, Any]:
    relative_path = preflight_entry["relative_path"]
    path = knowledge_root / relative_path
    if not path.is_file() or path.is_symlink():
        raise IngestApplyError("allowlisted source must be a regular non-symlink file")
    if sha256_file(path) != preflight_entry["sha256"]:
        raise IngestApplyError("allowlisted source hash drifted after preflight")
    content = path.read_text(encoding="utf-8").strip()
    if not content:
        raise IngestApplyError("allowlisted source content must not be empty")
    metadata = {
        "relative_path": relative_path,
        "category": Path(relative_path).parts[0],
        "source_extension": path.suffix.lower(),
        "source_asset": manifest_entry.get("source_asset"),
        "source_asset_sha256": manifest_entry.get("source_asset_sha256"),
        "publish_sha256": manifest_entry.get("publish_sha256"),
        "retrieval_policy": manifest_entry.get("retrieval_policy"),
        "source_id": manifest_entry.get("source_id"),
        "source_bound_allowlist_digest": preflight["allowlist_digest"],
        "marker_sha256": preflight["marker_sha256"],
        "manifest_sha256": preflight["manifest_sha256"],
    }
    return {
        "collection_slug": V4_COLLECTION,
        "external_id": relative_path,
        "title": manifest_entry.get("title") or path.stem.replace("_", " "),
        "content": content,
        "source_uri": path.resolve(strict=True).as_uri(),
        "metadata": {key: value for key, value in metadata.items() if value not in (None, "")},
        "owner": "PAISHU Knowledge Steward",
        "status": manifest_entry.get("status") or "active",
        "access_tier": manifest_entry.get("access_tier") or "internal",
        "language": manifest_entry.get("language") or "zh-CN",
        "last_reviewed_at": manifest_entry.get("last_reviewed_at") or date.today().isoformat(),
    }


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
    raise IngestApplyError(f"{name} is unavailable")


def create_validated_backup(backup_dir: Path) -> Path:
    pg_dump = locate_postgres_tool("pg_dump")
    pg_restore = locate_postgres_tool("pg_restore")
    if backup_dir.exists() and backup_dir.is_symlink():
        raise IngestApplyError("backup directory must not be a symlink")
    backup_dir.mkdir(parents=True, mode=0o700, exist_ok=True)
    backup_dir.chmod(0o700)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    target = backup_dir / f"paishu_knowledge-sourcebound-v4-{timestamp}.dump"
    with tempfile.NamedTemporaryFile(prefix=".paishu-v4-ingest-", suffix=".dump.partial", dir=backup_dir, delete=False) as tmp:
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


def execute(args: argparse.Namespace) -> dict[str, Any]:
    project_root = args.project_root.resolve(strict=True)
    module = load_preflight_module()
    preflight = module.build_preflight(project_root)
    expected = {
        "collection": V4_COLLECTION,
        "allowlist_digest": args.expected_allowlist_digest,
        "marker_sha256": args.expected_marker_sha256,
        "manifest_sha256": args.expected_manifest_sha256,
        "entry_count": args.expected_entry_count,
    }
    for key, value in expected.items():
        if preflight.get(key) != value:
            raise IngestApplyError(f"preflight {key} mismatch")
    env = parse_env_file(args.env_file)
    if env.get("KNOWLEDGE_DEFAULT_COLLECTION") != V4_COLLECTION:
        raise IngestApplyError("knowledge service default collection is not v4")
    if env.get("EMBEDDING_PROVIDER", "").lower() != "siliconflow":
        raise IngestApplyError("embedding provider is not siliconflow")
    if env.get("EMBEDDING_MODEL") != "Qwen/Qwen3-Embedding-0.6B":
        raise IngestApplyError("embedding model is not Qwen/Qwen3-Embedding-0.6B")
    if env.get("EMBEDDING_DIMENSIONS") != "768":
        raise IngestApplyError("embedding dimensions are not 768")
    if env.get("EMBEDDING_API_URL") != "https://api.siliconflow.cn/v1/embeddings":
        raise IngestApplyError("embedding endpoint is not the approved SiliconFlow URL")
    token = api_token_from_env(env)
    if not args.apply:
        return {
            "schema_version": "paishu-ceo-agent/source-bound-v4-ingest-receipt-v1",
            "applied": False,
            "dry_run": True,
            "collection": V4_COLLECTION,
            "entry_count": preflight["entry_count"],
            "allowlist_digest": preflight["allowlist_digest"],
            "marker_sha256": preflight["marker_sha256"],
            "manifest_sha256": preflight["manifest_sha256"],
        }
    if not args.allow_remote_provider:
        raise IngestApplyError("real execution requires --allow-remote-provider")

    health = request_json("GET", args.service_url, "/health")
    if health.get("default_collection") != V4_COLLECTION:
        raise IngestApplyError("live service health does not report v4 as default collection")
    manifest_before = request_json(
        "GET",
        args.service_url,
        f"/v1/documents/manifest?collection_slug={V4_COLLECTION}",
        token=token,
    ).get("content_hashes", {})
    if not isinstance(manifest_before, dict):
        raise IngestApplyError("service manifest response is invalid")
    backup = create_validated_backup(args.backup_dir)
    manifest_entries = parse_manifest_entries(module, project_root)
    knowledge_root = project_root / "knowledge-retrieval"
    applied: list[dict[str, Any]] = []
    expected_service_hashes: dict[str, str] = {}
    skipped = 0
    for entry in preflight["entries"]:
        relative_to_publish = Path(entry["relative_path"]).relative_to("10_GOVERNANCE/vector-publish").as_posix()
        manifest_entry = manifest_entries.get(relative_to_publish)
        if manifest_entry is None:
            raise IngestApplyError("preflight entry is absent from the publish manifest")
        payload = document_payload(
            project_root=project_root,
            knowledge_root=knowledge_root,
            preflight_entry=entry,
            manifest_entry=manifest_entry,
            preflight=preflight,
        )
        content_hash = hashlib.sha256(payload["content"].encode("utf-8")).hexdigest()
        expected_service_hashes[payload["external_id"]] = content_hash
        if manifest_before.get(payload["external_id"]) == content_hash:
            skipped += 1
            applied.append({
                "external_id": payload["external_id"],
                "sha256": entry["sha256"],
                "content_changed": False,
                "skipped_before_upsert": True,
            })
            continue
        result = request_json("POST", args.service_url, "/v1/documents/upsert", token=token, payload=payload)
        applied.append({
            "external_id": payload["external_id"],
            "sha256": entry["sha256"],
            "content_changed": bool(result.get("content_changed")),
            "chunk_count": result.get("chunk_count"),
            "revision": result.get("revision"),
            "document_id_sha256": sha256_bytes(str(result.get("document_id", "")).encode("utf-8")),
        })
    manifest_after = request_json(
        "GET",
        args.service_url,
        f"/v1/documents/manifest?collection_slug={V4_COLLECTION}",
        token=token,
    ).get("content_hashes", {})
    missing_after = []
    for external_id, expected_hash in expected_service_hashes.items():
        if manifest_after.get(external_id) != expected_hash:
            missing_after.append(external_id)
    if missing_after:
        raise IngestApplyError("service manifest does not match the source-bound allowlist after apply")
    return {
        "schema_version": "paishu-ceo-agent/source-bound-v4-ingest-receipt-v1",
        "applied": True,
        "collection": V4_COLLECTION,
        "entry_count": preflight["entry_count"],
        "allowlist_digest": preflight["allowlist_digest"],
        "marker_sha256": preflight["marker_sha256"],
        "manifest_sha256": preflight["manifest_sha256"],
        "backup_path": str(backup),
        "backup_sha256": sha256_file(backup),
        "skipped_before_upsert": skipped,
        "upserted_or_refreshed": len(applied) - skipped,
        "applied_digest": sha256_bytes(canonical_json(applied)),
        "provider_endpoint": "https://api.siliconflow.cn/v1/embeddings",
        "remote_provider_authorized": True,
    }


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--project-root", type=Path, required=True)
    root.add_argument("--env-file", type=Path, default=DEFAULT_ENV_FILE)
    root.add_argument("--backup-dir", type=Path, default=DEFAULT_BACKUP_DIR)
    root.add_argument("--service-url", default=DEFAULT_SERVICE_URL)
    root.add_argument("--expected-allowlist-digest", default=DEFAULT_ALLOWLIST_DIGEST)
    root.add_argument("--expected-marker-sha256", default=DEFAULT_MARKER_SHA256)
    root.add_argument("--expected-manifest-sha256", default=DEFAULT_MANIFEST_SHA256)
    root.add_argument("--expected-entry-count", type=int, default=91)
    root.add_argument("--apply", action="store_true")
    root.add_argument("--allow-remote-provider", action="store_true")
    root.add_argument("--receipt", type=Path)
    return root


def main() -> int:
    args = parser().parse_args()
    try:
        result = execute(args)
    except (IngestApplyError, OSError, UnicodeError, ValueError, subprocess.CalledProcessError) as exc:
        result = {
            "schema_version": "paishu-ceo-agent/source-bound-v4-ingest-receipt-v1",
            "applied": False,
            "error_class": type(exc).__name__,
            "error_code": "SOURCE_BOUND_V4_INGEST_FAILED",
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
