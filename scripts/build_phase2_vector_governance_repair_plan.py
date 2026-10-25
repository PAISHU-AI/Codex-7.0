#!/usr/bin/env python3
"""Freeze exact governance-text repairs found during Phase-2 retrieval QA."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


TARGETS = {
    "KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-01-WORKBENCH-METHOD-25C7F0690F68",
    "KB-52-AI-CONTENT-ENGINEERING-COURSE-EXECUTION-PLAYBOOK-D60FAEE4BC54",
    "KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6",
}
REPLACEMENTS = {
    "- Exception migration candidate; current selection is not changed.":
        "- Current governed knowledge; active in the local knowledge base and published to the approved internal vector collection on `2026-09-23`.",
    "- No provider, vector, runtime, or CURRENT_SELECTION action is authorized.":
        "- Published to `paishu-global-v4-siliconflow-qwen3-text06b` under the approved internal-access plan; further provider, vector, runtime, or selection changes require separate authorization.",
    "- Generated `2026-09-17`; `last_verified_at` remains null.":
        "- Generated `2026-09-17`; source and applicability reviewed by PAISHU on `2026-09-23`; `last_verified_at=2026-09-23`; `source_date` remains `null` because the original states no date.",
}


def sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def build(root: Path, catalog: dict, vector_plan_digest: str) -> dict:
    documents = {row["knowledge_id"]: row for row in catalog["documents"]}
    rows = []
    for knowledge_id in sorted(TARGETS):
        row = documents[knowledge_id]
        path = root / row["document_path"]
        before = path.read_text(encoding="utf-8")
        after = before
        for old, new in REPLACEMENTS.items():
            if before.count(old) != 1:
                raise ValueError("expected governance marker missing: " + knowledge_id)
            after = after.replace(old, new, 1)
        if "## Core knowledge" not in before or "## Evidence and source mapping" not in before:
            raise ValueError("core section boundary missing")
        core_before = before.split("## Core knowledge", 1)[1].split("## Evidence and source mapping", 1)[0]
        core_after = after.split("## Core knowledge", 1)[1].split("## Evidence and source mapping", 1)[0]
        if core_before != core_after:
            raise ValueError("core knowledge would change")
        rows.append({
            "knowledge_id": knowledge_id,
            "document_path": row["document_path"],
            "external_id": knowledge_id + ".md",
            "pre_sha256": sha(before.encode("utf-8")),
            "post_sha256": sha(after.encode("utf-8")),
            "access_tier": "internal",
            "owner": "PAISHU",
            "replacement_count": 3,
        })
    payload = {
        "source_vector_plan_digest": vector_plan_digest,
        "collection": "paishu-global-v4-siliconflow-qwen3-text06b",
        "targets": rows,
        "replacements": REPLACEMENTS,
        "expected_enabled_before": 52,
        "expected_enabled_after": 52,
    }
    return {
        "schema_version": "paishu/phase2-vector-governance-repair-plan-v1",
        **payload,
        "target_count": 3,
        "core_knowledge_changed": False,
        "source_files_changed": False,
        "expected_new_revisions": 3,
        "plan_digest": sha(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")),
        "mutation_authority": False,
        "vector_changed": False,
        "database_changed": False,
    }


def render(plan: dict) -> str:
    lines = [
        "# 第二阶段向量治理文字修正计划",
        "",
        f"- 修正计划摘要：`{plan['plan_digest']}`",
        f"- 来源向量计划：`{plan['source_vector_plan_digest']}`",
        f"- 精确目标：{plan['target_count']} 份 internal 文档",
        "- 原因：检索验收发现迁移期治理说明与当前 active/vector 状态矛盾。",
        "- 核心知识变化：`false`",
        "- enabled 前后态：`52 → 52`",
        "- 当前状态：只冻结计划，尚未修改文件或再次写入向量。",
        "",
        "## 目标",
        "",
        "| knowledge_id | pre SHA-256 | post SHA-256 |",
        "|---|---|---|",
    ]
    for row in plan["targets"]:
        lines.append(f"| {row['knowledge_id']} | `{row['pre_sha256']}` | `{row['post_sha256']}` |")
    lines.extend([
        "",
        "只允许替换三条迁移期治理说明，并对同一 external_id 生成新 revision。禁止新增文档、改变 access tier、禁用或删除文档、修改集合、模型、维度或 Schema。",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--catalog", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    parser.add_argument("--source-vector-plan-digest", required=True)
    args = parser.parse_args()
    if args.output_json.exists() or args.output_md.exists():
        raise SystemExit("outputs must be new")
    plan = build(args.root.resolve(), json.loads(args.catalog.read_text(encoding="utf-8")), args.source_vector_plan_digest)
    args.output_json.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(render(plan), encoding="utf-8")
    print(json.dumps({"ok": True, "target_count": 3, "plan_digest": plan["plan_digest"], "mutation_authority": False}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
