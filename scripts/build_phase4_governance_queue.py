#!/usr/bin/env python3
"""Build a bounded Phase-4 review queue from the remaining review corpus."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "phase3_queue", HERE / "build_phase3_governance_queue.py"
)
PHASE3 = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(PHASE3)


def digest(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(root: Path, catalog: dict, phase3_ledger: dict, generated_at: str) -> dict:
    reviewed_ids = {row["knowledge_id"] for row in phase3_ledger["documents"]}
    review_docs = [row for row in catalog["documents"] if row["status"] == "review"]
    pool = [
        row for row in review_docs
        if row["knowledge_id"] not in reviewed_ids and not PHASE3.hard_excluded(row)
    ]
    selected: list[dict] = []
    pool_counts: dict[str, int] = {}
    for portfolio, prefix, quota in PHASE3.PORTFOLIOS:
        candidates = []
        for row in pool:
            if not row["document_path"].startswith(prefix):
                continue
            points, reasons = PHASE3.score(row)
            candidates.append({
                "knowledge_id": row["knowledge_id"],
                "title": row["title"],
                "document_path": row["document_path"],
                "document_sha256": sha_file(root / row["document_path"]),
                "asset_path": row["asset_path"],
                "access_tier": row["access_tier"],
                "owner": row["owner"],
                "knowledge_types": row["knowledge_types"],
                "source_ids": row["source_ids"],
                "source_date": row["source_date"],
                "review_priority": row["review_priority"],
                "portfolio": portfolio,
                "score": points,
                "score_reasons": reasons,
                "mutation_authority": False,
                "vector_publishable": False,
            })
        candidates.sort(key=lambda row: (-row["score"], row["knowledge_id"]))
        pool_counts[portfolio] = len(candidates)
        used_titles: set[str] = set()
        asset_counts: Counter[str] = Counter()
        asset_cap = 1 if portfolio == "internalizable_research" else 2
        chosen = []
        for row in candidates:
            key = PHASE3.normalized_title(row["title"])
            if key in used_titles or asset_counts[row["asset_path"]] >= asset_cap:
                continue
            used_titles.add(key)
            asset_counts[row["asset_path"]] += 1
            chosen.append(row)
            if len(chosen) == quota:
                break
        selected.extend(chosen)
    selected.sort(key=lambda row: (-row["score"], row["portfolio"], row["knowledge_id"]))
    access_caps = {"internal": 20, "confidential": 5}
    for access_tier, cap in access_caps.items():
        candidates = [row for row in selected if row["access_tier"] == access_tier]
        remove_ids = {row["knowledge_id"] for row in candidates[cap:]}
        selected = [row for row in selected if row["knowledge_id"] not in remove_ids]
    selected.sort(key=lambda row: (-row["score"], row["portfolio"], row["knowledge_id"]))
    for rank, row in enumerate(selected, 1):
        row["rank"] = rank
    if len(selected) > 25 or len({row["knowledge_id"] for row in selected}) != len(selected):
        raise ValueError("phase4 queue coverage drift")
    if any(row["knowledge_id"] in reviewed_ids for row in selected):
        raise ValueError("phase3 document repeated in phase4")
    payload = {
        "source_catalog_digest": catalog["catalog_digest"],
        "phase3_ledger_digest": digest(phase3_ledger),
        "review_population": len(review_docs),
        "next_wave": selected,
        "portfolio_quotas": {name: quota for name, _prefix, quota in PHASE3.PORTFOLIOS},
    }
    return {
        "schema_version": "paishu/phase4-governance-queue-v1",
        "generated_at": generated_at,
        "owner": "PAISHU",
        "review_population": len(review_docs),
        "previously_reviewed_exclusion_count": len(reviewed_ids),
        "eligible_pool_count": len(pool),
        "next_wave_count": len(selected),
        "portfolio_quotas": payload["portfolio_quotas"],
        "portfolio_pool_counts": pool_counts,
        "access_caps": access_caps,
        "access_counts": dict(sorted(Counter(row["access_tier"] for row in selected).items())),
        "next_wave": selected,
        "source_catalog_digest": catalog["catalog_digest"],
        "phase3_ledger_digest": payload["phase3_ledger_digest"],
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
        "# 第四阶段知识治理队列",
        "",
        f"- 当前 review 母集：{result['review_population']} 份",
        f"- 已复核排除：{result['previously_reviewed_exclusion_count']} 个 Phase 3 处置 ID",
        f"- 可评分池：{result['eligible_pool_count']} 份",
        f"- 下一批候选：{result['next_wave_count']} 份（上限 25）",
        f"- 访问分布：{json.dumps(result['access_counts'], ensure_ascii=False)}",
        f"- 队列摘要：`{result['queue_digest']}`",
        "- 当前权限：只读规划；未修改知识、索引、向量或数据库。",
        "",
        "| 排名 | 分组 | 分数 | 访问级别 | 标题 |",
        "|---:|---|---:|---|---|",
    ]
    for row in result["next_wave"]:
        lines.append(
            f"| {row['rank']} | {labels[row['portfolio']]} | {row['score']} | "
            f"{row['access_tier']} | {row['title'].replace('|', '｜')} |"
        )
    lines.extend([
        "",
        "下一步由对应 Owner 核对来源、适用性、权利、时效与重复关系。任何状态修改或向量发布均需独立计划摘要。",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    for key in ("root", "catalog", "phase3-ledger", "output-json", "output-md"):
        parser.add_argument("--" + key, required=True, type=Path)
    parser.add_argument("--generated-at", required=True)
    args = parser.parse_args()
    if args.output_json.exists() or args.output_md.exists():
        raise SystemExit("outputs must be new")
    result = build(
        args.root.resolve(),
        json.loads(args.catalog.read_text(encoding="utf-8")),
        json.loads(args.phase3_ledger.read_text(encoding="utf-8")),
        args.generated_at,
    )
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(render(result), encoding="utf-8")
    print(json.dumps({"ok": True, "next_wave": result["next_wave_count"], "queue_digest": result["queue_digest"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
