#!/usr/bin/env python3
"""Refresh r18 after exactly 66 source-bounded review Markdown switches."""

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
from scripts import refresh_full_corpus_review_batch as prior


GLOBAL = Path("knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog")
OLD_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r17__20260928.json"
OLD_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r17__20260928.md"
NEW_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r18__20260928.json"
NEW_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r18__20260928.md"
MANIFEST = GLOBAL / "REVIEW658_LIMITED66_REVISION_PRESTATE__20260928.json"
OLD_JSON_SHA = "sha256:710858cbf157278b4f3eeafc4e31728d1a6d91eaf0b9dca61ee567a1df03c50c"
OLD_MD_SHA = "sha256:610e44d7d949a32385116ce2237e3bb83e1b415cec7dd0cc8e0603d763d2eb9a"
OLD_DIGEST = "sha256:a6b3bb2d4c81c3574135b83be033310ce8ba6443a2a149ab316b4019cf426980"
MANIFEST_SHA = "sha256:8cda8aa47a38624029fbced93b4db62ed9d044d5aacf1e110da43538a492eb46"
BUSINESS_DATE = "2026-09-28"


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def refresh(root: Path, generated_at: str, apply: bool,
            verify_existing: bool = False) -> dict:
    root = root.resolve()
    require(root.is_dir() and not root.is_symlink(), "project_root_missing")
    moment = datetime.fromisoformat(generated_at)
    require(moment.tzinfo is not None and moment.astimezone(
        ZoneInfo("Asia/Shanghai")).date().isoformat() == BUSINESS_DATE,
        "business_date_drift")
    require(not (apply and verify_existing), "mode_conflict")
    old_json = prior.file(root, OLD_JSON)
    old_md = prior.file(root, OLD_MD)
    require(ledger.sha256(old_json.read_bytes()) == OLD_JSON_SHA
            and ledger.sha256(old_md.read_bytes()) == OLD_MD_SHA,
            "r17_sha_drift")
    old = json.loads(old_json.read_text(encoding="utf-8"))
    ledger.verify_old_digest(old)
    require(old["ledger_digest"] == OLD_DIGEST and
            OLD_DIGEST in old_md.read_text(encoding="utf-8"),
            "r17_digest_drift")
    manifest_path = prior.file(root, MANIFEST)
    require(ledger.sha256(manifest_path.read_bytes()) == MANIFEST_SHA,
            "manifest_sha_drift")
    declared = json.loads(manifest_path.read_text(encoding="utf-8"))
    allowed_ids = {item["knowledge_id"] for item in declared["items"]}
    require(len(allowed_ids) == len(declared["items"]) == 66,
            "target_set_drift")
    targets, _ = prior.targets_from_manifest(
        root, MANIFEST, expected_count=66, allowed_ids=allowed_ids)
    current_inputs = {rel: ledger.sha256(prior.file(root, Path(rel)).read_bytes())
                      for rel in old["source_inputs_sha256"]}
    changed_inputs = {Path(rel).name for rel, value in current_inputs.items()
                      if value != old["source_inputs_sha256"][rel]}
    require(changed_inputs == prior.CHANGED_INPUTS,
            "source_input_delta_drift")
    catalog = ledger.verify_current_catalog(root / "knowledge-retrieval",
                                            BUSINESS_DATE)
    require(catalog["document_count"] == 763 and
            catalog["source_count"] == 853,
            "catalog_population_drift")
    old_target = {row["knowledge_id"]: row for row in old["records"]
                  if row["knowledge_id"] in allowed_ids}
    cleared = {kid for kid, row in old_target.items()
               if row["flags"]["third_party_insert"]}
    require(len(cleared) == 13 and
            old["summary"]["cross_flags"]["third_party_insert"] == 71 and
            old["summary"]["flags_by_category"]["review_health_pdf_missing"]
            ["third_party_insert"] == 69,
            "third_party_flag_prestate_drift")
    records, changed = prior.reconcile(
        old, catalog, root, targets,
        allow_cleared_insert_flags=cleared)
    publish = json.loads(prior.file(root, Path(
        "knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json"))
                         .read_text(encoding="utf-8"))
    expected_summary = deepcopy(old["summary"])
    expected_summary["cross_flags"]["third_party_insert"] -= len(cleared)
    expected_summary["flags_by_category"]["review_health_pdf_missing"][
        "third_party_insert"] -= len(cleared)
    ledger.verify_summary(expected_summary, records, publish)
    new = deepcopy(old)
    new["records"] = records
    new["summary"] = expected_summary
    new["generated_at"] = generated_at
    new["source_inputs_sha256"] = current_inputs
    new.pop("ledger_digest")
    new["ledger_digest"] = ledger.sha256(ledger.canonical(new))
    json_bytes = ledger.pretty(new)
    before = ledger.unique_by_id(old["records"], "old")
    after = ledger.unique_by_id(new["records"], "new")
    lines = [
        "# PAISHU 全库 763 个当前知识 ID 的处置台账 r18", "",
        f"- 生成时间：{generated_at}；负责人：PAISHU。",
        f"- r17 真 SHA {OLD_JSON_SHA}、摘要 {OLD_DIGEST}，原字节保留。",
        f"- r18 JSON 真 SHA {ledger.sha256(json_bytes)}、摘要 {new['ledger_digest']}。",
        f"- 依据 {MANIFEST.name} 真 SHA {MANIFEST_SHA}，精确换版 66 个 review/internal ID。", "",
        "## 当前知识版本路径变化", "",
        "| knowledge_id | 旧路径 | 新路径 | 旧 SHA-256 | 新 SHA-256 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for kid in changed:
        a, b = before[kid], after[kid]
        lines.append("| " + " | ".join((
            kid, a["current_document_path"], b["current_document_path"],
            a["current_document_sha256"], b["current_document_sha256"])) + " |")
    lines += [
        "", "66 项均为从原转写直贴版到一条有限历史命题或局部占位 hold 卡的"
        "保守换版；另 697/697 个稳定 ID 记录逐字段不变。"
        "正式状态仍为 93 active / 658 review / 12 deprecated，"
        "SOURCE 853、活动向量 80 不变。", "",
        "本次新卡不复制转写全文、联系方式或投资评级；原转写仍在登记 SOURCE 和旧版本。"
        "13 项当前摘要不再含旧版第三方插入内容，当前风险标记 71→58；"
        "这不构成对来源原件的清理或转载许可。"
        "所有 66 项 last_verified_at 仍为 null，不代表整文、权利、隐私或现时适用通过。", "",
        f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} "
        f"last_verified_at={generated_at} authority_scope=project-governance-derived-ledger "
        f"source_hash={ledger.sha256(json_bytes)} freshness_status=current "
        f"supersedes={OLD_JSON.name} superseded_by=none -->", "",
    ]
    md_bytes = "\n".join(lines).encode("utf-8")
    if verify_existing:
        require(prior.file(root, NEW_JSON).read_bytes() == json_bytes
                and prior.file(root, NEW_MD).read_bytes() == md_bytes,
                "r18_existing_drift")
    elif apply:
        require(not (root / NEW_JSON).exists() and not (root / NEW_MD).exists(),
                "r18_output_exists")
        require(ledger.verify_current_catalog(root / "knowledge-retrieval",
                                              BUSINESS_DATE) == catalog,
                "catalog_changed_before_write")
        ledger.write_new_pair(root / NEW_JSON, json_bytes,
                              root / NEW_MD, md_bytes)
    return {"ok": True, "mode": "verify_existing" if verify_existing else
            "apply" if apply else "dry_run", "changed_count": len(changed),
            "unchanged_count": 763 - len(changed),
            "cleared_current_insert_flags": len(cleared),
            "new_digest": new["ledger_digest"],
            "json_sha256": ledger.sha256(json_bytes),
            "md_sha256": ledger.sha256(md_bytes)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--generated-at", required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--verify-existing", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(refresh(args.project_root, args.generated_at,
                                 args.apply, args.verify_existing),
                         ensure_ascii=False, indent=2))
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
