"""Exact same-text health review batch regression without raw contact output."""
from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

from scripts import apply_markdown_review_revision_batch as batch
from scripts import prepare_health_r24_short12_revision as cards
from scripts import prepare_health_r25_duplicate25_revision as prep
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import refresh_full_corpus_health_r25 as refresh
from scripts import validate_markdown_first_knowledge_assets as validator

ROOT = Path(__file__).resolve().parents[1]
KB = ROOT / "knowledge-retrieval"
GLOBAL = KB / "10_GOVERNANCE/global-markdown-first-catalog"


class HealthR25Duplicate25Tests(unittest.TestCase):
    def test_all_new_versions_match_exact_transform_and_keep_sources(self) -> None:
        selection = json.loads((GLOBAL / "HEALTH_R25_DUPLICATE_TRANSCRIPTION_SELECTION__20260928.json")
                               .read_text(encoding="utf-8"))
        manifest = json.loads((GLOBAL / "HEALTH_R25_DUPLICATE25_REVISION_PRESTATE__20260928.json")
                              .read_text(encoding="utf-8"))
        by_id = {x["knowledge_id"]: x for x in manifest["items"]}
        self.assertEqual(25, len(by_id))
        self.assertEqual(12, len(selection["groups"]))
        contact = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}|(?<!\d)1[3-9]\d{9}(?!\d)", re.I)
        for group in selection["groups"]:
            gid = group["group_id"]
            kind, claim, locator, gaps = prep.GROUP_CARDS[gid]
            card = (kind, claim, locator, gaps + prep.DUPLICATE_BOUNDARY)
            for kid in group["knowledge_ids"]:
                with self.subTest(kid=kid):
                    item = by_id[kid]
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
                    expected = cards.transform(
                        old_path.read_text(encoding="utf-8"), old_meta,
                        item["old_file"], sid, source["sha256"], card)
                    self.assertEqual(expected, new_path.read_bytes())
                    self.assertEqual(source["sha256"].removeprefix("sha256:"),
                                     batch.sha(source_path.read_bytes()))
                    self.assertEqual(manifest["sha256"][asset + "/" + item["old_file"]],
                                     "sha256:" + batch.sha(old_path.read_bytes()))
                    self.assertEqual(manifest["sha256"][asset + "/" + item["new_file"]],
                                     "sha256:" + batch.sha(expected))
                    new_text = expected.decode("utf-8")
                    self.assertNotIn("## 完整转换文本", new_text)
                    self.assertIsNone(contact.search(new_text))
                    new_meta = validator.parse_frontmatter(new_path)
                    for field in ("knowledge_id", "status", "freshness_status",
                                  "access_tier", "source_ids", "source_ref",
                                  "source_date", "last_verified_at", "owner"):
                        self.assertEqual(old_meta[field], new_meta[field])

    def test_r17_delta_and_risk_flag_clear_are_exact(self) -> None:
        r16 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r16__20260928.json")
                         .read_text(encoding="utf-8"))
        r17 = json.loads((GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r17__20260928.json")
                         .read_text(encoding="utf-8"))
        ledger.verify_old_digest(r17)
        before = {r["knowledge_id"]: r for r in r16["records"]}
        after = {r["knowledge_id"]: r for r in r17["records"]}
        manifest = json.loads((GLOBAL / "HEALTH_R25_DUPLICATE25_REVISION_PRESTATE__20260928.json")
                              .read_text(encoding="utf-8"))
        selected = {x["knowledge_id"] for x in manifest["items"]}
        self.assertEqual(selected, {kid for kid in before if before[kid] != after[kid]})
        self.assertEqual(738, len(before) - len(selected))
        self.assertEqual(71, r17["summary"]["cross_flags"]["third_party_insert"])
        self.assertEqual(74, r16["summary"]["cross_flags"]["third_party_insert"])
        for kid in selected:
            fields = {key for key in before[kid] if before[kid][key] != after[kid][key]}
            expected = {"current_document_path", "current_document_sha256"}
            if kid in refresh.CLEARED_INSERT_IDS:
                expected.add("flags")
                self.assertFalse(after[kid]["flags"]["third_party_insert"])
            self.assertEqual(expected, fields)
            self.assertEqual("review", after[kid]["status"])
            self.assertEqual("internal", after[kid]["access_tier"])


if __name__ == "__main__":
    unittest.main()
