#!/usr/bin/env python3
"""Close the pending online-verification population without inventing activation evidence."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as atomic


SCHEMA = "paishu/online-verification-closure-ledger-v1"


def build(workset: dict, queue: dict, p1: dict, p2: dict, checked_at: str) -> dict:
    work_rows = workset["documents"]
    queue_rows = queue["documents"]
    if len(work_rows) != workset["pending_documents"]:
        raise ValueError("pending population drift")
    queue_by_id = {row["knowledge_id"]: row for row in queue_rows}
    if len(queue_by_id) != len(queue_rows):
        raise ValueError("duplicate queue knowledge_id")
    lead_ids = {row["knowledge_id"] for row in work_rows if row["online_leads_present"]}
    if lead_ids != set(queue_by_id):
        raise ValueError("workset and priority queue lead population differ")
    if p1["input_priority"] != "P1_official_authority" or p1["disposition_complete"] != p1["document_count"]:
        raise ValueError("P1 disposition is not closed")
    if p2["input_priority"] != "P2_first_party" or p2["disposition_complete"] != p2["document_count"]:
        raise ValueError("P2 disposition is not closed")
    priority_counts = Counter(row["priority"] for row in queue_rows)
    if priority_counts["P1_official_authority"] != p1["document_count"]:
        raise ValueError("P1 count drift")
    if priority_counts["P2_first_party"] != p2["document_count"]:
        raise ValueError("P2 count drift")

    rows = []
    for row in work_rows:
        queued = queue_by_id.get(row["knowledge_id"])
        if not queued:
            basis = "no_online_leads"
            priority = "NO_ONLINE_LEADS"
            reason = "No usable online lead was present; missing evidence cannot support activation."
        else:
            priority = queued["priority"]
            if priority == "P1_official_authority":
                basis = "closed_manual_p1_disposition"
                reason = "Official-domain leads were manually reviewed; no document met the activation gate."
            elif priority == "P2_first_party":
                basis = "closed_manual_p2_disposition"
                reason = "First-party leads were manually reviewed; document-wide support remains incomplete."
            elif priority == "P3_research_publisher":
                basis = "research_publisher_leads_only"
                reason = "Research-publisher URLs are discovery leads, not proof of the original file or every claim."
            else:
                basis = "mixed_or_secondary_leads_only"
                reason = "Mixed, unclassified or secondary URLs cannot authorize activation."
        rows.append({
            "knowledge_id": row["knowledge_id"],
            "title": row["title"],
            "asset_path": row["asset_path"],
            "document_path": row["document_path"],
            "access_tier": row["access_tier"],
            "priority": priority,
            "evidence_basis": basis,
            "decision": "keep_review",
            "reason": reason,
            "activation_authority": False,
            "vector_publishable": False,
        })
    rows.sort(key=lambda row: row["knowledge_id"].encode("utf-8"))
    basis_counts = Counter(row["evidence_basis"] for row in rows)
    return {
        "schema_version": SCHEMA,
        "checked_at": checked_at,
        "owner": "PAISHU",
        "pending_documents": len(rows),
        "online_lead_documents": len(queue_rows),
        "no_online_lead_documents": len(rows) - len(queue_rows),
        "disposition_complete": len(rows),
        "decision_counts": {"keep_review": len(rows), "activate": 0},
        "priority_counts": dict(sorted(priority_counts.items())),
        "evidence_basis_counts": dict(sorted(basis_counts.items())),
        "documents": rows,
        "knowledge_mutated": False,
        "vector_changed": False,
        "activation_authority": False,
        "boundary": "Missing or lead-only evidence closes to keep_review, never to automatic activation.",
    }


def markdown(result: dict) -> str:
    lines = [
        "# 在线核验剩余知识闭环总账",
        "",
        f"- 核验日期：`{result['checked_at']}`",
        "- 知识库负责人：`PAISHU`",
        f"- 待复核总数：`{result['pending_documents']}`",
        f"- 有联网线索：`{result['online_lead_documents']}`",
        f"- 无联网线索：`{result['no_online_lead_documents']}`",
        f"- 已形成处置：`{result['disposition_complete']}`",
        f"- 保持待复核：`{result['decision_counts']['keep_review']}`",
        "- 自动激活：`0`",
        "- 向量写入：`0`",
        "",
        "## 处置依据统计",
        "",
    ]
    for key, value in result["evidence_basis_counts"].items():
        lines.append(f"- `{key}`：`{value}`")
    lines.extend([
        "",
        "## 判定",
        "",
        "P1 与 P2 使用已完成的人审处置；P3、P4 的网址仍只是发现线索；没有联网线索的文档没有新增证据。证据不足只能关闭为 `keep_review`，不能反向推导为失效，也不能自动激活。",
        "",
        "详细文档级记录见同目录 `closure-ledger.json`。",
        "",
        "<!-- PAISHU_META updated_at=2026-09-22 last_verified_at=2026-09-22 authority_scope=project source_hash=derived freshness_status=current supersedes=none superseded_by=none -->",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workset", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--p1", type=Path, required=True)
    parser.add_argument("--p2", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-md", type=Path, required=True)
    parser.add_argument("--checked-at", required=True)
    args = parser.parse_args()
    result = build(
        json.loads(args.workset.read_text(encoding="utf-8")),
        json.loads(args.queue.read_text(encoding="utf-8")),
        json.loads(args.p1.read_text(encoding="utf-8")),
        json.loads(args.p2.read_text(encoding="utf-8")),
        args.checked_at,
    )
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    atomic.atomic_write(args.output_json, (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode())
    atomic.atomic_write(args.output_md, markdown(result).encode())
    print(json.dumps({
        "ok": True,
        "pending_documents": result["pending_documents"],
        "disposition_complete": result["disposition_complete"],
        "decision_counts": result["decision_counts"],
        "evidence_basis_counts": result["evidence_basis_counts"],
        "vector_changed": result["vector_changed"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
