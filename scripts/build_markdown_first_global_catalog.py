#!/usr/bin/env python3
"""Compile a deterministic global catalog and review queue from local assets."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_markdown_first_refresh_candidate as common
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/markdown-first-global-catalog-v1"


class CatalogError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CatalogError(message)


def cjson(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"


def digest(value: object) -> str:
    return "sha256:" + hashlib.sha256(cjson(value).encode("utf-8")).hexdigest()


def values(raw: str) -> list[str]:
    return validator.split_values(raw)


def current_document_paths(asset: Path, knowledge_rows: list[dict], version_rows: list[dict]) -> list[Path]:
    """Resolve current documents from both indexes, retaining history only in versions."""
    by_id = {}
    for row in knowledge_rows:
        knowledge_id = validator.clean_cell(row["knowledge_id"])
        require(knowledge_id not in by_id, "duplicate current knowledge ID: " + knowledge_id)
        by_id[knowledge_id] = validator.clean_cell(row["current_file"])
    current_versions = {}
    for row in version_rows:
        if validator.clean_cell(row["is_current"]).casefold() not in {"true", "yes", "1", "是"}:
            continue
        knowledge_id = validator.clean_cell(row["knowledge_id"])
        require(knowledge_id not in current_versions, "multiple current versions: " + knowledge_id)
        current_versions[knowledge_id] = validator.clean_cell(row["file"])
    require(by_id == current_versions, "knowledge/version current-file mismatch")
    paths = []
    for relative in sorted(by_id.values(), key=lambda value: value.encode("utf-8")):
        require(relative.startswith(validator.KNOWLEDGE_DIR + "/"), "current file outside KB zone")
        path = asset / relative
        require(path.is_file() and not path.is_symlink(), "current file missing or symlinked: " + relative)
        paths.append(path)
    return paths


def review_priority(asset: str, metadata: dict[str, str], tags: list[str]) -> tuple[str, str]:
    numbered = [part.split("-", 1)[0] for part in asset.split("/") if len(part) >= 3
                and part[:2].isdigit() and part[2:3] == "-"]
    category = numbered[1] if len(numbered) > 1 else numbered[0] if numbered else ""
    haystack = " ".join([asset, metadata.get("title", ""), *tags]).casefold()
    if category in {"81", "82", "83", "84"} or any(token in haystack for token in
            ("健康", "医疗", "养老", "health", "medical", "合规", "法律", "合同", "版权", "隐私", "安全", "高风险")):
        return "KR1", "高风险、权利、健康或合规内容；优先核对来源、适用范围和当前效力"
    if category in {"41", "42", "71", "74", "91", "94"} or any(token in haystack for token in
            ("平台", "数据", "行业", "趋势", "接口", "时效", "状态")):
        return "KR2", "外部事实、平台、行业、数据或技术状态可能变化"
    if category in {"12", "21", "22", "23", "25", "31", "32", "33", "34", "35", "36",
                    "51", "52", "53", "61", "63", "65", "92", "93", "95"}:
        return "KR3", "方法、流程、产品、课程或 AI 工作流需要负责人确认可执行性"
    return "KR4", "低时效或参考型知识；在高优先级队列完成后复核"


def build_records(root: Path, business_date: str) -> dict:
    validation_errors, documents, sources, versions = [], [], [], []
    tags: dict[str, list[dict]] = defaultdict(list)
    assets = validator.discover_assets(root)
    global_ids: set[str] = set()
    for asset in assets:
        issues, _ = validator.validate_asset(asset, root, date.fromisoformat(business_date))
        validation_errors.extend(issues)
        asset_path = asset.relative_to(root).as_posix()
        gov = asset / validator.GOVERNANCE_DIR
        source_rows = validator.parse_markdown_table(gov / "SOURCE_INDEX.md", validator.INDEX_COLUMNS["SOURCE_INDEX.md"])
        knowledge_rows = validator.parse_markdown_table(gov / "KNOWLEDGE_INDEX.md", validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"])
        version_rows = validator.parse_markdown_table(gov / "VERSION_INDEX.md", validator.INDEX_COLUMNS["VERSION_INDEX.md"])
        for row in source_rows:
            local_id = validator.clean_cell(row["source_id"])
            sources.append({
                "global_source_key": asset_path + "#" + local_id,
                "asset_path": asset_path, "source_id": local_id,
                "relative_path": validator.clean_cell(row["relative_path"]),
                "sha256": validator.clean_cell(row["sha256"]),
                "source_date": validator.clean_cell(row["source_date"]),
                "access_tier": validator.clean_cell(row["access_tier"]),
                "status": validator.clean_cell(row["status"]),
            })
        for row in version_rows:
            versions.append({"asset_path": asset_path, **{key: validator.clean_cell(row[key])
                            for key in validator.INDEX_COLUMNS["VERSION_INDEX.md"]}})
        for path in current_document_paths(asset, knowledge_rows, version_rows):
            metadata = validator.parse_frontmatter(path)
            knowledge_id = metadata["knowledge_id"]
            require(knowledge_id not in global_ids, "duplicate global knowledge ID: " + knowledge_id)
            global_ids.add(knowledge_id)
            doc_tags = values(metadata["tags"])
            source_ids = values(metadata["source_ids"])
            priority, reason = review_priority(asset_path, metadata, doc_tags)
            record = {
                "knowledge_id": knowledge_id, "title": metadata["title"],
                "asset_path": asset_path, "document_path": path.relative_to(root).as_posix(),
                "status": metadata["status"], "freshness_status": metadata["freshness_status"],
                "knowledge_types": values(metadata["knowledge_types"]), "owner": metadata["owner"],
                "access_tier": metadata["access_tier"], "source_ids": source_ids,
                "source_ref": metadata["source_ref"], "source_date": metadata["source_date"],
                "last_verified_at": metadata["last_verified_at"],
                "review_due_at": metadata["review_due_at"], "effective_until": metadata["effective_until"],
                "tags": doc_tags, "review_priority": priority, "review_reason": reason,
            }
            documents.append(record)
            for tag in doc_tags:
                tags[tag].append(record)
    require(not validation_errors, "registered-root validation failed")
    documents.sort(key=lambda row: row["knowledge_id"].encode("utf-8"))
    sources.sort(key=lambda row: row["global_source_key"].encode("utf-8"))
    versions.sort(key=lambda row: (row["knowledge_id"].encode("utf-8"), row["version"]))
    return {"schema_version": SCHEMA, "business_date": business_date, "mutation_authority": False,
            "asset_count": len(assets), "document_count": len(documents), "source_count": len(sources),
            "index_count": len(assets) * 4, "documents": documents, "sources": sources,
            "versions": versions, "tags": {tag: [row["knowledge_id"] for row in rows]
                                             for tag, rows in sorted(tags.items(), key=lambda item: item[0].encode("utf-8"))}}


def table(columns: tuple[str, ...], rows: list[dict]) -> str:
    return common.table(columns, rows)


def write_catalog(temporary: Path, catalog: dict) -> None:
    documents = catalog["documents"]
    asset_groups: dict[str, list[dict]] = defaultdict(list)
    for row in documents:
        asset_groups[row["asset_path"]].append(row)
    asset_rows = []
    for asset, rows in sorted(asset_groups.items(), key=lambda item: item[0].encode("utf-8")):
        counts = Counter(row["review_priority"] for row in rows)
        asset_rows.append({"asset_path": asset, "knowledge_documents": len(rows),
                           "KR1": counts["KR1"], "KR2": counts["KR2"],
                           "KR3": counts["KR3"], "KR4": counts["KR4"],
                           "status": "review" if any(row["status"] == "review" for row in rows) else "mixed"})
    knowledge_rows = [{"knowledge_id": row["knowledge_id"], "title": row["title"],
                       "asset_path": row["asset_path"], "document_path": row["document_path"],
                       "status": row["status"], "freshness_status": row["freshness_status"],
                       "source_ids": ", ".join(row["source_ids"]),
                       "last_verified_at": row["last_verified_at"],
                       "review_due_at": row["review_due_at"], "owner": row["owner"],
                       "review_priority": row["review_priority"]} for row in documents]
    source_rows = [{key: row[key] for key in ("global_source_key", "asset_path", "source_id",
                   "relative_path", "sha256", "source_date", "access_tier", "status")}
                   for row in catalog["sources"]]
    version_rows = [{key: row[key] for key in ("knowledge_id", "version", "asset_path", "file",
                    "generated_at", "updated_at", "supersedes", "superseded_by", "is_current")}
                    for row in catalog["versions"]]
    tag_rows = [{"tag": tag, "knowledge_ids": ", ".join(ids), "count": len(ids)}
                for tag, ids in catalog["tags"].items()]
    common.write_text(temporary, temporary / "README.md", "# Global Markdown-First Catalog\n\n"
        "This is a deterministic local navigation and review projection. Asset-level indexes remain authoritative.\n"
        "It does not change CURRENT_SELECTION, vector providers, runtime, document status, or last_verified_at.\n")
    common.write_text(temporary, temporary / "ASSET_INDEX.md", "# Asset Index\n\n" +
                      table(("asset_path", "knowledge_documents", "KR1", "KR2", "KR3", "KR4", "status"), asset_rows))
    common.write_text(temporary, temporary / "KNOWLEDGE_INDEX.md", "# Global Knowledge Index\n\n" +
                      table(("knowledge_id", "title", "asset_path", "document_path", "status", "freshness_status",
                             "source_ids", "last_verified_at", "review_due_at", "owner", "review_priority"), knowledge_rows))
    common.write_text(temporary, temporary / "SOURCE_INDEX.md", "# Global Source Index\n\n" +
                      table(("global_source_key", "asset_path", "source_id", "relative_path", "sha256",
                             "source_date", "access_tier", "status"), source_rows))
    common.write_text(temporary, temporary / "VERSION_INDEX.md", "# Global Version Index\n\n" +
                      table(("knowledge_id", "version", "asset_path", "file", "generated_at", "updated_at",
                             "supersedes", "superseded_by", "is_current"), version_rows))
    common.write_text(temporary, temporary / "TAG_INDEX.md", "# Global Tag Index\n\n" +
                      table(("tag", "knowledge_ids", "count"), tag_rows))
    priority_counts = Counter(row["review_priority"] for row in documents)
    review_rows = []
    for asset, rows in sorted(asset_groups.items(), key=lambda item: (
            min(row["review_priority"] for row in item[1]), item[0].encode("utf-8"))):
        counts = Counter(row["review_priority"] for row in rows)
        review_rows.append({"asset_path": asset, "documents": len(rows), "highest_priority": min(counts),
                            "KR1": counts["KR1"], "KR2": counts["KR2"], "KR3": counts["KR3"], "KR4": counts["KR4"],
                            "owner": ", ".join(sorted({row["owner"] for row in rows})),
                            "state": "待负责人核验"})
    common.write_text(temporary, temporary / "REVIEW_QUEUE.md", "# Knowledge Review Queue\n\n"
        "KR1 = high-risk/health/compliance; KR2 = time-sensitive facts/platform/data; "
        "KR3 = methods/process/product/course/AI workflow; KR4 = lower-volatility reference.\n\n"
        f"- KR1: {priority_counts['KR1']}\n- KR2: {priority_counts['KR2']}\n"
        f"- KR3: {priority_counts['KR3']}\n- KR4: {priority_counts['KR4']}\n\n" +
        table(("asset_path", "documents", "highest_priority", "KR1", "KR2", "KR3", "KR4", "owner", "state"), review_rows))
    common.write_text(temporary, temporary / "catalog.json", cjson(dict(catalog, catalog_digest=digest(catalog))))


def build(root_arg: Path, output_arg: Path, business_date: str) -> dict:
    business = common.parse_business_date(business_date)
    root = root_arg.resolve()
    require(root.is_dir() and not root.is_symlink(), "root missing or symlinked")
    output = output_arg.resolve(strict=False)
    require(not output.exists() and common.is_within(output, root), "output must be a new path inside root")
    require(output.parent.is_dir() and not output.parent.is_symlink(), "output parent missing or symlinked")
    catalog = build_records(root, business_date)
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".catalog-", dir=output.parent))
    try:
        write_catalog(temporary, catalog)
        require(build_records(root, business_date) == catalog, "knowledge root changed during catalog build")
        common.atomic_commit_no_replace(temporary, output)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    return {"ok": True, "output": str(output), "asset_count": catalog["asset_count"],
            "document_count": catalog["document_count"], "source_count": catalog["source_count"],
            "review_priorities": dict(Counter(row["review_priority"] for row in catalog["documents"])),
            "catalog_digest": digest(catalog), "mutation_authority": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--business-date", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr)
        return 2
    try:
        print(json.dumps(build(args.root, args.output, args.business_date), ensure_ascii=False, indent=2))
        return 0
    except (CatalogError, common.CandidateError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("catalog build refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
