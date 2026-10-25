#!/usr/bin/env python3
"""Build Phase-3 carryover disposition and next-wave review queues."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


PORTFOLIOS = (
    ("business_methods_delivery", "50-", 7),
    ("ai_capabilities", "60-", 5),
    ("internalizable_research", "70-", 8),
    ("risk_rights_compliance", "80-", 2),
    ("technology_governance", "90-", 3),
)
AREA_WEIGHT = {"50": 100, "60": 98, "90": 96, "80": 94, "70": 85}
POSITIVE = {"SOP": 7, "Playbook": 7, "方法论": 6, "工作流": 6, "架构": 5, "治理": 5,
            "规范": 5, "边界": 5, "框架": 4, "协议": 4, "知识地图": 3, "核验": 3}
NEGATIVE = {"质量报告": 12, "RAG 卡": 8, "RAG Cards": 8, "检索卡片": 8,
            "RAG 问答": 8, "问答卡": 7, "术语表": 7, "缺口": 7, "索引": 5, "登记表": 5}
PRIORITY = {"KR1": 5, "KR2": 4, "KR3": 6, "KR4": 2}


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def normalized_title(title: str) -> str:
    value = "".join(ch.casefold() for ch in title if ch.isalnum())
    for token in ("完整", "增强版", "总图", "父级", "卡片"):
        value = value.replace(token, "")
    return value


def score(row: dict) -> tuple[int, list[str]]:
    area = row["document_path"][:2]
    total = AREA_WEIGHT[area]
    reasons = [f"area={total}"]
    p = PRIORITY.get(row.get("review_priority"), 0)
    total += p
    reasons.append(f"review_priority={p}")
    types = set(row.get("knowledge_types", []))
    if "action" in types:
        total += 8; reasons.append("actionable=8")
    if "fact" in types:
        total += 3; reasons.append("fact=3")
    positive = sum(value for term, value in POSITIVE.items() if term in row["title"])
    negative = sum(value for term, value in NEGATIVE.items() if term in row["title"])
    total += positive - negative
    if positive: reasons.append(f"reuse={positive}")
    if negative: reasons.append(f"derived_penalty=-{negative}")
    if row.get("source_ids"):
        total += 2; reasons.append("sources=2")
    if row.get("access_tier") == "confidential":
        total -= 3; reasons.append("confidential_review_cost=-3")
    path = row["document_path"]
    if area == "70":
        if "health-industry-reports" in path:
            total -= 60; reasons.append("bulk_health_report=-60")
        if any(token in path for token in ("building-second-brain", "waic-2026", "first-principles")):
            total += 12; reasons.append("internalization_value=12")
    return total, reasons


def hard_excluded(row: dict) -> bool:
    path = row["document_path"]
    title = row["title"].casefold()
    if row.get("access_tier") == "public":
        return True
    if path.startswith(("90-技术知识治理与派生系统/94-", "90-技术知识治理与派生系统/95-", "90-技术知识治理与派生系统/99-")):
        return True
    return any(token in title for token in ("receipt", "manifest", "运行收据", "发布收据", "投影清单"))


def build(root: Path, catalog: dict, phase2_plan: dict, generated_at: str) -> dict:
    documents = {row["knowledge_id"]: row for row in catalog["documents"]}
    phase2_rows = phase2_plan["recommendations"]
    phase2_ids = {row["knowledge_id"] for row in phase2_rows}
    carryover = []
    for row in phase2_rows:
        if row["recommendation"] == "accept_active":
            continue
        current = documents[row["knowledge_id"]]
        if current["status"] != "review":
            raise ValueError("carryover status drift")
        carryover.append({
            "knowledge_id": row["knowledge_id"], "title": row["title"],
            "document_path": row["document_path"], "document_sha256": sha_file(root / row["document_path"]),
            "access_tier": row["access_tier"], "recommendation": row["recommendation"],
            "review_owner": row["review_owner"], "next_action": {
                "keep_review": "bounded_remediation_and_re_review",
                "request_source": "await_or_register_missing_source",
                "deprecate": "exact_status_change_after_paishu_authorization",
            }[row["recommendation"]],
            "mutation_authority": False,
        })
    carryover.sort(key=lambda row: (row["recommendation"], row["knowledge_id"]))

    review_docs = [row for row in catalog["documents"] if row["status"] == "review"]
    pool = [row for row in review_docs if row["knowledge_id"] not in phase2_ids]
    scoring_pool = [row for row in pool if not hard_excluded(row)]
    selected = []
    pool_counts = {}
    for portfolio, prefix, quota in PORTFOLIOS:
        candidates = []
        for row in scoring_pool:
            if not row["document_path"].startswith(prefix):
                continue
            points, reasons = score(row)
            candidates.append({
                "knowledge_id": row["knowledge_id"], "title": row["title"],
                "document_path": row["document_path"], "document_sha256": sha_file(root / row["document_path"]),
                "asset_path": row["asset_path"], "access_tier": row["access_tier"],
                "owner": row["owner"], "knowledge_types": row["knowledge_types"],
                "source_ids": row["source_ids"], "source_date": row["source_date"],
                "review_priority": row["review_priority"], "portfolio": portfolio,
                "score": points, "score_reasons": reasons,
                "mutation_authority": False, "vector_publishable": False,
            })
        candidates.sort(key=lambda row: (-row["score"], row["knowledge_id"]))
        pool_counts[portfolio] = len(candidates)
        used = set()
        asset_counts = Counter()
        asset_cap = 1 if portfolio == "internalizable_research" else 2
        chosen = []
        for row in candidates:
            key = normalized_title(row["title"])
            if key in used or asset_counts[row["asset_path"]] >= asset_cap:
                continue
            used.add(key); asset_counts[row["asset_path"]] += 1; chosen.append(row)
            if len(chosen) == quota:
                break
        selected.extend(chosen)
    selected.sort(key=lambda row: (-row["score"], row["portfolio"], row["knowledge_id"]))
    access_caps = {"internal": 20, "confidential": 5}
    access_counts = Counter(row["access_tier"] for row in selected)
    for access_tier, cap in access_caps.items():
        excess = max(0, access_counts[access_tier] - cap)
        if excess:
            removable = [row for row in reversed(selected) if row["access_tier"] == access_tier][:excess]
            remove_ids = {row["knowledge_id"] for row in removable}
            selected = [row for row in selected if row["knowledge_id"] not in remove_ids]
    for rank, row in enumerate(selected, 1): row["rank"] = rank
    if len(selected) > 25 or len({row["knowledge_id"] for row in selected}) != len(selected):
        raise ValueError("next wave coverage drift")

    payload = {
        "source_catalog_digest": catalog["catalog_digest"],
        "phase2_plan_digest": phase2_plan["plan_digest"],
        "carryover": carryover,
        "next_wave": selected,
        "portfolio_quotas": {name: quota for name, _prefix, quota in PORTFOLIOS},
    }
    return {
        "schema_version": "paishu/phase3-governance-queue-v1",
        "generated_at": generated_at,
        "owner": "PAISHU",
        "review_population": len(review_docs),
        "carryover_count": len(carryover),
        "unreviewed_pool_count": len(pool),
        "scoring_pool_count": len(scoring_pool),
        "next_wave_count": len(selected),
        "carryover_counts": dict(sorted(Counter(row["recommendation"] for row in carryover).items())),
        "portfolio_quotas": payload["portfolio_quotas"],
        "portfolio_asset_cap": 2,
        "internalizable_research_asset_cap": 1,
        "access_caps": access_caps,
        "portfolio_pool_counts": pool_counts,
        "carryover": carryover,
        "next_wave": selected,
        "source_catalog_digest": catalog["catalog_digest"],
        "phase2_plan_digest": phase2_plan["plan_digest"],
        "queue_digest": digest(payload),
        "mutation_authority": False,
        "knowledge_mutated": False,
        "indexes_changed": False,
        "vector_changed": False,
        "database_changed": False,
    }


def render(result: dict) -> str:
    labels = {
        "business_methods_delivery": "商业方法与交付",
        "ai_capabilities": "AI 能力",
        "technology_governance": "技术与知识治理",
        "risk_rights_compliance": "风险、权利与合规",
        "internalizable_research": "可内化研究",
    }
    lines = [
        "# 第三阶段知识治理队列",
        "",
        f"- 当前 review 母集：{result['review_population']} 份",
        f"- 上一批遗留处置：{result['carryover_count']} 份",
        f"- 未进入 Owner 复核池：{result['unreviewed_pool_count']} 份",
        f"- 下一批高价值候选：{result['next_wave_count']} 份（上限25）",
        f"- 队列摘要：`{result['queue_digest']}`",
        "- 当前权限：只读规划；未修改知识、索引、向量或数据库。",
        "",
        "## 遗留17份",
        "",
        "| 建议 | 数量 |",
        "|---|---:|",
    ]
    for key in ("keep_review", "request_source", "deprecate"):
        lines.append(f"| {key} | {result['carryover_counts'].get(key, 0)} |")
    lines.extend(["", "## 下一批配额", ""])
    for key, value in result["portfolio_quotas"].items(): lines.append(f"- {labels[key]}：{value} 份")
    lines.append("- 组合约束：普通分组同一资产最多2席；70区同源资产最多1席；internal最多20、confidential最多5。")
    lines.extend(["", "## 下一批候选", "", "| 排名 | 分组 | 分数 | 访问级别 | 标题 |", "|---:|---|---:|---|---|"])
    for row in result["next_wave"]:
        lines.append(f"| {row['rank']} | {labels[row['portfolio']]} | {row['score']} | {row['access_tier']} | {row['title'].replace('|','｜')} |")
    lines.extend(["", "下一步先对17份遗留项形成精确处置计划，再由对应 Owner 对下一批30份逐项复核。任何状态修改或向量发布都需要独立摘要绑定。", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    for key in ("root", "catalog", "phase2-plan", "output-json", "output-md"):
        parser.add_argument("--" + key, required=True, type=Path)
    parser.add_argument("--generated-at", required=True)
    args = parser.parse_args()
    if args.output_json.exists() or args.output_md.exists(): raise SystemExit("outputs must be new")
    result = build(args.root.resolve(), json.loads(args.catalog.read_text(encoding="utf-8")),
                   json.loads(args.phase2_plan.read_text(encoding="utf-8")), args.generated_at)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(render(result), encoding="utf-8")
    print(json.dumps({"ok": True, "carryover": 17, "next_wave": result["next_wave_count"], "queue_digest": result["queue_digest"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__": raise SystemExit(main())
