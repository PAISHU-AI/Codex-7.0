#!/usr/bin/env python3
"""Correct one HEALTH60 selection after an embedded confidentiality finding.

The prior receipt is preserved. This writes only a superseding governance
receipt; it does not touch formal knowledge, SOURCE, indexes, or vector state.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_review_revision_batch as batch
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator

GLOBAL = "10_GOVERNANCE/global-markdown-first-catalog/"
ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
OLD = GLOBAL + "review658-semantic-triage/HEALTH60_REVIEW_RECEIPT__20260929.json"
NEW_JSON = GLOBAL + "review658-semantic-triage/HEALTH60_REVIEW_RECEIPT__r02__20260929.json"
NEW_MD = GLOBAL + "review658-semantic-triage/HEALTH60_REVIEW_RECEIPT__r02__20260929.md"
QUEUE = GLOBAL + "REVIEW658_SINGLE_PASS_TASK_QUEUE__r11__20260929.json"
OLD_SHA = "sha256:0a780801822070a0ddb887cadee7f3d062a6f7f5968bdf9b368aedbffff5a996"
QUEUE_SHA = "sha256:a12f8297a070cd0aceb2e9452c48a11c67812444d7f2abd8c6e84c042585a7ad"
MANIFEST_SHA = "sha256:dc672dfbbc9fb43994baaf8c47949b98b9e9f9635a360b05cfb7ea5158775131"
EXCLUDED = "KB-71-HEALTH-REPORT-63B72A2B83D6"
REPLACEMENT = "KB-71-HEALTH-REPORT-9D3B6694B6EF"
DATE = "2026-09-29"


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def prepare(root: Path, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
            "business_date_changed")
    root = root.resolve()
    require(ledger.sha256(batch.regular(root / OLD)) == OLD_SHA and
            ledger.sha256(batch.regular(root / QUEUE)) == QUEUE_SHA,
            "frozen_receipt_or_queue_drift")
    old = json.loads(batch.regular(root / OLD))
    require(old["target_count"] == 60 and old["revised_count"] == 8 and
            old["hold_count"] == 52 and old["manifest_sha256"] == MANIFEST_SHA,
            "old_receipt_scope_drift")
    rows = {r["knowledge_id"]: r for r in old["records"]}
    require(len(rows) == 60 and EXCLUDED in rows and
            rows[EXCLUDED]["decision"] == "hold" and REPLACEMENT not in rows,
            "replacement_set_drift")
    current = {r["knowledge_id"]: r for r in json.loads(
        batch.regular(root / QUEUE))["records"]}
    candidate = current[REPLACEMENT]
    require(candidate["partition"] == "health559" and
            candidate["status"] == "review" and candidate["access_tier"] == "internal" and
            candidate["local_next_action"] ==
            "whole_document_current_applicability_and_rights_review" and
            not candidate["current_third_party_insert_flagged"] and
            not candidate["prior_local_only_stop"],
            "replacement_queue_scope_drift")
    old_md = candidate["current_md"]["path"].removeprefix("knowledge-retrieval/")
    old_md_sha = ledger.sha256(batch.regular(root / old_md))
    require(old_md_sha == candidate["current_md"]["sha256"] ==
            "sha256:08b19154483b376bf305f102708659ec204d0bc47db17770603ca80eacfd635d",
            "replacement_md_sha_drift")
    index_rows = batch.table_rows(root / ASSET / validator.GOVERNANCE_DIR /
                                  "SOURCE_INDEX.md", "SOURCE_INDEX.md")
    sources = []
    for declared in candidate["registered_sources"]:
        sr = batch.one(index_rows, source_id=declared["source_id"])
        rel = ASSET + "/" + sr["relative_path"]
        value = ledger.sha256(batch.regular(root / rel))
        require("knowledge-retrieval/" + rel == declared["path"] and
                value.removeprefix("sha256:") == declared["sha256"].removeprefix("sha256:") ==
                sr["sha256"].removeprefix("sha256:") and
                candidate["knowledge_id"] in validator.split_values(
                    sr["linked_knowledge_ids"]), "replacement_source_drift")
        sources.append({"source_id": declared["source_id"],
                        "source_path": rel, "source_sha256": value})
    require(len(sources) == 1 and
            sources[0]["source_sha256"] ==
            "sha256:bb1d4a77a243132e8cbbd6bc3b74158eb3de7cd9420031ad0f143482cd801a0e",
            "replacement_source_count_or_sha_drift")
    rows.pop(EXCLUDED)
    rows[REPLACEMENT] = {
        "knowledge_id": REPLACEMENT,
        "old_current_md": old_md,
        "old_md_sha256": old_md_sha,
        "registered_sources": sources,
        "status": "review", "access_tier": "internal",
        "last_verified_at": None,
        "whole_document_currentness_accepted": False,
        "rights_privacy_clearance": False,
        "historical_original_pdf_same_version": False,
        "decision": "hold",
        "reason": "首页OCR混排，原始市场数据底表缺失且存在第三方分发标记，旧PDF同版与再用权未核",
        "new_current_md": None,
    }
    result = dict(old)
    result["schema_version"] = "paishu/health60-review-receipt-v2"
    result["supersedes"] = {"path": OLD, "sha256": OLD_SHA}
    result["selection"] = (
        "first 60 sorted eligible full IDs after current risk, prior24, and "
        "newly discovered confidentiality exclusions")
    result["selection_correction"] = {
        "excluded_knowledge_id": EXCLUDED,
        "evidence": "SOURCE cover explicitly says Strictly Confidential; body not reread",
        "action": "excluded_before_ranked_first60; formal asset unchanged",
        "replacement_knowledge_id": REPLACEMENT,
        "replacement_action": "hold",
    }
    result["records"] = [rows[kid] for kid in sorted(rows)]
    require(len(result["records"]) == 60 and
            sum(r["decision"] == "finite_review_card" for r in result["records"]) == 8 and
            sum(r["decision"] == "hold" for r in result["records"]) == 52,
            "corrected_receipt_count_drift")
    json_bytes = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    lines = ["# HEALTH60 逐 ID 有限审查收据 r02 — 2026-09-29", "",
             f"- 本版替代初版收据，旧版 SHA-256：`{OLD_SHA}`；保留原字节。",
             "- 排序前剔除一份封面明示 Strictly Confidential 的材料；仅保留其 ID 与风险信号，未复读后页。",
             "- 补入下一个完整 ID，实算当前 MD 和登记 SOURCE 指纹，因 OCR、底表和第三方分发疑点保持 hold。",
             "- 最终 60 项：8 项有限内部 review 卡，52 项 hold/no-op；正式换版的 8 个 ID 及精确 manifest 未改变。",
             "- 原 PDF 同版、整文权利、隐私和现时适用仍未获放行；无数据库、向量或外发。", "",
             "| knowledge_id | 决定 | SOURCE 行位或 hold 原因 |",
             "| --- | --- | --- |"]
    for row in result["records"]:
        lines.append("| " + row["knowledge_id"] + " | " + row["decision"] +
                     " | " + row.get("source_line_locator", row["reason"]) + " |")
    lines += ["", f"<!-- PAISHU_META updated_at={DATE} last_verified_at=null "
              f"authority_scope=project-knowledge-governance source_hash={ledger.sha256(json_bytes)} "
              f"freshness_status=pending_review supersedes={Path(OLD).name} superseded_by=none -->", ""]
    md_bytes = "\n".join(lines).encode("utf-8")
    out = {"ok": True, "mode": "apply" if apply else "dry_run",
           "target_count": 60, "revised_count": 8, "hold_count": 52,
           "json_sha256": ledger.sha256(json_bytes),
           "md_sha256": ledger.sha256(md_bytes)}
    if not apply:
        return out
    require(not (root / NEW_JSON).exists() and not (root / NEW_MD).exists(),
            "corrected_receipt_exists")
    created: list[Path] = []
    try:
        for rel, data in ((NEW_JSON, json_bytes), (NEW_MD, md_bytes)):
            path = batch.ensure_parents(root, rel)
            with path.open("xb") as stream:
                created.append(path)
                stream.write(data)
    except Exception:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.root, args.apply), ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, UnicodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
