#!/usr/bin/env python3
"""Prepare, finalize, and verify the health-report PDF source lifecycle.

This script never deletes source files.  It freezes the exact PDF inventory,
adds honest author/responsibility metadata to the converted Markdown, and
records the post-deletion hash-only evidence state after an independently
authorized implementation owner supplies a deletion receipt.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT / "knowledge-retrieval/06_RESEARCH/health-industry-reports-2026"
REPORTS = ROOT / "kb/reports"
SOURCE = ROOT / "source"
REGISTER = SOURCE / "source-attribution-register.csv"
AUDIT = SOURCE / "source-attribution-audit.json"
LEDGER = SOURCE / "pdf-source-deletion-ledger.json"
RECEIPT = SOURCE / "pdf-source-deletion-receipt.json"
PACKET = SOURCE / "pdf-source-records-lifecycle-packet.json"
STATE = SOURCE / "pdf-source-lifecycle-state.json"

ALLOWED_ROOTS = (
    Path("/Users/hinchamtsang/Downloads/行业文件/保健"),
    Path("/Users/hinchamtsang/Downloads/行业文件/功能性食品饮料"),
    Path("/Users/hinchamtsang/Downloads/行业文件/康养"),
    Path("/Users/hinchamtsang/Downloads/行业文件/养老"),
)
AUTHORIZATION_TEXT = (
    "确认删除541份原始PDF（3.915 GiB），接受失去原页、图表及OCR复核能力，"
    "并允许知识库改为仅保留Markdown与SHA-256存证。"
)
SOURCE_CARD_BEGIN = "<!-- PAISHU_SOURCE_CARD_BEGIN -->"
SOURCE_CARD_END = "<!-- PAISHU_SOURCE_CARD_END -->"
PDF_COUNT = 541
REPORT_COUNT = 559

LIFECYCLE_FIELDS = (
    "author",
    "author_type",
    "co_authors",
    "author_confidence",
    "author_evidence",
    "author_verification_status",
    "source_original_path",
    "source_availability",
    "source_retention_status",
    "source_deleted_at",
    "source_deletion_plan_sha256",
    "source_deletion_authorization",
    "source_evidence_tier",
    "source_evidence_limitations",
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def json_hash(payload: Any) -> str:
    encoded = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def atomic_write_text(path: Path, text: str) -> None:
    temporary = path.with_name(f".{path.name}.paishu-tmp")
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        stream.write(text)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def atomic_write_json(path: Path, payload: Any) -> None:
    atomic_write_text(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def decode_scalar(raw: str) -> Any:
    raw = raw.strip()
    if raw == "null":
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.strip('"')


def yaml_value(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, (bool, int, float, list, dict)):
        return json.dumps(value, ensure_ascii=False)
    return json.dumps(str(value), ensure_ascii=False)


def parse_markdown(path: Path) -> tuple[list[str], dict[str, Any], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError(f"invalid frontmatter: {path}")
    end = text.find("\n---\n", 4)
    lines = text[4:end].splitlines()
    data: dict[str, Any] = {}
    for line in lines:
        match = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if match:
            data[match.group(1)] = decode_scalar(match.group(2))
    return lines, data, text[end + 5 :]


def replace_frontmatter_fields(lines: list[str], updates: dict[str, Any]) -> list[str]:
    keys = set(updates)
    kept: list[str] = []
    for line in lines:
        match = re.match(r"^([A-Za-z0-9_]+):", line)
        if match and match.group(1) in keys:
            continue
        kept.append(line)
    for key, value in updates.items():
        kept.append(f"{key}: {yaml_value(value)}")
    return kept


def parse_json_list(raw: str | None) -> list[str]:
    if not raw:
        return []
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        return []
    return [str(item) for item in value] if isinstance(value, list) else []


def author_fields(row: dict[str, str]) -> dict[str, Any]:
    institution = (row.get("source_institution") or "").strip()
    if institution and institution != "待核验":
        return {
            "author": institution,
            "author_type": "corporate_responsibility_candidate",
            "co_authors": parse_json_list(row.get("co_publishers")),
            "author_confidence": row.get("attribution_confidence") or "unknown",
            "author_evidence": row.get("attribution_evidence") or "none",
            "author_verification_status": (
                "auto_mapped_from_source_institution_pending_human_review"
            ),
        }
    return {
        "author": "待核验",
        "author_type": "unknown",
        "co_authors": [],
        "author_confidence": "unknown",
        "author_evidence": "none",
        "author_verification_status": "pending_human_source_page_review",
    }


def within_allowed_root(path: Path) -> Path:
    absolute = Path(os.path.abspath(path))
    for root in ALLOWED_ROOTS:
        try:
            absolute.relative_to(root)
        except ValueError:
            continue
        return root
    raise ValueError(f"source path outside approved roots: {absolute}")


def reject_symlink_components(path: Path, root: Path) -> None:
    relative = path.relative_to(root)
    cursor = root
    for part in relative.parts:
        cursor = cursor / part
        info = os.lstat(cursor)
        if stat.S_ISLNK(info.st_mode):
            raise ValueError(f"symlink component rejected: {cursor}")


def load_register() -> tuple[list[str], list[dict[str, str]]]:
    with REGISTER.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        fields = list(reader.fieldnames or [])
    if len(rows) != REPORT_COUNT:
        raise ValueError(f"expected {REPORT_COUNT} register rows, found {len(rows)}")
    return fields, rows


def pdf_rows(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    selected = [row for row in rows if row.get("source_format", "").lower() == "pdf"]
    if len(selected) != PDF_COUNT:
        raise ValueError(f"expected {PDF_COUNT} PDF rows, found {len(selected)}")
    if len({row["source_path"] for row in selected}) != PDF_COUNT:
        raise ValueError("PDF source paths are not unique")
    if len({row["source_sha256"] for row in selected}) != PDF_COUNT:
        raise ValueError("PDF source hashes are not unique")
    return selected


def source_card(
    row: dict[str, str],
    authors: dict[str, Any],
    availability: str,
    plan_sha256: str,
    deleted_at: str | None,
) -> str:
    def safe(value: Any) -> str:
        return str(value if value not in (None, "") else "待核验").replace("`", "'")

    if availability == "deleted_by_owner_after_verified_markdown_conversion":
        status = (
            "本地原始 PDF 已按用户授权删除；当前仅保留 Markdown 转写、历史路径与 "
            "SHA-256，无法直接回看原页、图表或版式。"
        )
    else:
        status = "原始 PDF 已完成删除前冻结，等待当前计划的平台执行。"
    co_authors = authors["co_authors"]
    co_author_text = "、".join(co_authors) if co_authors else "无已识别共同责任机构"
    return "\n".join(
        [
            SOURCE_CARD_BEGIN,
            "## 来源与作者卡",
            f"- 作者／责任机构：`{safe(authors['author'])}`",
            f"- 作者类型：`{safe(authors['author_type'])}`；共同责任机构：{safe(co_author_text)}。",
            (
                f"- 作者证据：`{safe(authors['author_evidence'])}`；置信度："
                f"`{safe(authors['author_confidence'])}`；状态："
                f"`{safe(authors['author_verification_status'])}`。"
            ),
            f"- 发布机构：`{safe(row.get('publisher'))}`；发布平台：`{safe(row.get('source_platform'))}`。",
            f"- 发布年份：`{safe(row.get('publication_year'))}`。",
            f"- 原始文件名：`{safe(row.get('source_filename'))}`",
            f"- 原始文件 SHA-256：`{safe(row.get('source_sha256'))}`",
            f"- 删除计划 SHA-256：`{plan_sha256}`",
            f"- 原件状态：{status}",
            f"- 原件删除时间：`{safe(deleted_at)}`。" if deleted_at else "- 原件删除时间：尚未执行。",
            SOURCE_CARD_END,
        ]
    )


def replace_source_card(body: str, card: str, finalized: bool) -> str:
    pattern = re.compile(
        rf"\n?{re.escape(SOURCE_CARD_BEGIN)}.*?{re.escape(SOURCE_CARD_END)}\n?",
        re.S,
    )
    body = pattern.sub("\n", body)
    title = re.search(r"^# .+$", body, flags=re.M)
    if title:
        insert_at = title.end()
        body = body[:insert_at] + "\n\n" + card + body[insert_at:]
    else:
        body = card + "\n\n" + body
    if finalized:
        body = body.replace(
            "- 本文保留来源文本与图片 OCR 文本；OCR 结果可能存在字符误识别，关键数据应回看原件核验。",
            "- 本文保留来源文本与图片 OCR 文本；本地原始 PDF 已按用户授权删除，无法回看原页，关键数据须重新取得权威原报告后复核。",
        )
    return body


def write_markdown(
    path: Path,
    row: dict[str, str],
    plan_sha256: str,
    finalized: bool,
    deleted_at: str | None,
) -> str:
    lines, fm, body = parse_markdown(path)
    if fm.get("source_path") != row["source_path"]:
        raise ValueError(f"Markdown/register source path mismatch: {path}")
    if fm.get("source_sha256") != row["source_sha256"]:
        raise ValueError(f"Markdown/register source hash mismatch: {path}")
    authors = author_fields(row)
    if finalized:
        availability = "deleted_by_owner_after_verified_markdown_conversion"
        retention = "markdown_and_sha256_only"
        evidence_tier = "derivative_hash_only"
        limitations = [
            "original_page_unavailable",
            "chart_and_layout_reverification_unavailable",
            "ocr_correction_requires_source_reacquisition",
        ]
        source_ref = f"sha256:{row['source_sha256']}"
        review_status = "source_landed_hash_only_original_deleted_pending_semantic_review"
    else:
        availability = "available_pending_owner_authorized_deletion"
        retention = "pending_verified_deletion"
        evidence_tier = "primary_source_available"
        limitations = []
        source_ref = row["source_path"]
        review_status = "source_landed_author_enriched_pending_owner_authorized_pdf_deletion"
    updates = {
        "review_status": review_status,
        "source_ref": source_ref,
        **authors,
        "source_original_path": row["source_path"],
        "source_availability": availability,
        "source_retention_status": retention,
        "source_deleted_at": deleted_at,
        "source_deletion_plan_sha256": plan_sha256,
        "source_deletion_authorization": "explicit_user_confirmation_2026-08-11",
        "source_evidence_tier": evidence_tier,
        "source_evidence_limitations": limitations,
    }
    new_lines = replace_frontmatter_fields(lines, updates)
    card = source_card(row, authors, availability, plan_sha256, deleted_at)
    new_body = replace_source_card(body, card, finalized)
    atomic_write_text(path, "---\n" + "\n".join(new_lines) + "\n---\n" + new_body)
    return file_hash(path)


def register_fields(existing: list[str]) -> list[str]:
    fields = list(existing)
    author_fields_order = [
        "author",
        "author_type",
        "co_authors",
        "author_confidence",
        "author_evidence",
        "author_verification_status",
    ]
    lifecycle_fields_order = [
        "source_original_path",
        "source_availability",
        "source_retention_status",
        "source_deleted_at",
        "source_deletion_plan_sha256",
        "source_deletion_authorization",
        "source_evidence_tier",
        "source_evidence_limitations",
    ]
    for field in author_fields_order + lifecycle_fields_order:
        if field not in fields:
            fields.append(field)
    return fields


def update_register_rows(
    fields: list[str],
    rows: list[dict[str, str]],
    plan_sha256: str,
    finalized: bool,
    deleted_at: str | None,
) -> None:
    pdf_path_set = {row["source_path"] for row in pdf_rows(rows)}
    for row in rows:
        if row["source_path"] not in pdf_path_set:
            continue
        authors = author_fields(row)
        row.update({key: str(value) for key, value in authors.items() if key != "co_authors"})
        row["co_authors"] = json.dumps(authors["co_authors"], ensure_ascii=False)
        row["source_original_path"] = row["source_path"]
        row["source_availability"] = (
            "deleted_by_owner_after_verified_markdown_conversion"
            if finalized
            else "available_pending_owner_authorized_deletion"
        )
        row["source_retention_status"] = (
            "markdown_and_sha256_only" if finalized else "pending_verified_deletion"
        )
        row["source_deleted_at"] = deleted_at or ""
        row["source_deletion_plan_sha256"] = plan_sha256
        row["source_deletion_authorization"] = "explicit_user_confirmation_2026-08-11"
        row["source_evidence_tier"] = "derivative_hash_only" if finalized else "primary_source_available"
        row["source_evidence_limitations"] = json.dumps(
            [
                "original_page_unavailable",
                "chart_and_layout_reverification_unavailable",
                "ocr_correction_requires_source_reacquisition",
            ]
            if finalized
            else [],
            ensure_ascii=False,
        )
        markdown_path = ROOT / row["markdown_path"]
        row["markdown_sha256_after_enrichment"] = file_hash(markdown_path)

    output_fields = register_fields(fields)
    temporary = REGISTER.with_name(f".{REGISTER.name}.paishu-tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=output_fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in output_fields})
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, REGISTER)


def update_audit(rows: list[dict[str, str]], plan_sha256: str, finalized: bool) -> None:
    payload = json.loads(AUDIT.read_text(encoding="utf-8"))
    pdf = pdf_rows(rows)
    unknown = [row["markdown_path"] for row in pdf if row.get("author") == "待核验"]
    payload.update(
        {
            "schema_version": "paishu-health-source-attribution/v2",
            "generated_at": utc_now(),
            "pdf_author_field_count": len(pdf),
            "pdf_author_candidate_count": len(pdf) - len(unknown),
            "pdf_author_pending_review_count": len(unknown),
            "pdf_original_source_deleted_count": len(pdf) if finalized else 0,
            "pdf_original_source_pending_deletion_count": 0 if finalized else len(pdf),
            "pdf_source_deletion_plan_sha256": plan_sha256,
            "pdf_source_evidence_state": (
                "markdown_and_sha256_only" if finalized else "primary_source_available_pending_deletion"
            ),
        }
    )
    exceptions = payload.setdefault("exceptions", {})
    exceptions["unknown_author_pdf"] = unknown
    payload["register_sha256"] = file_hash(REGISTER)
    atomic_write_json(AUDIT, payload)


def replace_section(text: str, heading: str, replacement: str) -> str:
    pattern = re.compile(rf"\n{re.escape(heading)}\n.*?(?=\n## |\Z)", re.S)
    text = pattern.sub("", text)
    return text.rstrip() + "\n\n" + heading + "\n\n" + replacement.strip() + "\n"


def finalize_root_docs(plan_sha256: str, deleted_at: str, total_bytes: int) -> None:
    readme_path = ROOT / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    readme = readme.replace(
        "- OCR 是可检索转写，关键图表、数字与强监管表述需回看原页复核。\n- 原始文件保持在用户下载目录中只读；本资产不复制原始 5GB+ 文件。",
        "- OCR 是可检索转写；541 份原始 PDF 已按用户明确授权删除，关键图表、数字与强监管表述须重新取得权威原报告后复核。\n- 当前仅保留 Markdown 转写、历史原始路径、逐文件 SHA-256、删除计划与执行回执；18 份非 PDF 来源继续保留。",
    )
    readme = replace_section(
        readme,
        "## PDF 原件删除与哈希存证（2026-08-11）",
        f"""
