from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import csv
import json
from pathlib import Path
from typing import Any, Iterator

import yaml


SUPPORTED_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".csv", ".docx", ".pdf"}
SKIPPED_DIRECTORIES = {".git", "__pycache__", ".pytest_cache", "data"}
MAX_SOURCE_BYTES = 50 * 1024 * 1024


@dataclass(frozen=True)
class SourceDocument:
    external_id: str
    title: str
    content: str
    source_uri: str
    metadata: dict[str, Any]
    owner: str
    status: str
    access_tier: str
    language: str
    last_reviewed_at: str | None


def _read_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".md", ".txt"}:
        return path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".json":
        value = json.loads(path.read_text(encoding="utf-8"))
        return json.dumps(value, ensure_ascii=False, indent=2)
    if suffix in {".yaml", ".yml"}:
        raw = path.read_text(encoding="utf-8")
        try:
            value = yaml.safe_load(raw)
        except yaml.YAMLError:
            return raw
        return json.dumps(value, ensure_ascii=False, indent=2, default=str)
    if suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as handle:
            return "\n".join(json.dumps(row, ensure_ascii=False) for row in csv.DictReader(handle))
    if suffix == ".docx":
        from docx import Document

        document = Document(path)
        parts = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
        for table in document.tables:
            for row in table.rows:
                values = [cell.text.strip() for cell in row.cells]
                if any(values):
                    parts.append(" | ".join(values))
        return "\n\n".join(parts)
    if suffix == ".pdf":
        from pypdf import PdfReader

        return "\n\n".join((page.extract_text() or "").strip() for page in PdfReader(path).pages)
    raise ValueError(f"Unsupported source extension: {suffix}")


def _asset_metadata(path: Path, root: Path) -> dict[str, Any]:
    metadata: dict[str, Any] = {
        "relative_path": path.relative_to(root).as_posix(),
        "category": path.relative_to(root).parts[0] if path.relative_to(root).parts else "root",
        "source_extension": path.suffix.lower(),
    }
    for parent in [path.parent, *path.parents]:
        if parent == root.parent:
            break
        candidate = parent / "metadata.yml"
        if candidate.exists() and candidate != path:
            try:
                value = yaml.safe_load(candidate.read_text(encoding="utf-8"))
            except yaml.YAMLError:
                value = None
            if isinstance(value, dict):
                metadata["asset_metadata"] = value
                for field in (
                    "id",
                    "source_ref",
                    "knowledge_type",
                    "knowledge_types",
                    "related",
                    "related_ids",
                    "valid_from",
                    "valid_until",
                    "supersedes",
                    "superseded_by",
                ):
                    if field in value:
                        metadata["related_ids" if field == "related" else field] = value[field]
            break
        if parent == root:
            break
    return metadata


def iter_knowledge_documents(
    root: Path,
    *,
    owner: str,
    access_tier: str,
    status: str = "active",
    language: str = "zh-CN",
) -> Iterator[SourceDocument]:
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Knowledge root is not a directory: {root}")
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        if any(part in SKIPPED_DIRECTORIES for part in path.relative_to(root).parts):
            continue
        if path.stat().st_size > MAX_SOURCE_BYTES:
            continue
        content = _read_text(path).strip()
        if not content:
            continue
        relative = path.relative_to(root).as_posix()
        metadata = _asset_metadata(path, root)
        asset = metadata.get("asset_metadata")
        asset = asset if isinstance(asset, dict) else {}
        document_owner = asset.get("owner") if isinstance(asset.get("owner"), str) else owner
        document_status = asset.get("status") if asset.get("status") in {
            "draft",
            "review",
            "active",
            "deprecated",
        } else status
        document_tier = asset.get("access_tier") if asset.get("access_tier") in {
            "public",
            "internal",
            "confidential",
        } else access_tier
        reviewed_value = asset.get("last_reviewed") or asset.get("last_reviewed_at")
        try:
            reviewed = date.fromisoformat(str(reviewed_value)[:10]).isoformat() if reviewed_value else None
        except ValueError:
            reviewed = None
        yield SourceDocument(
            external_id=relative,
            title=path.stem.replace("_", " "),
            content=content,
            source_uri=path.as_uri(),
            metadata=metadata,
            owner=document_owner,
            status=document_status,
            access_tier=document_tier,
            language=language,
            last_reviewed_at=reviewed,
        )
