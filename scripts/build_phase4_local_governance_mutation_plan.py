#!/usr/bin/env python3
"""Freeze exact Phase-4 local knowledge governance post-hashes."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_phase3_local_governance_mutation_plan as phase3


REVIEWED_AT = "2026-09-23"
REVIEW_DUE_AT = "2027-03-23"
EFFECTIVE_FROM = {
    "KB-82-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-REVIEW-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-7707DD890117": "2026-09-23",
    "KB-82-LEGAL-TENDER-AND-CONTRACT-PROMPT-BOUNDARY-REVIEW-LEGAL-TENDER-CONTRACT-PROMPT-BOUNDARY-B4A8B87DD563": "2026-09-23",
}


def digest(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def apply_overrides(text: str, row: dict) -> str:
    lines = text.splitlines(keepends=True)
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    if row.get("approved_source_date"):
        phase3.set_field(lines, end, "source_date", f'"{row["approved_source_date"]}"')
    if row["knowledge_id"] in EFFECTIVE_FROM:
        phase3.set_field(lines, end, "effective_from", f'"{EFFECTIVE_FROM[row["knowledge_id"]]}"')
    return "".join(lines)


def transform(text: str, row: dict) -> str:
    value = phase3.transform(
        text,
        row["recommendation"],
        row.get("acceptance_scope"),
        row["knowledge_id"],
    )
    return apply_overrides(value, row)


def build(root: Path, owner_plan: dict) -> dict:
    mutated = []
    unchanged = []
    for row in sorted(owner_plan["documents"], key=lambda item: item["knowledge_id"]):
        path = root / row["document_path"]
        before = path.read_text(encoding="utf-8")
        actual = hashlib.sha256(before.encode("utf-8")).hexdigest()
        if actual != row["document_sha256"]:
            raise ValueError("document pre-hash drift: " + row["knowledge_id"])
        if row["recommendation"] in {"accept_active", "deprecate"}:
            after = transform(before, row)
            if phase3.fidelity.extract_core(before) != phase3.fidelity.extract_core(after):
                raise ValueError("core knowledge changed: " + row["knowledge_id"])
            mutated.append({
                "knowledge_id": row["knowledge_id"],
                "decision": row["recommendation"],
                "document_path": row["document_path"],
                "access_tier": row["access_tier"],
                "review_owner": row["review_owner"],
                "pre_sha256": actual,
                "post_sha256": hashlib.sha256(after.encode("utf-8")).hexdigest(),
                "acceptance_scope": row.get("acceptance_scope"),
                "approved_source_date": row.get("approved_source_date"),
                "effective_from": EFFECTIVE_FROM.get(row["knowledge_id"]),
                "vector_publishable": row.get("vector_publishable", False),
            })
        else:
            unchanged.append({
                "knowledge_id": row["knowledge_id"],
                "decision": row["recommendation"],
                "document_path": row["document_path"],
                "document_sha256": actual,
                "access_tier": row["access_tier"],
                "review_owner": row["review_owner"],
            })
    counts = Counter(row["decision"] for row in [*mutated, *unchanged])
    payload = {
        "owner_plan_digest": owner_plan["plan_digest"],
        "mutated": mutated,
        "unchanged": unchanged,
        "reviewed_at": REVIEWED_AT,
        "review_due_at": REVIEW_DUE_AT,
    }
    return {
        "schema_version": "paishu/phase4-local-governance-mutation-plan-v1",
        "owner": "PAISHU",
        "document_count": len(mutated) + len(unchanged),
        "decision_counts": dict(sorted(counts.items())),
        "mutated_count": len(mutated),
        "unchanged_count": len(unchanged),
        "activation_access_counts": dict(sorted(Counter(
            row["access_tier"] for row in mutated if row["decision"] == "accept_active"
        ).items())),
        "owner_plan_digest": owner_plan["plan_digest"],
        "reviewed_at": REVIEWED_AT,
        "review_due_at": REVIEW_DUE_AT,
        "mutated": mutated,
        "unchanged": unchanged,
        "expected_local_after": {"active": 77, "review": 675, "deprecated": 11},
        "vector_enabled_expected": 60,
        "plan_digest": digest(payload),
        "mutation_authority": False,
        "knowledge_mutated": False,
        "indexes_changed": False,
        "vector_changed": False,
        "database_changed": False,
    }


def render(plan: dict) -> str:
    lines = [
        "# 第四阶段本地知识治理执行计划",
        "",
        f"- 计划摘要：`{plan['plan_digest']}`",
        f"- 精确覆盖：{plan['document_count']} 份",
        f"- 正式变更：{plan['mutated_count']} 份（激活 12、弃用 2）",
        f"- 保持 review：{plan['unchanged_count']} 份",
        f"- 激活访问分流：{json.dumps(plan['activation_access_counts'], ensure_ascii=False)}",
        f"- 预期本地状态：{json.dumps(plan['expected_local_after'], ensure_ascii=False)}",
        "- 向量保持 60；本计划不写数据库、不调用 Provider。",
        "",
        "| 决策 | access | knowledge_id | pre | post |",
        "|---|---|---|---|---|",
    ]
    for row in plan["mutated"]:
        lines.append(
            f"| {row['decision']} | {row['access_tier']} | {row['knowledge_id']} | "
            f"`{row['pre_sha256']}` | `{row['post_sha256']}` |"
        )
    lines.extend([
        "",
        "批准后仅修改上述 14 份正式 Markdown 的治理元数据/迁移说明及对应四索引；核心知识、来源字节、其余 675 份 review 和当前 60 份向量均不变。2 份弃用文档与来源完整保留。3 份 confidential 激活项保持 local-only。",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--owner-plan", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    args = parser.parse_args()
    if args.output_json.exists() or args.output_md.exists():
        raise SystemExit("outputs must be new")
    result = build(
        args.root.resolve(),
        json.loads(args.owner_plan.read_text(encoding="utf-8")),
    )
    args.output_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(render(result), encoding="utf-8")
    print(json.dumps({"ok": True, "mutated": result["mutated_count"], "plan_digest": result["plan_digest"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
