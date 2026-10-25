"""Exact local-only confidential wording batch regression; no content logging."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

from scripts import apply_markdown_review_revision_batch as batch
from scripts import prepare_review_wording_batch28 as transform
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator

ROOT = Path(__file__).resolve().parents[1]
KB = ROOT / "knowledge-retrieval"
GLOBAL = KB / "10_GOVERNANCE/global-markdown-first-catalog"


class ConfidentialReviewWordingBatch24Tests(unittest.TestCase):
    def test_tier_downgrade_and_public_are_rejected(self) -> None:
        manifest = json.loads((GLOBAL / "CONFIDENTIAL_REVIEW_WORDING_BATCH24_PRESTATE__20260928.json")
                              .read_text(encoding="utf-8"))
        item = manifest["items"][0]
        meta = validator.parse_frontmatter(KB / item["asset_path"] / item["old_file"])
        with self.assertRaisesRegex(ValueError, "old metadata drift"):
            transform.transform("", meta, item["old_file"], "sha256:0",
                                "internal")
        with self.assertRaisesRegex(ValueError, "old metadata drift"):
            transform.transform("", meta, item["old_file"], "sha256:0",
                                "public")

    def test_exact_transform_and_source_bytes(self) -> None:
        manifest = json.loads((GLOBAL / "CONFIDENTIAL_REVIEW_WORDING_BATCH24_PRESTATE__20260928.json")
                              .read_text(encoding="utf-8"))
        self.assertEqual(24, len(manifest["items"]))
        self.assertEqual({"confidential"},
                         {item["access_tier"] for item in manifest["items"]})
        for item in manifest["items"]:
            asset = item["asset_path"]
            old_path = KB / asset / item["old_file"]
            new_path = KB / asset / item["new_file"]
            meta = validator.parse_frontmatter(old_path)
            source_rows = batch.table_rows(
                KB / asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md",
                "SOURCE_INDEX.md")
            primary = batch.one(source_rows, relative_path=meta["source_ref"])
            expected = transform.transform(old_path.read_text(encoding="utf-8"),
                                           meta, item["old_file"], primary["sha256"],
                                           "confidential").encode("utf-8")
            with self.subTest(kid=item["knowledge_id"]):
                self.assertEqual(expected, new_path.read_bytes())
                self.assertEqual("sha256:" + batch.sha(old_path.read_bytes()),
                                 manifest["sha256"][asset + "/" + item["old_file"]])
                self.assertEqual("sha256:" + batch.sha(expected),
                                 manifest["sha256"][asset + "/" + item["new_file"]])
                new_meta = validator.parse_frontmatter(new_path)
                for field in ("knowledge_id", "status", "freshness_status",
                              "access_tier", "source_ids", "source_ref",
                              "last_verified_at", "owner"):
                    self.assertEqual(meta[field], new_meta[field])
                for sid in validator.split_values(meta["source_ids"]):
                    row = batch.one(source_rows, source_id=sid)
                    source_path = KB / asset / row["relative_path"]
                    self.assertEqual("confidential", row["access_tier"])
                    self.assertEqual(row["sha256"].removeprefix("sha256:"),
                                     batch.sha(source_path.read_bytes()))

    def test_r15_delta_is_only_twenty_four_current_paths_and_hashes(self) -> None:
        r14 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r14__20260928.json")
                         .read_text(encoding="utf-8"))
        r15 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r15__20260928.json")
                         .read_text(encoding="utf-8"))
        ledger.verify_old_digest(r15)
        before = {row["knowledge_id"]: row for row in r14["records"]}
        after = {row["knowledge_id"]: row for row in r15["records"]}
        manifest = json.loads((GLOBAL / "CONFIDENTIAL_REVIEW_WORDING_BATCH24_PRESTATE__20260928.json")
                              .read_text(encoding="utf-8"))
        selected = {item["knowledge_id"] for item in manifest["items"]}
        self.assertEqual(selected, {kid for kid in before if before[kid] != after[kid]})
        self.assertEqual(739, len(before) - len(selected))
        self.assertEqual(r14["summary"], r15["summary"])
        for kid in selected:
            self.assertEqual({"current_document_path", "current_document_sha256"},
                             {key for key in before[kid]
                              if before[kid][key] != after[kid][key]})
            self.assertEqual("confidential", after[kid]["access_tier"])
            self.assertIsNone(after[kid]["published_external_id"])


if __name__ == "__main__":
    unittest.main()