- 已按用户计划绑定确认删除 541 份 canonical PDF，共 {total_bytes} 字节（约 {total_bytes / 1024 ** 3:.3f} GiB）。
- 删除计划 SHA-256：`{plan_sha256}`；执行时间：`{deleted_at}`。
- 作者字段采用“个人作者／团体责任机构候选／待核验”分层，不把发布平台直接冒充作者。
- 原件删除后，Markdown 仍保留标题、作者候选、机构、平台、年份、历史路径与 SHA-256；但不再具备原页、图表、版式和 OCR 纠错复核能力。
- 精确清单：`source/pdf-source-deletion-ledger.json`；执行回执：`source/pdf-source-deletion-receipt.json`；记录生命周期包：`source/pdf-source-records-lifecycle-packet.json`。
""",
    )
    atomic_write_text(readme_path, readme)

    governance_path = ROOT / "governance.md"
    governance = governance_path.read_text(encoding="utf-8")
    governance = governance.replace(
        "- 任何健康、诊疗、处方、保险、个人数据、广告及强监管判断必须使用原页来源并经人工专业复核。",
        "- 任何健康、诊疗、处方、保险、个人数据、广告及强监管判断必须重新取得权威原报告后复核；本地 541 份 PDF 原件已按用户明确授权删除。",
    )
    governance = replace_section(
        governance,
        "## 原件删除后的证据边界（2026-08-11）",
        f"""
