#!/usr/bin/env python3
"""Prepare 15 exact review-only Markdown corrections; do not switch indexes.

The input is frozen to current catalog records and raw MD hashes. --apply
creates only new-version MD files and the exact-prestate batch manifest.
The existing batch transaction must still dry-run and apply the index switch.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_review_revision_batch as batch
from scripts import validate_markdown_first_knowledge_assets as validator


BUSINESS = "50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology"
SELF_MEDIA = "60-AI能力层/65-AI工作流与智能体协作/ai-self-media-workflow-corpus"
DATE = "2026-09-28"
STAMP = "20260928"
CATALOG = "10_GOVERNANCE/global-markdown-first-catalog"
MANIFEST = CATALOG + "/REVIEW_WORDING_BATCH15_PRESTATE__20260928.json"
TARGETS = {
    "KB-51-PAISHU-BUSINESS-METHODOLOGY-00-METHODOLOGY-MAP-FB6E8F948941": (BUSINESS, "88e7f243953742670ff6db7c6f42c23b371459fb8cb81c9a3e264680025d7ea9"),
    "KB-51-PAISHU-BUSINESS-METHODOLOGY-02-GLOBAL-OPERATION-8AE07DDBAE22": (BUSINESS, "5a53d845d3fc38d169bd23c71cac27fadc589c85e0ead109e7e1ba4e71808fd2"),
    "KB-51-PAISHU-BUSINESS-METHODOLOGY-03-STRATEGIC-OPERATION-30C2E5C702A9": (BUSINESS, "9120741b077ad70ef050fb776d4f1a8145a019e1c39acbbab5d25cd66dc51cf8"),
    "KB-51-PAISHU-BUSINESS-METHODOLOGY-04-COGNITION-AND-CASES-370780FFCF0C": (BUSINESS, "01d1c5451bbe0510777d380dcfbf474c57b6ac110e63207ca702c8956770ec7c"),
    "KB-51-PAISHU-BUSINESS-METHODOLOGY-QUALITY-REPORT-71EC87B6ED69": (BUSINESS, "87e267da04cbf2c1d96606e2d44b09057ed6a95bfc1617b08226de479578f1eb"),
    "KB-51-PAISHU-BUSINESS-METHODOLOGY-RAG-CARDS-AF986A69B9F1": (BUSINESS, "7fb5ab42c4e739c653dc19303ca6acb72c303f3ca319adf4fcaa3e53b57f188d"),
    "KB-51-PAISHU-BUSINESS-METHODOLOGY-TERMINOLOGY-34CEB5D68C5A": (BUSINESS, "601a6c9cd0402ec10954ae36d5c960d84cb7d2be9b961c6038d385b5dd28a71c"),
    "KB-65-AIGC-XIAOHONGSHU-PREDICTION-AIGC-E83D3A3ABE7A": (SELF_MEDIA, "6c01472c04f58353e1f8ce3a6045337134c94c4d5b9a99155e468c67fd27aee3"),
    "KB-65-CONTENT-DISTRIBUTION-DOC-9F64CD1F077D": (SELF_MEDIA, "51b4c6ea8cb59854f3e1dad92bfcb96097dbfba5671ff10cc102c93b43b8b791"),
    "KB-65-CREATIVE-MARKETING-TEXT-ASSETS-DOC-C9CF0BEC811E": (SELF_MEDIA, "8bd9d5c8f1e57a269f67700cf6bf6bd63d47c5cab900035e51f65721e2b54c5a"),
    "KB-65-CREATIVE-SCIENCE-CONTENT-DOC-613D9E05083B": (SELF_MEDIA, "1239fe860b3684f83242ac7aacec7582eb0cd44511cbd35eb96c64c9517ac5d5"),
    "KB-65-CREATIVE-SCRIPT-WRITING-DOC-A799EF7D0CA5": (SELF_MEDIA, "0c47279c29a0ffbcbe43cc0212adacddb377bc9e5af785a720ca50026b1d21f8"),
    "KB-65-RESEARCH-INFO-COLLECTION-DOC-8BF98D51C872": (SELF_MEDIA, "91bffae568d7fec4ff8735a23970c53e01a19123e9483863376aeaaabf5ef3b2"),
    "KB-65-RESEARCH-VIRAL-CONTENT-DOC-0F3358502B2F": (SELF_MEDIA, "e57dc494e5165d3f20c0e43ed61341ea246096fe031a1f147a97e4a2a62575db"),
    "KB-65-SOP-WECHAT-VIRAL-ARTICLE-DOC-A8F7D4690B45": (SELF_MEDIA, "b74597a56889fb5ea0eadac9b3a367d52e052835806a2a0a1f91d772efef4c6a"),
}
OLD_CANDIDATE = "- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending."
NEW_CANDIDATE = ("- This is the current registered document version for this knowledge_id, "
                 "but its knowledge status remains review/pending_review/internal; source "
                 "applicability, rights, and owner acceptance are pending.")
OLD_BOUNDARY = "- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime."
NEW_BOUNDARY = ("- Use only as an internal review reference. An embedded legacy active label is "
                "historical metadata, not the current formal status; do not treat this version "
                "as verified or eligible for active retrieval, external publication, or "
                "provider/vector/runtime delivery.")
PLACEHOLDER = "待补充的当前一方规则来源（未登记为本知识 SOURCE）"
NEW_RULE = ("本知识尚无已登记的现行一方规则来源；使用前须到对应主管部门、专业机构"
            "或平台官方页面核验并记录来源与日期；本文不证明规则当前有效。")


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def replace_one(body: str, old: str, new: str, label: str) -> str:
    require(body.count(old) == 1, "replacement coverage drift: " + label)
    return body.replace(old, new, 1)


def transform(kid: str, old_rel: str, body: str, primary_source_hash: str,
              meta: dict[str, str]) -> str:
    if kid.startswith("KB-51-"):
        body = replace_one(body, OLD_CANDIDATE, NEW_CANDIDATE, kid + ":candidate")
        body = replace_one(body, OLD_BOUNDARY, NEW_BOUNDARY, kid + ":boundary")
        if "QUALITY-REPORT" in kid:
            body = replace_one(
                body, "- 源文件处理：仅保存哈希、抽取字符数、脱敏标题和主题摘要。",
                "- 来源保留：原 HTML/PDF 全文未登记；现存哈希、清洗摘要及 940 条段落 JSONL。段落保留不等于其隐私与再用权利已核验。",
                kid + ":source-retention")
            body = replace_one(
                body, "- 当前状态：`active`，可内部检索；公开使用前需事实核验。",
                "- 当前正式状态：`review/pending_review/internal`，未进入活动检索；公开使用前须完成来源、权利与现时适用性核验。",
                kid + ":status")
    else:
        lines = body.splitlines(keepends=True)
        selected = [i for i, line in enumerate(lines) if PLACEHOLDER in line]
        require(len(selected) == 1, "rule placeholder coverage drift: " + kid)
        i = selected[0]
        old_line = lines[i].rstrip("\r\n")
        marker_at = old_line.index(PLACEHOLDER)
        stop = max(old_line.rfind("。", 0, marker_at),
                   old_line.rfind("；", 0, marker_at))
        require(stop >= 0,
                "rule clause boundary drift: " + kid)
        new_line = old_line[:stop + 1] + NEW_RULE
        ending = "\r\n" if lines[i].endswith("\r\n") else "\n"
        lines[i] = new_line + ending
        body = "".join(lines)
        if "CREATIVE-MARKETING" in kid:
            body = replace_one(
                body, "源材料中的两个同名页面内容重复，已在本资产中合并为一个可维护版本。",
                "两份登记原文题名不同、正文相同；本知识合并共同内容，两个 SOURCE ID 仍分别保留。",
                kid + ":duplicate-title")
        if "RESEARCH-VIRAL" in kid:
            body = replace_one(
                body, "围绕同一受众任务选择 3 至 10 个样本，避免只看单篇。",
                "围绕同一受众任务选择多个可比样本，预先记录纳入规则及反例；登记来源仅有单篇示例，不能据此推出固定样本数量。",
                kid + ":sample-threshold")
        if "AIGC-XIAOHONGSHU" in kid:
            body = replace_one(
                body, "## 研究流程\n\n",
                "## 研究流程\n\n以下分位数标签与时间切分是本知识提出的分析设计，"
                "不是登记 SOURCE 已验证的预测模型或平台规则。\n\n",
                kid + ":analysis-design")
    require(meta["id"] == meta["knowledge_id"] == kid and meta["status"] == "review"
            and meta["freshness_status"] == "pending_review"
            and meta["access_tier"] == "internal" and meta["owner"] == "PAISHU"
            and meta["last_verified_at"] == "null", "metadata prestate drift: " + kid)
    old_version = meta["version"]
    match = re.fullmatch(r"(\d+)\.(\d+)", old_version)
    require(match is not None, "version format drift: " + kid)
    new_version = f"{match.group(1)}.{int(match.group(2)) + 1}"
    for field, value in (("version", new_version), ("generated_at", DATE),
                         ("updated_at", DATE), ("supersedes", old_rel)):
        body, count = re.subn(rf'^{field}: .*$', f'{field}: "{value}"',
                              body, count=1, flags=re.MULTILINE)
        require(count == 1, "frontmatter field drift: " + kid + ":" + field)
    require(body.count('generated_at: "' + DATE + '"') == 1 and
            body.count('updated_at: "' + DATE + '"') == 1, "date update drift: " + kid)
    body = body.rstrip("\n") + (
        "\n\n- 2026-09-28：仅修正已定位的迁移期状态、来源或方法限定；"
        "核心来源、知识状态与负责人有效性核验未改变。\n\n"
        "<!-- PAISHU_META updated_at=2026-09-28 last_verified_at=null "
        "authority_scope=project-knowledge source_hash=sha256:" + primary_source_hash +
        " freshness_status=pending_review supersedes=" + old_rel +
        " superseded_by=none -->\n")
    return body


def prepare(root: Path, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
            "business date changed")
    catalog = json.loads((root / CATALOG / "catalog.json").read_text(encoding="utf-8"))
    current = {row["knowledge_id"]: row for row in catalog["documents"]}
    require(len(TARGETS) == 15 and set(TARGETS) <= set(current), "target set drift")
    outputs: dict[str, bytes] = {}
    items: list[dict] = []
    source_paths: set[str] = set()
    for kid in sorted(TARGETS):
        asset_rel, old_hash = TARGETS[kid]
        doc = current[kid]
        require(doc["asset_path"] == asset_rel and doc["status"] == "review"
                and doc["freshness_status"] == "pending_review"
                and doc["access_tier"] == "internal" and doc["owner"] == "PAISHU",
                "catalog governance drift: " + kid)
        old_full = doc["document_path"]
        old_rel = Path(old_full).relative_to(asset_rel).as_posix()
        old_path = root / old_full
        require(old_path.is_file() and not old_path.is_symlink(), "old MD missing: " + kid)
        old_bytes = old_path.read_bytes()
        require(digest(old_bytes) == old_hash, "old MD pre-hash drift: " + kid)
        old_meta = validator.parse_frontmatter(old_path)
        require(old_meta["source_ids"] and old_meta["source_ref"] == doc["source_ref"],
                "source metadata drift: " + kid)
        source_rows = batch.table_rows(
            root / asset_rel / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md", "SOURCE_INDEX.md")
        for sid in validator.split_values(old_meta["source_ids"]):
            source_row = batch.one(source_rows, source_id=sid)
            source_rel = source_row["relative_path"]
            source_full = asset_rel + "/" + source_rel
            source_path = root / source_full
            require(source_path.is_file() and not source_path.is_symlink()
                    and digest(source_path.read_bytes()) == source_row["sha256"].removeprefix("sha256:"),
                    "source SHA drift: " + kid + ":" + sid)
            source_paths.add(source_full)
        primary = batch.one(source_rows, relative_path=old_meta["source_ref"])
        old_name = Path(old_rel).name
        require(re.search(r"__202609(17|25)\.md$", old_name) is not None,
                "old filename date drift: " + kid)
        new_name = re.sub(r"__202609(17|25)\.md$", "__" + STAMP + ".md", old_name)
        new_rel = validator.KNOWLEDGE_DIR + "/" + new_name
        new_full = asset_rel + "/" + new_rel
        require(not (root / new_full).exists(), "new MD path occupied: " + new_full)
        new_body = transform(kid, old_rel, old_bytes.decode("utf-8"),
                             primary["sha256"].removeprefix("sha256:"), old_meta)
        outputs[new_full] = new_body.encode("utf-8")
        items.append({"knowledge_id": kid, "asset_path": asset_rel,
                      "old_file": old_rel, "new_file": new_rel})
    required = {batch.MARKER, *(CATALOG + "/" + name for name in batch.OUTPUTS)}
    required.update(source_paths)
    for asset in (BUSINESS, SELF_MEDIA):
        required.update(asset + "/" + validator.GOVERNANCE_DIR + "/" + name
                        for name in batch.INDEXES)
    for item in items:
        asset = item["asset_path"]
        required.add(asset + "/" + item["old_file"])
        required.add(asset + "/" + item["new_file"])
    hashes = {}
    for rel in sorted(required):
        data = outputs[rel] if rel in outputs else batch.regular(batch.ensure_parents(root, rel))
        hashes[rel] = "sha256:" + digest(data)
    manifest = {"schema_version": batch.SCHEMA, "business_date": DATE,
                "items": items, "sha256": hashes}
    result = {"ok": True, "mode": "apply" if apply else "dry_run",
              "knowledge_ids": sorted(TARGETS), "new_documents": len(outputs),
              "source_files_unchanged": len(source_paths),
              "manifest_path": MANIFEST,
              "manifest_sha256": "sha256:" + digest(
                  (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))}
    if not apply:
        return result
    created: list[Path] = []
    try:
        for rel, data in sorted(outputs.items()):
            target = root / rel
            require(not target.exists(), "new MD appeared: " + rel)
            with target.open("xb") as stream:
                created.append(target)
                stream.write(data)
        target = root / MANIFEST
        with target.open("xb") as stream:
            created.append(target)
            stream.write((json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    except Exception:
        for target in reversed(created):
            target.unlink(missing_ok=True)
        raise
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.root.resolve(), args.apply), ensure_ascii=False, indent=2))
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
