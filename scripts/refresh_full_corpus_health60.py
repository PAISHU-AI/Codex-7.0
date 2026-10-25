#!/usr/bin/env python3
"""Rebase full-corpus navigation after the bounded HEALTH60 review batch."""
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
from scripts import refresh_full_corpus_review_batch as batch

GLOBAL = Path("knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog")
OLD_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r26__20260929.json"
OLD_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r26__20260929.md"
NEW_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r27__20260929.json"
NEW_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r27__20260929.md"
MANIFEST = GLOBAL / "REVIEW658_HEALTH60_REVISION_PRESTATE__20260929.json"
RECEIPT = GLOBAL / "review658-semantic-triage/HEALTH60_REVIEW_RECEIPT__r02__20260929.json"
OLD_JSON_SHA = "sha256:a971e4e9b73308de98c54b81c04d5fc6e51d2a4f8dddce6e55fc1879f075d6fc"
OLD_MD_SHA = "sha256:55724b9d275bb8a93a2b6d9c604ba400321530488ca70fe9c052685f5cc99935"
OLD_DIGEST = "sha256:a9b6d6ccca511099a16a355f2b9503cb53ee63d21d81cfb63d7284cbaa551da2"
MANIFEST_SHA = "sha256:dc672dfbbc9fb43994baaf8c47949b98b9e9f9635a360b05cfb7ea5158775131"
RECEIPT_SHA = "sha256:4b0c850a3d9e8ffb4662bf339acdcc2cc24d71c5f9c14dc22a1b116edd2ed7c3"
DATE = "2026-09-29"
BATCH_NAME = "HEALTH60"
RECEIPT_LABEL = "修正收据"
OLD_LABEL = "r26"
NEW_LABEL = "r27"
EXPECTED_TARGET_COUNT = 8
BATCH_COVERAGE = 60
BATCH_HOLD = 52


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def targets(root: Path) -> dict[str, dict]:
    require(ledger.sha256(batch.file(root, MANIFEST).read_bytes()) == MANIFEST_SHA and
            ledger.sha256(batch.file(root, RECEIPT).read_bytes()) == RECEIPT_SHA,
            "manifest_or_receipt_drift")
    manifest = json.loads(batch.file(root, MANIFEST).read_text(encoding="utf-8"))
    receipt = json.loads(batch.file(root, RECEIPT).read_text(encoding="utf-8"))
    require(manifest["schema_version"] == "paishu/markdown-review-revision-batch-v1" and
            manifest["business_date"] == DATE and len(manifest["items"]) == EXPECTED_TARGET_COUNT and
            receipt["target_count"] == BATCH_COVERAGE and
            receipt["revised_count"] == EXPECTED_TARGET_COUNT and
            receipt["hold_count"] == BATCH_HOLD,
            "manifest_scope_drift")
    result: dict[str, dict] = {}
    for item in manifest["items"]:
        kid = item["knowledge_id"]
        require(kid not in result and item["asset_path"] ==
                "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026" and
                item["old_file"].startswith("10_知识文档_KB/") and
                item["new_file"].startswith("10_知识文档_KB/") and
                item["new_file"].endswith("__20260929.md"),
                "target_path_drift:" + kid)
        old_path = item["asset_path"] + "/" + item["old_file"]
        new_path = item["asset_path"] + "/" + item["new_file"]
        for path in (old_path, new_path):
            require(ledger.sha256(batch.file(root, Path("knowledge-retrieval") / path)
                                  .read_bytes()) == manifest["sha256"][path],
                    "target_document_drift:" + kid)
        result[kid] = {"asset": item["asset_path"], "old": old_path,
                       "new": new_path, "old_sha": manifest["sha256"][old_path],
                       "new_sha": manifest["sha256"][new_path]}
    return result


