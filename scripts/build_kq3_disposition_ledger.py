#!/usr/bin/env python3
"""Build a read-only KQ3 disposition ledger without mutating knowledge assets."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as atomic


SCHEMA = "paishu/kq3-disposition-ledger-v1"


def classify(flags: list[str]) -> str:
    pending = "pending_markers" in flags
    duplicate = "normalized_title_duplicate" in flags
    if pending and duplicate:
        return "D_pending_and_title_scope"
    if duplicate:
        return "C_title_scope"
    if pending:
        return "B_pending_marker"
    return "A_source_date_only"


def date_evidence(remediation: dict) -> str:
    count = remediation["candidate_count"]
    if count == 0:
        return "none"
    if remediation["remediation_status"] == "multiple_candidates_review":
        return "conflicting_candidates"
    return "candidate_only"


def build(diagnostics: dict, proposals: dict, remediation: dict,
          readiness: dict, checked_at: str) -> dict:
    prop_by_id = {row["knowledge_id"]: row for row in proposals["proposals"]}
    rem_by_id = {row["knowledge_id"]: row for row in remediation["documents"]}
    ready_by_id = {row["knowledge_id"]: row for row in readiness["documents"]}
    rows = []
    for diagnostic in diagnostics["documents"]:
        if diagnostic["diagnostic_class"] != "KQ3":
            continue
        knowledge_id = diagnostic["knowledge_id"]
        rem = rem_by_id[knowledge_id]
        actions = ["obtain_authoritative_source_date"]
        if "pending_markers" in diagnostic["flags"]:
            actions.append("resolve_or_preserve_pending_markers_with_evidence")
        if "normalized_title_duplicate" in diagnostic["flags"]:
            actions.append("confirm_distinct_semantic_title_scope")
        rows.append({
            "knowledge_id": knowledge_id,
            "title": diagnostic["title"],
            "document_path": diagnostic["document_path"],
            "asset_path": diagnostic["asset_path"],
            "access_tier": diagnostic["access_tier"],
            "review_batch_id": diagnostic["review_batch_id"],
            "disposition_group": classify(diagnostic["flags"]),
            "decision": "keep_review",
            "status": "review",
            "freshness_status": "pending_review",
            "source_date_evidence": date_evidence(rem),
            "source_date_candidates": rem["candidates"],
            "diagnostic_flags": diagnostic["flags"],
            "readiness_blockers": ready_by_id[knowledge_id]["blockers"],
            "proposed_actions": prop_by_id[knowledge_id]["proposed_actions"],
            "required_next_actions": actions,
            "supersession_action": "none_no_authoritative_withdrawal_or_exact_duplicate",
        })
    rows.sort(key=lambda row: row["knowledge_id"].encode("utf-8"))
    if len(rows) != 47:
        raise ValueError(f"KQ3 population drift: {len(rows)}")
    decisions = Counter(row["decision"] for row in rows)
    groups = Counter(row["disposition_group"] for row in rows)
    date_states = Counter(row["source_date_evidence"] for row in rows)
    tiers = Counter(row["access_tier"] for row in rows)
    return {
        "schema_version": SCHEMA,
        "checked_at": checked_at,
        "owner": "PAISHU",
        "mutation_authority": False,
        "knowledge_mutated": False,
        "source_bytes_changed": False,
        "provider_called": False,
        "vector_changed": False,
        "document_count": len(rows),
        "decision_counts": dict(sorted(decisions.items())),
        "disposition_group_counts": dict(sorted(groups.items())),
        "source_date_evidence_counts": dict(sorted(date_states.items())),
        "access_tier_counts": dict(sorted(tiers.items())),
        "safe_to_activate_now": 0,
        "keep_review": 47,
        "supersede_or_deprecate": 0,
        "documents": rows,
        "boundary": (
            "Disposition closure only. Missing source dates, unresolved placeholders, "
            "and title collisions remain explicit; no synthetic verification state."
        ),
    }


def render_markdown(result: dict) -> str:
    groups = result["disposition_group_counts"]
    dates = result["source_date_evidence_counts"]
    lines = [
        "# KQ3 低阻力波次处置闭环",
        "",
        f"- 核验日期：`{result['checked_at']}`",
        "- 知识库负责人：`PAISHU`",
        f"- 精确范围：`{result['document_count']}` 份 KQ3 正式 Markdown",
        "- 当前可安全激活：`0`",
        f"- 保持 `review/pending_review`：`{result['keep_review']}`",
        "- 执行 supersede/deprecate：`0`",
        "- SOURCE 字节变更：`0`",
        "- 向量变更：`0`",
        "",
        "## 处置分组",
        "",
        f"- A 仅来源日期链未闭合：`{groups.get('A_source_date_only', 0)}`",
        f"- B 来源日期 + pending marker：`{groups.get('B_pending_marker', 0)}`",
        f"- C 来源日期 + 同名范围：`{groups.get('C_title_scope', 0)}`",
        f"- D 来源日期 + pending marker + 同名范围：`{groups.get('D_pending_and_title_scope', 0)}`",
        "",
        "## 来源日期证据",
        "",
        f"- 无候选：`{dates.get('none', 0)}`",
        f"- 仅候选元数据，未获批准：`{dates.get('candidate_only', 0)}`",
        f"- 候选冲突：`{dates.get('conflicting_candidates', 0)}`",
        "",
        "## 决策边界",
        "",
        "47 份文档均保留原 `knowledge_id`、正式 Markdown 和来源映射。",
        "未取得原件明示日期或 PAISHU Source Owner 的明确日期决定前，不写入虚构 `source_date`，",
        "不刷新 `last_verified_at`，不进入默认向量检索。`effective_until: null` 继续表示未发现正式失效依据。",
        "",
        "## 逐项台账",
        "",
        "| knowledge_id | 标题 | 分组 | 日期证据 | 密级 | 下一动作 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in result["documents"]:
        title = row["title"].replace("|", "\\|")
        actions = ", ".join(row["required_next_actions"])
        lines.append(
            f"| {row['knowledge_id']} | {title} | {row['disposition_group']} | "
            f"{row['source_date_evidence']} | {row['access_tier']} | {actions} |"
        )
    lines.extend([
        "",
        "## 后续执行顺序",
        "",
        "1. 优先补齐 A 组的权威来源日期。",
        "2. B/D 组逐条判定待补项是模板空位、已知缺口还是未完成事实。",
        "3. C/D 组记录同名但语义资产不同的范围证明，不自动合并或删除。",
        "4. 只对证据闭合的最小子集激活，并重建全局索引、就绪性与向量投影。",
        "",
        "<!-- PAISHU_META updated_at=2026-09-21 last_verified_at=2026-09-21 "
        "authority_scope=project source_hash=derived freshness_status=current "
        "supersedes=none superseded_by=none -->",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("diagnostics", "proposals", "remediation", "readiness", "output_json", "output_md"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    parser.add_argument("--checked-at", required=True)
    args = parser.parse_args()
    result = build(
        json.loads(args.diagnostics.read_text(encoding="utf-8")),
        json.loads(args.proposals.read_text(encoding="utf-8")),
        json.loads(args.remediation.read_text(encoding="utf-8")),
        json.loads(args.readiness.read_text(encoding="utf-8")),
        args.checked_at,
    )
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    atomic.atomic_write(args.output_json, (
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode())
    atomic.atomic_write(args.output_md, render_markdown(result).encode())
    print(json.dumps({
        "ok": True,
        "documents": result["document_count"],
        "safe_to_activate_now": result["safe_to_activate_now"],
        "keep_review": result["keep_review"],
        "output_json": str(args.output_json),
        "output_md": str(args.output_md),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
