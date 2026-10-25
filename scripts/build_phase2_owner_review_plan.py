#!/usr/bin/env python3
"""Compile accepted domain-owner recommendations into a frozen Phase-2 plan."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


DECISIONS = {
    1: ("accept_active", "COO"), 2: ("deprecate", "COO"),
    3: ("accept_active", "CTO"), 4: ("accept_active", "CTO"),
    5: ("accept_active", "CTO"), 6: ("accept_active", "CTO"),
    7: ("accept_active", "COO"), 8: ("request_source", "COO"),
    9: ("request_source", "COO"), 10: ("accept_active", "COO"),
    11: ("accept_active", "CTO"), 12: ("deprecate", "COO"),
    13: ("keep_review", "CTO"), 14: ("keep_review", "CTO"),
    15: ("keep_review", "CTO"), 16: ("accept_active", "COO"),
    17: ("keep_review", "CTO"), 18: ("accept_active", "COO"),
    19: ("keep_review", "COO"), 20: ("deprecate", "CTO"),
    21: ("accept_active", "CMO"), 22: ("keep_review", "CBO"),
    23: ("request_source", "CMO"), 24: ("request_source", "CMO"),
    25: ("request_source", "CMO"), 26: ("keep_review", "CMO"),
    27: ("request_source", "CMO"), 28: ("accept_active", "CMO"),
    29: ("accept_active", "CMO"), 30: ("deprecate", "CMO"),
}


def sha_json(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def build(queue: dict, generated_at: str) -> dict:
    candidates = queue["candidates"]
    ranks = {row["rank"] for row in candidates}
    if ranks != set(DECISIONS):
        raise ValueError("decision ranks do not exactly match frozen candidates")

    rows = []
    for candidate in candidates:
        decision, owner = DECISIONS[candidate["rank"]]
        rows.append(
            {
                "rank": candidate["rank"],
                "knowledge_id": candidate["knowledge_id"],
                "title": candidate["title"],
                "document_path": candidate["document_path"],
                "document_sha256": candidate["document_sha256"],
                "access_tier": candidate["access_tier"],
                "portfolio": candidate["portfolio"],
                "recommendation": decision,
                "review_owner": owner,
                "paishu_reviewer_receipt": "pending",
                "mutation_authority": False,
            }
        )
    rows.sort(key=lambda row: row["rank"])
    counts = Counter(row["recommendation"] for row in rows)
    activation = [row for row in rows if row["recommendation"] == "accept_active"]
    activation_by_access = {
        tier: [row["knowledge_id"] for row in activation if row["access_tier"] == tier]
        for tier in ("internal", "confidential")
    }
    plan_contract = {
        "allowed_local_changes": [
            "13 exact knowledge Markdown metadata records after PAISHU receipt",
            "four governance indexes for those exact accepted records",
            "one immutable activation receipt bound to pre-hashes",
        ],
        "forbidden": [
            "source file modification",
            "changes to the remaining 707 review documents",
            "vector, database, collection, service, provider, or model changes",
            "publishing confidential documents to an internal access collection",
        ],
        "stop_conditions": [
            "any document or input hash drift",
            "PAISHU reviewer rejects or narrows any recommendation",
            "access tier changes",
            "validator error or index parity failure",
        ],
    }
    plan_payload = {
        "queue_batch_digest": queue["batch_digest"],
        "recommendations": rows,
        "activation_by_access": activation_by_access,
        "plan_contract": plan_contract,
    }
    return {
        "schema_version": "paishu/phase2-owner-review-plan-v1",
        "generated_at": generated_at,
        "owner": "PAISHU",
        "queue_batch_id": queue["batch_id"],
        "queue_candidate_digest": queue["candidate_digest"],
        "queue_batch_digest": queue["batch_digest"],
        "recommendation_counts": dict(sorted(counts.items())),
        "activation_by_access": activation_by_access,
        "activation_candidate_count": len(activation),
        "recommendations": rows,
        "plan_contract": plan_contract,
        "plan_digest": sha_json(plan_payload),
        "paishu_reviewer_receipt": "pending",
        "mutation_authority": False,
        "knowledge_mutated": False,
        "indexes_changed": False,
        "vector_changed": False,
    }


def render(plan: dict) -> str:
    lines = [
        "# 第二阶段 Owner 复核与激活预案",
        "",
        f"- 批次：`{plan['queue_batch_id']}`",
        f"- 候选摘要：`{plan['queue_candidate_digest']}`",
        f"- 批次摘要：`{plan['queue_batch_digest']}`",
        f"- 激活计划摘要：`{plan['plan_digest']}`",
        "- 知识负责人：PAISHU",
        "- 当前权限：`mutation_authority=false`",
        "- 当前状态：仅 Owner 建议；PAISHU reviewer receipt 尚未签发。",
        "",
        "## 结果",
        "",
    ]
    for decision in ("accept_active", "keep_review", "request_source", "deprecate"):
        lines.append(f"- `{decision}`：{plan['recommendation_counts'].get(decision, 0)} 份")
    lines.extend(
        [
            "",
            f"拟激活共 {plan['activation_candidate_count']} 份：`internal` {len(plan['activation_by_access']['internal'])} 份，`confidential` {len(plan['activation_by_access']['confidential'])} 份。两种访问级别必须分开处理；confidential 禁止进入 internal 向量集合。",
            "",
            "## 逐项建议",
            "",
            "| 排名 | Owner | 建议 | 访问级别 | 标题 |",
            "|---:|---|---|---|---|",
        ]
    )
    for row in plan["recommendations"]:
        lines.append(f"| {row['rank']} | {row['review_owner']} | {row['recommendation']} | {row['access_tier']} | {row['title'].replace('|', '｜')} |")
    lines.extend(
        [
            "",
            "## 激活边界",
            "",
            "只有 PAISHU 对 13 个精确 knowledge_id 签发 reviewer receipt 且所有前置哈希未漂移，才允许修改正式知识元数据与四大治理索引。此预案不授权向量写入、数据库变更、集合变更或来源文件修改。",
            "",
            "<!-- PAISHU_META updated_at=" + plan["generated_at"] + " last_verified_at=null authority_scope=knowledge-governance source_hash=" + plan["plan_digest"] + " freshness_status=review supersedes=none superseded_by=none -->",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    generated_at = datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    plan = build(json.loads(args.queue.read_text(encoding="utf-8")), generated_at)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "owner-review-plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.output_dir / "OWNER_REVIEW_SUMMARY.md").write_text(render(plan), encoding="utf-8")
    print(json.dumps({"ok": True, "plan_digest": plan["plan_digest"], "activation_candidate_count": plan["activation_candidate_count"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
