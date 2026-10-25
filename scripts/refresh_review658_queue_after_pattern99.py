#!/usr/bin/env python3
"""Rebase the exact 658-ID review queue to r20 after pattern99 revision."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
OLD = CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r04__20260929.json"
LEDGER = CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r20__20260929.json"
MANIFEST = CATALOG / "REVIEW658_PATTERN99_REVISION_PRESTATE__20260929.json"
SOURCE_INDEX = CATALOG / "SOURCE_INDEX.md"
VECTOR = ROOT / "knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json"
EXPECTED = {
    OLD: "ed4c8c33c3ba9fd35917c942463439bce457d5bd7b96bd3a955a5208c9db8168",
    LEDGER: "bfe765597639e228c789b1c02f6867268c57a2eb021584afae6c1787df717f6e",
    MANIFEST: "1a1d18be9837f7285192830b712669bf781a332d4c8e48b33518cc17b26e0ca7",
    SOURCE_INDEX: "f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    VECTOR: "178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90",
}
EXPECTED_COUNT = 99
LIMITED_TOTAL = 215
FORMAL_VERSIONS = 1111
PREFIX_REMAINING = 276
OLD_QUEUE_LABEL = "r04"
NEW_QUEUE_LABEL = "r05"
OLD_FORMAT_LABEL = "r03"
LEDGER_LABEL = "r20"
EVIDENCE_LAYER = "pattern299_claim_triage_limited99_current_revision"
SCHEMA_VERSION = "paishu/review658-single-pass-task-queue-v5"
OUTPUT_DATE = "20260929"
REVISION_DESCRIPTION = " SOURCE 行位限定的当前 review MD"
LIMITED_DESCRIPTION = "有限历史命题 review 新版"
LIMITED_INTERPRETATION = "limited-claim cards"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build(timestamp: str | None = None) -> tuple[dict, str]:
    for path, expected in EXPECTED.items():
        if digest(path) != expected:
            raise ValueError("frozen input drift: " + str(path))
    old = json.loads(OLD.read_text(encoding="utf-8"))
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    old_by = {r["knowledge_id"]: r for r in old["records"]}
    new_by = {r["knowledge_id"]: r for r in ledger["records"]}
    selected = {r["knowledge_id"] for r in manifest["items"]}
    if len(old_by) != 658 or len(new_by) != 763 or len(selected) != EXPECTED_COUNT:
        raise ValueError("population drift")
    if set(old_by) != {kid for kid, row in new_by.items() if row["status"] == "review"}:
        raise ValueError("review ID set changed")
    rows = []
    changed = set()
    for kid in sorted(old_by):
        previous = old_by[kid]
        current = new_by[kid]
        if previous["status"] != current["status"] or previous["access_tier"] != current["access_tier"]:
            raise ValueError("status/access drift: " + kid)
        if [s["source_id"] for s in previous["registered_sources"]] != current["source_ids"]:
            raise ValueError("source ID drift: " + kid)
        path = "knowledge-retrieval/" + current["current_document_path"]
        doc = ROOT / path
        if not doc.is_file() or doc.is_symlink() or not doc.resolve().is_relative_to(
                (ROOT / "knowledge-retrieval").resolve()):
            raise ValueError("unsafe current MD path: " + kid)
        if "sha256:" + digest(doc) != current["current_document_sha256"]:
            raise ValueError("current MD SHA mismatch: " + kid)
        row = dict(previous)
        row["current_md"] = {"path": path, "sha256": current["current_document_sha256"],
                             "byte_match": True}
        row["current_source_access_mismatch_flagged"] = current["flags"]["source_access_mismatch"]
        row["current_third_party_insert_flagged"] = current["flags"]["third_party_insert"]
        if kid in selected:
            changed.add(kid)
            row["prior_evidence_layers"] = previous["prior_evidence_layers"] + [EVIDENCE_LAYER]
            row["local_next_action"] = "whole_document_current_applicability_rights_privacy_owner_review"
            row["limited_claim_current_revision"] = True
        elif row["current_md"] != previous["current_md"]:
            raise ValueError("non-target current MD drift: " + kid)
        rows.append(row)
    if changed != selected:
        raise ValueError("target set mismatch")
    stamp = timestamp or datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    summary = dict(old["summary"])
    summary.update({"formal_review_revisions_limited_claim": LIMITED_TOTAL,
                    "formal_knowledge_versions": FORMAL_VERSIONS,
                    "review_third_party_mirror_watermarks_current": 0,
                    "current_review_ids": 658,
                    "active_ids": 93,
                    "deprecated_ids": 12,
                    "enabled_vector_documents": 80})
    result = {
        "schema_version": SCHEMA_VERSION,
        "owner": "PAISHU", "authority_scope": "project-knowledge-governance",
        "generated_at": stamp, "business_date": stamp[:10],
        "mutation_authority": False,
        "supersedes": {"path": str(OLD.relative_to(ROOT)), "sha256": "sha256:" + digest(OLD)},
        "prestate": {"current_ledger": str(LEDGER.relative_to(ROOT)),
                     "current_ledger_sha256": "sha256:" + digest(LEDGER),
                     "current_source_index": str(SOURCE_INDEX.relative_to(ROOT)),
                     "current_source_index_sha256": "sha256:" + digest(SOURCE_INDEX),
                     "vector_manifest_sha256": "sha256:" + digest(VECTOR)},
        "revision_manifest": {"path": str(MANIFEST.relative_to(ROOT)),
                              "sha256": "sha256:" + digest(MANIFEST)},
        "summary": summary,
        "interpretation": [
            f"All 658 review IDs remain review; {LIMITED_TOTAL} current {LIMITED_INTERPRETATION} are not whole-document validation.",
            f"The {OLD_QUEUE_LABEL} queue and format {OLD_FORMAT_LABEL} audit are historical; their {EXPECTED_COUNT} old paths are not current write prestates.",
            "SOURCE bytes, access tiers, owner verification dates, and 80 active vector documents did not change.",
            "No automatic activation or external projection is authorized by this queue.",
        ],
        "records": rows,
    }
    md = f"""# 658 项 review 当前任务队列 {NEW_QUEUE_LABEL} — {stamp[:10]}

