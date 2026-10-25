#!/usr/bin/env python3
"""Create r12 from r11 after the exact 15-document review wording batch.

Read-only by default. The existing review batch prestate manifest supplies
every old/new document path and raw SHA; this script never edits SOURCE, KB,
indexes, vector manifests, database, or an existing ledger.
"""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_review_revision_batch as review_batch
from scripts import refresh_full_corpus_disposition_ledger as prior


GLOBAL = Path("knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog")
OLD_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r11__20260928.json"
OLD_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r11__20260928.md"
NEW_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r12__20260928.json"
NEW_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r12__20260928.md"
MANIFEST = GLOBAL / "REVIEW_WORDING_BATCH15_PRESTATE__20260928.json"
OLD_JSON_SHA = "sha256:e51f82ee8a9bcb1a3770185f8c772cc1109f4fd515fff2a9266f47c9128b6153"
OLD_MD_SHA = "sha256:726b6e9ff0c8ad73b66e8b4fa32f2e4e04f46456da06f49d5719de6de5bf7925"
OLD_DIGEST = "sha256:3b13e821e668c0c5d781201cabd3437d385a5bf9b295a35d44a1b1506c86c0f9"
BUSINESS_DATE = "2026-09-28"
CHANGED_INPUTS = {"KNOWLEDGE_INDEX.md", "VERSION_INDEX.md", "catalog.json"}


class RefreshError(ValueError):
    pass


def require(ok: bool, code: str) -> None:
    if not ok:
        raise RefreshError(code)


def file(root: Path, relative: Path) -> Path:
    path = root / relative
    require(path.is_file() and not path.is_symlink() and
            path.resolve().is_relative_to(root.resolve()),
            "input_missing_or_symlink:" + str(relative))
    return path


def targets_from_manifest(root: Path, manifest_path: Path = MANIFEST,
                          expected_count: int = 15,
                          allowed_ids: set[str] | None = None,
                          required_tier: str = "internal") -> tuple[dict[str, dict], dict]:
    manifest = json.loads(file(root, manifest_path).read_text(encoding="utf-8"))
    require(manifest.get("schema_version") == review_batch.SCHEMA
            and manifest.get("business_date") == BUSINESS_DATE
            and isinstance(manifest.get("sha256"), dict), "batch_manifest_invalid")
    items = manifest.get("items")
    require(isinstance(items, list) and len(items) == expected_count,
            "batch_target_count")
    targets: dict[str, dict] = {}
    for item in items:
        expected_fields = {"knowledge_id", "asset_path", "old_file", "new_file"}
        if required_tier == "confidential":
            expected_fields.add("access_tier")
        require(set(item) == expected_fields and
                item.get("access_tier", "internal") == required_tier,
                "batch_item_fields")
        kid = item["knowledge_id"]
        require(kid not in targets and (
            kid in allowed_ids if allowed_ids is not None
            else kid.startswith(("KB-51-", "KB-65-"))), "batch_target_id")
        asset = item["asset_path"]
        old_rel = asset + "/" + item["old_file"]
        new_rel = asset + "/" + item["new_file"]
        require(item["old_file"].startswith("10_知识文档_KB/")
                and item["new_file"].startswith("10_知识文档_KB/")
                and item["new_file"].endswith("__20260928.md")
                and old_rel != new_rel, "batch_target_path:" + kid)
        for rel in (old_rel, new_rel):
            expected = manifest["sha256"].get(rel)
            require(isinstance(expected, str)
                    and expected == prior.sha256(file(root, Path("knowledge-retrieval") / rel).read_bytes()),
                    "batch_document_sha_drift:" + kid + ":" + rel)
        targets[kid] = {"asset": asset, "old": old_rel, "new": new_rel,
                        "old_sha": manifest["sha256"][old_rel],
                        "new_sha": manifest["sha256"][new_rel]}
    require(len(targets) == expected_count
            and (allowed_ids is None or set(targets) == allowed_ids),
            "batch_target_count")
    return targets, manifest


