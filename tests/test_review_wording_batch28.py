"""Read-only regression for the exact r13 -> r14 internal review batch."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

from scripts import apply_markdown_review_revision_batch as batch
from scripts import prepare_review_wording_batch15 as first
from scripts import prepare_review_wording_batch28 as second
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator

ROOT = Path(__file__).resolve().parents[1]
KB = ROOT / "knowledge-retrieval"
GLOBAL = KB / "10_GOVERNANCE/global-markdown-first-catalog"


class ReviewWordingBatch28Tests(unittest.TestCase):
    def test_all_twenty_eight_new_versions_equal_frozen_transform(self) -> None:
        manifest = json.loads((GLOBAL / "REVIEW_WORDING_BATCH28_PRESTATE__20260928.json")
                              .read_text(encoding="utf-8"))
        self.assertEqual(28, len(manifest["items"]))
        for item in manifest["items"]:
            with self.subTest(kid=item["knowledge_id"]):
                asset = item["asset_path"]
                old_path = KB / asset / item["old_file"]
                new_path = KB / asset / item["new_file"]
                meta = validator.parse_frontmatter(old_path)
                rows = batch.table_rows(
                    KB / asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md",
                    "SOURCE_INDEX.md")
                source = batch.one(rows, relative_path=meta["source_ref"])
                expected = second.transform(old_path.read_text(encoding="utf-8"),
                                            meta, item["old_file"],
                                            source["sha256"]).encode("utf-8")
                self.assertEqual(expected, new_path.read_bytes())
                self.assertEqual(manifest["sha256"][asset + "/" + item["old_file"]],
                                 "sha256:" + batch.sha(old_path.read_bytes()))
                self.assertEqual(manifest["sha256"][asset + "/" + item["new_file"]],
                                 "sha256:" + batch.sha(expected))

    def test_r14_changes_only_twenty_eight_paths_and_hashes(self) -> None:
        r13 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r13__20260928.json")
                         .read_text(encoding="utf-8"))
        r14 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r14__20260928.json")
                         .read_text(encoding="utf-8"))
        ledger.verify_old_digest(r14)
        before = {row["knowledge_id"]: row for row in r13["records"]}
        after = {row["knowledge_id"]: row for row in r14["records"]}
        changed = {kid for kid in before if before[kid] != after[kid]}
        manifest = json.loads((GLOBAL / "REVIEW_WORDING_BATCH28_PRESTATE__20260928.json")
                              .read_text(encoding="utf-8"))
        self.assertEqual({item["knowledge_id"] for item in manifest["items"]}, changed)
        self.assertEqual(28, len(changed))
        self.assertEqual(735, len(before) - len(changed))
        self.assertEqual(r13["summary"], r14["summary"])
        for kid in changed:
            self.assertEqual({"current_document_path", "current_document_sha256"},
                             {field for field in before[kid]
                              if before[kid][field] != after[kid][field]})
            self.assertEqual("internal", after[kid]["access_tier"])
            self.assertEqual("review", after[kid]["status"])

    def test_remaining_exact_template_hits_are_not_internal(self) -> None:
        catalog = json.loads((GLOBAL / "catalog.json").read_text(encoding="utf-8"))
        remaining = []
        for row in catalog["documents"]:
            if row["status"] != "review":
                continue
            body = (KB / row["document_path"]).read_text(encoding="utf-8")
            if first.OLD_CANDIDATE in body or first.OLD_BOUNDARY in body:
                remaining.append(row)
        self.assertEqual(1, len(remaining))
        self.assertEqual({"confidential": 0, "public": 1},
                         {tier: sum(row["access_tier"] == tier for row in remaining)
                          for tier in {"confidential", "public"}})


if __name__ == "__main__":
    unittest.main()
