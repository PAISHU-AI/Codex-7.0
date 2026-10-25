#!/usr/bin/env python3
"""Refresh r23 after the exact four health-report review short-card switches.

This is a derived-ledger transaction only. The source, knowledge documents,
indexes and vector projection are not written by this script.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import refresh_full_corpus_review_batch as review


GLOBAL = Path("knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog")
OLD_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json"
OLD_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.md"
NEW_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r23__20260929.json"
NEW_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r23__20260929.md"
MANIFEST = GLOBAL / "REVIEW658_HEALTH_BOOK4_REVISION_PRESTATE__20260929.json"
OLD_JSON_SHA = "sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688"
OLD_MD_SHA = "sha256:f7881c62069030bab59ac965b83eaf0ca5f74b0dfe03b15a17b9d76af1e9a56d"
OLD_DIGEST = "sha256:479e1f6737ff5381ef843acb8d0ff9d5460ebcd94e7f60bafff25bbd6c79299f"
MANIFEST_SHA = "sha256:c8a975a8c9cd7a90aba915d56e939e65180233504967a61efd3377236434b79d"
DATE = "2026-09-29"
ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
IDS = frozenset({
    "KB-71-HEALTH-REPORT-141E0EA82D50",
    "KB-71-HEALTH-REPORT-A646552F26C2",
    "KB-71-HEALTH-REPORT-B903DBC8496C",
    "KB-71-HEALTH-REPORT-F7D1F7D75CAC",
})
CHANGED_INPUTS = {"KNOWLEDGE_INDEX.md", "VERSION_INDEX.md", "catalog.json"}


def require(condition: bool, code: str) -> None:
    if not condition:
        raise ValueError(code)


def refresh(root: Path, generated_at: str, apply: bool,
            verify_existing: bool = False) -> dict:
    root = root.resolve()
    require(root.is_dir() and not root.is_symlink(), "project_root_missing")
    moment = datetime.fromisoformat(generated_at)
    require(moment.tzinfo is not None and moment.astimezone(
        ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
        "business_date_drift")
    require(not (apply and verify_existing), "mode_conflict")
    old_bytes = review.file(root, OLD_JSON).read_bytes()
    old_md_bytes = review.file(root, OLD_MD).read_bytes()
    require(ledger.sha256(old_bytes) == OLD_JSON_SHA and
            ledger.sha256(old_md_bytes) == OLD_MD_SHA, "old_ledger_sha_drift")
    old = json.loads(old_bytes)
    ledger.verify_old_digest(old)
    require(old["ledger_digest"] == OLD_DIGEST and
            OLD_DIGEST in old_md_bytes.decode("utf-8"), "old_ledger_digest_drift")
    manifest_bytes = review.file(root, MANIFEST).read_bytes()
    require(ledger.sha256(manifest_bytes) == MANIFEST_SHA, "manifest_sha_drift")
    manifest = json.loads(manifest_bytes)
    require(manifest.get("schema_version") == "paishu/markdown-review-revision-batch-v1"
            and manifest.get("business_date") == DATE and
            isinstance(manifest.get("items"), list) and
            len(manifest["items"]) == len(IDS), "manifest_scope_drift")
    targets: dict[str, dict] = {}
    for item in manifest["items"]:
        require(set(item) == {"knowledge_id", "asset_path", "old_file", "new_file"}
                and item["knowledge_id"] in IDS and item["knowledge_id"] not in targets
                and item["asset_path"] == ASSET and
                item["old_file"].startswith("10_知识文档_KB/") and
                item["old_file"].endswith("__20260917.md") and
                item["new_file"].startswith("10_知识文档_KB/") and
                item["new_file"].endswith("__20260929.md"),
                "manifest_target_drift")
        old_rel = ASSET + "/" + item["old_file"]
        new_rel = ASSET + "/" + item["new_file"]
        for rel in (old_rel, new_rel):
            require(manifest["sha256"].get(rel) == ledger.sha256(
                review.file(root, Path("knowledge-retrieval") / rel).read_bytes()),
                "document_sha_drift:" + item["knowledge_id"])
        targets[item["knowledge_id"]] = {
            "asset": ASSET, "old": old_rel, "new": new_rel,
            "old_sha": manifest["sha256"][old_rel],
            "new_sha": manifest["sha256"][new_rel],
        }
    require(set(targets) == IDS, "target_id_set_drift")
    current_inputs = {rel: ledger.sha256(review.file(root, Path(rel)).read_bytes())
                      for rel in old["source_inputs_sha256"]}
    changed_inputs = {Path(rel).name for rel, value in current_inputs.items()
                      if value != old["source_inputs_sha256"][rel]}
    require(changed_inputs == CHANGED_INPUTS, "global_input_delta_drift")
    catalog = ledger.verify_current_catalog(root / "knowledge-retrieval", DATE)
    require(catalog["document_count"] == 763 and catalog["source_count"] == 853,
            "catalog_population_drift")
    records, changed = review.reconcile(old, catalog, root, targets)
    require(set(changed) == IDS, "changed_id_set_drift")
    published = json.loads(review.file(root, Path(
        "knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json"
    )).read_text(encoding="utf-8"))
    ledger.verify_summary(old["summary"], records, published)
    new = deepcopy(old)
    new["records"] = records
    new["generated_at"] = generated_at
    new["source_inputs_sha256"] = current_inputs
    new.pop("ledger_digest")
    new["ledger_digest"] = ledger.sha256(ledger.canonical(new))
    json_bytes = ledger.pretty(new)
    before = ledger.unique_by_id(old["records"], "old")
    after = ledger.unique_by_id(new["records"], "new")
    lines = [
        "# PAISHU 全库 763 个当前知识 ID 的处置台账 r23", "",
        f"- 生成时间：{generated_at}；唯一知识负责人：PAISHU。",
        f"- r22 JSON 真 SHA-256：{OLD_JSON_SHA}；规范摘要：{OLD_DIGEST}；保留原字节。",
        f"- r23 JSON 真 SHA-256：{ledger.sha256(json_bytes)}；规范摘要：{new['ledger_digest']}。",
        f"- 精确依据：{MANIFEST.name}，真 SHA-256 {MANIFEST_SHA}。", "",
        "## 本批四项当前路径变化", "",
        "| knowledge_id | 旧路径 | 新路径 | 旧 SHA-256 | 新 SHA-256 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for kid in changed:
        a, b = before[kid], after[kid]
        lines.append("| " + " | ".join((kid, a["current_document_path"],
            b["current_document_path"], a["current_document_sha256"],
            b["current_document_sha256"])) + " |")
    lines += [
        "", "仅四份 review/internal OCR 直贴当前版换为有限历史书目短卡。"
        "其余 759/759 个稳定 ID 记录逐字段不变；状态仍为 93 active / 658 review / "
        "12 deprecated，853 SOURCE、80 项现行 internal 向量不变。", "",
        "旧正式 MD 与登记 SOURCE 保留原字节；新卡的 last_verified_at 仍为 null。"
        "第一方同题入口不证明旧 PDF 字节同版、全文权利、完整隐私或现时适用。", "",
        f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} "
        f"last_verified_at={generated_at} authority_scope=project-governance-derived-ledger "
        f"source_hash={ledger.sha256(json_bytes)} freshness_status=current "
        f"supersedes={OLD_JSON.name} superseded_by=none -->", "",
    ]
    md_bytes = "\n".join(lines).encode("utf-8")
    if verify_existing:
        require(review.file(root, NEW_JSON).read_bytes() == json_bytes and
                review.file(root, NEW_MD).read_bytes() == md_bytes,
                "existing_output_drift")
    elif apply:
        require(not (root / NEW_JSON).exists() and not (root / NEW_MD).exists(),
                "output_exists")
        require(ledger.verify_current_catalog(root / "knowledge-retrieval", DATE) == catalog,
                "catalog_changed_before_write")
        ledger.write_new_pair(root / NEW_JSON, json_bytes, root / NEW_MD, md_bytes)
    return {"ok": True, "mode": "verify_existing" if verify_existing else
            "apply" if apply else "dry_run", "changed_ids": changed,
            "unchanged_count": 763 - len(changed), "new_digest": new["ledger_digest"],
            "json_sha256": ledger.sha256(json_bytes),
            "md_sha256": ledger.sha256(md_bytes),
            "mutation_authority": apply}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--generated-at", required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--verify-existing", action="store_true")
    args = parser.parse_args()
    try:
        result = refresh(args.project_root, args.generated_at,
                         args.apply, args.verify_existing)
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
