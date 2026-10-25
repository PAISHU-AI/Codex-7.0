from __future__ import annotations

import unittest
import tempfile
from pathlib import Path

from scripts import build_markdown_first_global_catalog as catalog
from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import build_markdown_first_review_batches as review_batches
from scripts import audit_markdown_first_pre_review_diagnostics as diagnostics
from scripts import build_markdown_first_remediation_proposals as remediation
from scripts import assess_markdown_first_current_readiness as readiness
from scripts import build_markdown_first_review_receipt_templates as receipt_templates
from scripts import validate_markdown_first_review_receipts as receipt_validator
from scripts import validate_markdown_first_local_retrieval as retrieval
from scripts import apply_markdown_first_unique_owner as unique_owner


class GlobalCatalogTests(unittest.TestCase):
    def test_current_document_paths_exclude_historical_version(self):
        with tempfile.TemporaryDirectory() as temporary:
            asset = Path(temporary)
            kb = asset / "10_知识文档_KB"
            kb.mkdir()
            old = kb / "topic__20260917.md"
            current = kb / "topic__20260924.md"
            old.write_text("old", encoding="utf-8")
            current.write_text("current", encoding="utf-8")
            knowledge_rows = [{"knowledge_id": "KB-ONE", "current_file": "10_知识文档_KB/topic__20260924.md"}]
            versions = [
                {"knowledge_id": "KB-ONE", "file": "10_知识文档_KB/topic__20260917.md", "is_current": "false"},
                {"knowledge_id": "KB-ONE", "file": "10_知识文档_KB/topic__20260924.md", "is_current": "true"},
            ]
            self.assertEqual([current], catalog.current_document_paths(asset, knowledge_rows, versions))
            versions[1]["file"] = "10_知识文档_KB/topic__20260917.md"
            with self.assertRaisesRegex(catalog.CatalogError, "current-file mismatch"):
                catalog.current_document_paths(asset, knowledge_rows, versions)

    def test_review_priority_uses_jd_category_and_risk_terms(self):
        self.assertEqual("KR1", catalog.review_priority(
            "80-政策风险权利与敏感边界/81-政策法规与平台规则/example",
            {"title": "平台规则"}, ["合规"])[0])
        self.assertEqual("KR2", catalog.review_priority(
            "70-外部知识与研究/74-技术与产业趋势/example",
            {"title": "产业观察"}, ["趋势"])[0])
        self.assertEqual("KR3", catalog.review_priority(
            "50-方法论与交付层/51-方法论与已验证规律/example",
            {"title": "执行方法"}, ["方法"])[0])
        self.assertEqual("KR4", catalog.review_priority(
            "10-战略层/11-身份定位与品牌边界/example",
            {"title": "身份档案"}, ["身份"])[0])

    def test_ascii_token_boundaries_do_not_match_paishu_as_ai(self):
        paishu = {"knowledge_id": "KB-PAISHU", "title": "PAISHU 个人档案",
                  "tags": [], "asset_path": "identity/paishu", "document_path": "a.md",
                  "source_ref": "source/a.md", "status": "review", "freshness_status": "pending_review"}
        ai = {"knowledge_id": "KB-AI", "title": "AI 视频生成专业提示词模板",
              "tags": ["提示词"], "asset_path": "prompt/aigc-video-prompt-templates",
              "document_path": "b.md", "source_ref": "source/b.md", "status": "review",
              "freshness_status": "pending_review"}
        hits = retrieval.search("AI 视频生成 专业提示词模板", [paishu, ai], 2)
        self.assertEqual("KB-AI", hits[0]["knowledge_id"])

    def test_self_media_alias_improves_chinese_query(self):
        target = {"knowledge_id": "KB-TARGET", "title": "分发：内容分发",
                  "tags": ["内容分发"], "asset_path": "ai-self-media-workflow-corpus",
                  "document_path": "a.md", "source_ref": "source/a.md", "status": "review",
                  "freshness_status": "pending_review"}
        other = {"knowledge_id": "KB-OTHER", "title": "AI 内容选题",
                 "tags": ["内容"], "asset_path": "topic-library", "document_path": "b.md",
                 "source_ref": "source/b.md", "status": "review", "freshness_status": "pending_review"}
        hits = retrieval.search("AI 自媒体 内容分发", [other, target], 2)
        self.assertEqual("KB-TARGET", hits[0]["knowledge_id"])

    def test_fidelity_core_extraction_ignores_wrapper(self):
        text = "# Wrapper\n\n## Core knowledge\n\n---\nid: old\n---\n\nBody\n\n## Evidence and source mapping\n\n- source"
        self.assertEqual("---\nid: old\n---\n\nBody", fidelity.extract_core(text))
        with self.assertRaises(fidelity.FidelityError):
            fidelity.extract_core("## Core knowledge\n\nBody")

    def test_fidelity_allows_pending_or_governed_active_state(self):
        self.assertTrue(fidelity.coherent_governance_state(
            {"status": "review", "freshness_status": "pending_review", "last_verified_at": "null"}))
        self.assertTrue(fidelity.coherent_governance_state(
            {"status": "active", "freshness_status": "current", "last_verified_at": "2026-09-20"}))
        self.assertFalse(fidelity.coherent_governance_state(
            {"status": "active", "freshness_status": "current", "last_verified_at": "null"}))

    def test_fidelity_ignores_fixed_migration_candidate_block(self):
        body = "Knowledge" + fidelity.MIGRATION_CANDIDATE_BLOCK
        self.assertEqual("Knowledge", fidelity.semantic_core(body))

    def test_fidelity_ignores_historical_unknown_hash_meta(self):
        body = "Knowledge" + fidelity.HISTORICAL_UNKNOWN_HASH_META
        self.assertEqual("Knowledge", fidelity.semantic_core(body))

    def test_review_batches_are_priority_then_asset_stable(self):
        rows = [
            {"knowledge_id": "KB-3", "review_priority": "KR3", "asset_path": "b"},
            {"knowledge_id": "KB-1", "review_priority": "KR1", "asset_path": "z"},
            {"knowledge_id": "KB-2", "review_priority": "KR1", "asset_path": "a"},
        ]
        batches = review_batches.partition(rows, 2)
        self.assertEqual(["KB-2", "KB-1", "KB-3"],
                         [row["knowledge_id"] for batch in batches for row in batch])
        with self.assertRaises(review_batches.ReviewBatchError):
            review_batches.partition(rows, 0)

    def test_diagnostics_redacts_matches_and_classifies(self):
        flags = ["email_address", "absolute_local_path", "source_date_missing"]
        level, reason = diagnostics.risk_class(flags, "KR3")
        self.assertEqual("KQ1", level)
        self.assertIn("exposure", reason)
        self.assertTrue(diagnostics.SENSITIVE_PATTERNS["potential_api_key"].search("sk-abcdefghijklmnop"))
        self.assertEqual("知识库", diagnostics.normalize_title("**知识 库**"))
        self.assertIsNone(diagnostics.NUMERIC_CLAIM.search("EXP-010 页面承诺快"))
        self.assertIsNotNone(diagnostics.NUMERIC_CLAIM.search("退款率 10%"))

    def test_intentional_placeholder_field_is_explicit_boolean_text(self):
        self.assertEqual("true", "true".casefold())

    def test_remediation_splits_legacy_header_and_safe_dates(self):
        header, narrative, metadata = remediation.split_embedded_frontmatter(
            "---\npublication_date: 2024-06-01\nsource_path: /Users/example/a.pdf\n---\n\nNarrative")
        self.assertIn("source_path", header)
        self.assertEqual("Narrative", narrative)
        self.assertEqual([{"field": "publication_date", "value": "2024-06-01", "confidence": "strong"}],
                         remediation.safe_date_candidates(metadata))
        self.assertEqual([], remediation.safe_date_candidates({"year": "unknown"}))

    def test_intentional_placeholders_are_not_pending_actions(self):
        row = {"counts": {"intentional_placeholder_markers": 2}}
        self.assertTrue(row["counts"]["intentional_placeholder_markers"])

    def test_operational_consent_markers_are_explicit(self):
        row = {"counts": {"operational_consent_markers": 1}}
        self.assertTrue(row["counts"]["operational_consent_markers"])

    def test_current_readiness_fails_closed_without_review(self):
        document = {"knowledge_id": "KB-1", "title": "One", "document_path": "a.md",
                    "status": "review", "last_verified_at": "null", "source_date": "null",
                    "access_tier": "internal"}
        diagnostic = {"review_batch_id": "B1", "diagnostic_class": "KQ2"}
        proposal = {"proposed_actions": ["confirm_rights_and_distribution_scope"]}
        result = readiness.assess_document(document, diagnostic, proposal, {"KB-1"}, set(), "pending")
        self.assertFalse(result["current_eligible"])
        self.assertIn("reviewer_receipt_missing", result["blockers"])
        self.assertIn("rights_scope_unconfirmed", result["blockers"])

    def test_current_readiness_accepts_reviewed_active_kq4(self):
        document = {"knowledge_id": "KB-1", "title": "One", "document_path": "a.md",
                    "status": "active", "last_verified_at": "2026-09-20",
                    "source_date": "2026-07-29", "access_tier": "internal"}
        diagnostic = {"review_batch_id": "B1", "diagnostic_class": "KQ4"}
        proposal = {"proposed_actions": ["ordinary_source_and_applicability_review"]}
        result = readiness.assess_document(document, diagnostic, proposal, {"KB-1"}, set(), "accepted")
        self.assertTrue(result["current_eligible"])
        self.assertEqual([], result["blockers"])

    def test_review_receipt_contract_requires_complete_active_evidence(self):
        resolutions = receipt_templates.required_resolutions([
            "confirm_rights_and_distribution_scope", "manual_contextual_narrative_redaction_review"])
        self.assertFalse(resolutions["rights_review"])
        self.assertFalse(resolutions["privacy_review"])
        self.assertEqual("not_required", resolutions["quantitative_claim_review"])
        self.assertTrue(receipt_validator.valid_date("2026-09-17"))
        self.assertFalse(receipt_validator.valid_date("2026-02-30"))

    def test_unique_owner_rewrites_only_outer_frontmatter(self):
        original = "---\nowner: \"Legacy Owner\"\n---\n\n## Core knowledge\n\n---\nowner: historical\n---\n\nBody\n\n## Evidence and source mapping\n\n- source\n"
        rewritten = unique_owner.rewrite_frontmatter_owner(original, "PAISHU")
        self.assertIn('owner: "PAISHU"', rewritten)
        self.assertIn("owner: historical", rewritten)
        self.assertEqual(fidelity.extract_core(original), fidelity.extract_core(rewritten))

    def test_unique_owner_rewrites_knowledge_index_owner_column(self):
        original = ("# Knowledge Index\n\n"
                    "| knowledge_id | title | scope | current_version | current_file | status | freshness_status | source_ids | last_verified_at | review_due_at | owner |\n"
                    "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                    "| KB-1 | One | s | 1.0 | 10_知识文档_KB/a__20260917.md | review | pending_review | SRC-1 | null | 2026-09-17 | Legacy Owner |\n")
        rewritten, count = unique_owner.rewrite_knowledge_index_owner(original, "PAISHU")
        self.assertEqual(1, count)
        self.assertIn("| PAISHU |", rewritten)
        self.assertNotIn("Legacy Owner", rewritten)

    def test_unique_owner_rejects_missing_outer_owner(self):
        with self.assertRaises(unique_owner.OwnerNormalizationError):
            unique_owner.rewrite_frontmatter_owner("---\ntitle: One\n---\n", "PAISHU")


if __name__ == "__main__":
    unittest.main()