def reconcile(old: dict, catalog: dict, root: Path,
              targets: dict[str, dict],
              expected_tier: str = "internal",
              allow_cleared_insert_flags: set[str] | None = None) -> tuple[list[dict], list[str]]:
    old_by = prior.unique_by_id(old["records"], "old")
    current_by = prior.unique_by_id(catalog["documents"], "current")
    require(len(old_by) == len(current_by) == 763 and old_by.keys() == current_by.keys(),
            "current_id_set_drift")
    require(set(targets) <= old_by.keys(), "batch_target_missing")
    allowed_flag_clear = allow_cleared_insert_flags or set()
    require(allowed_flag_clear <= set(targets), "flag_clear_outside_target")
    source_keys = {(row["asset_path"], row["source_id"]): row
                   for row in catalog["sources"]}
    require(len(source_keys) == len(catalog["sources"]), "source_key_duplicate")
    result: list[dict] = []
    changed: list[str] = []
    for previous in old["records"]:
        kid = previous["knowledge_id"]
        document = current_by[kid]
        require(all(previous[field] == document[field]
                    for field in ("status", "freshness_status", "access_tier")),
                "governance_drift:" + kid)
        require(previous["source_ids"] == document["source_ids"]
                and previous["source_ref"] == document["source_ref"],
                "source_lineage_drift:" + kid)
        registered = {source_keys[(document["asset_path"], sid)]["relative_path"]
                      for sid in previous["source_ids"]
                      if (document["asset_path"], sid) in source_keys}
        require(len(registered) == len(previous["source_ids"])
                and previous["source_ref"] in registered,
                "source_registration_drift:" + kid)
        new_path = document["document_path"]
        new_sha = prior.sha256(prior.checked_path(root / "knowledge-retrieval",
                                                   new_path).read_bytes())
        updated = deepcopy(previous)
        updated["current_document_path"] = new_path
        updated["current_document_sha256"] = new_sha
        if kid in targets:
            target = targets[kid]
            current_flags = prior.target_flags(
                document, root / "knowledge-retrieval" / new_path,
                root / "knowledge-retrieval")
            if kid in allowed_flag_clear:
                require(previous["flags"]["third_party_insert"] is True
                        and current_flags["third_party_insert"] is False
                        and previous["flags"]["source_access_mismatch"] ==
                        current_flags["source_access_mismatch"],
                        "flag_clear_scope_drift:" + kid)
                updated["flags"] = current_flags
            else:
                require(previous["flags"] == current_flags,
                        "target_flag_drift:" + kid)
            require(previous["current_document_path"] == target["old"]
                    and previous["current_document_sha256"] == target["old_sha"]
                    and document["asset_path"] == target["asset"]
                    and new_path == target["new"] and new_sha == target["new_sha"],
                    "target_lineage_drift:" + kid)
            require(previous["status"] == "review"
                    and previous["freshness_status"] == "pending_review"
                    and previous["access_tier"] == expected_tier
                    and previous["published_external_id"] is None
                    and document["owner"] == "PAISHU"
                    and document["last_verified_at"] == "null"
                    and document["status"] == "review",
                    "target_scope_drift:" + kid)
            require(updated != previous, "target_not_changed:" + kid)
            changed.append(kid)
        else:
            require(updated == previous, "non_target_record_drift:" + kid)
        result.append(updated)
    require(set(changed) == set(targets), "target_change_set_drift")
    return result, sorted(changed, key=lambda kid: kid.encode("utf-8"))


def markdown(old: dict, new: dict, changed: list[str], json_bytes: bytes,
             generated_at: str) -> bytes:
    before = prior.unique_by_id(old["records"], "old")
    after = prior.unique_by_id(new["records"], "new")
    lines = [
        "# PAISHU 全库 763 个当前知识 ID 的处置台账 r12", "",
        f"- 生成时间：{generated_at}；负责人：PAISHU。",
        f"- 前版：{OLD_JSON.name}；真 SHA-256 {OLD_JSON_SHA}；规范摘要 {OLD_DIGEST}；保留原字节。",
        f"- 新 JSON：{NEW_JSON.name}；真 SHA-256 {prior.sha256(json_bytes)}；规范摘要 {new['ledger_digest']}。",
        f"- 依据：{MANIFEST.name} 的精确目标、旧/新 MD 指纹与现行全局目录；"
        "本台账只刷新派生导航，不改知识状态或访问级别。", "",
        "## 本次受控变化", "",
        "| knowledge_id | 旧路径 | 新路径 | 旧 SHA-256 | 新 SHA-256 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for kid in changed:
        previous, current = before[kid], after[kid]
        lines.append("| " + " | ".join((
            kid, previous["current_document_path"], current["current_document_path"],
            previous["current_document_sha256"], current["current_document_sha256"])) + " |")
    lines += [
        "", "15 项均保持 review/pending_review/internal，另 748 项逐字段不变。"
        "763 个稳定 ID、93 active / 658 review / 12 deprecated、80 项 internal 已发布、"
        "13 项 confidential 本地保留及既有风险标记均不变。", "",
        "## 使用边界", "",
        "本轮仅修正当前版本中的错误状态措辞、假来源指针或无依据的固定阈值；"
        "不代表整文来源、权利、隐私或现时适用性已获负责人核验。"
        "这 15 项不因换版而激活、外发、送 Provider 或写入向量。", "",
        f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} "
        f"last_verified_at={generated_at} authority_scope=project-governance-derived-ledger "
        f"source_hash={prior.sha256(json_bytes)} freshness_status=current "
        f"supersedes={OLD_JSON.name} superseded_by=none -->", "",
    ]
    return "\n".join(lines).encode("utf-8")


