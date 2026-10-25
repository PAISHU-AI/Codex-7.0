"""Read-only regression for the accepted r11 -> r12 -> r13 knowledge lineage."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

from scripts import apply_markdown_review_revision_batch as batch
from scripts import prepare_review_wording_batch15 as prep
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator

ROOT = Path(__file__).resolve().parents[1]
KB = ROOT / "knowledge-retrieval"
GLOBAL = KB / "10_GOVERNANCE/global-markdown-first-catalog"


class ReviewWordingBatch15Tests(unittest.TestCase):
    def test_all_fifteen_candidates_equal_exact_transform(self) -> None:
        manifest = json.loads((GLOBAL / "REVIEW_WORDING_BATCH15_PRESTATE__20260928.json")
                              .read_text(encoding="utf-8"))
        self.assertEqual(15, len(manifest["items"]))
        self.assertEqual(set(prep.TARGETS),
                         {item["knowledge_id"] for item in manifest["items"]})
        for item in manifest["items"]:
            with self.subTest(kid=item["knowledge_id"]):
                asset, declared_old_sha = prep.TARGETS[item["knowledge_id"]]
                self.assertEqual(asset, item["asset_path"])
                old_path = KB / asset / item["old_file"]
                new_path = KB / asset / item["new_file"]
                self.assertEqual(declared_old_sha, batch.sha(old_path.read_bytes()))
                rows = batch.table_rows(
                    KB / asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md",
                    "SOURCE_INDEX.md")
                old_meta = validator.parse_frontmatter(old_path)
                primary = batch.one(rows, relative_path=old_meta["source_ref"])
                expected = prep.transform(
                    item["knowledge_id"], item["old_file"],
                    old_path.read_text(encoding="utf-8"),
                    primary["sha256"].removeprefix("sha256:"), old_meta).encode("utf-8")
                self.assertEqual(expected, new_path.read_bytes())
                self.assertEqual(manifest["sha256"][asset + "/" + item["new_file"]],
                                 "sha256:" + batch.sha(expected))

    def test_r12_changes_only_fifteen_current_records(self) -> None:
        r11 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r11__20260928.json")
                         .read_text(encoding="utf-8"))
        r12 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r12__20260928.json")
                         .read_text(encoding="utf-8"))
        ledger.verify_old_digest(r11)
        ledger.verify_old_digest(r12)
        before = {row["knowledge_id"]: row for row in r11["records"]}
        after = {row["knowledge_id"]: row for row in r12["records"]}
        self.assertEqual(before.keys(), after.keys())
        changed = {kid for kid in before if before[kid] != after[kid]}
        self.assertEqual(set(prep.TARGETS), changed)
        self.assertEqual(748, len(before) - len(changed))
        self.assertEqual(r11["summary"], r12["summary"])
        for kid in changed:
            self.assertEqual({"current_document_path", "current_document_sha256"},
                             {field for field in before[kid]
                              if before[kid][field] != after[kid][field]})

    def test_r13_is_index_only_and_eight_due_dates_remain_held(self) -> None:
        r12 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r12__20260928.json")
                         .read_text(encoding="utf-8"))
        r13 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r13__20260928.json")
                         .read_text(encoding="utf-8"))
        ledger.verify_old_digest(r13)
        self.assertEqual(r12["records"], r13["records"])
        self.assertEqual(r12["summary"], r13["summary"])
        changed = {Path(rel).name for rel, sha in r13["source_inputs_sha256"].items()
                   if sha != r12["source_inputs_sha256"][rel]}
        self.assertEqual({"VERSION_INDEX.md", "catalog.json"}, changed)
        selection = json.loads((GLOBAL / "HEALTH8_PDF_VERSION_SELECTION__20260928.json")
                               .read_text(encoding="utf-8"))
        asset = KB / "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
        local_v = batch.table_rows(asset / validator.GOVERNANCE_DIR / "VERSION_INDEX.md",
                                   "VERSION_INDEX.md")
        global_v = validator.parse_markdown_table(
            GLOBAL / "VERSION_INDEX.md", validator.INDEX_COLUMNS["VERSION_INDEX.md"])
        local_k = validator.parse_markdown_table(
            asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md",
            validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"])
        for item in selection["items"]:
            kid = item["knowledge_id"]
            with self.subTest(kid=kid):
                self.assertEqual("2026-09-22",
                                 batch.one(local_v, knowledge_id=kid)["updated_at"])
                self.assertEqual("2026-09-22",
                                 batch.one(global_v, knowledge_id=kid)["updated_at"])
                self.assertEqual("2026-09-22",
                                 batch.one(local_k, knowledge_id=kid)["review_due_at"])


if __name__ == "__main__":
    unittest.main()
