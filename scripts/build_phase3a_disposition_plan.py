#!/usr/bin/env python3
"""Freeze exact disposition actions for the 17 Phase-2 carryover documents."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


REQUIREMENTS = {
    "KB-52-AIGC-COURSE-AND-CULTURAL-VIDEO-LESSON-DESIGN-SOP-AIGC-COURSE-AND-CULTURAL-VIDEO-LESSON-DESIGN-4C7C8CF4551A": "获授权的脱敏课程样例或课程设计表，以及文化素材授权与事实核验清单",
    "KB-52-AIGC-TRAINING-COURSE-TEMPLATE-GENERALIZATION-SOP-AIGC-TRAINING-TEMPLATE-GENERALIZATION-6EF3461F4F19": "获授权的通用化前后脱敏样例，以及字段级替换、保留和验收规则",
    "KB-31-PAISHU-2026-AI-CONTENT-TOPIC-LIBRARY-04-PUBLISHABLE-TOPIC-BACKLOG-1737A328C813": "直接登记的 WAIC 原始PDF、演讲条目或当前官方证据，并建立与选题矩阵的父子关系",
    "KB-21-HEMINGWAY-WRITING-CRAFT-METHOD-MAP-4F950473B42F": "权威书目与逐条原始出处；否则改为PAISHU克制型叙事方法并移除海明威归因",
    "KB-31-PAISHU-2026-AI-CONTENT-TOPIC-LIBRARY-02-SERIES-PLANS-E65F51CF5E18": "先补齐选题矩阵的直接证据，再作为栏目级派生视图复核",
    "KB-31-PAISHU-2026-AI-CONTENT-TOPIC-LIBRARY-01-TOPIC-MATRIX-422AFF4544CE": "WAIC原始PDF、对应演讲或章节定位、最新官方来源及confidence证据规则",
    "KB-61-STRUCTURED-LONG-IMAGE-MARKETING-PROMPT-FRAMEWORK-LONG-IMAGE-PROMPT-SOP-3528B130F545": "替换旧GPT-Image-2路径为当前gpt-image执行链，确认版权与分发范围",
    "KB-61-VIDEO-GENERATION-PROMPT-DIRECTOR-FRAMEWORK-VIDEO-GENERATION-PROMPT-SOP-E0940199E79F": "更新静态图交接路径，重新核对模型能力、参考素材限制及权利范围",
    "KB-65-GUOMAN-3D-STORYBOARD-PROMPT-SOP-STORYBOARD-PROMPT-SOP-8ED5E0EF8C87": "更新静态图交接路径，并明确禁止未授权特定作者、作品或角色模仿",
    "KB-65-SOP-WECHAT-VIRAL-ARTICLE-DOC-A8F7D4690B45": "修复失效current-sources链接，核对旧工具流程、外部链接及截图分发权利",
    "KB-53-ECOMMERCE-OPERATIONS-FAQ": "建立Q1-Q44章节级来源映射，并绑定现行合规、平台与经营知识",
    "KB-11-PERSONAL-IP-AND-KNOWLEDGE-AGENT-NARRATIVE-REVIEW-PERSONAL-IP-KNOWLEDGE-AGENT-NARRATIVE-D0746D736FBB": "收窄为个人品牌发布前检查表；由PAISHU确认公开边界并与现有个人IP知识去重",
    "KB-31-PAISHU-2026-AI-CONTENT-TOPIC-LIBRARY-03-PAISHU-POSITIONING-ANGLES-3A2DBAE8258A": "服从现行身份档案，弱化变现与趋势保证，并标明仅为传播角度",
}

DEPRECATION_RELATIONS = {
    "KB-53-AIGC-TRAINING-OPS-MESSAGE-TEMPLATE-SOP-AIGC-TRAINING-OPS-MESSAGE-TEMPLATE-AB27FDCC4965":
        "KB-53-ONLINE-COURSE-ENROLLMENT-ASSISTANT-OPS-SOP-ONLINE-COURSE-ENROLLMENT-ASSISTANT-OPS-SOP-9A3CFBC8D1FA",
    "KB-51-AI-MONETIZATION-MINIMUM-LOOP-02-SEVEN-DAY-TEST-SOP-015A1ABF0089":
        "KB-11-PAISHU-PERSONAL-IP-IP-COMMERCIAL-LOOP-9D1DEC2714F3",
    "KB-61-EXPLICIT-IMPLICIT-LOGIC-DOC-2AC80DF6C716": None,
    "KB-21-WRITING-SKILLS-DOC-8E029B22EDFF": None,
}


def digest(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def build(queue: dict) -> dict:
    carryover = queue["carryover"]
    if len(carryover) != 17:
        raise ValueError("carryover count drift")
    rows = []
    for row in carryover:
        item = dict(row)
        item["required_input_or_reentry_condition"] = REQUIREMENTS.get(row["knowledge_id"])
        if row["recommendation"] == "deprecate":
            if row["knowledge_id"] not in DEPRECATION_RELATIONS:
                raise ValueError("deprecation mapping missing")
            item["proposed_metadata_change"] = {
                "status": "deprecated",
                "freshness_status": "deprecated",
                "updated_at": "2026-09-23",
                "last_reviewed": "2026-09-23",
                "last_verified_at": "preserve_current_value",
                "superseded_by": DEPRECATION_RELATIONS[row["knowledge_id"]],
            }
        else:
            item["proposed_metadata_change"] = None
        rows.append(item)
    counts = {key: sum(row["recommendation"] == key for row in rows)
              for key in ("keep_review", "request_source", "deprecate")}
    payload = {
        "source_queue_digest": queue["queue_digest"],
        "rows": rows,
        "counts": counts,
        "boundary": {
            "deprecate": "metadata and indexes only; never delete source or knowledge files",
            "request_source": "ledger waiting_input only; keep document status review",
            "keep_review": "ledger reentry condition only; keep document status review",
            "vector": "no change to current 52 enabled documents",
        },
    }
    return {
        "schema_version": "paishu/phase3a-carryover-disposition-plan-v1",
        "owner": "PAISHU",
        "source_queue_digest": queue["queue_digest"],
        "document_count": 17,
        "counts": counts,
        "documents": rows,
        "boundary": payload["boundary"],
        "plan_digest": digest(payload),
        "mutation_authority": False,
        "knowledge_mutated": False,
        "indexes_changed": False,
        "vector_changed": False,
        "database_changed": False,
    }


def render(plan: dict) -> str:
    lines = [
        "# 第三阶段A：17份遗留知识处置计划",
        "",
        f"- 计划摘要：`{plan['plan_digest']}`",
        f"- keep_review：{plan['counts']['keep_review']}",
        f"- request_source：{plan['counts']['request_source']}",
        f"- deprecate：{plan['counts']['deprecate']}",
        "- 当前权限：只读计划；未修改知识、索引、向量或数据库。",
        "",
        "## 处置清单",
        "",
        "| 建议 | 访问级别 | 标题 | 下一条件 |",
        "|---|---|---|---|",
    ]
    for row in plan["documents"]:
        condition = row.get("required_input_or_reentry_condition") or "按Owner结论弃用并保留证据"
        lines.append(f"| {row['recommendation']} | {row['access_tier']} | {row['title'].replace('|','｜')} | {condition.replace('|','｜')} |")
    lines.extend([
        "", "## 变更边界", "",
        "批准后只有4份deprecate文档会修改正式Markdown元数据与对应治理索引；文档和源文件不删除。其余13份只进入治理等待账本，继续保持review。现有52份enabled向量文档不变。", "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    args = parser.parse_args()
    if args.output_json.exists() or args.output_md.exists(): raise SystemExit("outputs must be new")
    plan = build(json.loads(args.queue.read_text(encoding="utf-8")))
    args.output_json.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(render(plan), encoding="utf-8")
    print(json.dumps({"ok": True, "documents": 17, "plan_digest": plan["plan_digest"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__": raise SystemExit(main())
