#!/usr/bin/env python3
"""Ingest a status-aware Markdown publish root into a marker-bound projection.

This deliberately avoids printing credentials. It is intended for an explicitly
approved publish path whose target is resolved from the registered knowledge-root
marker and whose active, review, and draft assets retain their database status.
"""

from __future__ import annotations

from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


STATUS_MAP = {"active": "active", "reviewed": "active", "review": "review", "draft": "draft", "deprecated": "deprecated"}
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RETIRED_COLLECTIONS = {
    "paihang-global-v2",
    "paihang-global-v3-siliconflow-qwen3vl",
}
KNOWLEDGE_TYPES = {"fact", "judgment", "action"}


def load_env() -> dict[str, str]:
    path = Path(os.environ.get("<UserName>_KB_ENV_FILE", Path.home() / "Library/Application Support/<UserName>/knowledge-service/config/.env"))
    if not path.exists():
        raise RuntimeError(f"Knowledge service environment file is missing: {path}")
    values: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    if not values.get("KNOWLEDGE_SERVICE_API_TOKEN"):
        raise RuntimeError("KNOWLEDGE_SERVICE_API_TOKEN is missing from the service environment")
    return values


def frontmatter(content: str) -> dict[str, str]:
    if not content.startswith("---\n"):
        raise ValueError("publish document must start with YAML frontmatter")
    end = content.find("\n---", 4)
    if end < 0:
        raise ValueError("publish document frontmatter is not closed")
    values: dict[str, str] = {}
    for line in content[4:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def inline_list(value: str) -> list[str]:
    value = value.strip()
    if not value:
        return []
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]
    return [item.strip().strip('"').strip("'") for item in value.split(",") if item.strip()]


def marker_for(root: Path, project_root: Path) -> Path:
    current = root
    while current == project_root or project_root in current.parents:
        marker = current / ".paihang-knowledge-root.json"
        if marker.is_file() and not marker.is_symlink():
            return marker
        if current == project_root:
            break
        current = current.parent
    raise RuntimeError("publish root is not inside a registered knowledge root")


def resolve_collection(root: Path, project_root: Path, explicit: str | None) -> str:
    marker = json.loads(marker_for(root, project_root).read_text(encoding="utf-8"))
    projections = marker.get("vector_projections", [])
    active = [
        row for row in projections
        if isinstance(row, dict) and row.get("status") == "active" and row.get("sole_active_collection") is True
    ]
    if len(active) != 1 or not isinstance(active[0].get("collection"), str):
        raise RuntimeError("knowledge root must declare exactly one sole active vector projection")
    configured = active[0]["collection"]
    selected = explicit or configured
    if selected in RETIRED_COLLECTIONS:
        raise RuntimeError("retired vector collection is forbidden for active ingestion")
    if selected != configured:
        raise RuntimeError("explicit collection does not match the registered active projection")
    return selected


def request(settings: dict[str, str], method: str, path: str, payload: dict | None = None) -> dict:
    host = settings.get("KNOWLEDGE_SERVICE_HOST", "127.0.0.1")
    port = settings.get("KNOWLEDGE_SERVICE_PORT", "8765")
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    req = Request(
        f"http://{host}:{port}{path}",
        data=body,
        method=method,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-<UserName>-KB-Token": settings["KNOWLEDGE_SERVICE_API_TOKEN"],
        },
    )
    try:
        with urlopen(req, timeout=600) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {path} failed ({error.code}): {detail}") from error
    except URLError as error:
        raise RuntimeError(f"Knowledge service is unavailable: {error.reason}") from error


def ingest(root: Path, project_root: Path, explicit_collection: str | None) -> dict[str, int | str]:
    settings = load_env()
    root = root.expanduser().resolve()
    project_root = project_root.expanduser().resolve()
    collection = resolve_collection(root, project_root, explicit_collection)
    manifest_path = "/v1/documents/manifest?" + urlencode({"collection_slug": collection})
    known_hashes = request(settings, "GET", manifest_path)["content_hashes"]
    counts = {"ingested": 0, "skipped": 0, "failed": 0}
    for path in sorted(root.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        meta = frontmatter(content)
        source_status = meta.get("source_status", "")
        if source_status not in STATUS_MAP:
            raise ValueError(f"Unsupported source_status={source_status!r} in {path}")
        external_id = path.relative_to(root).as_posix()
        content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
        if known_hashes.get(external_id) == content_hash:
            counts["skipped"] += 1
            continue
        reviewed = meta.get("last_reviewed_at")
        knowledge_types = inline_list(meta.get("knowledge_types", ""))
        invalid_types = sorted(set(knowledge_types) - KNOWLEDGE_TYPES)
        if invalid_types:
            raise ValueError(f"Unsupported knowledge_types={invalid_types!r} in {path}")
        payload = {
            "collection_slug": collection,
            "external_id": external_id,
            "title": meta.get("title", path.stem.replace("_", " ")),
            "content": content,
            "source_uri": path.as_uri(),
            "metadata": {
                "relative_path": external_id,
                "source_asset": meta.get("source_asset", ""),
                "source_id": meta.get("source_id", ""),
                "source_status": source_status,
                "retrieval_policy": meta.get("retrieval_policy", ""),
                "knowledge_types": knowledge_types,
                "related_ids": inline_list(meta.get("related_ids", meta.get("related", ""))),
                "effective_from": meta.get("effective_from", "") or None,
                "effective_to": meta.get("effective_to", "") or None,
            },
            "owner": meta.get("source_owner") or "<UserName> Knowledge Steward",
            "status": STATUS_MAP[source_status],
            "access_tier": meta.get("access_tier", "internal"),
            "language": meta.get("language", "zh-CN"),
            "last_reviewed_at": reviewed if reviewed and DATE_PATTERN.match(reviewed) else None,
        }
        request(settings, "POST", "/v1/documents/upsert", payload)
        counts["ingested"] += 1
        known_hashes[external_id] = content_hash
    counts["collection"] = collection
    return counts


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Ingest status-aware Knowledge OS 2.0 Markdown into the registered active projection.")
    parser.add_argument("root", type=Path)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--collection", help="Must exactly match the registered sole active collection.")
    args = parser.parse_args()
    result = ingest(args.root, args.project_root, args.collection)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
