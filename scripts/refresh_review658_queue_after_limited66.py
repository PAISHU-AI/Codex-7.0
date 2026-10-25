#!/usr/bin/env python3
"""Rebase the complete review queue from r17 to the accepted r18 catalog."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
OLD_QUEUE = CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r02__20260928.json"
NEW_LEDGER = CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r18__20260928.json"
MANIFEST = CATALOG / "REVIEW658_LIMITED66_REVISION_PRESTATE__20260928.json"
SOURCE_INDEX = CATALOG / "SOURCE_INDEX.md"
VECTOR = ROOT / "knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json"
EXPECTED = {
    OLD_QUEUE: "4b9c346bd8fefec5d9f2a0d383fb2c9c9c1a42a22e86b4440457424106743fcd",
    NEW_LEDGER: "1e45077edcd2b77f36bec12db7fc6633387c9ab0387d9393beb965bf44162c7c",
    MANIFEST: "8cda8aa47a38624029fbced93b4db62ed9d044d5aacf1e110da43538a492eb46",
    SOURCE_INDEX: "f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    VECTOR: "178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90",
}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def checked_file(relative: str) -> Path:
    part = Path(relative)
    if part.is_absolute() or ".." in part.parts or part.parts[0] != "knowledge-retrieval":
        raise ValueError(f"unsafe path: {relative}")
    path = ROOT / part
    if not path.is_file() or not path.resolve().is_relative_to((ROOT / "knowledge-retrieval").resolve()):
        raise ValueError(f"missing/out-of-root current document: {relative}")
    return path


def build(timestamp: str | None = None) -> tuple[dict, str]:
    for path, expected in EXPECTED.items():
        if digest(path) != expected:
            raise ValueError(f"frozen input drift: {path}")
    old = json.loads(OLD_QUEUE.read_text(encoding="utf-8"))
    ledger = json.loads(NEW_LEDGER.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    old_by = {r["knowledge_id"]: r for r in old["records"]}
    new_by = {r["knowledge_id"]: r for r in ledger["records"]}
    selected = {r["knowledge_id"] for r in manifest["items"]}
    if len(old_by) != 658 or len(new_by) != 763 or len(selected) != 66:
        raise ValueError("population drift")
    if set(old_by) != {kid for kid, row in new_by.items() if row["status"] == "review"}:
        raise ValueError("review ID set changed")
    rows = []
    changed = set()
    for kid in sorted(old_by):
        prior = old_by[kid]
        current = new_by[kid]
        if prior["status"] != current["status"] or prior["access_tier"] != current["access_tier"]:
            raise ValueError(f"status/access drift: {kid}")
        if [s["source_id"] for s in prior["registered_sources"]] != current["source_ids"]:
            raise ValueError(f"source ID drift: {kid}")
        path = "knowledge-retrieval/" + current["current_document_path"]
        doc = checked_file(path)
        if "sha256:" + digest(doc) != current["current_document_sha256"]:
            raise ValueError(f"current MD SHA mismatch: {kid}")
        row = dict(prior)
        row["current_md"] = {"path": path, "sha256": current["current_document_sha256"], "byte_match": True}
        row["current_source_access_mismatch_flagged"] = current["flags"]["source_access_mismatch"]
        row["current_third_party_insert_flagged"] = current["flags"]["third_party_insert"]
        row.pop("source_access_mismatch_flagged_in_r17", None)
        if kid in selected:
            changed.add(kid)
            row["prior_evidence_layers"] = prior["prior_evidence_layers"] + ["limited66_current_review_revision"]
            row["local_next_action"] = "whole_document_current_applicability_rights_privacy_owner_review"
            row["limited_claim_current_revision"] = True
        else:
            if row["current_md"] != prior["current_md"]:
                raise ValueError(f"non-target current MD drift: {kid}")
            row["limited_claim_current_revision"] = False
        rows.append(row)
    if changed != selected:
        raise ValueError("target set mismatch")
    stamp = timestamp or datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    summary = dict(old["summary"])
    summary["current_source_access_mismatch_flag_ids"] = summary.pop(
        "r17_source_access_mismatch_flag_ids")
    summary.update({
        "formal_review_revisions_limited_claim": 66,
        "formal_knowledge_versions": 962,
        "review_third_party_insert_current": 58,
        "review_third_party_mirror_watermarks_current": 4,
        "current_review_ids": 658,
        "active_ids": 93,
        "deprecated_ids": 12,
        "enabled_vector_documents": 80,
    })
    result = {
        "schema_version": "paishu/review658-single-pass-task-queue-v3",
        "owner": "PAISHU",
        "authority_scope": "project-knowledge-governance",
        "generated_at": stamp,
        "business_date": stamp[:10],
        "mutation_authority": False,
        "supersedes": {"path": str(OLD_QUEUE.relative_to(ROOT)), "sha256": "sha256:" + digest(OLD_QUEUE)},
        "prestate": {
            "current_ledger": str(NEW_LEDGER.relative_to(ROOT)),
            "current_ledger_sha256": "sha256:" + digest(NEW_LEDGER),
            "current_source_index": str(SOURCE_INDEX.relative_to(ROOT)),
            "current_source_index_sha256": "sha256:" + digest(SOURCE_INDEX),
            "vector_manifest_sha256": "sha256:" + digest(VECTOR),
        },
        "revision_manifest": {"path": str(MANIFEST.relative_to(ROOT)), "sha256": "sha256:" + digest(MANIFEST)},
        "summary": summary,
        "interpretation": [
            "All 658 review IDs remain review; the 66 new Markdown versions are limited source-bounded historical/hold cards, not whole-document verification.",
            "The former r02 queue and format audit retain historical evidence but their 66 old current paths are no longer write prestates.",
            "SOURCE bytes and IDs, access tiers, owner verification dates, and the 80 active vector documents did not change.",
            "No automatic activation or external projection is authorized by this queue.",
        ],
        "records": rows,
    }
    md = f"""# 658 项 review 当前任务队列 r03 — {stamp[:10]}

