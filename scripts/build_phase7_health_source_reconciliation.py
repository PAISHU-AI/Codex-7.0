#!/usr/bin/env python3
"""Build a read-only, byte-grounded disposition inventory for health reports."""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo


ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
SCHEMA = "paishu/phase7-health-source-reconciliation-v2"
SHA_LINE = re.compile(r"^source_sha256:\s*(?:sha256:)?([0-9a-f]{64})\s*$", re.M)
PATH_LINE = re.compile(r"^source_path:\s*(.+?)\s*$", re.M)


def digest(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(pattern: re.Pattern[str], text: str) -> str | None:
    match = pattern.search(text)
    return match.group(1).strip().strip("\"'") if match else None


def missing_original_disposition(original_filename: str) -> tuple[str, str, str]:
    """Classify the historical original by its recorded filename, not the Markdown transcript."""
    extension = Path(original_filename).suffix.lower()
    if extension == ".pdf":
        return (
            extension,
            "hold_original_pdf_missing",
            "locate_original_or_upstream_release_then_verify_bytes_rights_and_report_date",
        )
    return (
        extension,
        "hold_original_non_pdf_missing",
        "locate_original_or_upstream_release_then_verify_bytes_rights_and_format_specific_content",
    )


def build(root: Path, catalog: dict, generated_at: str) -> dict:
    asset = root / ASSET
    if not asset.is_dir() or asset.is_symlink():
        raise ValueError("health report asset missing or symlinked")
    source_index = asset / "20_治理索引_GOVERNANCE/SOURCE_INDEX.md"
    if not source_index.is_file() or source_index.is_symlink():
        raise ValueError("source index missing or symlinked")
    source_records = {row["global_source_key"]: row for row in catalog["sources"]}
    selected = [row for row in catalog["documents"] if row["asset_path"] == ASSET and row["status"] == "review"]
    if len(selected) != 559:
        raise ValueError(f"health review population drift: {len(selected)}")
    rows = []
    for row in selected:
        document_path = root / row["document_path"]
        source_ref = row["source_ref"]
        source_path = asset / source_ref
        if not document_path.is_file() or document_path.is_symlink():
            raise ValueError("document missing or symlinked: " + row["knowledge_id"])
        if not source_path.is_file() or source_path.is_symlink():
            raise ValueError("source missing or symlinked: " + row["knowledge_id"])
        matching_source_ids = [
            source_id for source_id in row["source_ids"]
            if source_records[ASSET + "#" + source_id]["relative_path"] == source_ref
        ]
        if not matching_source_ids:
            raise ValueError("source_ref not linked in SOURCE_INDEX: " + row["knowledge_id"])
        source_sha = file_sha(source_path)
        for source_id in matching_source_ids:
            if source_records[ASSET + "#" + source_id]["sha256"] != "sha256:" + source_sha:
                raise ValueError("registered source hash mismatch: " + source_id)
        document_text = document_path.read_text(encoding="utf-8")
        claimed_original_sha = extract(SHA_LINE, document_text)
        source_extension = source_path.suffix.lower()
        if source_extension == ".md":
            transcript_text = source_path.read_text(encoding="utf-8")
            original_path_raw = extract(PATH_LINE, transcript_text)
            if not original_path_raw:
                raise ValueError("transcript lacks original path: " + row["knowledge_id"])
            original_path = Path(original_path_raw)
            original_present = original_path.is_file()
            if original_present:
                raise ValueError("historical original unexpectedly present; replan required: " + row["knowledge_id"])
            original_filename = original_path.name
            original_extension, disposition, next_action = missing_original_disposition(original_filename)
            registered_pdf_sha = None
        elif source_extension == ".pdf":
            original_path_raw = extract(PATH_LINE, document_text)
            original_filename = Path(original_path_raw).name if original_path_raw else None
            original_extension = Path(original_filename).suffix.lower() if original_filename else None
            original_present = Path(original_path_raw).is_file() if original_path_raw else False
            if original_present:
                raise ValueError("historical original PDF unexpectedly present; replan required: " + row["knowledge_id"])
            registered_pdf_sha = source_sha
            if claimed_original_sha is None:
                raise ValueError("PDF-linked document lacks claimed original hash: " + row["knowledge_id"])
            if claimed_original_sha == registered_pdf_sha:
                raise ValueError("original and registered PDF hash now match; replan required: " + row["knowledge_id"])
            disposition = "hold_pdf_version_unmatched"
            next_action = "compare_original_edition_to_registered_pdf_page_by_page_then_distill_new_knowledge_version"
        else:
            raise ValueError("unexpected source extension: " + source_extension)
        rows.append({
            "knowledge_id": row["knowledge_id"],
            "title": row["title"],
            "document_path": row["document_path"],
            "document_sha256": "sha256:" + file_sha(document_path),
            "status": row["status"],
            "freshness_status": row["freshness_status"],
            "last_verified_at": row["last_verified_at"],
            "access_tier": row["access_tier"],
            "source_ids": row["source_ids"],
            "source_ref": source_ref,
            "registered_source_sha256": "sha256:" + source_sha,
            "source_extension": source_extension,
            "claimed_original_sha256": "sha256:" + claimed_original_sha if claimed_original_sha else None,
            "original_filename": original_filename,
            "original_extension": original_extension,
            "registered_source_file_present": True,
            "historical_original_file_present": original_present,
            "registered_pdf_sha256": "sha256:" + registered_pdf_sha if registered_pdf_sha else None,
            "disposition": disposition,
            "next_action": next_action,
            "mutation_authority": False,
        })
    rows.sort(key=lambda item: item["knowledge_id"])
    if len({row["knowledge_id"] for row in rows}) != 559:
        raise ValueError("duplicate health knowledge ID")
    counts = Counter(row["disposition"] for row in rows)
    if counts != {"hold_original_pdf_missing": 533, "hold_original_non_pdf_missing": 18, "hold_pdf_version_unmatched": 8}:
        raise ValueError("source disposition count drift")
    pdf_paths = {row["source_ref"] for row in rows if row["source_extension"] == ".pdf"}
    if len(pdf_paths) != 5:
        raise ValueError("registered PDF path count drift")
    result = {
        "schema_version": SCHEMA,
        "owner": "PAISHU",
        "generated_at": generated_at,
        "source_catalog_digest": catalog["catalog_digest"],
        "asset_path": ASSET,
        "source_index_sha256": "sha256:" + file_sha(source_index),
        "document_count": 559,
        "disposition_counts": dict(sorted(counts.items())),
        "original_extension_counts": dict(sorted(Counter(row["original_extension"] for row in rows).items())),
        "unique_registered_pdf_paths": len(pdf_paths),
        "documents": rows,
        "mutation_authority": False,
        "knowledge_mutated": False,
        "source_bytes_changed": False,
        "indexes_changed": False,
        "vector_changed": False,
        "database_changed": False,
    }
    result["inventory_digest"] = digest({key: value for key, value in result.items() if key != "inventory_digest"})
    return result


def render(result: dict) -> str:
    return "\n".join([
        "# 第七阶段健康行业报告来源对账",
        "",
        f"- 负责人：PAISHU；资产：`{result['asset_path']}`。",
        f"- 逐份覆盖：{result['document_count']} 份；摘要：`{result['inventory_digest']}`。",
        "- 533份：已登记的SOURCE材料是Markdown转写；其中记载的历史原PDF路径当前均不可用。",
        "- 18份：已登记的SOURCE材料是Markdown转写；历史原件是Word、图片、表格或文本，不得按PDF处理。",
        "- 8份：指向5个已登记PDF，但知识文档内记载的历史原件SHA-256与当前PDF真实字节SHA-256均不一致。",
        "- 559份均保持review；本清单不将报告转写认定为整理后的正式有效知识，也不改动来源或向量。",
        "",
        "## 下一动作",
        "",
        "1. 对533份PDF转写，按需求优先级找回原PDF或上游发布版本；找不到时明确标注仅存转写证据。",
        "2. 对18份非PDF转写，按原格式分别核对Word、图片、表格或文本，不能用PDF逐页算法判为空。",
        "3. 对8份已登记PDF，先解决版本等价性、报告日期、页码和权利问题；只对能逐条溯源的结论新建标准知识版本。",
        "4. 对标题相似项，继续采用既有碰撞台账的人工版本核对；名称相同不自动合并或弃用。",
        "",
        "## 解释边界",
        "",
        "真实SOURCE字节及SOURCE_INDEX指纹已对账，但历史原件字节不可据此补造。PDF封面可识别报告身份，不证明与旧转写版本内容等价。",
        "",
        f"<!-- PAISHU_META updated_at={result['generated_at']} last_verified_at={result['generated_at']} authority_scope=project source_hash={result['inventory_digest']} freshness_status=current supersedes=none superseded_by=none -->",
        "",
    ])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-md", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if args.output_json.exists() or args.output_md.exists():
        raise SystemExit("outputs must be new")
    root = args.root.resolve()
    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    result = build(root, catalog, datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"))
    if not args.apply:
        print(json.dumps({"ok": True, "documents": result["document_count"], "counts": result["disposition_counts"], "inventory_digest": result["inventory_digest"], "mutation_authority": False}, ensure_ascii=False))
        return 0
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(render(result), encoding="utf-8")
    print(json.dumps({"ok": True, "documents": result["document_count"], "counts": result["disposition_counts"], "inventory_digest": result["inventory_digest"], "mutation_authority": False}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
