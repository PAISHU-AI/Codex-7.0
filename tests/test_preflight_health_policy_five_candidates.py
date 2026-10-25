from __future__ import annotations

from pathlib import Path
import shutil
import tempfile
import unittest

from scripts import preflight_health_policy_five_candidates as subject
from scripts import refresh_health_policy_five_ledger as ledger
from scripts.validate_markdown_first_knowledge_assets import (
    INDEX_COLUMNS, clean_cell, parse_frontmatter, parse_markdown_table,
)


PROJECT = Path(__file__).resolve().parent.parent


class CandidatePairTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="paishu-health-five-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.suffix = ledger.SUFFIXES[0]
        old_sid = ledger.TARGETS["KB-71-HEALTH-REPORT-" + self.suffix][2]
        real_pack = PROJECT / subject.PACK
        real_draft = next((real_pack / "knowledge-drafts").glob(
            f"*-{self.suffix.casefold()}-*__{subject.DAY}.md"))
        real_ref = real_pack / "source-references" / f"URL_REFERENCE__{self.suffix}.md"
        self.draft = self.copy(real_draft, self.root / subject.PACK / "knowledge-drafts" / real_draft.name)
        self.ref = self.copy(real_ref, self.root / subject.PACK / "source-references" / real_ref.name)
        old_rel = parse_frontmatter(real_draft)["supersedes"]
        old_doc = PROJECT / subject.ASSET / old_rel
        self.old_doc = self.copy(old_doc, self.root / subject.ASSET / old_rel)
        index = PROJECT / subject.ASSET / "20_治理索引_GOVERNANCE/SOURCE_INDEX.md"
        rows = parse_markdown_table(index, INDEX_COLUMNS["SOURCE_INDEX.md"])
        old_row = next(row for row in rows if clean_cell(row["source_id"]) == old_sid)
        self.source_rows = {old_sid: old_row}
        old_source_rel = clean_cell(old_row["relative_path"])
        self.copy(PROJECT / subject.ASSET / old_source_rel,
                  self.root / subject.ASSET / old_source_rel)

    @staticmethod
    def copy(source: Path, target: Path) -> Path:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        return target

    def test_exact_pair_passes_without_writing_formal_targets(self) -> None:
        result = subject.candidate_pair(self.root, self.suffix, self.source_rows)
        self.assertEqual("KB-71-HEALTH-REPORT-" + self.suffix, result["knowledge_id"])
        self.assertFalse((self.root / result["formal_document_target"]).exists())
        self.assertFalse((self.root / result["formal_source_target"]).exists())

    def test_candidate_byte_change_fails_closed(self) -> None:
        self.draft.write_bytes(self.draft.read_bytes() + b"\nchanged")
        with self.assertRaisesRegex(subject.PreflightError, "candidate_document_drift"):
            subject.candidate_pair(self.root, self.suffix, self.source_rows)

    def test_old_document_byte_change_fails_closed(self) -> None:
        self.old_doc.write_bytes(self.old_doc.read_bytes() + b"\nchanged")
        with self.assertRaisesRegex(subject.PreflightError, "old_document_drift"):
            subject.candidate_pair(self.root, self.suffix, self.source_rows)

    def test_source_target_collision_fails_closed(self) -> None:
        target = self.root / subject.ASSET / f"00_知识源文件_SOURCE/SRC-{subject.DAY}-001/URL_REFERENCE__{self.suffix}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("occupied", encoding="utf-8")
        with self.assertRaisesRegex(subject.PreflightError, "formal_target_occupied"):
            subject.candidate_pair(self.root, self.suffix, self.source_rows)

    def test_business_day_drift_fails_before_other_reads(self) -> None:
        with self.assertRaisesRegex(subject.PreflightError, "business_date_drift"):
            subject.preflight(self.root, business_day="20260927")


if __name__ == "__main__":
    unittest.main()