- 负责人 PAISHU；当前导航以[全库 {LEDGER_LABEL}]({LEDGER.name})为准，真 SHA `sha256:{digest(LEDGER)}`。{OLD_QUEUE_LABEL} 队列保留为历史证据。
- 658/658 个 review ID 与 {LEDGER_LABEL} 精确相等。新增 {EXPECTED_COUNT} 个{REVISION_DESCRIPTION}，另 {658 - EXPECTED_COUNT} 个 review 当前路径/指纹不变；全库状态仍 93 active、658 review、12 deprecated。当前正式 MD 版本 {FORMAL_VERSIONS}，SOURCE 853，活动向量 80。
- 累计 {LIMITED_TOTAL} 个{LIMITED_DESCRIPTION}不等于整文核验或激活。{EXPECTED_COUNT} 项均保留 `last_verified_at=null`、密级和来源 ID；原转写保留为 SOURCE 及历史 MD。第三方插页当前标记仍为 58，镜像水印实测为 0。
- {OLD_QUEUE_LABEL} 队列中这 {EXPECTED_COUNT} 项旧 MD 路径/哈希不得用于写入前态；当前精确前态以本 JSON 为准。其余 {PREFIX_REMAINING} 个直接转写前缀只作为待核格式信号，须另做现行审计确认。

<!-- PAISHU_META updated_at={stamp} last_verified_at={stamp} authority_scope=project source_hash=sha256:{digest(LEDGER)} freshness_status=current supersedes={OLD.name} superseded_by=none -->
"""
    return result, md


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.write and args.verify:
        parser.error("choose one mode")
    jpath = CATALOG / f"REVIEW658_SINGLE_PASS_TASK_QUEUE__{NEW_QUEUE_LABEL}__{OUTPUT_DATE}.json"
    mpath = CATALOG / f"REVIEW658_SINGLE_PASS_TASK_QUEUE__{NEW_QUEUE_LABEL}__{OUTPUT_DATE}.md"
    recorded = json.loads(jpath.read_text(encoding="utf-8"))["generated_at"] if args.verify and jpath.exists() else None
    result, md = build(recorded)
    payloads = ((jpath, json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"),
                (mpath, md))
    if args.write:
        for path, content in payloads:
            if path.exists() and path.read_text(encoding="utf-8") != content:
                raise ValueError("refuse overwrite: " + str(path))
        for path, content in payloads:
            if not path.exists():
                path.write_text(content, encoding="utf-8")
    if args.verify:
        for path, content in payloads:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise ValueError("queue drift: " + str(path))
    print(json.dumps({"summary": result["summary"],
                      "json": str(jpath), "markdown": str(mpath)},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
