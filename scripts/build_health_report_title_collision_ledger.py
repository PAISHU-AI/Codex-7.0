#!/usr/bin/env python3
"""Build an evidence-only same-title ledger for the health-report asset."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as atomic


SCHEMA = "paishu/health-report-title-collision-ledger-v1"
ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"


def build(catalog: dict, diagnostics: dict, checked_at: str) -> dict:
    documents = {row["knowledge_id"]: row for row in catalog["documents"]}
    diagnostic_rows = {row["knowledge_id"]: row for row in diagnostics["documents"]}
    sources = {row["global_source_key"]: row for row in catalog["sources"]}
    groups = []
    for ids in diagnostics["normalized_title_duplicate_groups"]:
        health_ids = [knowledge_id for knowledge_id in ids
                      if documents[knowledge_id]["asset_path"] == ASSET]
        if len(health_ids) < 2:
            continue
        members = []
        for knowledge_id in sorted(health_ids):
            document = documents[knowledge_id]
            source_rows = []
            for source_id in document["source_ids"]:
                source = sources[ASSET + "#" + source_id]
                source_rows.append({
                    "source_id": source_id,
                    "relative_path": source["relative_path"],
                    "sha256": source["sha256"],
                    "source_date": source["source_date"],
                })
            members.append({
                "knowledge_id": knowledge_id,
                "title": document["title"],
                "document_path": document["document_path"],
                "body_sha256": diagnostic_rows[knowledge_id]["body_sha256"],
                "status": document["status"],
                "freshness_status": document["freshness_status"],
                "source_ref": document["source_ref"],
                "sources": source_rows,
            })
        body_hashes = sorted({member["body_sha256"] for member in members})
        groups.append({
            "group_id": f"HEALTH-TITLE-{len(groups) + 1:02d}",
            "member_count": len(members),
            "distinct_body_hashes": len(body_hashes),
            "body_sha256s": body_hashes,
            "members": members,
            "decision": "manual_similarity_and_version_review_required",
            "safe_action_now": "keep_review_and_do_not_auto_supersede",
            "future_action": (
                "compare source bytes, report editions, page counts, and substantive body differences; "
                "preserve every SOURCE file; only then select a canonical knowledge identity or confirm distinct editions"
            ),
        })
    groups.sort(key=lambda row: row["group_id"])
    if len(groups) != 8:
        raise ValueError(f"health title-collision group drift: {len(groups)}")
    if any(group["distinct_body_hashes"] < 2 for group in groups):
        raise ValueError("a title-collision group unexpectedly has identical bodies")
    return {
        "schema_version": SCHEMA,
        "checked_at": checked_at,
        "owner": "PAISHU",
        "asset_path": ASSET,
        "mutation_authority": False,
        "knowledge_mutated": False,
        "source_bytes_changed": False,
        "vector_changed": False,
        "group_count": len(groups),
        "document_memberships": sum(row["member_count"] for row in groups),
        "exact_body_duplicate_groups": 0,
        "groups": groups,
        "boundary": (
            "Normalized-title equality is a collision lead only. All eight groups have distinct body hashes; "
            "it does not prove duplicate editions or authorize supersession."
        ),
    }


def markdown(result: dict) -> str:
    lines = [
        "# 健康行业报告同名碰撞台账",
        "",
        f"- 核验日期：`{result['checked_at']}`",
        "- 知识库负责人：`PAISHU`",
        f"- 同名碰撞组：`{result['group_count']}`",
        f"- 涉及文档成员：`{result['document_memberships']}`",
        "- 正文完全重复组：`0`",
        "- SOURCE 修改：`false`",
        "- 向量修改：`false`",
        "",
        "这些是标题规范化后相同的候选，不是正文重复。八组内部正文 SHA-256 均不同，当前不得自动删除、合并或建立 supersession。",
        "",
    ]
    for group in result["groups"]:
        lines.extend([
            f"## {group['group_id']}",
            "",
            f"- 不同正文哈希数：`{group['distinct_body_hashes']}`",
            f"- 当前处置：`{group['safe_action_now']}`",
            "",
            "| knowledge_id | 标题 | 正文 SHA-256 | source_ref |",
            "| --- | --- | --- | --- |",
        ])
        for member in group["members"]:
            title = member["title"].replace("|", "\\|")
            lines.append(
                f"| {member['knowledge_id']} | {title} | {member['body_sha256']} | {member['source_ref']} |"
            )
        lines.append("")
    lines.extend([
        "<!-- PAISHU_META updated_at=2026-09-22 last_verified_at=2026-09-22 authority_scope=project source_hash=derived freshness_status=current supersedes=none superseded_by=none -->",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--diagnostics", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-md", type=Path, required=True)
    parser.add_argument("--checked-at", required=True)
    args = parser.parse_args()
    result = build(
        json.loads(args.catalog.read_text(encoding="utf-8")),
        json.loads(args.diagnostics.read_text(encoding="utf-8")),
        args.checked_at,
    )
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    atomic.atomic_write(args.output_json, (
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode())
    atomic.atomic_write(args.output_md, markdown(result).encode())
    print(json.dumps({
        "ok": True,
        "groups": result["group_count"],
        "memberships": result["document_memberships"],
        "exact_body_duplicate_groups": result["exact_body_duplicate_groups"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
