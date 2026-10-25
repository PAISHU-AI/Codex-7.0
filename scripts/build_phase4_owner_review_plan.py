#!/usr/bin/env python3
"""Compile Phase-4 COO/CTO/CDO/CCO read-only review decisions."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


DECISIONS = {
    "KB-52-AI-CONTENT-ENGINEERING-COURSE-KNOWLEDGE-MAP-278B745875F2": ("accept_active", "COO", "internal_course_navigation_and_delivery_planning", "2026-07-29"),
    "KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-KNOWLEDGE-E93DA061578A": ("accept_active", "COO", "internal_parent_navigation_and_retrieval_routing", "2026-07-29"),
    "KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-03-HEALTHCARE-BOUNDARY-C63B6A02B6C9": ("keep_review", "COO", None, None),
    "KB-51-AI-ENTERPRISE-DECISION-COGNITION-DOC-AA38AB8352F4": ("request_source", "COO", None, None),
    "KB-51-AI-MONETIZATION-MINIMUM-LOOP-00-METHODOLOGY-MAP-B8A61F79E146": ("accept_active", "COO", "internal_small_scale_business_validation_framework", "2026-08-02"),
    "KB-51-AI-MONETIZATION-MINIMUM-LOOP-01-CORE-CONCEPTS-FC4DDF6A0266": ("accept_active", "COO", "internal_operating_experiment_concept_cards", "2026-08-02"),
    "KB-51-BUSINESS-ESSENCE-THREE-LAYER-DOC-CDC2EB19FD41": ("keep_review", "COO", None, None),
    "KB-65-ECOMMERCE-SIX-BLADES-PIPELINE-CONTRACT-52A96378AFEA": ("accept_active", "CTO", "internal_commerce_content_pipeline_v1_technical_handoff", None),
    "KB-61-VIDEO-GENERATION-PROMPT-DIRECTOR-FRAMEWORK-RAG-CARDS-DF1013F5232F": ("accept_active", "CTO", "confidential_local_provider_neutral_video_prompt_patterns", "2026-02-10"),
    "KB-61-STRUCTURED-LONG-IMAGE-MARKETING-PROMPT-FRAMEWORK-RAG-CARDS-07F8071C2FD7": ("keep_review", "CTO", None, None),
    "KB-93-PAI-ZONG-NB-V5-8-INTAKE-CLEAN-ROOM-INTAKE-LESSONS-EB1F5EE26EC4": ("keep_review", "CTO", None, None),
    "KB-65-CONTENT-DISTRIBUTION-DOC-9F64CD1F077D": ("request_source", "CTO", None, None),
    "KB-65-CREATIVE-MARKETING-TEXT-ASSETS-DOC-C9CF0BEC811E": ("request_source", "CTO", None, None),
    "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-02-AI-READING-PROTOCOL-38EAC8DABD17": ("request_source", "CTO", None, None),
    "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-04-RAG-AND-VECTOR-BOUNDARY-4F13A5EEB6B6": ("deprecate", "CTO", None, None),
    "KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-05-SKILL-WORKFLOW-INTEGRATION-02A8DDCFB3BD": ("deprecate", "CDO", None, None),
    "KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-02-INDUSTRY-CARDS-3268091D5A83": ("request_source", "CDO", None, None),
    "KB-72-ZK-SKILLS-METHODS-20260809-09-SAFETY-BOUNDARIES-BF08A1C91491": ("accept_active", "CDO", "internal_external_skill_intake_safety_boundaries_only", None),
    "KB-71-DAHHEALTH-BUSINESS-FORMAT-AI-CAPABILITY-MAP-20260809-DOC-C8342E1A1AC9": ("accept_active", "CDO", "internal_health_business_and_ai_classification_framework_only", None),
    "KB-71-ECOMMERCE-PLATFORM-MATRIX-03-CROSS-PLATFORM-OPERATING-MODEL-15BCDB3FA28E": ("accept_active", "CDO", "internal_cross_platform_operating_simulation_framework", "2026-07-29"),
    "KB-74-AI-JOB-EFFICIENCY-SUITE-INTAKE-ABSORPTION-MATRIX-40032C4FC2FB": ("request_source", "CDO", None, None),
    "KB-74-FDE-INDUSTRY-OBSERVATION-PRACTICE-2026-DOC-AF120C13B611": ("accept_active", "CDO", "internal_fde_delivery_and_reusable_capability_research_framework", None),
    "KB-82-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-REVIEW-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-7707DD890117": ("accept_active", "CCO", "confidential_local_high_stakes_prompt_process_control_only", None),
    "KB-82-LEGAL-TENDER-AND-CONTRACT-PROMPT-BOUNDARY-REVIEW-LEGAL-TENDER-CONTRACT-PROMPT-BOUNDARY-B4A8B87DD563": ("accept_active", "CCO", "confidential_local_legal_tender_contract_prompt_process_control_only", None),
}


def digest(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build(queue: dict) -> dict:
    rows = queue["next_wave"]
    if {row["knowledge_id"] for row in rows} != set(DECISIONS):
        raise ValueError("phase4 owner decision coverage drift")
    documents = []
    for row in rows:
        decision, owner, scope, source_date = DECISIONS[row["knowledge_id"]]
        documents.append({
            "rank": row["rank"],
            "knowledge_id": row["knowledge_id"],
            "title": row["title"],
            "document_path": row["document_path"],
            "document_sha256": row["document_sha256"],
            "access_tier": row["access_tier"],
            "portfolio": row["portfolio"],
            "recommendation": decision,
            "review_owner": owner,
            "acceptance_scope": scope,
            "approved_source_date": source_date,
            "vector_publishable": decision == "accept_active" and row["access_tier"] == "internal",
            "mutation_authority": False,
        })
    documents.sort(key=lambda row: row["rank"])
    counts = dict(sorted(Counter(row["recommendation"] for row in documents).items()))
    accepted = [row for row in documents if row["recommendation"] == "accept_active"]
    access_counts = dict(sorted(Counter(row["access_tier"] for row in accepted).items()))
    payload = {
        "source_queue_digest": queue["queue_digest"],
        "documents": documents,
        "counts": counts,
        "accepted_access_counts": access_counts,
    }
    return {
        "schema_version": "paishu/phase4-owner-review-plan-v1",
        "owner": "PAISHU",
        "source_queue_digest": queue["queue_digest"],
        "document_count": len(documents),
        "recommendation_counts": counts,
        "accepted_access_counts": access_counts,
        "documents": documents,
        "plan_digest": digest(payload),
        "mutation_authority": False,
        "knowledge_mutated": False,
        "indexes_changed": False,
        "vector_changed": False,
        "database_changed": False,
    }


def render(plan: dict) -> str:
    lines = [
        "# 第四阶段 Owner 复核计划",
        "",
        f"- 计划摘要：`{plan['plan_digest']}`",
        f"- accept_active：{plan['recommendation_counts'].get('accept_active', 0)}",
        f"- keep_review：{plan['recommendation_counts'].get('keep_review', 0)}",
        f"- request_source：{plan['recommendation_counts'].get('request_source', 0)}",
        f"- deprecate：{plan['recommendation_counts'].get('deprecate', 0)}",
        f"- 激活访问分流：{json.dumps(plan['accepted_access_counts'], ensure_ascii=False)}",
        "- 当前权限：只读 Owner 计划；尚未修改知识、索引、向量或数据库。",
        "",
        "| 排名 | Owner | 建议 | 访问级别 | 标题 |",
        "|---:|---|---|---|---|",
    ]
    for row in plan["documents"]:
        lines.append(
            f"| {row['rank']} | {row['review_owner']} | {row['recommendation']} | "
            f"{row['access_tier']} | {row['title'].replace('|', '｜')} |"
        )
    lines.extend([
        "",
        "12 份建议激活中仅 9 份 internal 可进入后续 internal 向量候选；3 份 confidential 必须保持 local-only。2 份弃用只改治理状态，不删除知识正文或来源。",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    args = parser.parse_args()
    if args.output_json.exists() or args.output_md.exists():
        raise SystemExit("outputs must be new")
    plan = build(json.loads(args.queue.read_text(encoding="utf-8")))
    args.output_json.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(render(plan), encoding="utf-8")
    print(json.dumps({"ok": True, "documents": plan["document_count"], "plan_digest": plan["plan_digest"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
