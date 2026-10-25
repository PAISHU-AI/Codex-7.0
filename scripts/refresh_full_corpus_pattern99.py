#!/usr/bin/env python3
"""Refresh r20 after the exact pattern99 review-only Markdown revision."""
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
OLD_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r19__20260929.json"
OLD_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r19__20260929.md"
NEW_JSON = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r20__20260929.json"
NEW_MD = GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r20__20260929.md"
MANIFEST = GLOBAL / "REVIEW658_PATTERN99_REVISION_PRESTATE__20260929.json"
OLD_JSON_SHA = "sha256:cda99791b3b9430723448831980b1ed76873db2d84d8004c0445c1f01e579c6b"
OLD_MD_SHA = "sha256:30eeeaa046741779ffed50cc9aa6ce3c7fb3e9683eab48adcabfdd4389b2a077"
OLD_DIGEST = "sha256:f7ab8642649c1ecb7e1715ff2a4d44798b47aa8c489bc423a4b83ba1317ede1f"
MANIFEST_SHA = "sha256:1a1d18be9837f7285192830b712669bf781a332d4c8e48b33518cc17b26e0ca7"
DATE = "2026-09-29"
EXPECTED_COUNT = 99
OLD_LABEL = "r19"
NEW_LABEL = "r20"
BATCH_SENTENCE = "99 项仅将已通过本地敏感邻域筛查的来源转写整理成一条历史命题；"


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def refresh(root: Path, generated_at: str, apply: bool,
            verify_existing: bool = False) -> dict:
    root = root.resolve()
    require(root.is_dir() and not root.is_symlink(), "project_root_missing")
    moment = datetime.fromisoformat(generated_at)
    require(moment.tzinfo is not None and moment.astimezone(
        ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
        "business_date_drift")
    require(not (apply and verify_existing), "mode_conflict")
    old_bytes = prior.file(root, OLD_JSON).read_bytes()
    old_md_bytes = prior.file(root, OLD_MD).read_bytes()
    require(ledger.sha256(old_bytes) == OLD_JSON_SHA and
            ledger.sha256(old_md_bytes) == OLD_MD_SHA, "r19_sha_drift")
    old = json.loads(old_bytes)
    ledger.verify_old_digest(old)
    require(old["ledger_digest"] == OLD_DIGEST and
            OLD_DIGEST in old_md_bytes.decode("utf-8"), "r19_digest_drift")
    manifest_bytes = prior.file(root, MANIFEST).read_bytes()
    require(ledger.sha256(manifest_bytes) == MANIFEST_SHA, "manifest_sha_drift")
    manifest = json.loads(manifest_bytes)
    require(manifest.get("business_date") == DATE and
            len(manifest.get("items", [])) == EXPECTED_COUNT,
            "manifest_scope_drift")
    targets = {}
    for item in manifest["items"]:
        kid = item["knowledge_id"]
        require(kid not in targets and set(item) == {
            "knowledge_id", "asset_path", "old_file", "new_file"},
            "manifest_item_drift:" + kid)
        asset = item["asset_path"]
        old_rel = asset + "/" + item["old_file"]
        new_rel = asset + "/" + item["new_file"]
        require(item["old_file"].startswith("10_知识文档_KB/") and
                item["new_file"].startswith("10_知识文档_KB/") and
                item["new_file"].endswith("__20260929.md") and
                old_rel != new_rel, "manifest_path_drift:" + kid)
        for rel in (old_rel, new_rel):
            require(manifest["sha256"].get(rel) == ledger.sha256(
                prior.file(root, Path("knowledge-retrieval") / rel).read_bytes()),
                "document_sha_drift:" + kid + ":" + rel)
        targets[kid] = {"asset": asset, "old": old_rel, "new": new_rel,
                        "old_sha": manifest["sha256"][old_rel],
                        "new_sha": manifest["sha256"][new_rel]}
    require(len(targets) == EXPECTED_COUNT, "target_count_drift")
    current_inputs = {rel: ledger.sha256(prior.file(root, Path(rel)).read_bytes())
                      for rel in old["source_inputs_sha256"]}
    changed_inputs = {Path(rel).name for rel, value in current_inputs.items()
                      if value != old["source_inputs_sha256"][rel]}
    require(changed_inputs == prior.CHANGED_INPUTS, "source_input_delta_drift")
    catalog = ledger.verify_current_catalog(root / "knowledge-retrieval", DATE)
    require(catalog["document_count"] == 763 and catalog["source_count"] == 853,
            "catalog_population_drift")
    records, changed = prior.reconcile(old, catalog, root, targets)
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
        f"# PAISHU 全库 763 个当前知识 ID 的处置台账 {NEW_LABEL}", "",
        f"- 生成时间：{generated_at}；负责人：PAISHU。",
        f"- {OLD_LABEL} 真 SHA {OLD_JSON_SHA}、摘要 {OLD_DIGEST}，原字节保留。",
        f"- {NEW_LABEL} JSON 真 SHA {ledger.sha256(json_bytes)}、摘要 {new['ledger_digest']}。",
        f"- 依据 {MANIFEST.name} 真 SHA {MANIFEST_SHA}，精确换版 {EXPECTED_COUNT} 个 review/internal ID。", "",
        "## 当前知识版本路径变化", "",
        "| knowledge_id | 旧路径 | 新路径 | 旧 SHA-256 | 新 SHA-256 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for kid in changed:
        a, b = before[kid], after[kid]
        lines.append("| " + " | ".join((kid, a["current_document_path"],
            b["current_document_path"], a["current_document_sha256"],
            b["current_document_sha256"])) + " |")
    lines += [
        "", BATCH_SENTENCE +
        f"另 {763 - EXPECTED_COUNT}/{763 - EXPECTED_COUNT} 个稳定 ID 记录逐字段不变。状态仍为 93 active / 658 review / "
        "12 deprecated；SOURCE 853、活动向量 80 不变。", "",
        f"{EXPECTED_COUNT} 项 last_verified_at 仍为 null，未确认整文、历史原 PDF 同版、第三方再用权利、"
        "完整隐私或现时适用性。旧版转写及登记 SOURCE 保留原字节。", "",
        f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} "
        f"last_verified_at={generated_at} authority_scope=project-governance-derived-ledger "
        f"source_hash={ledger.sha256(json_bytes)} freshness_status=current "
        f"supersedes={OLD_JSON.name} superseded_by=none -->", "",
    ]
    md_bytes = "\n".join(lines).encode("utf-8")
    if verify_existing:
        require(prior.file(root, NEW_JSON).read_bytes() == json_bytes and
                prior.file(root, NEW_MD).read_bytes() == md_bytes,
                "r20_existing_drift")
    elif apply:
        require(not (root / NEW_JSON).exists() and not (root / NEW_MD).exists(),
                "r20_output_exists")
        require(ledger.verify_current_catalog(root / "knowledge-retrieval", DATE) == catalog,
                "catalog_changed_before_write")
        ledger.write_new_pair(root / NEW_JSON, json_bytes,
                              root / NEW_MD, md_bytes)
    return {"ok": True, "mode": "verify_existing" if verify_existing else
            "apply" if apply else "dry_run", "changed_count": len(changed),
            "unchanged_count": 763 - len(changed),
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
