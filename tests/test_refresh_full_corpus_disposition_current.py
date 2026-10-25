from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import refresh_full_corpus_disposition_current as subject
from scripts import refresh_full_corpus_disposition_ledger as prior


ROOT = Path(__file__).resolve().parents[1]
STAMP = "2026-09-28T12:45:00+08:00"


class CurrentLedgerRefreshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # r09 is a frozen historical transition after later ledger revisions.
        cls.old = json.loads((ROOT / subject.OLD_JSON).read_text(encoding="utf-8"))
        cls.catalog = json.loads((ROOT / subject.CATALOG_DIR / "catalog.json")
                                 .read_text(encoding="utf-8"))
        r09 = json.loads((ROOT / subject.OUTPUT_JSON).read_text(encoding="utf-8"))
        prior_target = {row["knowledge_id"]: row for row in r09["records"]}
        for row in cls.catalog["documents"]:
            if row["knowledge_id"] in subject.TARGET_IDS:
                continue
            historical = prior_target[row["knowledge_id"]]
            row["document_path"] = historical["current_document_path"]
        cls.catalog["catalog_digest"] = subject.catalog_builder.digest(
            {key: value for key, value in cls.catalog.items() if key != "catalog_digest"})

    @staticmethod
    def current_input_hashes() -> dict[str, str]:
        return {relative: prior.sha256((ROOT / relative).read_bytes())
                for relative in subject.CURRENT_INPUT_SHA}

    def test_historical_r09_is_read_only_and_exact_eight(self):
        targets = [ROOT / subject.OUTPUT_JSON, ROOT / subject.OUTPUT_MD]
        before = [path.read_bytes() for path in targets]
        current = json.loads(before[0])
        prior.verify_old_digest(current)
        old_by_id = {row["knowledge_id"]: row for row in self.old["records"]}
        changed = sorted(row["knowledge_id"] for row in current["records"]
                         if row != old_by_id[row["knowledge_id"]])
        self.assertEqual(763, len(current["records"]))
        self.assertEqual(sorted(subject.TARGET_IDS), changed)
        self.assertEqual(755, len(current["records"]) - len(changed))
        self.assertEqual(80, current["summary"]["published_internal"])
        self.assertEqual(before, [path.read_bytes() for path in targets])

    def test_r08_json_and_markdown_are_both_byte_bound(self):
        with patch.object(subject, "OLD_SHA", "sha256:" + "0" * 64):
            with self.assertRaisesRegex(subject.RefreshError, "r08_file_sha_drift"):
                subject.verify_inputs(ROOT)
        with patch.object(subject, "OLD_MD_SHA", "sha256:" + "0" * 64):
            with self.assertRaisesRegex(subject.RefreshError, "r08_md_sha_drift"):
                subject.verify_inputs(ROOT)

    def test_current_global_catalog_and_source_index_are_byte_bound(self):
        baseline = self.current_input_hashes()
        for name in ("catalog.json", "SOURCE_INDEX.md", "KNOWLEDGE_INDEX.md",
                     "VERSION_INDEX.md"):
            key = str(subject.CATALOG_DIR / name)
            expected = dict(baseline)
            expected[key] = "sha256:" + "0" * 64
            with self.subTest(name=name), patch.object(subject, "CURRENT_INPUT_SHA", expected):
                with self.assertRaisesRegex(subject.RefreshError,
                                            "current_input_drift:" + key):
                    subject.verify_inputs(ROOT)

    def test_catalog_digest_or_date_drift_fails(self):
        changed = deepcopy(self.catalog)
        changed["catalog_digest"] = "sha256:" + "0" * 64
        with patch.object(prior, "verify_current_catalog", return_value=changed):
            with self.assertRaisesRegex(subject.RefreshError, "catalog_digest_drift"):
                subject.verify_catalog(ROOT)
        changed = deepcopy(self.catalog)
        changed["business_date"] = "2026-09-27"
        changed["catalog_digest"] = subject.catalog_builder.digest(
            {key: value for key, value in changed.items() if key != "catalog_digest"})
        with patch.object(prior, "verify_current_catalog", return_value=changed):
            with self.assertRaisesRegex(subject.RefreshError, "catalog_date_drift"):
                subject.verify_catalog(ROOT)

    def test_non_target_path_or_bytes_cannot_change(self):
        changed = deepcopy(self.catalog)
        non_target = next(row for row in changed["documents"]
                          if row["knowledge_id"] not in subject.TARGET_IDS)
        target = next(row for row in changed["documents"]
                      if row["knowledge_id"] in subject.TARGET_IDS)
        non_target["document_path"] = target["document_path"]
        with self.assertRaisesRegex(subject.RefreshError, "non_target_record_drift"):
            subject.reconcile(self.old, changed, ROOT / "knowledge-retrieval")

    def test_target_status_source_and_flags_are_frozen(self):
        target_id = next(iter(subject.TARGET_IDS))
        for field, value, code in (
            ("status", "active", "governance_drift"),
            ("source_ref", "changed.md", "source_lineage_drift"),
        ):
            changed = deepcopy(self.catalog)
            row = next(row for row in changed["documents"] if row["knowledge_id"] == target_id)
            row[field] = value
            with self.subTest(field=field), self.assertRaisesRegex(subject.RefreshError, code):
                subject.reconcile(self.old, changed, ROOT / "knowledge-retrieval")
        old = deepcopy(self.old)
        row = next(row for row in old["records"] if row["knowledge_id"] == target_id)
        row["flags"]["third_party_insert"] = not row["flags"]["third_party_insert"]
        with self.assertRaisesRegex(subject.RefreshError, "target_flags_drift"):
            subject.reconcile(old, self.catalog, ROOT / "knowledge-retrieval")

    def test_second_file_failure_removes_only_new_first_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output_json, output_md = root / "r09.json", root / "r09.md"
            survivor = root / "other.txt"
            survivor.write_text("user data", encoding="utf-8")

            def failing_writer(path, stream, data):
                if path == output_md:
                    stream.write(data[:3])
                    raise OSError("second write failed")
                stream.write(data)

            with self.assertRaisesRegex(OSError, "second write failed"):
                prior.write_new_pair(output_json, b"json", output_md, b"markdown",
                                     injector=failing_writer)
            self.assertFalse(output_json.exists())
            self.assertFalse(output_md.exists())
            self.assertEqual("user data", survivor.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
