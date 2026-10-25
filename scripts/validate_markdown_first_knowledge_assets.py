#!/usr/bin/env python3
"""Validate prospective Markdown-first knowledge assets without mutating them."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from datetime import date
from pathlib import Path
from typing import Iterable


SOURCE_DIR = "00_知识源文件_SOURCE"
KNOWLEDGE_DIR = "10_知识文档_KB"
GOVERNANCE_DIR = "20_治理索引_GOVERNANCE"
ZONE_NAMES = (SOURCE_DIR, KNOWLEDGE_DIR, GOVERNANCE_DIR)
INDEX_FILES = (
    "KNOWLEDGE_INDEX.md",
    "SOURCE_INDEX.md",
    "VERSION_INDEX.md",
    "TAG_INDEX.md",
)
GOVERNANCE_FILES = ("GOVERNANCE.md", *INDEX_FILES)
DOCUMENT_SCHEMA = "paishu/markdown-knowledge-document-v1"
FILENAME_RE = re.compile(r"^.+?(?:__r(?:0[2-9]|[1-9][0-9]+))?__(\d{8})\.md$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHA_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{1,127}$")
NULLS = {"", "null", "~", "none"}
THIRD_PARTY_INSERT_MARKERS = (
    "每日分享50+",
    "全网唯一终身制知识社群",
    "扫码加入资料社群",
    "添加客服",
)
PAGE_HEADING_RE = re.compile(r"##\s*第\s*\d+\s*页")
MIRROR_DOMAIN_RE = re.compile(r"(?<![\w.-])(?:www\.)?sgpjbg\.com(?![\w.-])", re.IGNORECASE)
MIRROR_USER_RE = re.compile(r"(?:user\s*id|用户\s*id)\s*[:：=]\s*\d+", re.IGNORECASE)
MIRROR_DOC_RE = re.compile(r"(?:doc\s*id|文档\s*id)\s*[:：=]\s*\d+", re.IGNORECASE)
MIRROR_DATE_RE = re.compile(
    r"(?:\bdate|下载日期|下载时间)\s*[:：=]?\s*\d{4}[-/.]\d{1,2}[-/.]\d{1,2}",
    re.IGNORECASE,
)

REQUIRED_FRONTMATTER = (
    "schema_version",
    "id",
    "knowledge_id",
    "title",
    "version",
    "status",
    "freshness_status",
    "knowledge_types",
    "owner",
    "access_tier",
    "source_ids",
    "source_ref",
    "source_date",
    "generated_at",
    "updated_at",
    "last_verified_at",
    "last_reviewed",
    "review_due_at",
    "effective_until",
    "tags",
    "supersedes",
    "superseded_by",
)

INDEX_COLUMNS = {
    "SOURCE_INDEX.md": (
        "source_id",
        "relative_path",
        "sha256",
        "source_date",
        "registered_at",
        "access_tier",
        "linked_knowledge_ids",
        "status",
    ),
    "KNOWLEDGE_INDEX.md": (
        "knowledge_id",
        "title",
        "scope",
        "current_version",
        "current_file",
        "status",
        "freshness_status",
        "source_ids",
        "last_verified_at",
        "review_due_at",
        "owner",
    ),
    "VERSION_INDEX.md": (
        "knowledge_id",
        "version",
        "file",
        "generated_at",
        "updated_at",
        "supersedes",
        "superseded_by",
        "is_current",
    ),
    "TAG_INDEX.md": ("tag", "knowledge_ids", "current_files", "updated_at"),
}


def clean_cell(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == "`":
        return value[1:-1].strip()
    return value


def split_values(value: str) -> list[str]:
    value = clean_cell(value)
    if value.casefold() in NULLS:
        return []
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]
    return [part.strip().strip("'\"") for part in re.split(r"[,;，]", value) if part.strip()]


def parse_frontmatter(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing YAML frontmatter opening delimiter")
    try:
        end = next(index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---")
    except StopIteration as exc:
        raise ValueError("missing YAML frontmatter closing delimiter") from exc
    result: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith((" ", "\t")) or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if key in result:
            raise ValueError(f"duplicate frontmatter key: {key}")
        result[key] = value.strip().strip("'\"")
    return result


def declared_source_access_tier(path: Path) -> str | None:
    """Read an explicit tier from a Markdown source, without inferring one."""
    if path.suffix.casefold() != ".md":
        return None
    try:
        metadata = parse_frontmatter(path)
    except (OSError, UnicodeError, ValueError):
        return None
    tier = metadata.get("access_tier", "").strip()
    return tier or None


def has_third_party_mirror_watermark(body: str) -> bool:
    """Find a download stamp on one report page line, not an ordinary URL citation."""
    in_page = False
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            in_page = PAGE_HEADING_RE.fullmatch(stripped) is not None
            continue
        if stripped == "---":
            in_page = False
        if in_page and all(
            pattern.search(line)
            for pattern in (MIRROR_DOMAIN_RE, MIRROR_USER_RE, MIRROR_DOC_RE, MIRROR_DATE_RE)
        ):
            return True
    return False


def parse_markdown_table(path: Path, required: Iterable[str]) -> list[dict[str, str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    required_tuple = tuple(required)
    for index, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            continue
        headers = [clean_cell(cell) for cell in line.strip().strip("|").split("|")]
        if not set(required_tuple).issubset(headers):
            continue
        if index + 1 >= len(lines) or not re.fullmatch(
            r"\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*", lines[index + 1]
        ):
            continue
        rows: list[dict[str, str]] = []
        for row_line in lines[index + 2 :]:
            if not row_line.lstrip().startswith("|"):
                break
            cells = [clean_cell(cell) for cell in row_line.strip().strip("|").split("|")]
            if len(cells) != len(headers):
                raise ValueError("table row column count does not match header")
            rows.append(dict(zip(headers, cells)))
        return rows
    raise ValueError(f"required table columns not found: {', '.join(required_tuple)}")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def parse_date(value: str, field: str, *, nullable: bool) -> date | None:
    normalized = clean_cell(value).casefold()
    if normalized in NULLS:
        if nullable:
            return None
        raise ValueError(f"{field} must not be null")
    if not DATE_RE.fullmatch(normalized):
        raise ValueError(f"{field} must use YYYY-MM-DD or null")
    try:
        return date.fromisoformat(normalized)
    except ValueError as exc:
        raise ValueError(f"{field} is not a real calendar date") from exc


def relative_files(directory: Path) -> list[Path]:
    return sorted(
        path
        for path in directory.rglob("*")
        if path.is_file() and path.name != ".DS_Store"
    )


def inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def discover_assets(root: Path) -> list[Path]:
    assets: set[Path] = set()
    for zone in ZONE_NAMES:
        for path in root.rglob(zone):
            if path.is_dir() and not path.is_symlink():
                assets.add(path.parent)
    return sorted(assets)


def error(errors: list[str], asset: Path, root: Path, message: str) -> None:
    errors.append(f"{asset.relative_to(root).as_posix()}:{message}")


def validate_asset(asset: Path, root: Path, today: date) -> tuple[list[str], dict[str, int]]:
    errors: list[str] = []
    counts = {"sources": 0, "knowledge_documents": 0, "indexes": 0,
              "review_third_party_inserts": 0,
              "review_third_party_mirror_watermarks": 0,
              "review_source_access_mismatches": 0}

    for zone in ZONE_NAMES:
        path = asset / zone
        if not path.is_dir() or path.is_symlink():
            error(errors, asset, root, f"missing_or_invalid_zone:{zone}")
    if errors:
        return errors, counts

    source_dir = asset / SOURCE_DIR
    knowledge_dir = asset / KNOWLEDGE_DIR
    governance_dir = asset / GOVERNANCE_DIR

    for legacy in ("source", "kb"):
        if (asset / legacy).exists():
            error(errors, asset, root, f"legacy_new_layout_mixed:{legacy}")

    source_files = relative_files(source_dir)
    knowledge_files = relative_files(knowledge_dir)
    counts["sources"] = len(source_files)
    counts["knowledge_documents"] = len(knowledge_files)
    if not source_files:
        error(errors, asset, root, "source_zone_is_empty")
    if not knowledge_files:
        error(errors, asset, root, "knowledge_zone_is_empty")
    for path in knowledge_files:
        if path.suffix != ".md":
            error(errors, asset, root, f"non_markdown_in_knowledge_zone:{path.relative_to(asset)}")
        if path.is_symlink():
            error(errors, asset, root, f"symlink_in_knowledge_zone:{path.relative_to(asset)}")
        if unicodedata.normalize("NFC", path.name) != path.name:
            error(errors, asset, root, f"non_nfc_knowledge_filename:{path.relative_to(asset)}")

    for name in GOVERNANCE_FILES:
        path = governance_dir / name
        if not path.is_file() or path.is_symlink():
            error(errors, asset, root, f"missing_governance_file:{name}")
    if any(not (governance_dir / name).is_file() for name in GOVERNANCE_FILES):
        return errors, counts
    counts["indexes"] = len(INDEX_FILES)

    tables: dict[str, list[dict[str, str]]] = {}
    for name, columns in INDEX_COLUMNS.items():
        try:
            tables[name] = parse_markdown_table(governance_dir / name, columns)
        except (OSError, UnicodeError, ValueError) as exc:
            error(errors, asset, root, f"invalid_index:{name}:{exc}")
            tables[name] = []

    source_rows = tables["SOURCE_INDEX.md"]
    source_by_path: dict[str, dict[str, str]] = {}
    source_by_id: dict[str, dict[str, str]] = {}
    for row in source_rows:
        relative = clean_cell(row["relative_path"])
        source_id = clean_cell(row["source_id"])
        if relative in source_by_path:
            error(errors, asset, root, f"duplicate_source_path:{relative}")
        if source_id in source_by_id:
            error(errors, asset, root, f"duplicate_source_id:{source_id}")
        source_by_path[relative] = row
        source_by_id[source_id] = row
        if not ID_RE.fullmatch(source_id):
            error(errors, asset, root, f"invalid_source_id:{source_id}")
        if not relative.startswith(SOURCE_DIR + "/"):
            error(errors, asset, root, f"source_index_path_outside_source_zone:{relative}")
            continue
        indexed_path = asset / relative
        if not inside(indexed_path, source_dir):
            error(errors, asset, root, f"source_index_path_escape:{relative}")
            continue
        if not indexed_path.is_file() or indexed_path.is_symlink():
            error(errors, asset, root, f"registered_source_missing:{relative}")
            continue
        if unicodedata.normalize("NFC", indexed_path.name) != indexed_path.name:
            error(errors, asset, root, f"non_nfc_source_filename:{relative}")
        indexed_hash = clean_cell(row["sha256"])
        if not SHA_RE.fullmatch(indexed_hash):
            error(errors, asset, root, f"invalid_source_sha256:{source_id}")
        elif sha256_file(indexed_path) != indexed_hash:
            error(errors, asset, root, f"source_sha256_mismatch:{source_id}")
        try:
            parse_date(row["source_date"], "source_date", nullable=True)
            parse_date(row["registered_at"], "registered_at", nullable=False)
        except ValueError as exc:
            error(errors, asset, root, f"source_index_date:{source_id}:{exc}")

    for path in source_files:
        relative = path.relative_to(asset).as_posix()
        if path.is_symlink():
            error(errors, asset, root, f"symlink_in_source_zone:{relative}")
        if relative not in source_by_path:
            error(errors, asset, root, f"unregistered_source:{relative}")

    knowledge_rows = tables["KNOWLEDGE_INDEX.md"]
    knowledge_by_id: dict[str, dict[str, str]] = {}
    for row in knowledge_rows:
        knowledge_id = clean_cell(row["knowledge_id"])
        if knowledge_id in knowledge_by_id:
            error(errors, asset, root, f"duplicate_current_knowledge_id:{knowledge_id}")
        knowledge_by_id[knowledge_id] = row
        current_file = clean_cell(row["current_file"])
        if not current_file.startswith(KNOWLEDGE_DIR + "/"):
            error(errors, asset, root, f"knowledge_index_path_outside_kb_zone:{current_file}")
        elif not (asset / current_file).is_file():
            error(errors, asset, root, f"knowledge_index_file_missing:{current_file}")

    version_rows = tables["VERSION_INDEX.md"]
    version_files = {clean_cell(row["file"]) for row in version_rows}
    current_counts: dict[str, int] = {}
    for row in version_rows:
        knowledge_id = clean_cell(row["knowledge_id"])
        is_current = clean_cell(row["is_current"]).casefold() in {"true", "yes", "1", "是"}
        current_counts[knowledge_id] = current_counts.get(knowledge_id, 0) + int(is_current)
        file_value = clean_cell(row["file"])
        if not file_value.startswith(KNOWLEDGE_DIR + "/") or not (asset / file_value).is_file():
            error(errors, asset, root, f"version_index_file_missing_or_outside:{file_value}")
    for knowledge_id, row in knowledge_by_id.items():
        if current_counts.get(knowledge_id) != 1:
            error(errors, asset, root, f"version_index_requires_one_current:{knowledge_id}")
        if clean_cell(row["current_file"]) not in version_files:
            error(errors, asset, root, f"current_file_missing_from_version_index:{knowledge_id}")

    tag_rows = tables["TAG_INDEX.md"]
    tag_pairs = {
        (clean_cell(row["tag"]), knowledge_id)
        for row in tag_rows
        for knowledge_id in split_values(row["knowledge_ids"])
    }

    for path in knowledge_files:
        relative = path.relative_to(asset).as_posix()
        if path.suffix != ".md":
            continue
        filename_match = FILENAME_RE.fullmatch(path.name)
        if not filename_match:
            error(errors, asset, root, f"invalid_knowledge_filename:{path.name}")
        try:
            metadata = parse_frontmatter(path)
        except (OSError, UnicodeError, ValueError) as exc:
            error(errors, asset, root, f"invalid_frontmatter:{relative}:{exc}")
            continue
        missing = [field for field in REQUIRED_FRONTMATTER if field not in metadata]
        if missing:
            error(errors, asset, root, f"missing_frontmatter:{relative}:{','.join(missing)}")
            continue
        if metadata["schema_version"] != DOCUMENT_SCHEMA:
            error(errors, asset, root, f"schema_mismatch:{relative}")
        if metadata["id"] != metadata["knowledge_id"]:
            error(errors, asset, root, f"id_knowledge_id_mismatch:{relative}")
        knowledge_id = metadata["knowledge_id"]
        if not ID_RE.fullmatch(knowledge_id):
            error(errors, asset, root, f"invalid_knowledge_id:{relative}")
        current_row = knowledge_by_id.get(knowledge_id)
        if current_row is None:
            error(errors, asset, root, f"knowledge_id_missing_from_index:{knowledge_id}")
        elif relative == clean_cell(current_row["current_file"]):
            for field in ("status", "freshness_status"):
                if metadata[field] != clean_cell(current_row[field]):
                    error(errors, asset, root, f"current_{field}_mismatch:{relative}")
            current_status = clean_cell(current_row["status"]).casefold()
            if current_status in {"active", "review"}:
                body = path.read_text(encoding="utf-8")
                if any(marker in body for marker in THIRD_PARTY_INSERT_MARKERS):
                    if current_status == "active":
                        error(errors, asset, root, f"active_third_party_insert:{relative}")
                    else:
                        counts["review_third_party_inserts"] += 1
                if has_third_party_mirror_watermark(body):
                    if current_status == "active":
                        error(errors, asset, root, f"active_third_party_mirror_watermark:{relative}")
                    else:
                        counts["review_third_party_mirror_watermarks"] += 1
        if relative not in version_files:
            error(errors, asset, root, f"knowledge_file_missing_from_version_index:{relative}")
        source_ids = split_values(metadata["source_ids"])
        if not source_ids:
            error(errors, asset, root, f"empty_source_ids:{relative}")
        for source_id in source_ids:
            if source_id not in source_by_id:
                error(errors, asset, root, f"unknown_source_id:{relative}:{source_id}")
        source_ref = clean_cell(metadata["source_ref"])
        if not source_ref.startswith(SOURCE_DIR + "/") or not (asset / source_ref).is_file():
            error(errors, asset, root, f"invalid_source_ref:{relative}:{source_ref}")
        elif current_row and relative == clean_cell(current_row["current_file"]):
            declared_tier = declared_source_access_tier(asset / source_ref)
            if declared_tier and declared_tier != metadata["access_tier"]:
                current_status = clean_cell(current_row["status"]).casefold()
                if current_status == "active":
                    error(errors, asset, root, f"active_source_access_mismatch:{relative}")
                elif current_status == "review":
                    counts["review_source_access_mismatches"] += 1
        try:
            generated = parse_date(metadata["generated_at"], "generated_at", nullable=False)
            updated = parse_date(metadata["updated_at"], "updated_at", nullable=False)
            parse_date(metadata["source_date"], "source_date", nullable=True)
            parse_date(metadata["last_verified_at"], "last_verified_at", nullable=True)
            parse_date(metadata["last_reviewed"], "last_reviewed", nullable=True)
            review_due = parse_date(metadata["review_due_at"], "review_due_at", nullable=False)
            effective_until = parse_date(metadata["effective_until"], "effective_until", nullable=True)
            if generated and updated and updated < generated:
                raise ValueError("updated_at precedes generated_at")
            if filename_match and generated and filename_match.group(1) != generated.strftime("%Y%m%d"):
                raise ValueError("filename date does not match generated_at")
            freshness = metadata["freshness_status"].casefold()
            if review_due and review_due < today and freshness not in {
                "pending_review",
                "待复核",
                "expired",
                "deprecated",
            }:
                raise ValueError("review_due_at passed but freshness_status is not pending_review")
            if effective_until and effective_until < today and freshness not in {
                "expired",
                "deprecated",
            }:
                raise ValueError("effective_until passed but freshness_status is not expired/deprecated")
        except ValueError as exc:
            error(errors, asset, root, f"frontmatter_date:{relative}:{exc}")
        for tag in split_values(metadata["tags"]):
            if (tag, knowledge_id) not in tag_pairs:
                error(errors, asset, root, f"tag_index_missing:{relative}:{tag}")

    return errors, counts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("knowledge-retrieval"))
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    if not root.is_dir() or root.is_symlink():
        result = {"ok": False, "error": "root must be a non-symlink directory", "root": str(root)}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2
    assets = discover_assets(root)
    errors: list[str] = []
    totals = {"sources": 0, "knowledge_documents": 0, "indexes": 0,
              "review_third_party_inserts": 0,
              "review_third_party_mirror_watermarks": 0,
              "review_source_access_mismatches": 0}
    for asset in assets:
        asset_errors, counts = validate_asset(asset, root, date.today())
        errors.extend(asset_errors)
        for key, value in counts.items():
            totals[key] += value
    result = {
        "ok": not errors,
        "validator": "paishu/markdown-first-knowledge-assets-v1",
        "root": str(root),
        "asset_count": len(assets),
        **totals,
        "errors": errors,
        "legacy_scope": "not_migrated_or_inferred",
        "mutation_authority": False,
    }
    if args.format == "markdown":
        print(f"# Markdown-First Knowledge Validation\n\n- ok: `{str(result['ok']).lower()}`")
        print(f"- assets: `{len(assets)}`")
        print(f"- sources: `{totals['sources']}`")
        print(f"- knowledge documents: `{totals['knowledge_documents']}`")
        print(f"- review documents with third-party insert markers: `{totals['review_third_party_inserts']}`")
        print(f"- review documents with third-party mirror watermarks: "
              f"`{totals['review_third_party_mirror_watermarks']}`")
        print(f"- review documents with source access mismatches: `{totals['review_source_access_mismatches']}`")
        if errors:
            print("\n## Errors\n")
            for item in errors:
                print(f"- `{item}`")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
