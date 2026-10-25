#!/usr/bin/env python3
"""Create r15 after the exact 24-document local-only review wording revision."""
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
OLD_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r14__20260928.json"
OLD_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r14__20260928.md"
NEW_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r15__20260928.json"
NEW_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r15__20260928.md"
MANIFEST = GLOBAL / "CONFIDENTIAL_REVIEW_WORDING_BATCH24_PRESTATE__20260928.json"
OLD_JSON_SHA = "sha256:865bb62dd445e743113e039fbdc8a41a1983b30d75b9c1fa4cf82b7faeaf88a4"
OLD_MD_SHA = "sha256:dcb68bcc33570704892828549935d105ea59e26cf57acc71fe183ae8ea6314b7"
OLD_DIGEST = "sha256:e01145ea6178f8cfc53ee9a5c96dc2237384fecc92ec1324c26173800d8497dd"
MANIFEST_SHA = "sha256:b03917e5723bcc66a75134a3417e90684c4c515b1b6fdab546628d99ceb48484"
BUSINESS_DATE = "2026-09-28"


def require(ok: bool, reason: str) -> None:
    if not ok:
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
            "old_ledger_sha_drift")
    old = json.loads(old_json.read_text(encoding="utf-8"))
    ledger.verify_old_digest(old)
    require(old["ledger_digest"] == OLD_DIGEST
            and OLD_DIGEST in old_md.read_text(encoding="utf-8"),
            "old_ledger_digest_drift")
    manifest_path = prior.file(root, MANIFEST)
    require(ledger.sha256(manifest_path.read_bytes()) == MANIFEST_SHA,
            "batch_manifest_sha_drift")
    declared = json.loads(manifest_path.read_text(encoding="utf-8"))
    allowed_ids = {item["knowledge_id"] for item in declared["items"]}
    require(len(allowed_ids) == 24, "batch_target_count")
    targets, _ = prior.targets_from_manifest(
        root, MANIFEST, expected_count=24, allowed_ids=allowed_ids,
        required_tier="confidential")
    current_inputs = {rel: ledger.sha256(prior.file(
        root, Path(rel)).read_bytes()) for rel in old["source_inputs_sha256"]}
    changed_inputs = {Path(rel).name for rel, value in current_inputs.items()
                      if value != old["source_inputs_sha256"][rel]}
    require(changed_inputs == prior.CHANGED_INPUTS, "source_input_delta_drift")
    catalog = ledger.verify_current_catalog(root / "knowledge-retrieval",
                                            BUSINESS_DATE)
    require(catalog["document_count"] == 763 and catalog["source_count"] == 853,
            "catalog_scope_drift")
    records, changed = prior.reconcile(old, catalog, root, targets,
                                       expected_tier="confidential")
    publish = json.loads(prior.file(root, Path(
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
    lines = [
        "# PAISHU 全库 763 个当前知识 ID 的处置台账 r15", "",
        f"- 生成时间：{generated_at}；负责人：PAISHU。",
        f"- 前版 {OLD_JSON.name} 真 SHA-256 {OLD_JSON_SHA}、摘要 {OLD_DIGEST}；保留原字节。",
        f"- 新 JSON {NEW_JSON.name} 真 SHA-256 {ledger.sha256(json_bytes)}、摘要 {new['ledger_digest']}。",
        f"- 依据：{MANIFEST.name} 真 SHA-256 {MANIFEST_SHA} 的 24 个精确旧/新 MD "
        "及四索引前态；只换版 review/confidential 的错误治理措辞。", "",
        "## 当前版本路径变化", "",
        "| knowledge_id | 旧路径 | 新路径 | 旧 SHA-256 | 新 SHA-256 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for kid in changed:
        a, b = before[kid], after[kid]
        lines.append("| " + " | ".join((
            kid, a["current_document_path"], b["current_document_path"],
            a["current_document_sha256"], b["current_document_sha256"])) + " |")
    lines += [
        "", "24 项保持 review/pending_review/confidential、本地仅供授权复核；"
        "其余 739/739 条逐字段不变。全库仍为 93 active / 658 review / "
        "12 deprecated、853 个 SOURCE、80 项 internal 已发布、"
        "13 项 confidential active 本地保留。", "",
        "## 使用边界", "",
        "本轮只将“非当前登记候选”纠为“该 ID 当前登记版本但未激活”。"
        "没有把 confidential 内容外送、向量化或开放检索。"
        "它不证明整文事实、权利、隐私、现时适用或负责人验收；"
        "另外 1 项 public 敏感候选未纳入。", "",
        f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} "
        f"last_verified_at={generated_at} authority_scope=project-governance-derived-ledger "
        f"source_hash={ledger.sha256(json_bytes)} freshness_status=current "
        f"supersedes={OLD_JSON.name} superseded_by=none -->", "",
    ]
    md_bytes = "\n".join(lines).encode("utf-8")
    if verify_existing:
        require(prior.file(root, NEW_JSON).read_bytes() == json_bytes
                and prior.file(root, NEW_MD).read_bytes() == md_bytes,
                "existing_output_drift")
    elif apply:
        require(not (root / NEW_JSON).exists() and not (root / NEW_MD).exists(),
                "output_exists")
        require(prior.targets_from_manifest(
            root, MANIFEST, expected_count=24, allowed_ids=allowed_ids,
            required_tier="confidential")[0] == targets,
            "manifest_prestate_changed")
        require(ledger.verify_current_catalog(root / "knowledge-retrieval",
                                              BUSINESS_DATE) == catalog,
                "catalog_changed_before_write")
        ledger.write_new_pair(root / NEW_JSON, json_bytes, root / NEW_MD, md_bytes)
    return {"ok": True, "mode": "verify_existing" if verify_existing else
            "apply" if apply else "dry_run", "changed_count": len(changed),
            "unchanged_count": 763 - len(changed),
            "new_digest": new["ledger_digest"],
            "json_sha256": ledger.sha256(json_bytes),
            "md_sha256": ledger.sha256(md_bytes),
            "mutation_authority": apply}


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
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc),
                          "mutation_authority": False}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
