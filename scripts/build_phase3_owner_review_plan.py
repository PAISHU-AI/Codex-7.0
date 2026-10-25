#!/usr/bin/env python3
"""Compile the 22-document Phase-3 Owner review decisions."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


DECISIONS = {
    "KB-52-AI-CONTENT-ENGINEERING-COURSE-TRAINING-DELIVERY-PLAYBOOK-BD95AFBDC3AA": ("keep_review", "COO"),
    "KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-ARCHITECTURE-470A359B9597": ("accept_active", "COO"),
    "KB-51-AI-PROJECT-PROPOSAL-REVIEW-SOP": ("accept_active", "COO"),
    "KB-52-PERSONAL-OPERATING-GROWTH-COURSE-KNOWLEDGE-MAP-97437483D02C": ("accept_active", "COO"),
    "KB-51-PAISHU-BUSINESS-METHODOLOGY-00-METHODOLOGY-MAP-FB6E8F948941": ("keep_review", "COO"),
    "KB-52-ECOMMERCE-SIMULATION-CASE-LIBRARY-CASE-LIBRARY-5335061A6696": ("accept_active", "COO"),
    "KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-01-DEFINITION-AND-BOUNDARIES-0B03103FC7F1": ("accept_active", "COO"),
    "KB-65-ECOMMERCE-SIX-BLADES-SOURCE-ATTRIBUTION-AB50F3ADFBE1": ("accept_active", "CTO"),
    "KB-65-ECOMMERCE-SIX-BLADES-COMPLIANCE-REFERENCE-ED6C8CD904EE": ("keep_review", "CTO"),
    "KB-65-AIGC-XIAOHONGSHU-PREDICTION-AIGC-E83D3A3ABE7A": ("request_source", "CTO"),
    "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-01-ARCHITECTURE-PRINCIPLES-CD748AE26A6E": ("deprecate", "CTO"),
    "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-03-METADATA-AND-GOVERNANCE-697DF84557E4": ("deprecate", "CTO"),
    "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73": ("request_source", "CTO"),
    "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A": ("request_source", "CTO"),
    "KB-93-SKILL-ARCHITECTURE-PATTERNS-REVIEW-SKILL-ARCHITECTURE-PATTERNS-46415AC3333F": ("deprecate", "CTO"),
    "KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-02-CODE-WORKFLOW-SOP-52758F7CE847": ("accept_active", "CDO"),
    "KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-05-UPDATE-INTAKE-PROTOCOL-99BCA2C01719": ("deprecate", "CDO"),
    "KB-72-ZK-SKILLS-METHODS-20260809-07-AGENT-WORKFLOW-META-CA1DD022C071": ("accept_active", "CDO"),
    "KB-72-FIRST-PRINCIPLES-COGNITION-DOC-B061017DB214": ("deprecate", "CDO"),
    "KB-71-DAHHEALTH-BUSINESS-FORMAT-AI-CAPABILITY-MAP-20260809-DOC-2B50021173FE": ("request_source", "CDO"),
    "KB-83-ZK-SKILLS-INTAKE-20260809-DEDUP-AND-RELATIONSHIPS-B8E674FEF264": ("keep_review", "CCO"),
    "KB-83-ZK-SKILLS-INTAKE-20260809-LICENSE-AND-RIGHTS-MATRIX-2EB533286B68": ("accept_active", "CCO"),
}

ACCEPTANCE_SCOPES = {
    "KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-ARCHITECTURE-470A359B9597": "course_architecture_navigation_only",
    "KB-51-AI-PROJECT-PROPOSAL-REVIEW-SOP": "confidential_internal_workflow_only",
    "KB-52-PERSONAL-OPERATING-GROWTH-COURSE-KNOWLEDGE-MAP-97437483D02C": "internal_navigation_and_diagnosis_map",
    "KB-52-ECOMMERCE-SIMULATION-CASE-LIBRARY-CASE-LIBRARY-5335061A6696": "teaching_simulation_only",
    "KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-01-DEFINITION-AND-BOUNDARIES-0B03103FC7F1": "controlled_concept_definition",
    "KB-65-ECOMMERCE-SIX-BLADES-SOURCE-ATTRIBUTION-AB50F3ADFBE1": "internal_source_authority_and_compilation_boundary",
    "KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-02-CODE-WORKFLOW-SOP-52758F7CE847": "public_method_internal_paishu_adaptation",
    "KB-72-ZK-SKILLS-METHODS-20260809-07-AGENT-WORKFLOW-META-CA1DD022C071": "internal_method_synthesis_no_source_redistribution",
    "KB-83-ZK-SKILLS-INTAKE-20260809-LICENSE-AND-RIGHTS-MATRIX-2EB533286B68": "deny_by_default_internal_rights_control_not_legal_advice",
}


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build(queue: dict) -> dict:
    rows = queue["next_wave"]
    if {row["knowledge_id"] for row in rows} != set(DECISIONS):
        raise ValueError("owner decision coverage drift")
    documents = []
    for row in rows:
        decision, owner = DECISIONS[row["knowledge_id"]]
        documents.append({
            "rank": row["rank"], "knowledge_id": row["knowledge_id"], "title": row["title"],
            "document_path": row["document_path"], "document_sha256": row["document_sha256"],
            "access_tier": row["access_tier"], "portfolio": row["portfolio"],
            "recommendation": decision, "review_owner": owner,
            "acceptance_scope": ACCEPTANCE_SCOPES.get(row["knowledge_id"]),
            "paishu_reviewer_receipt": "pending", "mutation_authority": False,
        })
    documents.sort(key=lambda row: row["rank"])
    counts = dict(sorted(Counter(row["recommendation"] for row in documents).items()))
    accepted = [row for row in documents if row["recommendation"] == "accept_active"]
    access_counts = dict(sorted(Counter(row["access_tier"] for row in accepted).items()))
    payload = {"source_queue_digest": queue["queue_digest"], "documents": documents,
               "counts": counts, "accepted_access_counts": access_counts}
    return {
        "schema_version": "paishu/phase3-owner-review-plan-v1",
        "owner": "PAISHU", "source_queue_digest": queue["queue_digest"],
        "document_count": len(documents), "recommendation_counts": counts,
        "accepted_access_counts": access_counts, "documents": documents,
        "plan_digest": digest(payload), "mutation_authority": False,
        "knowledge_mutated": False, "indexes_changed": False,
        "vector_changed": False, "database_changed": False,
    }


def render(plan: dict) -> str:
    lines = ["# 第三阶段 Owner 复核计划", "", f"- 计划摘要：`{plan['plan_digest']}`",
             f"- accept_active：{plan['recommendation_counts'].get('accept_active',0)}",
             f"- keep_review：{plan['recommendation_counts'].get('keep_review',0)}",
             f"- request_source：{plan['recommendation_counts'].get('request_source',0)}",
             f"- deprecate：{plan['recommendation_counts'].get('deprecate',0)}",
             f"- 激活访问分流：{json.dumps(plan['accepted_access_counts'],ensure_ascii=False)}",
             "- 当前权限：只读计划；PAISHU reviewer receipt 待签发。", "",
             "| 排名 | Owner | 建议 | 访问级别 | 标题 |", "|---:|---|---|---|---|"]
    for row in plan["documents"]:
        lines.append(f"| {row['rank']} | {row['review_owner']} | {row['recommendation']} | {row['access_tier']} | {row['title'].replace('|','｜')} |")
    lines.extend(["", "9份建议激活中只有8份internal可进入后续internal向量计划；1份confidential不得进入当前集合。5份弃用只改状态，不删除来源或文档。", ""])
    return "\n".join(lines)


def main() -> int:
    parser=argparse.ArgumentParser(); parser.add_argument("--queue",required=True,type=Path); parser.add_argument("--output-json",required=True,type=Path); parser.add_argument("--output-md",required=True,type=Path); a=parser.parse_args()
    if a.output_json.exists() or a.output_md.exists(): raise SystemExit("outputs must be new")
    plan=build(json.loads(a.queue.read_text(encoding="utf-8"))); a.output_json.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); a.output_md.write_text(render(plan),encoding="utf-8")
    print(json.dumps({"ok":True,"documents":plan["document_count"],"plan_digest":plan["plan_digest"]},ensure_ascii=False)); return 0


if __name__=="__main__": raise SystemExit(main())