- 负责人 PAISHU；当前导航以[全库 r18](FULL_CORPUS_DISPOSITION_LEDGER__r18__20260928.json)为准，真 SHA `sha256:{digest(NEW_LEDGER)}`。本版取代[r02 队列](REVIEW658_SINGLE_PASS_TASK_QUEUE__r02__20260928.json)的当前文件路径，保留 r02 为历史证据。
- 658/658 个 review ID 与 r18 集合精确相等。66 个 limited-claim 新版已切为当前 review MD、另外 592 个 review 当前路径/指纹不变；所有 763 个正式 ID 的状态仍为 93 active、658 review、12 deprecated。知识版本 896→962，SOURCE 853、活动向量 80 不变。
- 66 个新卡只保存一条有 SOURCE 行位的有限历史陈述或局部占位 hold，旧转写仍在登记 SOURCE 与非当前旧版。`last_verified_at`、密级、来源 ID 均未变；13 个当前版已不含旧第三方插入，风险标记 71→58，另 4 个镜像水印风险仍在。无整文现时适用、权利、隐私或负责人验收通过。
- r02 与[旧格式审计](REVIEW658_CORE_FORMAT_AUDIT__20260928.json)中的这 66 个旧 MD 路径/哈希不得再用于写入前态；本机原样源与索引当前前态由本 JSON 逐 ID 提供。尚未处理的直接转写格式信号预计由 491 降至 425，须另做现行格式审计确认，不能只靠减法宣称。

<!-- PAISHU_META updated_at={stamp} last_verified_at={stamp} authority_scope=project source_hash=sha256:{digest(NEW_LEDGER)} freshness_status=current supersedes=REVIEW658_SINGLE_PASS_TASK_QUEUE__r02__20260928.json superseded_by=none -->
"""
    return result, md


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--business-date", help="YYYYMMDD output date; defaults to current Shanghai date")
    args = parser.parse_args()
    if args.write and args.verify:
        parser.error("choose one mode")
    today = args.business_date or datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d")
    if len(today) != 8 or not today.isdigit():
        parser.error("--business-date must be YYYYMMDD")
    jpath = CATALOG / f"REVIEW658_SINGLE_PASS_TASK_QUEUE__r03__{today}.json"
    mpath = CATALOG / f"REVIEW658_SINGLE_PASS_TASK_QUEUE__r03__{today}.md"
    recorded = json.loads(jpath.read_text(encoding="utf-8"))["generated_at"] if args.verify and jpath.exists() else None
    result, md = build(recorded)
    payloads = ((jpath, json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"), (mpath, md))
    if args.write:
        for path, content in payloads:
            if path.exists() and path.read_text(encoding="utf-8") != content:
                raise ValueError(f"refuse overwrite: {path}")
        for path, content in payloads:
            if not path.exists():
                path.write_text(content, encoding="utf-8")
    if args.verify:
        for path, content in payloads:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise ValueError(f"queue drift: {path}")
    print(json.dumps({"summary": result["summary"], "json": str(jpath), "markdown": str(mpath)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
