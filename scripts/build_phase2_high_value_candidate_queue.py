#!/usr/bin/env python3
"""Build a deterministic, read-only Phase-2 knowledge review candidate queue."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


PORTFOLIO = (
    ("personal_ip_strategy", "10-", 1),
    ("content_assets", "20-", 5),
    ("content_production", "30-", 4),
    ("business_methods_and_ops", "50-", 10),
    ("ai_workflows", "60-", 10),
)

AREA_WEIGHT = {"10": 100, "20": 95, "30": 94, "50": 98, "60": 96}
PRIORITY_WEIGHT = {
    "P1_official_authority": 10,
    "P2_first_party": 8,
    "P3_research_publisher": 4,
    "P4_mixed_or_unclassified": 1,
    "P4_secondary_only": 0,
    "NO_ONLINE_LEADS": 3,
}
POSITIVE_TERMS = {
    "SOP": 7,
    "Playbook": 7,
    "工作流": 6,
    "方法论": 6,
    "规范": 5,
    "框架": 4,
    "选题": 4,
    "定位": 4,
    "知识地图": 3,
    "课程架构": 3,
}
NEGATIVE_TERMS = {
    "质量报告": 12,
    "RAG 卡": 8,
    "RAG Cards": 8,
    "检索卡片": 8,
    "问答卡片": 8,
    "术语表": 8,
    "缺口": 8,
    "登记表": 5,
    "索引": 5,
}
RISK_BLOCKERS = {
    "privacy_redaction_review_open": 8,
    "quantitative_claim_review_open": 5,
    "rights_scope_unconfirmed": 4,
    "same_title_comparison_open": 3,
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def score(document: dict, closure: dict, readiness: dict) -> tuple[int, list[str]]:
    area = document["document_path"][:2]
    total = AREA_WEIGHT[area]
    reasons = [f"area_weight={AREA_WEIGHT[area]}"]

    p_weight = PRIORITY_WEIGHT.get(closure["priority"], 0)
    total += p_weight
    reasons.append(f"evidence_priority={p_weight}")

    types = set(document.get("knowledge_types", []))
    if "action" in types:
        total += 8
        reasons.append("actionable=8")
    if "fact" in types:
        total += 3
        reasons.append("fact_supported=3")

    title = document["title"]
    term_score = sum(value for term, value in POSITIVE_TERMS.items() if term in title)
    penalty = sum(value for term, value in NEGATIVE_TERMS.items() if term in title)
    if term_score:
        total += term_score
        reasons.append(f"reuse_signal={term_score}")
    if penalty:
        total -= penalty
        reasons.append(f"derived_or_admin_penalty=-{penalty}")

    if document.get("source_ids"):
        total += 2
        reasons.append("source_registered=2")
    if document.get("source_date"):
        total += 2
        reasons.append("source_date_present=2")

    risk = sum(RISK_BLOCKERS.get(item, 0) for item in readiness["blockers"])
    if risk:
        total -= risk
        reasons.append(f"review_risk=-{risk}")
    return total, reasons


def topic_key(title: str) -> str:
    """Collapse obvious title variants so one theme cannot consume two seats."""
    normalized = re.sub(r"[\s`*_：:·（）()]+", "", title).lower()
    for token in ("完整", "增强版", "父级", "总图"):
        normalized = normalized.replace(token, "")
    return normalized


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build(
    catalog: dict,
    closure: dict,
    readiness: dict,
    generated_at: str,
    knowledge_root: Path | None = None,
    input_hashes: dict[str, str] | None = None,
) -> dict:
    documents = {row["document_path"]: row for row in catalog["documents"]}
    readiness_by_path = {row["document_path"]: row for row in readiness["documents"]}
    closure_rows = {
        row["document_path"]: row
        for row in closure["documents"]
        if row["decision"] == "keep_review"
    }
    current_versions = {
        row["knowledge_id"]: row
        for row in catalog.get("versions", [])
        if row.get("is_current")
    }
    sources_by_asset_and_id = {
        (row["asset_path"], row["source_id"]): row
        for row in catalog.get("sources", [])
    }

    ranked_by_portfolio: dict[str, list[dict]] = {}
    selected: list[dict] = []
    for portfolio, prefix, quota in PORTFOLIO:
        pool: list[dict] = []
        for path, closure_row in closure_rows.items():
            if not path.startswith(prefix):
                continue
            document = documents[path]
            ready = readiness_by_path[path]
            total, reasons = score(document, closure_row, ready)
            version = current_versions.get(document["knowledge_id"], {})
            source_records = []
            for source_id in document.get("source_ids", []):
                source = sources_by_asset_and_id.get((document["asset_path"], source_id))
                if source:
                    source_records.append(
                        {
                            "source_id": source_id,
                            "relative_path": source.get("relative_path"),
                            "sha256": source.get("sha256"),
                            "source_date": source.get("source_date"),
                            "status": source.get("status"),
                        }
                    )
                else:
                    source_records.append({"source_id": source_id, "registered_record_missing": True})
            document_sha = None
            if knowledge_root is not None:
                document_file = knowledge_root / path
                document_sha = file_sha256(document_file) if document_file.is_file() else None
            pool.append(
                {
                    "knowledge_id": document["knowledge_id"],
                    "title": document["title"],
                    "document_path": path,
                    "asset_path": document["asset_path"],
                    "owner": document["owner"],
                    "access_tier": document["access_tier"],
                    "knowledge_types": document.get("knowledge_types", []),
                    "source_ids": document.get("source_ids", []),
                    "source_records": source_records,
                    "source_ref": document.get("source_ref"),
                    "source_date": document.get("source_date"),
                    "document_sha256": document_sha,
                    "status": document.get("status"),
                    "freshness_status": document.get("freshness_status"),
                    "last_verified_at": document.get("last_verified_at"),
                    "review_due_at": document.get("review_due_at"),
                    "effective_until": document.get("effective_until"),
                    "version": version.get("version"),
                    "supersedes": version.get("supersedes"),
                    "superseded_by": version.get("superseded_by"),
                    "evidence_priority": closure_row["priority"],
                    "blockers": ready["blockers"],
                    "score": total,
                    "score_reasons": reasons,
                    "portfolio": portfolio,
                    "activation_authority": False,
                    "vector_publishable": False,
                    "next_action": "manual_source_and_applicability_review",
                }
            )
        pool.sort(key=lambda row: (-row["score"], row["knowledge_id"], row["document_path"]))
        ranked_by_portfolio[portfolio] = pool
        portfolio_selected = []
        used_topics = set()
        for row in pool:
            normalized_topic = topic_key(row["title"])
            if normalized_topic in used_topics:
                continue
            used_topics.add(normalized_topic)
            portfolio_selected.append(row)
            if len(portfolio_selected) == quota:
                break
        selected.extend(portfolio_selected)

    selected.sort(key=lambda row: (-row["score"], row["portfolio"], row["knowledge_id"]))
    for rank, row in enumerate(selected, 1):
        row["rank"] = rank

    digest_input = json.dumps(selected, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(digest_input.encode("utf-8")).hexdigest()
    ranking_contract = {
        "algorithm": "phase2-high-value-review-score-v2",
        "portfolio": [{"name": name, "path_prefix": prefix, "quota": quota} for name, prefix, quota in PORTFOLIO],
        "tie_break": ["score_desc", "knowledge_id_asc", "document_path_asc"],
        "topic_deduplication": "normalized title removes punctuation and tokens 完整/增强版/父级/总图; first score wins",
        "hard_boundary": "only keep_review documents in areas 10, 20, 30, 50, and 60",
        "post_freeze_drift": "any input hash, algorithm, weight, quota, or exact candidate-set change requires a new batch digest",
    }
    inputs = input_hashes or {}
    batch_digest_payload = {
        "schema_version": "paishu/phase2-high-value-review-queue-v1",
        "input_hashes": inputs,
        "ranking_contract": ranking_contract,
        "candidates": selected,
    }
    batch_digest = hashlib.sha256(
        json.dumps(batch_digest_payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    access_lanes = Counter(row["access_tier"] for row in selected)
    return {
        "schema_version": "paishu/phase2-high-value-review-queue-v1",
        "generated_at": generated_at,
        "owner": "PAISHU",
        "source_catalog_digest": catalog["catalog_digest"],
        "input_hashes": inputs,
        "batch_id": "KREV-PHASE2-20260922-001",
        "ranking_contract": ranking_contract,
        "source_document_count": len(closure_rows),
        "candidate_count": len(selected),
        "portfolio_quotas": {name: quota for name, _prefix, quota in PORTFOLIO},
        "candidate_digest": digest,
        "batch_digest": batch_digest,
        "access_lanes": dict(sorted(access_lanes.items())),
        "access_lane_boundary": {
            "internal": "may enter a later exact activation plan after reviewer acceptance",
            "confidential": "must remain access-isolated and must not enter an internal vector collection",
        },
        "mutation_authority": False,
        "knowledge_mutated": False,
        "vector_changed": False,
        "activation_authority": False,
        "boundary": "review queue only; no status, source, index, service, database, or vector mutation",
        "candidates": selected,
        "reserve_counts": {name: max(0, len(rows) - dict((n, q) for n, _p, q in PORTFOLIO)[name]) for name, rows in ranked_by_portfolio.items()},
    }


def render_summary(queue: dict) -> str:
    lines = [
        "# 第二阶段高价值知识复核队列",
        "",
        f"- 负责人：{queue['owner']}",
        f"- 生成时间：{queue['generated_at']}",
        f"- 待复核母集：{queue['source_document_count']} 份",
        f"- 首批候选：{queue['candidate_count']} 份",
        f"- 候选摘要：`{queue['candidate_digest']}`",
        f"- 批次摘要：`{queue['batch_digest']}`（绑定输入、算法、配额与候选集合）",
        "- 权限边界：只生成复核队列；未激活知识、未修改索引、未写入向量库。",
        "",
        "## 组合配额",
        "",
    ]
    labels = {
        "personal_ip_strategy": "个人 IP 与战略",
        "content_assets": "内容资产",
        "content_production": "内容生产",
        "business_methods_and_ops": "商业方法与运营 SOP",
        "ai_workflows": "AI 工作流",
    }
    for key, value in queue["portfolio_quotas"].items():
        lines.append(f"- {labels[key]}：{value} 份")
    lines.extend(
        [
            "",
            "个人 IP 池当前只有 1 份、内容生产池当前只有 4 份，配额等于可用池上限，并非漏选。",
            "",
            "## 访问通道",
            "",
            f"- `internal`：{queue['access_lanes'].get('internal', 0)} 份；人工复核通过后才可进入独立激活计划。",
            f"- `confidential`：{queue['access_lanes'].get('confidential', 0)} 份；必须保持访问隔离，禁止进入 access=`internal` 的向量集合。",
        ]
    )
    lines.extend(
        [
            "",
            "## 排序规则",
            "",
            "排序综合 Johnny.Decimal 业务区域、来源证据优先级、行动性、可复用信号、来源登记完整度与人工复核风险；不以文件名日期最大作为权威判断。质量报告、RAG 卡、术语表、缺口登记等派生或管理型文档降权，但不删除。",
            "",
            "## 首批 30 份",
            "",
            "| 排名 | 分组 | 分数 | 访问级别 | 知识标题 | 主要待复核项 |",
            "|---:|---|---:|---|---|---|",
        ]
    )
    for row in queue["candidates"]:
        blockers = "、".join(row["blockers"])
        lines.append(f"| {row['rank']} | {labels[row['portfolio']]} | {row['score']} | {row['access_tier']} | {row['title'].replace('|', '｜')} | {blockers} |")
    lines.extend(
        [
            "",
            "## 下一道门",
            "",
            "每份候选仍必须完成来源、适用性、权利范围、隐私与量化声明核验，并形成 reviewer receipt。只有明确通过的精确文档集合，才可另行冻结激活与向量发布计划。",
            "",
            "<!-- PAISHU_META updated_at=" + queue["generated_at"] + " last_verified_at=null authority_scope=knowledge-governance source_hash=" + queue["candidate_digest"] + " freshness_status=review supersedes=none superseded_by=none -->",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--readiness", type=Path, required=True)
    parser.add_argument("--closure-ledger", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--generated-at")
    args = parser.parse_args()

    generated_at = args.generated_at or datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    knowledge_root = args.catalog.parents[2]
    input_hashes = {
        "catalog": file_sha256(args.catalog),
        "readiness": file_sha256(args.readiness),
        "closure_ledger": file_sha256(args.closure_ledger),
    }
    queue = build(
        load_json(args.catalog),
        load_json(args.closure_ledger),
        load_json(args.readiness),
        generated_at,
        knowledge_root=knowledge_root,
        input_hashes=input_hashes,
    )
    if queue["candidate_count"] != 30:
        raise SystemExit(f"expected 30 candidates, got {queue['candidate_count']}")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "queue.json").write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.output_dir / "SUMMARY.md").write_text(render_summary(queue), encoding="utf-8")
    print(json.dumps({"ok": True, "candidate_count": 30, "candidate_digest": queue["candidate_digest"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
