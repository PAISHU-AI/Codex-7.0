#!/usr/bin/env python3
"""Prepare 50 tightly attributed review cards from the accepted safe119 evidence.

This creates new Markdown candidates and an exact-prestate manifest only. The
separate review batch engine performs the index switch after its own preflight.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_review_revision_batch as batch
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator
from scripts.prepare_review658_limited66_revision import CONTACT, LOCATOR, safe_line


GLOBAL = "10_GOVERNANCE/global-markdown-first-catalog/"
ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
LEDGER = GLOBAL + "FULL_CORPUS_DISPOSITION_LEDGER__r18__20260928.json"
LEDGER_SHA = "sha256:1e45077edcd2b77f36bec12db7fc6633387c9ab0387d9393beb965bf44162c7c"
QUEUE = GLOBAL + "REVIEW658_SINGLE_PASS_TASK_QUEUE__r03__20260928.json"
QUEUE_SHA = "sha256:7d6476e77e670058344e1e08490941756c4a58467692977ec7af625c975bb8bf"
FORMAT = GLOBAL + "REVIEW658_CORE_FORMAT_AUDIT__r02__20260928.json"
FORMAT_SHA = "sha256:29a2c0b5cc362b5771cda50253357dd748051d058d394bac1a942fe4327c5cf0"
TRIAGE = GLOBAL + "review658-semantic-triage/REVIEW658_SAFE119_SEMANTIC_TRIAGE__r02__20260928.json"
TRIAGE_SHA = "sha256:2f70961ccdf45ae2a336960b4a976bd15137ea384dd250ba8e22e991c9d2a221"


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def card(old_text: str, meta: dict[str, str], old_rel: str,
         claim: dict, source_sha: str, business_date: str) -> bytes:
    kid = meta["knowledge_id"]
    require(meta["version"] == "1.0" and meta["status"] == "review" and
            meta["freshness_status"] == "pending_review" and
            meta["access_tier"] == "internal" and meta["owner"] == "PAISHU" and
            meta["last_verified_at"] == "null", "old_metadata_drift:" + kid)
    require(old_text.startswith("---\n") and "\n---\n" in old_text,
            "old_frontmatter_missing:" + kid)
    front = old_text.split("\n---\n", 1)[0] + "\n---\n"
    for field, value in (("version", "1.1"), ("generated_at", business_date),
                         ("updated_at", business_date), ("supersedes", old_rel)):
        front, count = re.subn(rf"^{field}: .*$", f'{field}: "{value}"',
                               front, count=1, flags=re.MULTILINE)
        require(count == 1, "frontmatter_field_drift:" + field + ":" + kid)
    paraphrase = safe_line(claim["short_claim_paraphrase"], "claim")
    scope = safe_line(claim["historical_scope"], "scope")
    locator = safe_line(claim["source_line_locator"], "locator")
    limits = [safe_line(x, "limit") for x in claim["rights_privacy_original_limits"]
              if isinstance(x, str) and x not in {
                  "local_internal_review_only",
                  "commercial_or_external_republication_rights_not_confirmed",
                  "basic_scan_no_pattern_is_not_privacy_clearance",
                  "historical_original_pdf_same_version_not_established"}]
    detail = "；".join(limits) if limits else "原件同版和细节仍待核"
    require(not CONTACT.search(detail), "contact_detail_risk:" + kid)
    body = (
        f"# {meta['title']}\n\n"
        "## Applicable scope\n\n"
        f"- {scope}。本版仅组织一条可定位的历史材料陈述，不代表整份报告、图表、数字或现时适用性通过。\n"
        "- 保持 `review/pending_review/internal`、`last_verified_at=null`；旧版转写及登记 SOURCE 原字节保留。\n\n"
        "## Core knowledge\n\n"
        f"- 登记转写 {locator} 的作者当时陈述或转引：{paraphrase}。"
        "此句只供本地定位，未经第一方原版及现时材料独立核验，不得转为当下事实。\n\n"
        "## Evidence and source mapping\n\n"
        f"- 登记 SOURCE：`{claim['source_id']}`；现存来源 SHA-256：`{source_sha}`。\n"
        f"- 局部定位：`{locator}`；核对了登记转写行位与旧 MD 对应文本；"
        "未复得历史原 PDF 的物理页、图表或同版字节。\n\n"
        "## Conflicts, uncertainty, and missing information\n\n"
        f"- 本条特有限制：{detail}。\n"
        "- 原件同版、完整隐私、第三方再用权利、当前适用性与 PAISHU 正式接受仍待核；"
        "基础模式扫描未命中不等于隐私放行。\n\n"
        "## Usage boundary\n\n"
        "- 仅供本地授权复核，不得作为现行医疗、金融、法律或政策建议，"
        "不得进入活动检索、Provider、向量或对外发布。\n\n"
        "## Review record\n\n"
        f"- {business_date}：仅完成上述有限 SOURCE 行位和历史命题整理，"
        "不刷新负责人对来源及现时适用性的核验日期。\n\n"
        f"<!-- PAISHU_META updated_at={business_date} last_verified_at=null "
        f"authority_scope=project-knowledge source_hash={source_sha} "
        f"freshness_status=pending_review supersedes={old_rel} "
        "superseded_by=none -->\n"
    )
    return (front + "\n" + body).encode("utf-8")


def prepare(root: Path, business_date: str, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == business_date,
            "business_date_changed")
    stamp = business_date.replace("-", "")
    root = root.resolve()
    require(root.is_dir() and not root.is_symlink(), "knowledge_root_missing")
    for rel, expected in ((LEDGER, LEDGER_SHA), (QUEUE, QUEUE_SHA),
                          (FORMAT, FORMAT_SHA), (TRIAGE, TRIAGE_SHA)):
        require(ledger.sha256(batch.regular(root / rel)) == expected,
                "frozen_input_drift:" + rel)
    current = {r["knowledge_id"]: r for r in json.loads(
        batch.regular(root / (GLOBAL + "catalog.json")))["documents"]}
    prior = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / LEDGER))["records"]}
    queue = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / QUEUE))["records"]}
    fmt = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / FORMAT))["records"]}
    triage = json.loads(batch.regular(root / TRIAGE))
    claims = triage["reviewed_records"]
    require(len(claims) == len({c["knowledge_id"] for c in claims}) == 50,
            "accepted_50_drift")
    require(len(triage["unreviewed_records"]) == 69 and
            len(triage["all_target_knowledge_ids"]) == 119,
            "triage_119_drift")
    source_rows = batch.table_rows(root / ASSET / validator.GOVERNANCE_DIR /
                                   "SOURCE_INDEX.md", "SOURCE_INDEX.md")
    outputs: dict[str, bytes] = {}
    items = []
    source_paths: set[str] = set()
    for claim in sorted(claims, key=lambda c: c["knowledge_id"]):
        kid = claim["knowledge_id"]
        require(kid in current and kid in prior and kid in queue and kid in fmt and
                prior[kid]["status"] == queue[kid]["status"] == "review" and
                current[kid]["access_tier"] == "internal" and
                fmt[kid]["format_signal"] == "direct_source_yaml_prefix" and
                not queue[kid]["current_third_party_insert_flagged"] and
                claim["whole_document_reviewed"] is False and
                claim["activation_ready"] is False and
                claim["suggested_disposition"] == "unknown",
                "selection_scope_drift:" + kid)
        old_full = current[kid]["document_path"]
        require(old_full == prior[kid]["current_document_path"] ==
                claim["current_md_path"].removeprefix("knowledge-retrieval/") and
                old_full.startswith(ASSET + "/10_知识文档_KB/") and
                old_full.endswith("__20260917.md") and
                not queue[kid]["prior_local_only_stop"],
                "current_document_drift:" + kid)
        old_bytes = batch.regular(root / old_full)
        require(ledger.sha256(old_bytes) == prior[kid]["current_document_sha256"] ==
                claim["current_md_sha256"], "old_md_sha_drift:" + kid)
        meta = validator.parse_frontmatter(root / old_full)
        require(meta["knowledge_id"] == meta["id"] == kid and
                validator.split_values(meta["source_ids"]) == current[kid]["source_ids"] and
                meta["source_ref"] == current[kid]["source_ref"],
                "metadata_lineage_drift:" + kid)
        locator = LOCATOR.fullmatch(claim["source_line_locator"])
        require(locator is not None and locator.group(1) == claim["source_id"],
                "source_locator_drift:" + kid)
        for sid in current[kid]["source_ids"]:
            source_row = batch.one(source_rows, source_id=sid)
            source_full = ASSET + "/" + source_row["relative_path"]
            source_bytes = batch.regular(root / source_full)
            require(source_row["sha256"] == ledger.sha256(source_bytes) and
                    source_row["access_tier"] == "internal" and
                    kid in validator.split_values(source_row["linked_knowledge_ids"]),
                    "registered_source_drift:" + kid + ":" + sid)
            source_paths.add(source_full)
            if sid == claim["source_id"]:
                require(claim["source_path"].removeprefix("knowledge-retrieval/") == source_full and
                        claim["source_sha256"] == source_row["sha256"],
                        "reviewed_source_drift:" + kid)
                lines = source_bytes.decode("utf-8").splitlines()
                start, end = int(locator.group(2)), int(locator.group(3))
                require(0 < start <= end <= len(lines) and
                        "\n".join(lines[start-1:end]) in old_bytes.decode("utf-8"),
                        "source_line_not_in_old_md:" + kid)
        old_rel = Path(old_full).relative_to(ASSET).as_posix()
        new_rel = old_rel.replace("__20260917.md", f"__{stamp}.md")
        new_full = ASSET + "/" + new_rel
        require(not (root / new_full).exists(), "new_file_occupied:" + kid)
        outputs[new_full] = card(old_bytes.decode("utf-8"), meta, old_rel,
                                 claim, claim["source_sha256"], business_date)
        items.append({"knowledge_id": kid, "asset_path": ASSET,
                      "old_file": old_rel, "new_file": new_rel})
    required = {batch.MARKER, *(batch.GLOBAL + "/" + name for name in batch.OUTPUTS)}
    required.update(source_paths)
    required.update(ASSET + "/" + validator.GOVERNANCE_DIR + "/" + name
                    for name in batch.INDEXES)
    for item in items:
        required.add(item["asset_path"] + "/" + item["old_file"])
        required.add(item["asset_path"] + "/" + item["new_file"])
    hashes = {rel: "sha256:" + batch.sha(outputs[rel] if rel in outputs else
                                         batch.regular(batch.ensure_parents(root, rel)))
              for rel in sorted(required)}
    manifest = {"schema_version": batch.SCHEMA, "business_date": business_date,
                "items": items, "sha256": hashes}
    payload = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    result = {"ok": True, "mode": "apply" if apply else "dry_run",
              "selected": len(items), "new_md_candidates": len(outputs),
              "unique_registered_sources": len(source_paths),
              "manifest_sha256": ledger.sha256(payload)}
    if not apply:
        return result
    created: list[Path] = []
    manifest_path = root / (GLOBAL + f"REVIEW658_LIMITED50_REVISION_PRESTATE__{stamp}.json")
    try:
        for rel, data in sorted(outputs.items()):
            path = root / rel
            with path.open("xb") as stream:
                created.append(path)
                stream.write(data)
        with manifest_path.open("xb") as stream:
            created.append(manifest_path)
            stream.write(payload)
    except Exception:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--business-date", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.root, args.business_date, args.apply),
                         ensure_ascii=False, indent=2))
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
