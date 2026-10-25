#!/usr/bin/env python3
"""Create r13 after the exact HEALTH8 version-date index repair.

No current knowledge record may change. Only the two derived input hashes
(global VERSION_INDEX and catalog.json), generated_at, and ledger digest move.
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

from scripts import refresh_full_corpus_disposition_ledger as prior

GLOBAL = Path("knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog")
OLD_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r12__20260928.json"
OLD_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r12__20260928.md"
NEW_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r13__20260928.json"
NEW_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r13__20260928.md"
OLD_JSON_SHA = "sha256:db6eaf1cca7587ef427969d93607a181f04ec60985b3376f55656dac86bd9fca"
OLD_MD_SHA = "sha256:09078cc4052d287bee18924d5f405f771dd82a82eb8cfd17cb7129013306254f"
OLD_DIGEST = "sha256:0c0798ad88ac38c620e9be5304810a2bfe71c4ae78a86d81bb6d2645c803ae29"
REPAIR_SELECTION = GLOBAL / "HEALTH8_PDF_VERSION_SELECTION__20260928.json"
REPAIR_SELECTION_SHA = "sha256:5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085"


class RefreshError(ValueError):
    pass


def require(ok: bool, code: str) -> None:
    if not ok:
        raise RefreshError(code)


def file(root: Path, rel: Path) -> Path:
    path = root / rel
    require(path.is_file() and not path.is_symlink()
            and path.resolve().is_relative_to(root.resolve()),
            "missing_or_symlink:" + str(rel))
    return path


def refresh(root: Path, generated_at: str, apply: bool,
            verify_existing: bool = False) -> dict:
    root = root.resolve()
    require(root.is_dir() and not root.is_symlink(), "project_root_missing")
    moment = datetime.fromisoformat(generated_at)
    require(moment.tzinfo is not None and moment.astimezone(
        ZoneInfo("Asia/Shanghai")).date().isoformat() == "2026-09-28",
        "business_date_drift")
    require(not (apply and verify_existing), "mode_conflict")
    old_json = file(root, OLD_JSON)
    old_md = file(root, OLD_MD)
    require(prior.sha256(old_json.read_bytes()) == OLD_JSON_SHA
            and prior.sha256(old_md.read_bytes()) == OLD_MD_SHA,
            "old_ledger_sha_drift")
    old = json.loads(old_json.read_text(encoding="utf-8"))
    prior.verify_old_digest(old)
    require(old["ledger_digest"] == OLD_DIGEST
            and OLD_DIGEST in old_md.read_text(encoding="utf-8"),
            "old_ledger_digest_drift")
    selection = file(root, REPAIR_SELECTION)
    require(prior.sha256(selection.read_bytes()) == REPAIR_SELECTION_SHA,
            "repair_selection_drift")
    items = json.loads(selection.read_text(encoding="utf-8"))["items"]
    require(len(items) == 8 and len({item["knowledge_id"] for item in items}) == 8,
            "repair_selection_count")
    current_inputs = {rel: prior.sha256(file(root, Path(rel)).read_bytes())
                      for rel in old["source_inputs_sha256"]}
    changed_inputs = {Path(rel).name for rel, value in current_inputs.items()
                      if value != old["source_inputs_sha256"][rel]}
    require(changed_inputs == {"VERSION_INDEX.md", "catalog.json"},
            "index_only_input_delta_drift")
    catalog = prior.verify_current_catalog(root / "knowledge-retrieval",
                                           "2026-09-28")
    require(catalog["document_count"] == 763 and catalog["source_count"] == 853,
            "catalog_scope_drift")
    before = prior.unique_by_id(old["records"], "old")
    current = prior.unique_by_id(catalog["documents"], "current")
    require(before.keys() == current.keys() and len(before) == 763,
            "knowledge_id_set_drift")
    for kid, row in before.items():
        doc = current[kid]
        actual_sha = prior.sha256(prior.checked_path(
            root / "knowledge-retrieval", doc["document_path"]).read_bytes())
        require(row["current_document_path"] == doc["document_path"]
                and row["current_document_sha256"] == actual_sha
                and row["status"] == doc["status"]
                and row["freshness_status"] == doc["freshness_status"]
                and row["access_tier"] == doc["access_tier"]
                and row["source_ids"] == doc["source_ids"]
                and row["source_ref"] == doc["source_ref"],
                "record_drift:" + kid)
    local_version = file(root, Path(
        "knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/"
        "health-industry-reports-2026/20_治理索引_GOVERNANCE/VERSION_INDEX.md"))
    global_version = file(root, GLOBAL / "VERSION_INDEX.md")
    from scripts import validate_markdown_first_knowledge_assets as validator
    local_rows = validator.parse_markdown_table(
        local_version, validator.INDEX_COLUMNS["VERSION_INDEX.md"])
    global_rows = validator.parse_markdown_table(
        global_version, validator.INDEX_COLUMNS["VERSION_INDEX.md"])
    for item in items:
        kid = item["knowledge_id"]
        require(any(row["knowledge_id"] == kid and row["updated_at"] == "2026-09-22"
                    and row["is_current"] == "true" for row in local_rows)
                and any(row["knowledge_id"] == kid and row["updated_at"] == "2026-09-22"
                        and row["is_current"] == "true" for row in global_rows),
                "health_version_date_not_repaired:" + kid)
    manifest = json.loads(file(root, Path(
        "knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json"))
                          .read_text(encoding="utf-8"))
    prior.verify_summary(old["summary"], old["records"], manifest)
    new = deepcopy(old)
    new["generated_at"] = generated_at
    new["source_inputs_sha256"] = current_inputs
    new.pop("ledger_digest")
    new["ledger_digest"] = prior.sha256(prior.canonical(new))
    json_bytes = prior.pretty(new)
    md_lines = [
        "# PAISHU 全库 763 个当前知识 ID 的处置台账 r13", "",
        f"- 生成时间：{generated_at}；负责人：PAISHU。",
        f"- 前版 {OLD_JSON.name} 真 SHA-256 {OLD_JSON_SHA}、摘要 {OLD_DIGEST}；保留原字节。",
        f"- 新 JSON {NEW_JSON.name} 真 SHA-256 {prior.sha256(json_bytes)}、摘要 {new['ledger_digest']}。",
        "- 此版只对 8 个 HEALTH review ID 的本地及全局 VERSION_INDEX.updated_at "
        "各 8 格做派生索引纠错，并刷新 catalog 与本台账的输入指纹。", "",
        "## 不变量与未决项", "",
        "763/763 条当前知识记录逐字段不变；853 个 SOURCE、807 个正式 MD 版本、"
        "93 active / 658 review / 12 deprecated、80 项 internal 向量投影及"
        "13 项 confidential 本地资产均不因此改变。正式 MD 的 updated_at "
        "原为 2026-09-22，本次仅使两个 VERSION_INDEX 与其一致；"
        "本地 KNOWLEDGE_INDEX 的 8 个 review_due_at 冲突仍缺负责人排期依据，"
        "本次未裁定。索引日期修复不代表健康报告的权利、现时适用性或全文核验。", "",
        f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} "
        f"last_verified_at={generated_at} authority_scope=project-governance-derived-ledger "
        f"source_hash={prior.sha256(json_bytes)} freshness_status=current "
        f"supersedes={OLD_JSON.name} superseded_by=none -->", "",
    ]
    md_bytes = "\n".join(md_lines).encode("utf-8")
    if verify_existing:
        require(file(root, NEW_JSON).read_bytes() == json_bytes
                and file(root, NEW_MD).read_bytes() == md_bytes,
                "existing_output_drift")
    elif apply:
        require(not (root / NEW_JSON).exists() and not (root / NEW_MD).exists(),
                "output_exists")
        require(prior.verify_current_catalog(root / "knowledge-retrieval",
                                             "2026-09-28") == catalog,
                "catalog_changed_before_write")
        prior.write_new_pair(root / NEW_JSON, json_bytes, root / NEW_MD, md_bytes)
    return {"ok": True, "mode": "verify_existing" if verify_existing else
            "apply" if apply else "dry_run", "current_ids": 763,
            "changed_record_ids": 0, "corrected_index_cells": 16,
            "remaining_due_date_cells": 8, "new_digest": new["ledger_digest"],
            "json_sha256": prior.sha256(json_bytes),
            "md_sha256": prior.sha256(md_bytes), "mutation_authority": apply}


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