def refresh(root: Path, generated_at: str, apply: bool, verify_existing: bool) -> dict:
    root = root.resolve()
    require(not (apply and verify_existing), "mode_conflict")
    moment = datetime.fromisoformat(generated_at)
    require(moment.tzinfo is not None and moment.astimezone(
        ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE, "date_drift")
    old_json = batch.file(root, OLD_JSON)
    old_md = batch.file(root, OLD_MD)
    require(ledger.sha256(old_json.read_bytes()) == OLD_JSON_SHA and
            ledger.sha256(old_md.read_bytes()) == OLD_MD_SHA,
            "old_ledger_drift")
    old = json.loads(old_json.read_text(encoding="utf-8"))
    ledger.verify_old_digest(old)
    require(old["ledger_digest"] == OLD_DIGEST and OLD_DIGEST in
            old_md.read_text(encoding="utf-8"), "old_digest_drift")
    target = targets(root)
    current_inputs = {rel: ledger.sha256(batch.file(root, Path(rel)).read_bytes())
                      for rel in old["source_inputs_sha256"]}
    changed_inputs = {Path(rel).name for rel, value in current_inputs.items()
                      if value != old["source_inputs_sha256"][rel]}
    require(changed_inputs == {"KNOWLEDGE_INDEX.md", "VERSION_INDEX.md", "catalog.json"},
            "source_input_delta_drift")
    catalog = ledger.verify_current_catalog(root / "knowledge-retrieval", DATE)
    require(catalog["document_count"] == 763 and catalog["source_count"] == 853,
            "catalog_population_drift")
    records, changed = batch.reconcile(old, catalog, root, target)
    publish = json.loads(batch.file(root, Path(
        "knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json"))
                         .read_text(encoding="utf-8"))
    ledger.verify_summary(old["summary"], records, publish)
    new = deepcopy(old)
    new["records"] = records
    new["generated_at"] = generated_at
    new["source_inputs_sha256"] = current_inputs
    new.pop("ledger_digest")
    new["ledger_digest"] = ledger.sha256(ledger.canonical(new))
    json_bytes = ledger.pretty(new)
    before = ledger.unique_by_id(old["records"], "old")
    after = ledger.unique_by_id(new["records"], "new")
    lines = [f"# PAISHU 全库 763 个当前知识 ID 的处置台账 {NEW_LABEL}", "",
             f"- 生成时间：{generated_at}；负责人：PAISHU。",
             f"- 前版 {OLD_LABEL} 真 SHA-256：`{OLD_JSON_SHA}`，规范摘要：`{OLD_DIGEST}`；保留原字节。",
             f"- 新版 JSON 真 SHA-256：`{ledger.sha256(json_bytes)}`，规范摘要：`{new['ledger_digest']}`。",
             f"- 依据 {BATCH_NAME} {RECEIPT_LABEL} `{RECEIPT_SHA}` 和前态清单 `{MANIFEST_SHA}`；{BATCH_COVERAGE} 项中 {EXPECTED_TARGET_COUNT} 项有限换版，{BATCH_HOLD} 项 hold/no-op。", "",
             "## 仅改变的当前文件", "",
             "| knowledge_id | 旧路径 | 新路径 | 旧 SHA-256 | 新 SHA-256 |",
             "| --- | --- | --- | --- | --- |"]
    for kid in changed:
        a, b = before[kid], after[kid]
        lines.append("| " + " | ".join((kid, a["current_document_path"],
                     b["current_document_path"], a["current_document_sha256"],
                     b["current_document_sha256"])) + " |")
    lines += ["", f"仅 {EXPECTED_TARGET_COUNT} 个目标当前路径与 SHA 改变；其余 {763 - EXPECTED_TARGET_COUNT}/{763 - EXPECTED_TARGET_COUNT} 个稳定 ID 逐字段不变。"
              "全库仍 93 active / 658 review / 12 deprecated，853 SOURCE 和 80 个活动向量不变。", "",
              "## 使用边界", "",
              "本批仅组织历史来源行位与作者当时口径，不证明原 PDF 同版、整文权利、隐私或现时适用。"
              f"{EXPECTED_TARGET_COUNT} 项保持 review/internal、last_verified_at=null；{BATCH_HOLD} 项维持 hold。无数据库、Provider 或向量写入。", "",
              f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} "
              f"last_verified_at={generated_at} authority_scope=project-governance-derived-ledger "
              f"source_hash={ledger.sha256(json_bytes)} freshness_status=current "
              f"supersedes={OLD_JSON.name} superseded_by=none -->", ""]
    md_bytes = "\n".join(lines).encode("utf-8")
    if verify_existing:
        require(batch.file(root, NEW_JSON).read_bytes() == json_bytes and
                batch.file(root, NEW_MD).read_bytes() == md_bytes,
                "existing_output_drift")
    elif apply:
        require(not (root / NEW_JSON).exists() and not (root / NEW_MD).exists(),
                "output_exists")
        require(targets(root) == target and
                ledger.verify_current_catalog(root / "knowledge-retrieval", DATE) == catalog,
                "prewrite_drift")
        ledger.write_new_pair(root / NEW_JSON, json_bytes,
                              root / NEW_MD, md_bytes)
    return {"ok": True, "mode": "verify_existing" if verify_existing else
            "apply" if apply else "dry_run", "changed_count": len(changed),
            "unchanged_count": 763 - len(changed),
            "json_sha256": ledger.sha256(json_bytes),
            "md_sha256": ledger.sha256(md_bytes),
            "ledger_digest": new["ledger_digest"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--generated-at", required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--verify-existing", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(refresh(args.project_root, args.generated_at,
                                 args.apply, args.verify_existing),
                         ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
