#!/usr/bin/env python3
"""Build the bounded Phase-5 queue after excluding Phase-3 and Phase-4 decisions."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("phase4_queue", HERE / "build_phase4_governance_queue.py")
PHASE4 = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(PHASE4)


def build(root: Path, catalog: dict, ledgers: list[dict], generated_at: str) -> dict:
    combined = {"documents": [row for ledger in ledgers for row in ledger["documents"]]}
    ids = [row["knowledge_id"] for row in combined["documents"]]
    if len(ids) != len(set(ids)):
        raise ValueError("prior disposition ledger overlap")
    result = PHASE4.build(root, catalog, combined, generated_at)
    result["schema_version"] = "paishu/phase5-governance-queue-v1"
    result["prior_adjudicated_exclusion_count"] = len(ids)
    result.pop("previously_reviewed_exclusion_count", None)
    result["prior_ledgers_digest"] = result.pop("phase3_ledger_digest")
    payload = {
        "source_catalog_digest": result["source_catalog_digest"],
        "prior_ledgers_digest": result["prior_ledgers_digest"],
        "review_population": result["review_population"],
        "next_wave": result["next_wave"],
        "portfolio_quotas": result["portfolio_quotas"],
    }
    result["queue_digest"] = PHASE4.digest(payload)
    return result


def render(result: dict) -> str:
    labels = {
        "business_methods_delivery": "商业方法与交付",
        "ai_capabilities": "AI 能力",
        "technology_governance": "技术与知识治理",
        "risk_rights_compliance": "风险、权利与合规",
        "internalizable_research": "可内化研究",
    }
    lines = [
        "# 第五阶段知识治理队列",
        "",
        f"- 当前 review 母集：{result['review_population']} 份",
        f"- 已判定排除：{result['prior_adjudicated_exclusion_count']} 个 Phase 3/4 ID",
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
        lines.append(f"| {row['rank']} | {labels[row['portfolio']]} | {row['score']} | {row['access_tier']} | {row['title'].replace('|', '｜')} |")
    lines.extend(["", "下一步由 COO/CTO/CDO/CCO 只读核对来源、适用性、权利、时效与重复关系。", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--catalog", required=True, type=Path)
    parser.add_argument("--ledger", action="append", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    parser.add_argument("--generated-at", required=True)
    args = parser.parse_args()
    if args.output_json.exists() or args.output_md.exists():
        raise SystemExit("outputs must be new")
    result = build(
        args.root.resolve(),
        json.loads(args.catalog.read_text(encoding="utf-8")),
        [json.loads(path.read_text(encoding="utf-8")) for path in args.ledger],
        args.generated_at,
    )
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(render(result), encoding="utf-8")
    print(json.dumps({"ok": True, "next_wave": result["next_wave_count"], "queue_digest": result["queue_digest"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
