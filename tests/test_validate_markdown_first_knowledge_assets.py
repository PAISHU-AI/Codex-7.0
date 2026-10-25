from __future__ import annotations

import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT / "scripts/validate_markdown_first_knowledge_assets.py"
SPEC = importlib.util.spec_from_file_location("markdown_first_validator", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class MarkdownFirstKnowledgeValidatorTests(unittest.TestCase):
    def build_asset(self, root: Path) -> tuple[Path, Path]:
        asset = root / "06_RESEARCH" / "sample-asset"
        source_dir = asset / validator.SOURCE_DIR / "SRC-20260917-001"
        kb_dir = asset / validator.KNOWLEDGE_DIR
        gov_dir = asset / validator.GOVERNANCE_DIR
        source_dir.mkdir(parents=True)
        kb_dir.mkdir()
        gov_dir.mkdir()
        source = source_dir / "原始报告.pdf"
        source.write_bytes(b"real source bytes")
        digest = "sha256:" + hashlib.sha256(source.read_bytes()).hexdigest()
        relative_source = source.relative_to(asset).as_posix()
        knowledge_file = kb_dir / "示例知识__20260917.md"
        knowledge_file.write_text(
            f"""---
schema_version: paishu/markdown-knowledge-document-v1
id: KB-SAMPLE-001
knowledge_id: KB-SAMPLE-001
title: 示例知识
version: v1.0
status: active
freshness_status: current
knowledge_types: [fact]
owner: owner
access_tier: internal
source_ids: [SRC-20260917-001-01]
source_ref: {relative_source}
source_date: null
generated_at: 2026-09-17
updated_at: 2026-09-17
last_verified_at: 2026-09-17
last_reviewed: 2026-09-17
review_due_at: 2099-09-17
effective_until: null
tags: [示例]
supersedes: null
superseded_by: null
---

# 示例知识
""",
            encoding="utf-8",
        )
        (gov_dir / "GOVERNANCE.md").write_text("# Governance\n", encoding="utf-8")
        (gov_dir / "SOURCE_INDEX.md").write_text(
            f"""# Source Index

| source_id | relative_path | sha256 | source_date | registered_at | access_tier | linked_knowledge_ids | status |
|---|---|---|---|---|---|---|---|
| SRC-20260917-001-01 | `{relative_source}` | `{digest}` | null | 2026-09-17 | internal | KB-SAMPLE-001 | registered |
""",
            encoding="utf-8",
        )
        relative_knowledge = knowledge_file.relative_to(asset).as_posix()
        (gov_dir / "KNOWLEDGE_INDEX.md").write_text(
            f"""# Knowledge Index

| knowledge_id | title | scope | current_version | current_file | status | freshness_status | source_ids | last_verified_at | review_due_at | owner |
|---|---|---|---|---|---|---|---|---|---|---|
| KB-SAMPLE-001 | 示例知识 | internal | v1.0 | `{relative_knowledge}` | active | current | SRC-20260917-001-01 | 2026-09-17 | 2099-09-17 | owner |
""",
            encoding="utf-8",
        )
        (gov_dir / "VERSION_INDEX.md").write_text(
            f"""# Version Index

| knowledge_id | version | file | generated_at | updated_at | supersedes | superseded_by | is_current |
|---|---|---|---|---|---|---|---|
| KB-SAMPLE-001 | v1.0 | `{relative_knowledge}` | 2026-09-17 | 2026-09-17 | null | null | true |
""",
            encoding="utf-8",
        )
        (gov_dir / "TAG_INDEX.md").write_text(
            f"""# Tag Index

| tag | knowledge_ids | current_files | updated_at |
|---|---|---|---|
| 示例 | KB-SAMPLE-001 | `{relative_knowledge}` | 2026-09-17 |
""",
            encoding="utf-8",
        )
        return asset, source

    def test_valid_asset_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            errors, counts = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertEqual(errors, [])
            self.assertEqual(counts["sources"], 1)
            self.assertEqual(counts["knowledge_documents"], 1)

    def test_hash_drift_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, source = self.build_asset(root)
            source.write_bytes(b"mutated source bytes")
            errors, _ = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertTrue(any("source_sha256_mismatch" in item for item in errors))

    def test_non_markdown_in_knowledge_zone_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            (asset / validator.KNOWLEDGE_DIR / "forbidden.pdf").write_bytes(b"x")
            errors, _ = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertTrue(any("non_markdown_in_knowledge_zone" in item for item in errors))

    def test_overdue_review_requires_pending_review(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            errors, _ = validator.validate_asset(asset, root, validator.date(2100, 1, 1))
            self.assertTrue(any("review_due_at passed" in item for item in errors))

    def test_legacy_and_new_layout_cannot_mix(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            (asset / "source").mkdir()
            errors, _ = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertTrue(any("legacy_new_layout_mixed" in item for item in errors))

    def test_filename_date_must_match_generated_at(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            knowledge = asset / validator.KNOWLEDGE_DIR / "示例知识__20260917.md"
            content = knowledge.read_text(encoding="utf-8").replace(
                "generated_at: 2026-09-17", "generated_at: 2026-09-18"
            ).replace("updated_at: 2026-09-17", "updated_at: 2026-09-18")
            knowledge.write_text(content, encoding="utf-8")
            errors, _ = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertTrue(any("filename date does not match" in item for item in errors))

    def test_active_third_party_insert_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            knowledge = asset / validator.KNOWLEDGE_DIR / "示例知识__20260917.md"
            knowledge.write_text(
                knowledge.read_text(encoding="utf-8") + "\n## 第 2 页\n每日分享50+行业报告\n",
                encoding="utf-8",
            )
            errors, _ = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertTrue(any("active_third_party_insert" in item for item in errors))

    def test_review_third_party_insert_remains_readable(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            knowledge = asset / validator.KNOWLEDGE_DIR / "示例知识__20260917.md"
            knowledge.write_text(
                knowledge.read_text(encoding="utf-8").replace("status: active", "status: review")
                + "\n## 第 2 页\n每日分享50+行业报告\n",
                encoding="utf-8",
            )
            index = asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md"
            index.write_text(
                index.read_text(encoding="utf-8").replace("| active |", "| review |"),
                encoding="utf-8",
            )
            errors, counts = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertEqual(errors, [])
            self.assertEqual(counts["review_third_party_inserts"], 1)

    def test_active_third_party_mirror_watermark_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            knowledge = asset / validator.KNOWLEDGE_DIR / "示例知识__20260917.md"
            knowledge.write_text(
                knowledge.read_text(encoding="utf-8")
                + "\n## 第 10 页\n"
                + "userid:58234,docid:169262,date:2024-07-24,sgpjbg.com\n",
                encoding="utf-8",
            )
            errors, counts = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertTrue(any("active_third_party_mirror_watermark" in item for item in errors))
            self.assertEqual(counts["review_third_party_inserts"], 0)

    def test_review_third_party_mirror_watermark_counted_separately(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            knowledge = asset / validator.KNOWLEDGE_DIR / "示例知识__20260917.md"
            knowledge.write_text(
                knowledge.read_text(encoding="utf-8").replace("status: active", "status: review")
                + "\n## 第 10 页\n"
                + "本报告来源于三个皮匠报告站（www.sgpjbg.com）,"
                + "由用户Id:107695下载,文档Id:180092,下载日期:2024-11-06\n",
                encoding="utf-8",
            )
            index = asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md"
            index.write_text(
                index.read_text(encoding="utf-8").replace("| active |", "| review |"),
                encoding="utf-8",
            )
            errors, counts = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertEqual(errors, [])
            self.assertEqual(counts["review_third_party_inserts"], 0)
            self.assertEqual(counts["review_third_party_mirror_watermarks"], 1)

    def test_plain_mirror_url_is_not_a_watermark(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            knowledge = asset / validator.KNOWLEDGE_DIR / "示例知识__20260917.md"
            knowledge.write_text(
                knowledge.read_text(encoding="utf-8")
                + "\n## 第 10 页\n来源链接：https://www.sgpjbg.com/baogao/example.html\n",
                encoding="utf-8",
            )
            errors, counts = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertEqual(errors, [])
            self.assertEqual(counts["review_third_party_mirror_watermarks"], 0)

    def test_mirror_stamp_outside_page_body_is_not_a_watermark(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            knowledge = asset / validator.KNOWLEDGE_DIR / "示例知识__20260917.md"
            knowledge.write_text(
                knowledge.read_text(encoding="utf-8")
                + "\n来源注记：userid:58234,docid:169262,date:2024-07-24,sgpjbg.com\n",
                encoding="utf-8",
            )
            errors, counts = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertEqual(errors, [])
            self.assertEqual(counts["review_third_party_mirror_watermarks"], 0)

    def test_mirror_watermark_and_insert_marker_count_independently(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            knowledge = asset / validator.KNOWLEDGE_DIR / "示例知识__20260917.md"
            knowledge.write_text(
                knowledge.read_text(encoding="utf-8").replace("status: active", "status: review")
                + "\n## 第 2 页\n每日分享50+行业报告\n"
                + "\n## 第 11 页\n"
                + "本报告来源于三个皮匠报告站（www.sgpjbg.com）,"
                + "由用户Id:107695下载,文档Id:180092,下载日期:2024-11-06\n",
                encoding="utf-8",
            )
            index = asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md"
            index.write_text(
                index.read_text(encoding="utf-8").replace("| active |", "| review |"),
                encoding="utf-8",
            )
            errors, counts = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertEqual(errors, [])
            self.assertEqual(counts["review_third_party_inserts"], 1)
            self.assertEqual(counts["review_third_party_mirror_watermarks"], 1)

    def test_current_status_must_match_index(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, _ = self.build_asset(root)
            knowledge = asset / validator.KNOWLEDGE_DIR / "示例知识__20260917.md"
            knowledge.write_text(
                knowledge.read_text(encoding="utf-8").replace("status: active", "status: review"),
                encoding="utf-8",
            )
            errors, _ = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertTrue(any("current_status_mismatch" in item for item in errors))

    def test_source_access_tier_is_only_read_from_markdown_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.md"
            source.write_text("---\naccess_tier: restricted\n---\n# source\n", encoding="utf-8")
            self.assertEqual(validator.declared_source_access_tier(source), "restricted")
            source.write_text("# no frontmatter\n", encoding="utf-8")
            self.assertIsNone(validator.declared_source_access_tier(source))

    def test_active_source_access_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset, source = self.build_asset(root)
            old_relative = source.relative_to(asset).as_posix()
            old_digest = "sha256:" + hashlib.sha256(source.read_bytes()).hexdigest()
            replacement = source.with_suffix(".md")
            replacement.write_text(
                "---\naccess_tier: restricted\n---\n# Source evidence\n", encoding="utf-8"
            )
            source.unlink()
            new_relative = replacement.relative_to(asset).as_posix()
            new_digest = "sha256:" + hashlib.sha256(replacement.read_bytes()).hexdigest()
            source_index = asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md"
            source_index.write_text(
                source_index.read_text(encoding="utf-8")
                .replace(old_relative, new_relative)
                .replace(old_digest, new_digest),
                encoding="utf-8",
            )
            knowledge = asset / validator.KNOWLEDGE_DIR / "示例知识__20260917.md"
            knowledge.write_text(
                knowledge.read_text(encoding="utf-8").replace(old_relative, new_relative),
                encoding="utf-8",
            )
            errors, _ = validator.validate_asset(asset, root, validator.date(2026, 9, 17))
            self.assertTrue(any("active_source_access_mismatch" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
