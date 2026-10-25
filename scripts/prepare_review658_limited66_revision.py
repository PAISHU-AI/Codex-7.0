#!/usr/bin/env python3
"""Prepare 66 source-bounded review cards without changing current status.

The source triage is evidence only. This script creates new version candidates
and an exact-prestate manifest; the separate batch engine switches indexes.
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


DATE = "2026-09-28"
GLOBAL = "10_GOVERNANCE/global-markdown-first-catalog/"
LEDGER = GLOBAL + "FULL_CORPUS_DISPOSITION_LEDGER__r17__20260928.json"
LEDGER_SHA = "sha256:710858cbf157278b4f3eeafc4e31728d1a6d91eaf0b9dca61ee567a1df03c50c"
TRIAGE = GLOBAL + "review658-semantic-triage/REVIEW658_DIRECT_PREFIX_SEMANTIC_TRIAGE__20260928.json"
TRIAGE_SHA = "sha256:97a03a89240318e76f524418e225d054986845d335ea2e38f8c40cec9f188f0d"
QUEUE = GLOBAL + "REVIEW658_SINGLE_PASS_TASK_QUEUE__r02__20260928.json"
QUEUE_SHA = "sha256:4b9c346bd8fefec5d9f2a0d383fb2c9c9c1a42a22e86b4440457424106743fcd"
FORMAT = GLOBAL + "REVIEW658_CORE_FORMAT_AUDIT__20260928.json"
FORMAT_SHA = "sha256:7e4e4621a7bb9a63217bd894d7300ef1ae784eecc4257b322a744adab4527c95"
MANIFEST = GLOBAL + "REVIEW658_LIMITED66_REVISION_PRESTATE__20260928.json"
ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
CONTACT = re.compile(r"@|\b1[3-9]\d{9}\b|微信|扫码|联系方式|电话号码|电子邮箱")
LOCATOR = re.compile(r"^(SRC-[A-Z0-9-]+):L(\d+)-L(\d+)$")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def safe_line(value: object, field: str) -> str:
    require(isinstance(value, str) and value.strip() and "\n" not in value
            and "\r" not in value and "<" not in value and ">" not in value
            and not CONTACT.search(value), "unsafe_or_empty_" + field)
    return value.strip()


def card(old_text: str, meta: dict[str, str], old_rel: str,
         claim: dict, source_sha: str) -> bytes:
    require(meta["version"] == "1.0" and meta["status"] == "review"
            and meta["freshness_status"] == "pending_review"
            and meta["access_tier"] == "internal"
            and meta["owner"] == "PAISHU"
            and meta["last_verified_at"] == "null",
            "old_review_metadata_drift:" + meta["knowledge_id"])
    require(old_text.startswith("---\n") and "\n---\n" in old_text,
            "old_frontmatter_missing:" + meta["knowledge_id"])
    front = old_text.split("\n---\n", 1)[0] + "\n---\n"
    for field, value in (("version", "1.1"), ("generated_at", DATE),
                         ("updated_at", DATE), ("supersedes", old_rel)):
        front, changed = re.subn(rf"^{field}: .*$", f'{field}: "{value}"',
                                 front, count=1, flags=re.MULTILINE)
        require(changed == 1, "frontmatter_field_drift:" + field)
    paraphrase = safe_line(claim["short_claim_paraphrase"], "claim")
    historical_scope = safe_line(claim["historical_scope"], "historical_scope")
    locator = safe_line(claim["source_line_locator"], "source_locator")
    source_id = claim["source_id"]
    if claim["suggested_disposition"] == "no_retain":
        core = (
            f"- 登记转写 {locator} 显示：{paraphrase}。这只支持局部占位片段的"
            "`no_retain` 建议，不裁定整份来源或正式知识可删除。\n"
            "- 当前未从该片段提炼出可用于健康、营养或医疗判断的可靠命题。"
        )
    else:
        require(claim["suggested_disposition"] == "unknown",
                "unexpected_disposition:" + meta["knowledge_id"])
        core = (
            f"- 登记转写 {locator} 的有限历史陈述或作者判断：{paraphrase}。"
            "此句只作为报告当时口径的内部检索线索，尚未由第一方原版或现时资料独立核验。"
        )
    body = (
        f"# {meta['title']}\n\n"
        "## Applicable scope\n\n"
        f"- {historical_scope}。本版只整理一个可定位的局部命题或占位片段，"
        "不代表原报告整文、图表、数字或 2026 年适用性通过。\n"
        "- 仍为 `review/pending_review/internal`，`last_verified_at=null`；"
        "旧版转写及登记 SOURCE 原字节保留。\n\n"
        "## Core knowledge\n\n"
        f"{core}\n\n"
        "## Evidence and source mapping\n\n"
        f"- 登记 SOURCE：`{source_id}`；现存来源 SHA-256：`{source_sha}`。\n"
        f"- 局部定位：`{locator}`；只验该短段与现行 MD 中相同的登记转写，"
        "不声称已回看历史原 PDF 的物理页、图表或版次。\n"
        "- 其他登记来源若有，未因本版的一条局部证据自动获得语义验收。\n\n"
        "## Conflicts, uncertainty, and missing information\n\n"
        "- 历史原件同版、OCR 正确性、发布者及统计/监管口径仍可能待核；"
        "不能把转写的真实 SHA-256 当作已删除原件的字节证明。\n"
        "- 当前适用性、第三方转载或商用复用权、完整隐私放行和 PAISHU 对具体版本的正式接受均未建立。\n\n"
        "## Usage boundary\n\n"
        "- 仅供本地授权复核；不得作为现行医疗、法律、投资或政策建议，"
        "不得进入活动检索、Provider、向量或对外发布。\n\n"
        "## Review record\n\n"
        "- 2026-09-28：完成登记转写的上述有限行位和命题整理。"
        "不刷新来源及现时适用性的负责人核验日期。\n\n"
        "<!-- PAISHU_META updated_at=2026-09-28 last_verified_at=null "
        "authority_scope=project-knowledge source_hash=" + source_sha +
        " freshness_status=pending_review supersedes=" + old_rel +
        " superseded_by=none -->\n"
    )
    return (front + "\n" + body).encode("utf-8")


def prepare(root: Path, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
            "business_date_changed")
    root = root.resolve()
    require(root.is_dir() and not root.is_symlink(), "knowledge_root_missing")
    for rel, expected in ((LEDGER, LEDGER_SHA), (TRIAGE, TRIAGE_SHA),
                          (QUEUE, QUEUE_SHA), (FORMAT, FORMAT_SHA)):
        require(ledger.sha256(batch.regular(root / rel)) == expected,
                "frozen_input_drift:" + rel)
    current = {r["knowledge_id"]: r for r in json.loads(
        batch.regular(root / (GLOBAL + "catalog.json")))["documents"]}
    prior = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / LEDGER))["records"]}
    triage = json.loads(batch.regular(root / TRIAGE))
    claims = triage["reviewed_records"]
    require(len(claims) == 66 and len({c["knowledge_id"] for c in claims}) == 66,
            "selected_66_drift")
    queue = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / QUEUE))["records"]}
    fmt = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / FORMAT))["records"]}
    source_rows = batch.table_rows(root / ASSET / validator.GOVERNANCE_DIR /
                                   "SOURCE_INDEX.md", "SOURCE_INDEX.md")
    outputs: dict[str, bytes] = {}
    items = []
    source_paths: set[str] = set()
    for claim in sorted(claims, key=lambda c: c["knowledge_id"]):
        kid = claim["knowledge_id"]
        require(kid in prior and kid in current and kid in queue and kid in fmt
                and prior[kid]["status"] == queue[kid]["status"] == "review"
                and current[kid]["access_tier"] == "internal"
                and fmt[kid]["format_signal"] == "direct_source_yaml_prefix"
                and claim["whole_document_reviewed"] is False
                and claim["activation_ready"] is False,
                "selection_scope_drift:" + kid)
        old_full = current[kid]["document_path"]
        require(old_full == prior[kid]["current_document_path"]
                and old_full == claim["current_md_path"].removeprefix("knowledge-retrieval/")
                and old_full.startswith(ASSET + "/10_知识文档_KB/")
                and old_full.endswith("__20260917.md")
                and not queue[kid]["prior_local_only_stop"],
                "current_document_drift:" + kid)
        old_bytes = batch.regular(root / old_full)
        require(ledger.sha256(old_bytes) == prior[kid]["current_document_sha256"]
                == claim["current_md_sha256"], "old_md_sha_drift:" + kid)
        meta = validator.parse_frontmatter(root / old_full)
        require(meta["knowledge_id"] == meta["id"] == kid and
                validator.split_values(meta["source_ids"]) == current[kid]["source_ids"]
                and meta["source_ref"] == current[kid]["source_ref"],
                "metadata_lineage_drift:" + kid)
        locator = LOCATOR.fullmatch(claim["source_line_locator"])
        require(locator is not None and locator.group(1) == claim["source_id"],
                "source_locator_drift:" + kid)
        for sid in current[kid]["source_ids"]:
            source_row = batch.one(source_rows, source_id=sid)
            source_full = ASSET + "/" + source_row["relative_path"]
            source_bytes = batch.regular(root / source_full)
            require(source_row["sha256"] == ledger.sha256(source_bytes)
                    and source_row["access_tier"] == "internal"
                    and kid in validator.split_values(source_row["linked_knowledge_ids"]),
                    "registered_source_drift:" + kid + ":" + sid)
            source_paths.add(source_full)
            if sid == claim["source_id"]:
                require(claim["source_path"].removeprefix("knowledge-retrieval/") == source_full
                        and claim["source_sha256"] == source_row["sha256"],
                        "reviewed_source_drift:" + kid)
                lines = source_bytes.decode("utf-8").splitlines()
                start, end = int(locator.group(2)), int(locator.group(3))
                require(0 < start <= end <= len(lines) and
                        "\n".join(lines[start - 1:end]) in old_bytes.decode("utf-8"),
                        "source_line_not_in_old_md:" + kid)
        old_rel = Path(old_full).relative_to(ASSET).as_posix()
        new_rel = old_rel.replace("__20260917.md", "__20260928.md")
        new_full = ASSET + "/" + new_rel
        require(not (root / new_full).exists(), "new_file_occupied:" + kid)
        outputs[new_full] = card(old_bytes.decode("utf-8"), meta, old_rel,
                                 claim, claim["source_sha256"])
        items.append({"knowledge_id": kid, "asset_path": ASSET,
                      "old_file": old_rel, "new_file": new_rel})
    required = {batch.MARKER, *(batch.GLOBAL + "/" + name for name in batch.OUTPUTS)}
    required.update(source_paths)
    required.update(ASSET + "/" + validator.GOVERNANCE_DIR + "/" + name
                    for name in batch.INDEXES)
    for item in items:
        required.add(item["asset_path"] + "/" + item["old_file"])
        required.add(item["asset_path"] + "/" + item["new_file"])
    hashes = {}
    for rel in sorted(required):
        data = outputs[rel] if rel in outputs else batch.regular(batch.ensure_parents(root, rel))
        hashes[rel] = "sha256:" + batch.sha(data)
    manifest = {"schema_version": batch.SCHEMA, "business_date": DATE,
                "items": items, "sha256": hashes}
    payload = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    result = {"ok": True, "mode": "apply" if apply else "dry_run",
              "selected": len(items), "new_md_candidates": len(outputs),
              "unique_registered_sources": len(source_paths),
              "manifest_sha256": ledger.sha256(payload)}
    if not apply:
        return result
    created: list[Path] = []
    try:
        for rel, data in sorted(outputs.items()):
            path = root / rel
            with path.open("xb") as stream:
                created.append(path)
                stream.write(data)
        path = root / MANIFEST
        with path.open("xb") as stream:
            created.append(path)
            stream.write(payload)
    except Exception:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.root, args.apply), ensure_ascii=False, indent=2))
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
