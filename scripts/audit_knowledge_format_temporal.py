#!/usr/bin/env python3
"""Read-only audit of the current review Markdown corpus' format and time scope.

The source ledger and formal Markdown are read; no original PDF, SOURCE file,
index, vector service, or provider is opened. ``--write`` creates only the two
explicit governance reports, and ``--check`` verifies reproducibility.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime
import hashlib
import json
from pathlib import Path
import re
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import validate_markdown_first_knowledge_assets as knowledge_validator


SCHEMA = "paishu/format-temporal-full-review-v1"
LEDGER_REL = Path(
    "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/"
    "FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json"
)
REPORT_DIR_REL = Path("knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog")
HEALTH_DISPOSITIONS = frozenset({
    "review_health_pdf_missing", "review_health_nonpdf_missing", "review_health_pdf_mismatch"
})
EXPECTED_GROUPS = {
    "review_health_pdf_missing": 533,
    "review_health_nonpdf_missing": 18,
    "review_health_pdf_mismatch": 8,
    "review_other": 99,
}
EXPECTED_TIERS = {"internal": 632, "confidential": 25, "public": 1}
REQUIRED_SECTIONS = (
    "Applicable scope",
    "Core knowledge",
    "Evidence and source mapping",
    "Conflicts, uncertainty, and missing information",
    "Usage boundary",
    "Review record",
)
INNER_DATE_RE = re.compile(
    r"^\s*(publication_date|publication_year|source_date_original|source_year)\s*:\s*"
    r"[\"']?(\d{4}(?:-\d{2}(?:-\d{2})?)?)",
    re.MULTILINE,
)
PRESENT_RE = re.compile(r"截至目前|目前|如今|当前|现行|最新|现任|现在|已经")
FORECAST_RE = re.compile(r"预计|预测|有望|未来\s*(?:\d+\s*年|将)|到\s*20\d{2}\s*年")
OCR_UNCERTAIN_RE = re.compile(r"OCR.{0,12}(?:待复核|不确定|失败)|无法识别|未提取到可用文字|未抽取到可用文字|�")
SENSITIVE_DOMAIN_RE = {
    "medical_health": re.compile(r"医疗|康复|养老|保健|药品|癌症|治疗|健康"),
    "finance": re.compile(r"投资|收益|保险|养老金|证券|股价|金融|ROI"),
    "platform_technology": re.compile(r"平台规则|算法|模型版本|API|软件版本|现行工具|投流"),
    "legal_rights": re.compile(r"法规|监管|合规|版权|授权|许可|隐私"),
}
WRAPPER_PATTERNS = {
    "embedded_conversion_frontmatter": re.compile(r"(?m)^asset_type:\s*industry_report_conversion\b"),
    "paishu_source_card": re.compile(r"PAISHU_SOURCE_CARD_BEGIN"),
    "converted_page_transcript": re.compile(r"(?m)^##\s*(?:完整转换文本|第\s*\d+\s*页)"),
    "legacy_status_in_core": re.compile(r"(?m)^\s*status:\s*(?:active|deprecated)\s*$"),
    "third_party_insert": re.compile("|".join(re.escape(value) for value in knowledge_validator.THIRD_PARTY_INSERT_MARKERS)),
}


class AuditError(ValueError):
    """Refuse a stale or malformed audit input before any report write."""


def sha256(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def canonical_json(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def parse_outer(text: str) -> tuple[dict[str, str], str]:
    """Parse only the first YAML-like frontmatter; inner conversion YAML is body."""
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("outer_frontmatter_open_missing")
    try:
        closing = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("outer_frontmatter_close_missing") from exc
    metadata: dict[str, str] = {}
    for line in lines[1:closing]:
        if not line or line.lstrip().startswith("#") or line[0].isspace():
            continue
        if ":" not in line:
            raise ValueError("outer_frontmatter_malformed_line")
        key, value = line.split(":", 1)
        key = key.strip()
        if not key or key in metadata:
            raise ValueError("outer_frontmatter_duplicate_or_empty_key")
        metadata[key] = value.strip().strip("\"'")
    return metadata, "\n".join(lines[closing + 1 :])


def maybe_date(metadata: dict[str, str], field: str, issues: list[str], *, nullable: bool) -> date | None:
    try:
        return knowledge_validator.parse_date(metadata.get(field, ""), field, nullable=nullable)
    except ValueError:
        issues.append("invalid_" + field)
        return None


def core_text(body: str) -> str:
    match = re.search(r"(?m)^## Core knowledge\s*$", body)
    if not match:
        return ""
    tail = body[match.end() :]
    end = re.search(r"(?m)^## Evidence and source mapping\s*$", tail)
    return tail[: end.start()] if end else tail


def structured_date_hints(core: str) -> list[dict[str, object]]:
    hints: list[dict[str, object]] = []
    for match in INNER_DATE_RE.finditer(core):
        value = match.group(2)
        try:
            date.fromisoformat(value) if len(value) == 10 else None
        except ValueError:
            continue
        hints.append({
            "value": value,
            "locator": "core_line_" + str(core.count("\n", 0, match.start()) + 1),
            "basis": match.group(1),
            "confidence": "candidate_only",
        })
        if len(hints) == 2:
            break
    return hints


def audit_record(knowledge_root: Path, row: dict, as_of: date) -> dict:
    """Return a redacted row; no document body or claim excerpt leaves scope."""
    kid = row["knowledge_id"]
    disposition = row["disposition"]
    tier = row["access_tier"]
    relative = row["current_document_path"]
    expected_sha = row["current_document_sha256"]
    result = {
        "knowledge_id": kid,
        "disposition": disposition,
        "access_tier": tier,
        "document_path": relative if tier != "confidential" else None,
        "expected_sha256": expected_sha,
        "actual_sha256": None,
        "outer_format": "fail",
        "format_issues": [],
        "conversion_flags": [],
        "content_scan": "metadata_and_headings_only" if tier == "confidential" else "bounded_lexical_flags",
        "review_due_at": None,
        "review_due_state": "unknown",
        "source_date_state": "unknown",
        "source_date_ledger_schema_state": "unknown",
        "source_date_candidates": [],
        "last_verified_state": "unknown",
        "effective_until_state": "unknown",
        "historical_context": disposition in HEALTH_DISPOSITIONS,
        "temporal_flags": [],
        "temporal_conclusion": "unassessed",
        "current_applicability": "not_verified_by_this_audit",
        "next_disposition": "manual_format_repair",
        "safe_auto_fix": False,
    }
    issues: list[str] = result["format_issues"]
    rel_path = Path(relative)
    if rel_path.is_absolute() or ".." in rel_path.parts or "10_知识文档_KB" not in rel_path.parts:
        issues.append("invalid_formal_path")
        return result
    path = knowledge_root / rel_path
    if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(knowledge_root.resolve()):
        issues.append("missing_or_unsafe_formal_file")
        return result
    try:
        raw = path.read_bytes()
        result["actual_sha256"] = sha256(raw)
        if result["actual_sha256"] != expected_sha:
            issues.append("document_sha256_mismatch")
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        issues.append("utf8_decode_failed")
        return result
    except OSError:
        issues.append("formal_file_read_failed")
        return result
    if raw.startswith(b"\xef\xbb\xbf"):
        issues.append("utf8_bom_before_frontmatter")
    if "\x00" in text:
        issues.append("nul_control_character")
    if not knowledge_validator.FILENAME_RE.fullmatch(path.name):
        issues.append("invalid_formal_filename")
    try:
        metadata, body = parse_outer(text)
    except ValueError as exc:
        issues.append(str(exc))
        return result

    issues.extend("missing_" + key for key in knowledge_validator.REQUIRED_FRONTMATTER if key not in metadata)
    if metadata.get("schema_version") != knowledge_validator.DOCUMENT_SCHEMA:
        issues.append("schema_mismatch")
    if metadata.get("knowledge_id") != kid or metadata.get("id") != kid:
        issues.append("knowledge_id_mismatch")
    if metadata.get("status") != "review" or row.get("status") != "review":
        issues.append("review_status_mismatch")
    if metadata.get("freshness_status") != row.get("freshness_status"):
        issues.append("freshness_status_mismatch")
    if metadata.get("access_tier") != tier:
        issues.append("access_tier_mismatch")
    if metadata.get("owner") != "PAISHU":
        issues.append("owner_mismatch")
    if knowledge_validator.split_values(metadata.get("source_ids", "")) != row.get("source_ids"):
        issues.append("source_ids_mismatch")
    if metadata.get("source_ref") != row.get("source_ref"):
        issues.append("source_ref_mismatch")
    if not knowledge_validator.split_values(metadata.get("knowledge_types", "")):
        issues.append("knowledge_types_empty")
    headings = {match.group(1) for match in re.finditer(r"(?m)^## ([^\n]+)\s*$", body)}
    issues.extend("missing_section_" + section.replace(" ", "_")
                  for section in REQUIRED_SECTIONS if section not in headings)
    if not re.search(r"(?m)^# [^#\n].+$", body):
        issues.append("title_heading_missing")
    core = core_text(body)
    if not core.strip():
        issues.append("core_knowledge_empty")

    generated = maybe_date(metadata, "generated_at", issues, nullable=False)
    updated = maybe_date(metadata, "updated_at", issues, nullable=False)
    due = maybe_date(metadata, "review_due_at", issues, nullable=False)
    source_date = maybe_date(metadata, "source_date", issues, nullable=True)
    verified = maybe_date(metadata, "last_verified_at", issues, nullable=True)
    effective_until = maybe_date(metadata, "effective_until", issues, nullable=True)
    maybe_date(metadata, "effective_from", issues, nullable=True)
    if generated and updated and updated < generated:
        issues.append("updated_before_generated")
    if generated and path.name[-11:-3] != generated.strftime("%Y%m%d"):
        issues.append("filename_generated_date_mismatch")
    result["review_due_at"] = due.isoformat() if due else None
    result["review_due_state"] = "overdue_pending_review" if due and due < as_of else (
        "due_today" if due == as_of else "not_due" if due else "unknown")
    result["source_date_state"] = "formal_date_present" if source_date else "formal_null_unverified"
    # r08 is a disposition ledger, not a date-bearing catalog. A missing key
    # must never be interpreted as a ledger value of null or as metadata drift.
    result["source_date_ledger_schema_state"] = (
        "present_in_ledger_schema" if "source_date" in row else "not_in_ledger_schema"
    )
    result["last_verified_state"] = "date_present_not_revalidated" if verified else "formal_null"
    result["effective_until_state"] = (
        "explicit_end_passed" if effective_until and effective_until < as_of else
        "explicit_end_not_passed" if effective_until else "no_explicit_end"
    )
    if tier != "confidential":
        result["source_date_candidates"] = structured_date_hints(core) if source_date is None else []
        result["conversion_flags"] = sorted(name for name, pattern in WRAPPER_PATTERNS.items() if pattern.search(core))
        if "图片 OCR 文本" in core:
            result["conversion_flags"].append("ocr_page_text_present")
        if OCR_UNCERTAIN_RE.search(core):
            result["conversion_flags"].append("ocr_uncertainty_marker")
        if PRESENT_RE.search(core):
            result["temporal_flags"].append("present_tense_language_requires_context")
        if FORECAST_RE.search(core):
            result["temporal_flags"].append("forecast_language_historical_not_outcome")
        domains = sorted(name for name, pattern in SENSITIVE_DOMAIN_RE.items()
                         if pattern.search(metadata.get("title", "") + "\n" + core))
        result["temporal_flags"].extend("domain_" + domain for domain in domains)
    else:
        result["temporal_flags"].append("confidential_body_not_scanned")
    if due and due < as_of:
        result["temporal_flags"].append("review_due_passed_not_expiry")
    if source_date is None:
        result["temporal_flags"].append("source_date_unverified")
    if verified is None:
        result["temporal_flags"].append("last_verified_missing")
    result["conversion_flags"] = sorted(set(result["conversion_flags"]))
    result["temporal_flags"] = sorted(set(result["temporal_flags"]))
    result["format_issues"] = sorted(set(issues))
    result["outer_format"] = "pass" if not issues else "fail"
    if effective_until and effective_until < as_of:
        result["temporal_conclusion"] = "explicit_effective_end_passed"
    elif tier == "confidential":
        result["temporal_conclusion"] = "local_owner_review_body_not_scanned"
    elif disposition in HEALTH_DISPOSITIONS:
        result["temporal_conclusion"] = "historical_report_currentness_unverified"
    elif "present_tense_language_requires_context" in result["temporal_flags"]:
        result["temporal_conclusion"] = "present_claims_need_current_review"
    else:
        result["temporal_conclusion"] = "owner_applicability_review_pending"
    if issues:
        result["next_disposition"] = "manual_format_repair"
    elif tier == "confidential":
        result["next_disposition"] = "confidential_local_owner_review"
    elif result["conversion_flags"]:
        result["next_disposition"] = "bounded_wrapper_cleanup_review"
    elif disposition in HEALTH_DISPOSITIONS:
        result["next_disposition"] = "historical_context_owner_review"
    elif result["temporal_conclusion"] == "present_claims_need_current_review":
        result["next_disposition"] = "current_claim_owner_review"
    else:
        result["next_disposition"] = "owner_applicability_review"
    return result


def build_report(project_root: Path, as_of: date, *, expected_total: int = 658,
                 ledger_relative: Path = LEDGER_REL,
                 expected_groups: dict[str, int] | None = None,
                 expected_tiers: dict[str, int] | None = None) -> dict:
    project_root = project_root.resolve()
    ledger_path = project_root / ledger_relative
    if not ledger_path.is_file() or ledger_path.is_symlink():
        raise AuditError("ledger_missing_or_unsafe")
    ledger_bytes = ledger_path.read_bytes()
    ledger = json.loads(ledger_bytes.decode("utf-8"))
    if ledger.get("schema_version") != "paishu/full-corpus-disposition-ledger-v1":
        raise AuditError("unexpected_ledger_schema")
    rows = [row for row in ledger.get("records", []) if row.get("status") == "review"]
    ids = [row.get("knowledge_id") for row in rows]
    if len(rows) != expected_total or len(set(ids)) != expected_total:
        raise AuditError(f"review_count_or_identity_mismatch:{len(rows)}:{len(set(ids))}:{expected_total}")
    groups = dict(Counter(row["disposition"] for row in rows))
    tiers = dict(Counter(row["access_tier"] for row in rows))
    if groups != (EXPECTED_GROUPS if expected_groups is None else expected_groups):
        raise AuditError("review_disposition_set_mismatch:" + json.dumps(groups, sort_keys=True))
    if tiers != (EXPECTED_TIERS if expected_tiers is None else expected_tiers):
        raise AuditError("review_access_tier_set_mismatch:" + json.dumps(tiers, sort_keys=True))
    knowledge_root = project_root / "knowledge-retrieval"
    records = [audit_record(knowledge_root, row, as_of) for row in sorted(rows, key=lambda row: row["knowledge_id"])]
    if len(records) != expected_total:
        raise AuditError("incomplete_record_scan")
    return {
        "schema_version": SCHEMA,
        "as_of": as_of.isoformat(),
        "owner": "PAISHU",
        "mutation_authority": False,
        "source_ledger": ledger_relative.as_posix(),
        "source_ledger_sha256": sha256(ledger_bytes),
        "supersedes_report": "FORMAT_TEMPORAL_FULL_REVIEW__20260926.json",
        "correction": "r08 records omit source_date; absent key is not a null date or a drift finding",
        "scope": "current review Markdown only; no original PDF or SOURCE read",
        "summary": {
            "review_records": len(records),
            "disposition_counts": groups,
            "access_tier_counts": tiers,
            "outer_format_counts": dict(Counter(row["outer_format"] for row in records)),
            "temporal_conclusion_counts": dict(Counter(row["temporal_conclusion"] for row in records)),
            "next_disposition_counts": dict(Counter(row["next_disposition"] for row in records)),
            "review_due_state_counts": dict(Counter(row["review_due_state"] for row in records)),
            "conversion_flag_counts": dict(Counter(flag for row in records for flag in row["conversion_flags"])),
            "format_issue_counts": dict(Counter(flag for row in records for flag in row["format_issues"])),
            "source_date_null": sum(row["source_date_state"] == "formal_null_unverified" for row in records),
            "source_date_ledger_schema_counts": dict(Counter(
                row["source_date_ledger_schema_state"] for row in records)),
            "source_date_formal_present": sum(row["source_date_state"] == "formal_date_present" for row in records),
            "safe_auto_fix_count": sum(row["safe_auto_fix"] for row in records),
        },
        "records": records,
    }


def render_markdown(report: dict) -> str:
    summary = report["summary"]
    lines = [
        "# 658 份 review Markdown：格式与时效全库审计",
        "",
        f"- 审计日：`{report['as_of']}`；负责人：PAISHU；只读输入，`mutation_authority=false`。",
        f"- 输入：`{report['source_ledger']}`；真实 SHA-256：`{report['source_ledger_sha256']}`。",
        "- 本 r02 更正旧版同日报告：r08 `records[]` 不承载 `source_date`；旧版所称 8 项 ledger-vs-MD drift 撤销。旧文件保留作审计历史，不应再作为当前结论。",
        "- 逐 ID 完整格式结论、时间结论及下一处置在同名 JSON 的 `records` 658 行；本页只给聚合与缺陷 ID，不复制知识正文。",
        "- 审计不读取已删历史 PDF 或登记 SOURCE，绝不凭格式通过刷新 `last_verified_at`、`source_date`、状态、访问级别或向量。",
        "",
        "## 结果",
        "",
        "| 指标 | 本轮实算 |",
        "| --- | ---: |",
        f"| 当前 review ID | {summary['review_records']} |",
        f"| 外层正式 Markdown 格式通过 | {summary['outer_format_counts'].get('pass', 0)} |",
        f"| 外层格式失败 | {summary['outer_format_counts'].get('fail', 0)} |",
        f"| 转换壳待精确评估 | {sum(bool(row['conversion_flags']) for row in report['records'])} |",
        f"| 复核日已过（不等于失效） | {summary['review_due_state_counts'].get('overdue_pending_review', 0)} |",
        f"| 正式 source_date 仍为 null | {summary['source_date_null']} |",
        f"| 正式 MD 有显式 source_date | {summary['source_date_formal_present']} |",
        f"| r08 无 source_date 字段（不构成差异） | {summary['source_date_ledger_schema_counts'].get('not_in_ledger_schema', 0)} |",
        f"| 无须语义判断即可安全自动改正式知识 | {summary['safe_auto_fix_count']} |",
        "",
        "### 时间结论与下一处置",
        "",
        "| 类别 | 数量 |",
        "| --- | ---: |",
    ]
    lines += [f"| `{name}` | {count} |" for name, count in sorted(summary["temporal_conclusion_counts"].items())]
    lines += ["", "| 下一处置 | 数量 |", "| --- | ---: |"]
    lines += [f"| `{name}` | {count} |" for name, count in sorted(summary["next_disposition_counts"].items())]
    lines += [
        "",
        "## 格式缺陷与转换残留：两个不同层级",
        "",
        "外层失败是 UTF-8、真实 SHA、首层 frontmatter/字段/必需章节等结构错误。"
        "Core 内的旧 PDF 转写 frontmatter、来源卡、OCR 页标题及旧 `status` 是转换残留信号，"
        "不是外层字段，不能据此改当前状态或判整份 Markdown 格式失败。",
        "",
        "| 外层问题 | 数量 |",
        "| --- | ---: |",
    ]
    lines += [f"| `{name}` | {count} |" for name, count in sorted(summary["format_issue_counts"].items())]
    if not summary["format_issue_counts"]:
        lines.append("| 无 | 0 |")
    lines += ["", "| 内层信号 | 数量 |", "| --- | ---: |"]
    lines += [f"| `{name}` | {count} |" for name, count in sorted(summary["conversion_flag_counts"].items())]
    if not summary["conversion_flag_counts"]:
        lines.append("| 无 | 0 |")
    failed = [row["knowledge_id"] for row in report["records"] if row["outer_format"] == "fail"]
    lines += ["", "### 外层失败 ID", ""]
    lines += [f"- `{kid}`" for kid in failed] if failed else ["无；本轮不制造格式修复项。"]
    lines += [
        "",
        "## 时效与使用边界",
        "",
        "- 历史健康报告是历史时点材料；其中预测、旧数据或当时政策不自动等于今天事实。"
        "本审计只做机器可识别风险分流，未进行逐句真伪或当前适用性核验。",
        "- `review_due_at` 超期只产生待复核；只有明确 `effective_until` 或正式撤销依据才可支持失效结论。",
        "- 正式 `source_date=null` 不由标题、文件名或内文年份自动填充；JSON 内少量结构化日期只作候选线索。r08 本来不承载该字段，来源日期应查正式 MD 与治理 catalog，而非从 r08 缺键推断。",
        f"- confidential {summary['access_tier_counts'].get('confidential', 0)} 份只看字节、外层元数据和章节结构，不扫描/输出正文主张；不得送 internal 向量或 Provider。",
        "- 转换壳剥离、OCR 修正、旧 `active` 文字清理、补章节与引用纠偏都需要精确版本/保真/权利判断，"
        "本轮 `safe_auto_fix_count=0` 表示本审计不授予自动写正式知识，而非证明全文无瑕疵。",
        "- 既有 `pre-review-diagnostics/diagnostics.json` 未被本轮作为当前事实输入；其旧文档指纹/路径未经逐 ID 新鲜性对账。",
        "",
    ]
    return "\n".join(lines)


def report_paths(project_root: Path, as_of: date) -> tuple[Path, Path]:
    directory = project_root / REPORT_DIR_REL
    stem = "FORMAT_TEMPORAL_FULL_REVIEW__r02__" + as_of.strftime("%Y%m%d")
    return directory / (stem + ".json"), directory / (stem + ".md")


def deliver(report: dict, project_root: Path, *, mode: str) -> dict:
    as_of = date.fromisoformat(report["as_of"])
    json_path, md_path = report_paths(project_root, as_of)
    json_bytes = canonical_json(report)
    md_bytes = render_markdown(report).encode("utf-8")
    if mode == "check":
        if not json_path.is_file() or not md_path.is_file():
            raise AuditError("expected_reports_missing")
        if json_path.read_bytes() != json_bytes or md_path.read_bytes() != md_bytes:
            raise AuditError("report_reproducibility_mismatch")
    elif mode == "write":
        if not json_path.parent.is_dir() or json_path.exists() or md_path.exists():
            raise AuditError("report_targets_not_empty")
        # Exclusive creation prevents silent replacement. A partial write is
        # reported and preserved for exact recovery, never overwritten.
        with json_path.open("xb") as handle:
            handle.write(json_bytes)
        with md_path.open("xb") as handle:
            handle.write(md_bytes)
    else:
        raise AuditError("unknown_delivery_mode")
    return {
        "ok": True,
        "mode": mode,
        "json_path": str(json_path),
        "json_sha256": sha256(json_bytes),
        "md_path": str(md_path),
        "md_sha256": sha256(md_bytes),
        "review_records": report["summary"]["review_records"],
        "summary": report["summary"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--as-of", default=datetime.now().astimezone().date().isoformat())
    parser.add_argument("--expected-ledger-sha256")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="create the exact dated JSON/MD pair once")
    mode.add_argument("--check", action="store_true", help="compare existing reports byte-for-byte")
    args = parser.parse_args(argv)
    try:
        as_of = date.fromisoformat(args.as_of)
        project_root = args.project_root.resolve()
        report = build_report(project_root, as_of)
        if args.expected_ledger_sha256 and report["source_ledger_sha256"] != args.expected_ledger_sha256:
            raise AuditError("source_ledger_sha256_drift")
        if args.write or args.check:
            result = deliver(report, project_root, mode="write" if args.write else "check")
        else:
            result = {"ok": True, "mode": "read_only", "summary": report["summary"],
                      "source_ledger_sha256": report["source_ledger_sha256"]}
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
        return 0
    except (AuditError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("format-temporal audit refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
