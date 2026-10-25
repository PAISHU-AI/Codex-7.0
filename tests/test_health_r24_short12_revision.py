"""Read-only regression for the twelve source-bounded health review cards."""
from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

from scripts import apply_markdown_review_revision_batch as batch
from scripts import prepare_health_r24_short12_revision as prep
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator

ROOT = Path(__file__).resolve().parents[1]
KB = ROOT / "knowledge-retrieval"
GLOBAL = KB / "10_GOVERNANCE/global-markdown-first-catalog"


class HealthR24Short12Tests(unittest.TestCase):
    def test_new_versions_are_exact_source_bounded_transforms(self) -> None:
        manifest = json.loads((GLOBAL / "HEALTH_R24_SHORT12_REVISION_PRESTATE__20260928.json")
                              .read_text(encoding="utf-8"))
        self.assertEqual(12, len(manifest["items"]))
        self.assertEqual(7, sum(x[0] == "historical" for x in prep.CARDS.values()))
        self.assertEqual(5, sum(x[0] == "no_retain_content"
                                for x in prep.CARDS.values()))
        for item in manifest["items"]:
            with self.subTest(kid=item["knowledge_id"]):
                asset = item["asset_path"]
                old_path = KB / asset / item["old_file"]
                new_path = KB / asset / item["new_file"]
                old_meta = validator.parse_frontmatter(old_path)
                source_rows = batch.table_rows(
                    KB / asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md",
                    "SOURCE_INDEX.md")
                sid = validator.split_values(old_meta["source_ids"])[0]
                source = batch.one(source_rows, source_id=sid)
                source_path = KB / asset / source["relative_path"]
                expected = prep.transform(
                    old_path.read_text(encoding="utf-8"), old_meta,
                    item["old_file"], sid, source["sha256"],
                    prep.CARDS[item["knowledge_id"].rsplit("-", 1)[-1]])
                self.assertEqual(expected, new_path.read_bytes())
                self.assertEqual(source["sha256"].removeprefix("sha256:"),
                                 batch.sha(source_path.read_bytes()))
                self.assertEqual("sha256:" + batch.sha(old_path.read_bytes()),
                                 manifest["sha256"][asset + "/" + item["old_file"]])
                self.assertEqual("sha256:" + batch.sha(expected),
                                 manifest["sha256"][asset + "/" + item["new_file"]])
                new_text = expected.decode("utf-8")
                self.assertNotIn("## 完整转换文本", new_text)
                self.assertNotRegex(new_text, re.compile(
                    r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I))
                new_meta = validator.parse_frontmatter(new_path)
                for field in ("knowledge_id", "status", "freshness_status",
                              "access_tier", "source_ids", "source_ref",
                              "source_date", "last_verified_at", "owner"):
                    self.assertEqual(old_meta[field], new_meta[field])

    def test_r16_only_twelve_paths_and_hashes_change(self) -> None:
        r15 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r15__20260928.json")
                         .read_text(encoding="utf-8"))
        r16 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r16__20260928.json")
                         .read_text(encoding="utf-8"))
        ledger.verify_old_digest(r16)
        before = {r["knowledge_id"]: r for r in r15["records"]}
        after = {r["knowledge_id"]: r for r in r16["records"]}
        manifest = json.loads((GLOBAL / "HEALTH_R24_SHORT12_REVISION_PRESTATE__20260928.json")
                              .read_text(encoding="utf-8"))
        selected = {x["knowledge_id"] for x in manifest["items"]}
        self.assertEqual(selected, {kid for kid in before if before[kid] != after[kid]})
        self.assertEqual(751, len(before) - len(selected))
        self.assertEqual(r15["summary"], r16["summary"])
        for kid in selected:
            self.assertEqual({"current_document_path", "current_document_sha256"},
                             {field for field in before[kid]
                              if before[kid][field] != after[kid][field]})
            self.assertEqual("review", after[kid]["status"])
            self.assertEqual("internal", after[kid]["access_tier"])


if __name__ == "__main__":
    unittest.main()