def refresh(root: Path, generated_at: str, apply: bool,
            verify_existing: bool = False) -> dict:
    root = root.resolve()
    require(root.is_dir() and not root.is_symlink(), "project_root_missing")
    moment = datetime.fromisoformat(generated_at)
    require(moment.tzinfo is not None and moment.astimezone(
        ZoneInfo("Asia/Shanghai")).date().isoformat() == BUSINESS_DATE,
        "business_date_drift")
    require(not (apply and verify_existing), "mode_conflict")
    old_json = file(root, OLD_JSON)
    old_md = file(root, OLD_MD)
    require(prior.sha256(old_json.read_bytes()) == OLD_JSON_SHA
            and prior.sha256(old_md.read_bytes()) == OLD_MD_SHA, "old_ledger_sha_drift")
    old = json.loads(old_json.read_text(encoding="utf-8"))
    prior.verify_old_digest(old)
    require(old["ledger_digest"] == OLD_DIGEST
            and OLD_DIGEST in old_md.read_text(encoding="utf-8"), "old_ledger_digest_drift")
    targets, manifest = targets_from_manifest(root)
    current_inputs = {rel: prior.sha256(file(root, Path(rel)).read_bytes())
                      for rel in old["source_inputs_sha256"]}
    changed_inputs = {Path(rel).name for rel, value in current_inputs.items()
                      if value != old["source_inputs_sha256"][rel]}
    require(changed_inputs == CHANGED_INPUTS, "source_input_delta_drift")
    catalog = prior.verify_current_catalog(root / "knowledge-retrieval", BUSINESS_DATE)
    require(catalog["document_count"] == 763 and catalog["source_count"] == 853,
            "catalog_count_drift")
    records, changed = reconcile(old, catalog, root, targets)
    publish = json.loads(file(root, Path(
        "knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json"))
                         .read_text(encoding="utf-8"))
    prior.verify_summary(old["summary"], records, publish)
    new = deepcopy(old)
    new["records"] = records
    new["generated_at"] = generated_at
    new["source_inputs_sha256"] = current_inputs
    new.pop("ledger_digest")
    new["ledger_digest"] = prior.sha256(prior.canonical(new))
    json_bytes = prior.pretty(new)
    md_bytes = markdown(old, new, changed, json_bytes, generated_at)
    out_json, out_md = root / NEW_JSON, root / NEW_MD
    if verify_existing:
        require(file(root, NEW_JSON).read_bytes() == json_bytes
                and file(root, NEW_MD).read_bytes() == md_bytes,
                "existing_output_drift")
    elif apply:
        require(not out_json.exists() and not out_md.exists(), "output_exists")
        require(targets_from_manifest(root)[0] == targets, "manifest_prestate_changed")
        require(prior.verify_current_catalog(root / "knowledge-retrieval",
                                             BUSINESS_DATE) == catalog,
                "catalog_changed_before_write")
        prior.write_new_pair(out_json, json_bytes, out_md, md_bytes)
    return {"ok": True, "mode": "verify_existing" if verify_existing else
            "apply" if apply else "dry_run", "changed_ids": changed,
            "unchanged_ids": 763 - len(changed), "new_digest": new["ledger_digest"],
            "json_sha256": prior.sha256(json_bytes),
            "md_sha256": prior.sha256(md_bytes),
            "manifest_sha256": prior.sha256(file(root, MANIFEST).read_bytes()),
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
