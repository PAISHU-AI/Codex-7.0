"""Focused, offline contract tests for the 658-review format/time audit."""

from datetime import date
from pathlib import Path
import tempfile
import unittest

from scripts import audit_knowledge_format_temporal as audit


class FormatTemporalAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.relative = Path("71-example/10_知识文档_KB/测试知识__20260917.md")
        self.file = self.root / self.relative
        self.file.parent.mkdir(parents=True)

    def make(self, *, core="普通历史记录。", tier="internal", source_date="null", due="2026-09-17"):
        text = f"""---
schema_version: {audit.knowledge_validator.DOCUMENT_SCHEMA}
id: KB-TEST-1
knowledge_id: KB-TEST-1
title: 测试知识
version: 1
status: review
freshness_status: pending_review
knowledge_types: [research]
owner: PAISHU
access_tier: {tier}
source_ids: [SRC-TEST]
source_ref: SRC-TEST
source_date: {source_date}
generated_at: 2026-09-17
updated_at: 2026-09-17
last_verified_at: null
last_reviewed: null
review_due_at: {due}
effective_until: null
tags: [test]
supersedes: null
superseded_by: null
---
# 测试知识

## Applicable scope
历史材料。

## Core knowledge
{core}

## Evidence and source mapping
来源。

## Conflicts, uncertainty, and missing information
待核。

## Usage boundary
不可作当前结论。

## Review record
待复核。
"""
        self.file.write_text(text, encoding="utf-8")
        row = {
            "knowledge_id": "KB-TEST-1",
            "disposition": "review_health_pdf_missing",
            "access_tier": tier,
            "current_document_path": self.relative.as_posix(),
            "current_document_sha256": audit.sha256(self.file.read_bytes()),
            "status": "review",
            "freshness_status": "pending_review",
            "source_ids": ["SRC-TEST"],
            "source_ref": "SRC-TEST",
        }
        return row

    def test_outer_pass_and_overdue_is_not_expiry(self):
        result = audit.audit_record(self.root, self.make(), date(2026, 9, 26))
        self.assertEqual(result["outer_format"], "pass")
        self.assertEqual(result["review_due_state"], "overdue_pending_review")
        self.assertEqual(result["effective_until_state"], "no_explicit_end")
        self.assertEqual(result["temporal_conclusion"], "historical_report_currentness_unverified")
        self.assertFalse(result["safe_auto_fix"])

    def test_inner_wrapper_is_not_outer_failure(self):
        core = "---\nasset_type: industry_report_conversion\nsource_date_original: 2020-01-01\n---\nPAISHU_SOURCE_CARD_BEGIN\nstatus: active\n## 第 1 页\n旧内容。"
        result = audit.audit_record(self.root, self.make(core=core), date(2026, 9, 26))
        self.assertEqual(result["outer_format"], "pass")
        self.assertIn("embedded_conversion_frontmatter", result["conversion_flags"])
        self.assertEqual(result["source_date_state"], "formal_null_unverified")
        self.assertEqual(result["source_date_candidates"][0]["value"], "2020-01-01")

    def test_missing_ledger_date_key_is_not_a_null_value_or_drift(self):
        result = audit.audit_record(self.root, self.make(source_date="2020-01-01"), date(2026, 9, 26))
        self.assertEqual(result["outer_format"], "pass")
        self.assertEqual(result["source_date_state"], "formal_date_present")
        self.assertEqual(result["source_date_ledger_schema_state"], "not_in_ledger_schema")
        self.assertNotIn("drift", str(result).lower())

    def test_confidential_body_not_semantically_scanned(self):
        core = "PAISHU_SOURCE_CARD_BEGIN 2029年预测 现行医疗平台规则"
        result = audit.audit_record(self.root, self.make(core=core, tier="confidential"), date(2026, 9, 26))
        self.assertIsNone(result["document_path"])
        self.assertEqual(result["content_scan"], "metadata_and_headings_only")
        self.assertEqual(result["conversion_flags"], [])
        self.assertEqual(result["source_date_candidates"], [])
        self.assertNotIn("forecast_language_historical_not_outcome", result["temporal_flags"])
        self.assertEqual(result["next_disposition"], "confidential_local_owner_review")

    def test_hash_mismatch_and_utf8_error(self):
        row = self.make()
        self.file.write_text(self.file.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        result = audit.audit_record(self.root, row, date(2026, 9, 26))
        self.assertIn("document_sha256_mismatch", result["format_issues"])
        self.file.write_bytes(b"\xff")
        result = audit.audit_record(self.root, row, date(2026, 9, 26))
        self.assertIn("utf8_decode_failed", result["format_issues"])

    def test_report_delivery_create_only_and_reproducible(self):
        reports = self.root / audit.REPORT_DIR_REL
        reports.mkdir(parents=True)
        report = {"as_of": "2026-09-26", "summary": {
            "review_records": 0, "outer_format_counts": {}, "review_due_state_counts": {},
            "source_date_null": 0, "source_date_formal_present": 0,
            "source_date_ledger_schema_counts": {},
            "safe_auto_fix_count": 0, "access_tier_counts": {}, "temporal_conclusion_counts": {},
            "next_disposition_counts": {}, "format_issue_counts": {}, "conversion_flag_counts": {},
        }, "source_ledger": "ledger.json", "source_ledger_sha256": "sha256:test", "records": []}
        audit.deliver(report, self.root, mode="write")
        audit.deliver(report, self.root, mode="check")
        with self.assertRaises(audit.AuditError):
            audit.deliver(report, self.root, mode="write")


if __name__ == "__main__":
    unittest.main()