- 当前 541 份 PDF 转写进入 `derivative_hash_only`：仅保留 Markdown、历史路径、SHA-256、来源卡、删除计划与回执。
- `author` 为个人作者或团体责任机构候选；凡无法从现有来源卡可靠确认者保持 `待核验`，不得据此宣称已完成人工书目核验。
- 删除计划 SHA-256 为 `{plan_sha256}`；任何未来重新取得的原件必须重新计算哈希并建立新的来源版本，不得静默覆盖现有存证。
- 原页、图表、版式和 OCR 纠错能力已失去；相关强结论不得由 hash-only Markdown 单独升级为 `active`。
- 18 份非 PDF 来源、193 个重复输入、9 个排除项和 4 个失败源不在本次删除范围内。
""",
    )
    atomic_write_text(governance_path, governance)

    metadata_path = ROOT / "metadata.yml"
    metadata = metadata_path.read_text(encoding="utf-8")
    now = utc_now()
    replacements = {
        "updated_at": now,
        "last_verified_at": now,
        "source_hash": f"pdf_deletion_plan_sha256:{plan_sha256}",
        "freshness_status": "current_hash_only_pdf_sources",
        "vector_projection": "stale_after_source_lifecycle_change_pending_explicit_provider_sync",
    }
    for key, value in replacements.items():
        line = f"{key}: {value}"
        if re.search(rf"^{re.escape(key)}:", metadata, flags=re.M):
            metadata = re.sub(rf"^{re.escape(key)}:.*$", line, metadata, flags=re.M)
        else:
            metadata = metadata.rstrip() + "\n" + line + "\n"
    atomic_write_text(metadata_path, metadata)


def build_inventory(rows: list[dict[str, str]]) -> tuple[list[dict[str, Any]], int]:
    entries: list[dict[str, Any]] = []
    total_bytes = 0
    for row in sorted(pdf_rows(rows), key=lambda item: item["source_path"]):
        path = Path(row["source_path"])
        root = within_allowed_root(path)
        reject_symlink_components(path, root)
        info = os.lstat(path)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError(f"source is not a regular file: {path}")
        actual_hash = file_hash(path)
        if actual_hash != row["source_sha256"]:
            raise ValueError(f"source hash drift: {path}")
        markdown_path = ROOT / row["markdown_path"]
        if not markdown_path.is_file():
            raise ValueError(f"Markdown missing: {markdown_path}")
        _, fm, _ = parse_markdown(markdown_path)
        if fm.get("source_path") != row["source_path"] or fm.get("source_sha256") != actual_hash:
            raise ValueError(f"Markdown source binding drift: {markdown_path}")
        entry = {
            "source_path": str(path),
            "source_root": str(root),
            "source_sha256": actual_hash,
            "source_size": info.st_size,
            "source_device": info.st_dev,
            "source_inode": info.st_ino,
            "source_mtime_ns": info.st_mtime_ns,
            "markdown_path": row["markdown_path"],
            "industry_bucket": row["industry_bucket"],
        }
        entries.append(entry)
        total_bytes += info.st_size
    return entries, total_bytes


def lifecycle_packet(plan_sha256: str, total_bytes: int) -> dict[str, Any]:
    return {
        "schema_version": "records-lifecycle/v1",
        "status": "authorized-handoff",
        "scope": {
            "inventory_id": f"health-pdf-source-delete:{plan_sha256[:16]}",
            "owner": "PAISHU",
            "jurisdiction": "user-controlled local research archive; PRC personal workspace",
            "effective_date": "2026-08-11",
            "source_systems": [str(root) for root in ALLOWED_ROOTS],
        },
        "execution": {"mode": "proposal-only", "remote_action_performed": False},
        "naming_policy": {
            "pattern": "historical source_filename retained in Markdown and ledger",
            "version_rule": "SHA-256 identifies the converted source version",
            "collision_rule": "541 canonical source paths and hashes must remain unique",
        },
        "record_classes": [
            {
                "id": "health-report-canonical-pdf-source",
                "name": "大健康行业报告 canonical PDF 原件",
                "business_owner": "PAISHU",
                "authoritative_copy": "Markdown derivative plus SHA-256 ledger after approved source destruction",
                "access_tier": "internal",
                "retention": {
                    "trigger": "verified Markdown conversion and explicit owner disposition confirmation",
                    "duration": 1,
                    "unit": "days",
                    "authority": "explicit user instruction dated 2026-08-11",
                    "review_status": "approved",
                },
            }
        ],
        "duplicate_candidates": [],
        "legal_holds": [],
        "disposition_proposals": [
            {
                "id": f"review-delete:{plan_sha256[:16]}",
                "record_class_id": "health-report-canonical-pdf-source",
                "action": "review-delete",
                "affected_count": PDF_COUNT,
                "evidence": f"{LEDGER.relative_to(ROOT)}; {total_bytes} bytes; user confirmation captured",
                "legal_hold_checked": True,
                "approval_status": "approved",
            }
        ],
        "permissions_plan": [],
        "gates": [
            {"name": "inventory", "status": "passed", "evidence": str(LEDGER.relative_to(ROOT))},
            {"name": "retention", "status": "passed", "evidence": "explicit owner disposition after verified conversion"},
            {"name": "holds", "status": "passed", "evidence": "scope is a user-controlled collection of external research copies; no active hold was asserted"},
            {"name": "owner-approval", "status": "passed", "evidence": AUTHORIZATION_TEXT},
            {"name": "handoff", "status": "passed", "evidence": "exact plan digest and platform permission required before implementation"},
        ],
        "unknowns": [],
    }


def prepare() -> dict[str, Any]:
    if RECEIPT.exists():
        raise ValueError(f"existing deletion receipt blocks a new prepare: {RECEIPT}")
    fields, rows = load_register()
    entries, total_bytes = build_inventory(rows)
    core = {
        "schema_version": "paishu-health-pdf-source-deletion-plan/v1",
        "generated_at": utc_now(),
        "authorization_text": AUTHORIZATION_TEXT,
        "mutation_authority": False,
        "source_record_count": len(entries),
        "total_bytes": total_bytes,
        "allowed_roots": [str(root) for root in ALLOWED_ROOTS],
        "exclusions": [
            "193 duplicate inputs",
            "9 excluded inputs",
            "4 failed inputs",
            "18 non-PDF canonical sources",
            "all paths outside the 541 register-bound PDF rows",
        ],
        "entries": entries,
    }
    plan_sha256 = json_hash(core)
    ledger = {**core, "plan_sha256": plan_sha256}
    atomic_write_json(LEDGER, ledger)
    atomic_write_json(PACKET, lifecycle_packet(plan_sha256, total_bytes))

    by_path = {row["source_path"]: row for row in pdf_rows(rows)}
    for entry in entries:
        row = by_path[entry["source_path"]]
        markdown_path = ROOT / row["markdown_path"]
        row["markdown_sha256_after_enrichment"] = write_markdown(
            markdown_path, row, plan_sha256, finalized=False, deleted_at=None
        )
    update_register_rows(fields, rows, plan_sha256, finalized=False, deleted_at=None)
    _, refreshed_rows = load_register()
    update_audit(refreshed_rows, plan_sha256, finalized=False)
    state = {
        "schema_version": "paishu-health-pdf-source-lifecycle-state/v1",
        "status": "prepared_waiting_platform_permission",
        "updated_at": utc_now(),
        "plan_sha256": plan_sha256,
        "source_record_count": len(entries),
        "total_bytes": total_bytes,
        "receipt": None,
    }
    atomic_write_json(STATE, state)
    return state


def load_and_validate_ledger() -> dict[str, Any]:
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    expected = ledger.get("plan_sha256")
    core = dict(ledger)
    core.pop("plan_sha256", None)
    actual = json_hash(core)
    if expected != actual:
        raise ValueError(f"ledger digest mismatch: {expected} != {actual}")
    if ledger.get("source_record_count") != PDF_COUNT or len(ledger.get("entries", [])) != PDF_COUNT:
        raise ValueError("ledger PDF count mismatch")
    return ledger


def finalize() -> dict[str, Any]:
    ledger = load_and_validate_ledger()
    receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
    plan_sha256 = ledger["plan_sha256"]
    if receipt.get("plan_sha256") != plan_sha256:
        raise ValueError("receipt/ledger plan digest mismatch")
    if receipt.get("status") != "success" or receipt.get("deleted_count") != PDF_COUNT:
        raise ValueError("receipt does not prove complete deletion")
    deleted_at = receipt.get("completed_at")
    if not isinstance(deleted_at, str) or not deleted_at:
        raise ValueError("receipt completed_at missing")
    for entry in ledger["entries"]:
        if os.path.lexists(entry["source_path"]):
            raise ValueError(f"source still exists after receipt: {entry['source_path']}")

    fields, rows = load_register()
    by_path = {row["source_path"]: row for row in pdf_rows(rows)}
    for entry in ledger["entries"]:
        row = by_path[entry["source_path"]]
        markdown_path = ROOT / row["markdown_path"]
        row["markdown_sha256_after_enrichment"] = write_markdown(
            markdown_path, row, plan_sha256, finalized=True, deleted_at=deleted_at
        )
    update_register_rows(fields, rows, plan_sha256, finalized=True, deleted_at=deleted_at)
    _, refreshed_rows = load_register()
    update_audit(refreshed_rows, plan_sha256, finalized=True)
    finalize_root_docs(plan_sha256, deleted_at, int(ledger["total_bytes"]))
    state = {
        "schema_version": "paishu-health-pdf-source-lifecycle-state/v1",
        "status": "complete_hash_only_pdf_sources",
        "updated_at": utc_now(),
        "plan_sha256": plan_sha256,
        "source_record_count": PDF_COUNT,
        "total_bytes": ledger["total_bytes"],
        "receipt": str(RECEIPT.relative_to(ROOT)),
        "original_sources_present": 0,
        "markdown_and_sha256_only": PDF_COUNT,
    }
    atomic_write_json(STATE, state)
    return state


def verify() -> dict[str, Any]:
    errors: list[str] = []
    ledger = load_and_validate_ledger()
    fields, rows = load_register()
    required_register_fields = set(LIFECYCLE_FIELDS)
    missing_register_fields = sorted(required_register_fields - set(fields))
    if missing_register_fields:
        errors.append(f"register missing lifecycle fields: {missing_register_fields}")
    state = json.loads(STATE.read_text(encoding="utf-8"))
    finalized = state.get("status") == "complete_hash_only_pdf_sources"
    for row in pdf_rows(rows):
        markdown_path = ROOT / row["markdown_path"]
        _, fm, body = parse_markdown(markdown_path)
        missing = [field for field in LIFECYCLE_FIELDS if field not in fm]
        if missing:
            errors.append(f"{row['markdown_path']}: missing {missing}")
        if SOURCE_CARD_BEGIN not in body or SOURCE_CARD_END not in body:
            errors.append(f"{row['markdown_path']}: source card missing")
        exists = os.path.isfile(row["source_path"])
        if finalized and exists:
            errors.append(f"deleted source unexpectedly exists: {row['source_path']}")
        if not finalized and not exists:
            errors.append(f"prepared source unexpectedly missing: {row['source_path']}")
        expected_availability = (
            "deleted_by_owner_after_verified_markdown_conversion"
            if finalized
            else "available_pending_owner_authorized_deletion"
        )
        if fm.get("source_availability") != expected_availability:
            errors.append(f"{row['markdown_path']}: source_availability mismatch")
    return {
        "ok": not errors,
        "status": state.get("status"),
        "plan_sha256": ledger["plan_sha256"],
        "pdf_records": PDF_COUNT,
        "total_bytes": ledger["total_bytes"],
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "finalize", "verify"))
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            result = prepare()
        elif args.command == "finalize":
            result = finalize()
        else:
            result = verify()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 1
    if args.command != "verify":
        result = {"ok": True, **result}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
