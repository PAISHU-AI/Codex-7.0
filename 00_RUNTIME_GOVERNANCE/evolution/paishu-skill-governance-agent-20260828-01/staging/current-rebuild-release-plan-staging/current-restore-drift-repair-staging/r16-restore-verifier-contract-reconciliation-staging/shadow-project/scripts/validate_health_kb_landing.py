#!/usr/bin/env python3
"""Validate the frozen health-report Markdown landing and its source ledger."""

from __future__ import annotations

import csv
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT / "knowledge-retrieval/06_RESEARCH/health-industry-reports-2026"
REPORTS = ROOT / "kb/reports"
SOURCE = ROOT / "source"
REQUIRED = {
    "title", "id", "status", "access_tier", "last_reviewed", "source_ref",
    "source_path", "source_sha256", "publisher", "source_institution",
    "source_platform", "publishing_platform", "publication_year", "year",
    "usage_rights", "review_status", "source_collection_assurance",
    "attribution_verification_status", "sensitive_data_screening", "vector_eligibility",
}

PDF_LIFECYCLE_REQUIRED = {
    "author", "author_type", "author_verification_status", "source_original_path",
    "source_availability", "source_retention_status", "source_deletion_plan_sha256",
}

DELETED_PDF_STATE = "deleted_by_owner_after_verified_markdown_conversion"
PENDING_PDF_STATE = "available_pending_owner_authorized_deletion"


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError("missing frontmatter")
    end = text.find("\n---\n", 4)
    data: dict[str, str] = {}
    for line in text[4:end].splitlines():
        match = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if match:
            data[match.group(1)] = match.group(2).strip().strip('"')
    data["__body"] = text[end + 5:]
    return data


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    with (SOURCE / "conversion-manifest.csv").open(encoding="utf-8-sig", newline="") as stream:
        manifest = list(csv.DictReader(stream))
    summary = json.loads((SOURCE / "conversion-summary.json").read_text(encoding="utf-8"))
    attribution = json.loads((SOURCE / "source-attribution-audit.json").read_text(encoding="utf-8"))
    coverage = json.loads((SOURCE / "failed-source-coverage-map.json").read_text(encoding="utf-8"))
    with (SOURCE / "source-attribution-register.csv").open(encoding="utf-8-sig", newline="") as stream:
        register = list(csv.DictReader(stream))
    lifecycle_state_path = SOURCE / "pdf-source-lifecycle-state.json"
    deletion_ledger_path = SOURCE / "pdf-source-deletion-ledger.json"
    deletion_receipt_path = SOURCE / "pdf-source-deletion-receipt.json"
    lifecycle_state = json.loads(lifecycle_state_path.read_text(encoding="utf-8")) if lifecycle_state_path.is_file() else {}
    deletion_ledger = json.loads(deletion_ledger_path.read_text(encoding="utf-8")) if deletion_ledger_path.is_file() else {}
    deletion_receipt = json.loads(deletion_receipt_path.read_text(encoding="utf-8")) if deletion_receipt_path.is_file() else {}
    deletion_entries = {
        item.get("source_path"): item
        for item in deletion_ledger.get("entries", [])
        if isinstance(item, dict) and item.get("source_path")
    }
    status_counts = Counter(row["status"] for row in manifest)
    if dict(status_counts) != summary.get("status_counts"):
        errors.append(f"manifest/summary status mismatch: {dict(status_counts)} != {summary.get('status_counts')}")
    converted = [row for row in manifest if row["status"] == "converted"]
    converted_by_output = {row["output_path"]: row for row in converted}
    failed_by_path = {row["source_path"]: row for row in manifest if row["status"] == "failed"}
    converted_by_path = {row["source_path"]: row for row in converted}
    paths = sorted(REPORTS.glob("*.md"))
    if len(paths) != 559 or len(converted) != 559 or len(register) != 559:
        errors.append(f"count mismatch reports={len(paths)} converted={len(converted)} register={len(register)}")

    ids: list[str] = []
    source_paths: list[str] = []
    source_hashes: list[str] = []
    pdf_docs = 0
    non_pdf_docs = 0
    deleted_pdf_docs = 0
    pending_delete_pdf_docs = 0
    pdf_author_pending = 0
    for path in paths:
        try:
            fm = frontmatter(path)
        except Exception as exc:
            errors.append(f"{path.name}: {type(exc).__name__}: {exc}")
            continue
        missing = sorted(REQUIRED - set(fm))
        if missing:
            errors.append(f"{path.name}: missing fields {missing}")
        body = fm.pop("__body")
        rel = path.relative_to(ROOT).as_posix()
        manifest_row = converted_by_output.get(rel)
        if not manifest_row:
            errors.append(f"{path.name}: no converted manifest row")
        else:
            if fm.get("source_path") != manifest_row["source_path"] or fm.get("source_sha256") != manifest_row["sha256"]:
                errors.append(f"{path.name}: source path/hash does not match manifest")
        source = Path(fm.get("source_path", ""))
        if "## 完整转换文本" not in body:
            errors.append(f"{path.name}: full conversion section missing")
        if source.suffix.lower() == ".pdf":
            pdf_docs += 1
            missing_pdf_lifecycle = sorted(PDF_LIFECYCLE_REQUIRED - set(fm))
            if missing_pdf_lifecycle:
                errors.append(f"{path.name}: missing PDF lifecycle fields {missing_pdf_lifecycle}")
            if "## 第 1 页" not in body:
                errors.append(f"{path.name}: PDF page structure missing")
            availability = fm.get("source_availability")
            ledger_entry = deletion_entries.get(fm.get("source_path"))
            if not ledger_entry:
                errors.append(f"{path.name}: no PDF deletion-ledger binding")
            elif ledger_entry.get("source_sha256") != fm.get("source_sha256"):
                errors.append(f"{path.name}: PDF deletion-ledger hash mismatch")
            if availability == DELETED_PDF_STATE:
                deleted_pdf_docs += 1
                expected_ref = f"sha256:{fm.get('source_sha256')}"
                if fm.get("source_ref") != expected_ref:
                    errors.append(f"{path.name}: deleted PDF source_ref must use SHA-256")
                if source.exists() or source.is_symlink():
                    errors.append(f"{path.name}: deleted PDF source unexpectedly exists")
                if fm.get("source_retention_status") != "markdown_and_sha256_only":
                    errors.append(f"{path.name}: deleted PDF retention status mismatch")
                if not fm.get("source_deleted_at") or fm.get("source_deleted_at") == "null":
                    errors.append(f"{path.name}: deleted PDF timestamp missing")
            elif availability == PENDING_PDF_STATE:
                pending_delete_pdf_docs += 1
                if fm.get("source_ref") != fm.get("source_path"):
                    errors.append(f"{path.name}: pending PDF source_ref mismatch")
                if not source.is_file():
                    errors.append(f"{path.name}: pending PDF original source missing")
            else:
                errors.append(f"{path.name}: unsupported PDF source availability {availability}")
            if fm.get("source_original_path") != fm.get("source_path"):
                errors.append(f"{path.name}: source_original_path mismatch")
            if not fm.get("author") or fm.get("author") in {"null", ""}:
                errors.append(f"{path.name}: author field empty")
            if fm.get("author") == "待核验":
                pdf_author_pending += 1
            if "<!-- PAISHU_SOURCE_CARD_BEGIN -->" not in body or "<!-- PAISHU_SOURCE_CARD_END -->" not in body:
                errors.append(f"{path.name}: source/author card missing")
        else:
            non_pdf_docs += 1
            if fm.get("source_ref") != fm.get("source_path"):
                errors.append(f"{path.name}: non-PDF source_ref mismatch")
            if not source.is_file():
                errors.append(f"{path.name}: non-PDF original source missing")
        ids.append(fm.get("id", ""))
        source_paths.append(fm.get("source_path", ""))
        source_hashes.append(fm.get("source_sha256", ""))

    for label, values in (("id", ids), ("source_path", source_paths), ("source_sha256", source_hashes)):
        if len(values) != len(set(values)) or "" in values:
            errors.append(f"{label} uniqueness/nonempty failed")
    restricted = [row for row in register if row["access_tier"] == "restricted"]
    if len(restricted) != 1 or "中国社会养老创新发展论坛会议签到汇总" not in restricted[0]["source_filename"]:
        errors.append("restricted source classification mismatch")
    if restricted and restricted[0]["vector_eligibility"] != "blocked_sensitive_source":
        errors.append("restricted source is not vector-blocked")
    if attribution.get("record_count") != 559 or not attribution.get("formal_local_landing"):
        errors.append("formal local landing audit mismatch")
    if deletion_ledger:
        if deletion_ledger.get("source_record_count") != 541 or len(deletion_entries) != 541:
            errors.append("PDF deletion ledger count mismatch")
        if len({item.get("source_sha256") for item in deletion_entries.values()}) != 541:
            errors.append("PDF deletion ledger hash uniqueness mismatch")
    if deleted_pdf_docs:
        if deletion_receipt.get("status") != "success" or deletion_receipt.get("deleted_count") != 541:
            errors.append("deleted PDF state lacks a complete deletion receipt")
        if deletion_receipt.get("plan_sha256") != deletion_ledger.get("plan_sha256"):
            errors.append("PDF deletion receipt/ledger plan mismatch")
        if lifecycle_state.get("status") != "complete_hash_only_pdf_sources":
            errors.append("PDF lifecycle state is not finalized")
    elif pending_delete_pdf_docs and lifecycle_state.get("status") != "prepared_waiting_platform_permission":
        errors.append("PDF lifecycle state is not prepared")
    coverage_records = coverage.get("records", [])
    if len(coverage_records) != 4 or coverage.get("failed_source_count") != 4:
        errors.append("failed-source coverage map count mismatch")
    for item in coverage_records:
        failed = failed_by_path.get(item.get("failed_source_path"))
        counterpart = converted_by_path.get(item.get("readable_counterpart_path"))
        if not failed or failed["sha256"] != item.get("failed_sha256"):
            errors.append(f"failed-source coverage binding mismatch: {item.get('failed_source_path')}")
        if not counterpart or counterpart["sha256"] != item.get("readable_counterpart_sha256"):
            errors.append(f"readable-counterpart coverage binding mismatch: {item.get('readable_counterpart_path')}")
        if counterpart and counterpart["output_path"] != item.get("markdown_path"):
            errors.append(f"readable-counterpart Markdown binding mismatch: {item.get('markdown_path')}")
        if not (ROOT / str(item.get("markdown_path"))).is_file():
            errors.append(f"readable-counterpart Markdown missing: {item.get('markdown_path')}")
    if attribution.get("unknown_institution_count"):
        warnings.append(f"publisher/source institution pending review: {attribution['unknown_institution_count']}")
    if attribution.get("unknown_platform_count"):
        warnings.append(f"source platform pending review: {attribution['unknown_platform_count']}")
    if attribution.get("unknown_publication_year_count"):
        warnings.append(f"publication year pending review: {attribution['unknown_publication_year_count']}")
    temporary_files = list((ROOT / "缓存/临时渲染/tmp").rglob("*")) if (ROOT / "缓存/临时渲染/tmp").exists() else []
    temporary_files = [path for path in temporary_files if path.is_file()]
    if temporary_files:
        errors.append(f"converter temp files remain: {len(temporary_files)}")

    ocr_pages = 0
    total_pages = 0
    ocr_characters = 0
    note_parse_errors = 0
    for row in converted:
        try:
            stats = json.loads(row["note"])
            if stats.get("pages") is not None:
                total_pages += int(stats["pages"])
            ocr_pages += int(stats.get("ocr_pages") or 0)
            ocr_characters += int(stats.get("ocr_characters") or 0)
        except Exception:
            note_parse_errors += 1
    if note_parse_errors:
        errors.append(f"unparseable converted-note stats: {note_parse_errors}")

    payload = {
        "schema_version": "paishu-health-kb-landing-validation/v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": "pass" if not errors else "fail",
        "hard_errors": errors,
        "review_warnings": warnings,
        "source_files": len(manifest),
        "status_counts": dict(status_counts),
        "markdown_reports": len(paths),
        "pdf_reports": pdf_docs,
        "non_pdf_reports": non_pdf_docs,
        "deleted_pdf_sources": deleted_pdf_docs,
        "pending_delete_pdf_sources": pending_delete_pdf_docs,
        "pdf_author_pending_review": pdf_author_pending,
        "pdf_source_evidence_state": (
            "markdown_and_sha256_only"
            if deleted_pdf_docs == pdf_docs and pdf_docs
            else "primary_source_available_pending_deletion"
        ),
        "pdf_source_deletion_plan_sha256": deletion_ledger.get("plan_sha256"),
        "pdf_pages": total_pages,
        "ocr_pages": ocr_pages,
        "ocr_characters": ocr_characters,
        "unique_ids": len(set(ids)),
        "unique_source_paths": len(set(source_paths)),
        "unique_source_hashes": len(set(source_hashes)),
        "restricted_reports": len(restricted),
        "failed_sources_with_readable_counterparts": len(coverage_records),
        "failed_source_topic_coverage_complete": len(coverage_records) == 4 and not any("coverage binding" in error or "counterpart" in error for error in errors),
        "attribution_review_queue": {
            "publisher_or_institution": attribution.get("unknown_institution_count"),
            "platform": attribution.get("unknown_platform_count"),
            "publication_year": attribution.get("unknown_publication_year_count"),
            "ambiguous_year_candidates": attribution.get("ambiguous_publication_year_candidates_count"),
            "no_year_evidence": attribution.get("no_publication_year_evidence_count"),
        },
    }
    (SOURCE / "knowledge-landing-validation.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
