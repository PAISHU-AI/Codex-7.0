from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import refresh_full_corpus_disposition_ledger as subject


class RefreshDispositionLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        asset = self.root / "asset"
        (asset / "10_知识文档_KB").mkdir(parents=True)
        (asset / "00_知识源文件_SOURCE").mkdir()
        (asset / "00_知识源文件_SOURCE/source.md").write_text("blank source", encoding="utf-8")
        (asset / "10_知识文档_KB/old.md").write_text("old", encoding="utf-8")
        (asset / "10_知识文档_KB/new.md").write_text("new", encoding="utf-8")
        (asset / "10_知识文档_KB/other.md").write_text("other", encoding="utf-8")
        self.source = [{"asset_path": "asset", "source_id": "SRC-1",
                        "relative_path": "00_知识源文件_SOURCE/source.md"}]
        self.old = [self.record("TARGET", "asset/10_知识文档_KB/old.md"),
                    self.record("OTHER", "asset/10_知识文档_KB/other.md")]
        self.current = [self.document("TARGET", "asset/10_知识文档_KB/new.md"),
                        self.document("OTHER", "asset/10_知识文档_KB/other.md")]

    def record(self, kid: str, path: str) -> dict:
        return {
            "knowledge_id": kid, "current_document_path": path,
            "current_document_sha256": subject.sha256((self.root / path).read_bytes()),
            "source_ref": "00_知识源文件_SOURCE/source.md", "source_ids": ["SRC-1"],
            "status": "review", "freshness_status": "pending_review", "access_tier": "internal",
            "disposition": "review_other", "published_external_id": None,
            "current_registered_pdf": False, "phase7_historical_disposition": None,
            "flags": {"third_party_insert": False, "source_access_mismatch": False},
        }

    @staticmethod
    def document(kid: str, path: str) -> dict:
        return {"knowledge_id": kid, "document_path": path, "asset_path": "asset",
                "source_ref": "00_知识源文件_SOURCE/source.md", "source_ids": ["SRC-1"],
                "status": "review", "freshness_status": "pending_review", "access_tier": "internal",
                "owner": "PAISHU", "last_verified_at": "null", "source_date": "null"}

    def reconcile(self, old=None, current=None):
        return subject.reconcile_records(old or self.old, current or self.current,
                                         self.root, {"TARGET"}, self.source, expected_count=2)

    def dual_rows(self):
        first, second = sorted(subject.BATCH28_TWO_TARGETS)
        (self.root / "asset/10_知识文档_KB/new2.md").write_text("new2", encoding="utf-8")
        old = [self.record(first, "asset/10_知识文档_KB/old.md"),
               self.record(second, "asset/10_知识文档_KB/other.md")]
        current = [self.document(first, "asset/10_知识文档_KB/new.md"),
                   self.document(second, "asset/10_知识文档_KB/new2.md")]
        return old, current

    def waic_rows(self):
        first, second = sorted(subject.BATCH31_WAIC_TWO_TARGETS)
        (self.root / "asset/10_知识文档_KB/new2.md").write_text("new2", encoding="utf-8")
        old = [self.record(first, "asset/10_知识文档_KB/old.md"),
               self.record(second, "asset/10_知识文档_KB/other.md")]
        current = [self.document(first, "asset/10_知识文档_KB/new.md"),
                   self.document(second, "asset/10_知识文档_KB/new2.md")]
        return old, current

    def test_current_target_version_switch_only(self):
        records, changed = self.reconcile()
        self.assertEqual(["TARGET"], changed)
        self.assertEqual(self.old[1], records[1])
        self.assertEqual("asset/10_知识文档_KB/new.md", records[0]["current_document_path"])
        self.assertEqual(subject.sha256(b"new"), records[0]["current_document_sha256"])

    def test_reading_protocol_registered_source_addition_is_exact(self):
        (self.root / "asset/00_知识源文件_SOURCE/current.md").write_text(
            "registered current standard", encoding="utf-8")
        source = [*self.source, {"asset_path": "asset", "source_id": "SRC-2",
                                 "relative_path": "00_知识源文件_SOURCE/current.md"}]
        old = [self.record("TARGET", "asset/10_知识文档_KB/old.md"),
               self.record("OTHER", "asset/10_知识文档_KB/other.md")]
        current = [self.document("TARGET", "asset/10_知识文档_KB/new.md"),
                   self.document("OTHER", "asset/10_知识文档_KB/other.md")]
        current[0]["source_ids"] = ["SRC-1", "SRC-2"]
        current[0]["source_ref"] = "00_知识源文件_SOURCE/current.md"
        with patch.multiple(subject, READING_PROTOCOL_TARGET="TARGET",
                            READING_PROTOCOL_OLD="asset/10_知识文档_KB/old.md",
                            READING_PROTOCOL_ADDITIONS=("SRC-2",)):
            rows, changed = subject.reconcile_records(old, current, self.root,
                                                      {"TARGET"}, source, expected_count=2)
            self.assertEqual(["TARGET"], changed)
            self.assertEqual(["SRC-1", "SRC-2"], rows[0]["source_ids"])
            wrong = deepcopy(current)
            wrong[0]["source_ids"] = ["SRC-2", "SRC-1"]
            with self.assertRaisesRegex(subject.RefreshError, "target_source_ids_changed"):
                subject.reconcile_records(old, wrong, self.root,
                                          {"TARGET"}, source, expected_count=2)

    def test_status_drift_is_rejected(self):
        current = deepcopy(self.current)
        current[0]["status"] = "active"
        with self.assertRaisesRegex(subject.RefreshError, "governance_drift:TARGET:status"):
            self.reconcile(current=current)

    def test_access_tier_drift_is_rejected(self):
        current = deepcopy(self.current)
        current[0]["access_tier"] = "confidential"
        with self.assertRaisesRegex(subject.RefreshError, "governance_drift:TARGET:access_tier"):
            self.reconcile(current=current)

    def test_non_target_record_change_is_rejected(self):
        current = deepcopy(self.current)
        current[1]["source_ref"] = "00_知识源文件_SOURCE/other.md"
        with self.assertRaisesRegex(subject.RefreshError, "non_target_record_drift:OTHER"):
            self.reconcile(current=current)

    def test_multiple_allowed_ids_are_rejected(self):
        with self.assertRaisesRegex(subject.RefreshError, "two_target_scope"):
            subject.reconcile_records(self.old, self.current, self.root,
                                      {"TARGET", "OTHER"}, self.source, expected_count=2)

    def test_batch28_two_targets_change_only_lineage_fields(self):
        old, current = self.dual_rows()
        records, changed = subject.reconcile_records(old, current, self.root,
                                                     set(subject.BATCH28_TWO_TARGETS),
                                                     self.source, expected_count=2)
        self.assertEqual(sorted(subject.BATCH28_TWO_TARGETS), changed)
        self.assertEqual(["review_other", "review_other"], [r["disposition"] for r in records])
        self.assertTrue(all(r["source_ids"] == ["SRC-1"] for r in records))

    def test_batch28_dual_target_requires_review_paishu_null(self):
        old, current = self.dual_rows()
        current[0]["last_verified_at"] = "2026-09-25"
        with self.assertRaisesRegex(subject.RefreshError, "two_target_governance_drift"):
            subject.reconcile_records(old, current, self.root,
                                      set(subject.BATCH28_TWO_TARGETS), self.source,
                                      expected_count=2)

    def test_batch28_dual_target_rejects_changed_source_ids(self):
        old, current = self.dual_rows()
        current[0]["source_ids"] = ["SRC-1", "SRC-2"]
        sources = [*self.source, {"asset_path": "asset", "source_id": "SRC-2",
                                  "relative_path": "00_知识源文件_SOURCE/source.md"}]
        with self.assertRaisesRegex(subject.RefreshError, "target_source_ids_changed"):
            subject.reconcile_records(old, current, self.root,
                                      set(subject.BATCH28_TWO_TARGETS), sources,
                                      expected_count=2)

    def test_batch28_dual_target_rejects_unregistered_source_ref(self):
        old, current = self.dual_rows()
        (self.root / "asset/00_知识源文件_SOURCE/extra.md").write_text("extra", encoding="utf-8")
        current[0]["source_ref"] = "00_知识源文件_SOURCE/extra.md"
        with self.assertRaisesRegex(subject.RefreshError, "target_source_ref_not_registered"):
            subject.reconcile_records(old, current, self.root,
                                      set(subject.BATCH28_TWO_TARGETS), self.source,
                                      expected_count=2)

    def test_batch28_dual_target_rejects_sensitive_access_drift(self):
        old, current = self.dual_rows()
        current[0]["access_tier"] = "confidential"
        with self.assertRaisesRegex(subject.RefreshError, "governance_drift"):
            subject.reconcile_records(old, current, self.root,
                                      set(subject.BATCH28_TWO_TARGETS), self.source,
                                      expected_count=2)

    def test_batch28_dual_target_rejects_risk_flag_drift(self):
        old, current = self.dual_rows()
        old[0]["flags"]["third_party_insert"] = True
        with self.assertRaisesRegex(subject.RefreshError, "target_risk_flag_drift"):
            subject.reconcile_records(old, current, self.root,
                                      set(subject.BATCH28_TWO_TARGETS), self.source,
                                      expected_count=2)

    def test_batch28_dual_target_rejects_non_target_drift(self):
        old, current = self.dual_rows()
        old.append(self.record("EXTRA", "asset/10_知识文档_KB/other.md"))
        extra = self.document("EXTRA", "asset/10_知识文档_KB/other.md")
        extra["source_ref"] = "00_知识源文件_SOURCE/changed.md"
        current.append(extra)
        with self.assertRaisesRegex(subject.RefreshError, "non_target_record_drift:EXTRA"):
            subject.reconcile_records(old, current, self.root,
                                      set(subject.BATCH28_TWO_TARGETS), self.source,
                                      expected_count=3)

    def test_batch28_zero_unrelated_three_and_duplicate_targets_rejected(self):
        with self.assertRaisesRegex(subject.RefreshError, "target_count_required"):
            subject.checked_allowed_ids([])
        with self.assertRaisesRegex(subject.RefreshError, "three_target_scope"):
            subject.checked_allowed_ids(["A", "B", "C"])
        with self.assertRaisesRegex(subject.RefreshError, "duplicate_allowed_id"):
            subject.checked_allowed_ids(["TARGET", "TARGET"])

    def test_batch37_three_target_set_is_exact(self):
        self.assertEqual(set(subject.BATCH37_THREE_TARGETS),
                         subject.checked_allowed_ids(list(subject.BATCH37_THREE_TARGETS)))
        with self.assertRaisesRegex(subject.RefreshError, "three_target_scope"):
            subject.checked_allowed_ids(["A", "B", "C"])
        with self.assertRaisesRegex(subject.RefreshError, "target_count_required"):
            subject.checked_allowed_ids(["A", "B", "C", "D"])

    def test_batch37_archive_ids_are_append_only_for_exact_targets(self):
        ids = ("TARGET-A", "TARGET-B", "TARGET-C")
        (self.root / "asset/00_知识源文件_SOURCE/archive.zip").write_bytes(b"zip")
        old = [self.record(kid, "asset/10_知识文档_KB/old.md") for kid in ids]
        current = [self.document(kid, "asset/10_知识文档_KB/new.md") for kid in ids]
        sources = [*self.source, {"asset_path": "asset", "source_id": "ARC",
                                  "relative_path": "00_知识源文件_SOURCE/archive.zip"}]
        for row in current:
            row["source_ids"].append("ARC")
        lineage = {kid: ("old.md", "oldhash", "new.md", "newhash", ("ARC",))
                   for kid in ids}
        with patch.multiple(subject, BATCH37_THREE_TARGETS=frozenset(ids),
                            BATCH37_LINEAGE=lineage):
            records, changed = subject.reconcile_records(old, current, self.root,
                                                         set(ids), sources, expected_count=3)
            self.assertEqual(sorted(ids), changed)
            self.assertTrue(all(row["source_ids"] == ["SRC-1", "ARC"] for row in records))
            wrong = deepcopy(current)
            wrong[0]["source_ids"] = ["ARC", "SRC-1"]
            with self.assertRaisesRegex(subject.RefreshError, "target_source_ids_changed"):
                subject.reconcile_records(old, wrong, self.root, set(ids), sources,
                                          expected_count=3)

    def test_batch37_r07_markdown_reports_three_without_activation(self):
        ids = list(subject.BATCH37_THREE_TARGETS)
        old = {"ledger_digest": "old", "records": [self.record(kid, "asset/10_知识文档_KB/old.md")
                                                 for kid in ids]}
        new = {"ledger_digest": "new", "records": [self.record(kid, "asset/10_知识文档_KB/new.md")
                                                 for kid in ids]}
        old_path = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r06__20260925.json"
        out_path = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r07__20260925.json"
        first = subject.build_markdown(old_path, out_path, 6, 7, "20260925",
                                       old, new, ids, b"{}\n", "2026-09-25T22:40:00+08:00")
        second = subject.build_markdown(old_path, out_path, 6, 7, "20260925",
                                        old, new, list(reversed(ids)), b"{}\n",
                                        "2026-09-25T22:40:00+08:00")
        self.assertEqual(first, second)
        self.assertIn("其余 760", first.decode())
        self.assertIn("不得因台账刷新而激活", first.decode())

    def test_batch31_exact_two_target_set_only(self):
        self.assertEqual(set(subject.BATCH31_WAIC_TWO_TARGETS),
                         subject.checked_allowed_ids(list(subject.BATCH31_WAIC_TWO_TARGETS)))
        with self.assertRaisesRegex(subject.RefreshError, "two_target_scope"):
            subject.checked_allowed_ids([next(iter(subject.BATCH28_TWO_TARGETS)),
                                         next(iter(subject.BATCH31_WAIC_TWO_TARGETS))])
        with self.assertRaisesRegex(subject.RefreshError, "two_target_scope"):
            subject.checked_allowed_ids(["UNRELATED-A", "UNRELATED-B"])

    def test_other2_exact_lineage_and_content_drift(self):
        ids = sorted(subject.OTHER2_TARGETS)
        (self.root / "asset/10_知识文档_KB/new2.md").write_text("new2", encoding="utf-8")
        old = [self.record(ids[0], "asset/10_知识文档_KB/old.md"),
               self.record(ids[1], "asset/10_知识文档_KB/other.md")]
        current = [self.document(ids[0], "asset/10_知识文档_KB/new.md"),
                   self.document(ids[1], "asset/10_知识文档_KB/new2.md")]
        names = (("old.md", "new.md"), ("other.md", "new2.md"))
        lineage = {}
        items = []
        hashes = {}
        for kid, (old_name, new_name) in zip(ids, names):
            old_rel = "asset/10_知识文档_KB/" + old_name
            new_rel = "asset/10_知识文档_KB/" + new_name
            old_sha = subject.sha256((self.root / old_rel).read_bytes())
            new_sha = subject.sha256((self.root / new_rel).read_bytes())
            lineage[kid] = (old_name, old_sha, new_name, new_sha,
                            "00_知识源文件_SOURCE/source.md")
            items.append({"knowledge_id": kid, "asset_path": "asset",
                          "old_file": "10_知识文档_KB/" + old_name,
                          "new_file": "10_知识文档_KB/" + new_name})
            hashes[old_rel] = old_sha
            hashes[new_rel] = new_sha
        manifest = {"schema_version": "paishu/markdown-review-revision-batch-v1",
                    "business_date": "2026-09-29", "items": items, "sha256": hashes}
        manifest_path = self.root / "manifest.json"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        with patch.multiple(subject, OTHER2_OLD_DIGEST="old-digest",
                            OTHER2_ASSET="asset", OTHER2_MANIFEST="manifest.json",
                            OTHER2_MANIFEST_SHA=subject.sha256(manifest_path.read_bytes()),
                            OTHER2_LINEAGE=lineage):
            subject.verify_other2_exact_lineage(
                {"ledger_digest": "old-digest", "records": old},
                {"documents": current}, self.root)
            (self.root / "asset/10_知识文档_KB/new2.md").write_text(
                "changed", encoding="utf-8")
            with self.assertRaisesRegex(subject.RefreshError,
                                        "other2_document_content_drift"):
                subject.verify_other2_exact_lineage(
                    {"ledger_digest": "old-digest", "records": old},
                    {"documents": current}, self.root)

    def test_other2_scope_does_not_mix_prior_batches(self):
        self.assertEqual(set(subject.OTHER2_TARGETS),
                         subject.checked_allowed_ids(list(subject.OTHER2_TARGETS)))
        with self.assertRaisesRegex(subject.RefreshError, "two_target_scope"):
            subject.checked_allowed_ids([next(iter(subject.OTHER2_TARGETS)),
                                         next(iter(subject.BATCH31_WAIC_TWO_TARGETS))])

    def test_batch31_two_targets_change_only_path_and_hash(self):
        old, current = self.waic_rows()
        records, changed = subject.reconcile_records(
            old, current, self.root, set(subject.BATCH31_WAIC_TWO_TARGETS),
            self.source, expected_count=2)
        self.assertEqual(sorted(subject.BATCH31_WAIC_TWO_TARGETS), changed)
        self.assertTrue(all(row["source_ref"] == "00_知识源文件_SOURCE/source.md" for row in records))
        current[1]["document_path"] = old[1]["current_document_path"]
        with self.assertRaisesRegex(subject.RefreshError, "target_change_set_mismatch"):
            subject.reconcile_records(old, current, self.root,
                                      set(subject.BATCH31_WAIC_TWO_TARGETS),
                                      self.source, expected_count=2)

    def test_batch31_registered_but_changed_source_ref_is_rejected(self):
        old, current = self.waic_rows()
        (self.root / "asset/00_知识源文件_SOURCE/other.md").write_text("other", encoding="utf-8")
        current[0]["source_ref"] = "00_知识源文件_SOURCE/other.md"
        sources = [*self.source, {"asset_path": "asset", "source_id": "SRC-2",
                                  "relative_path": "00_知识源文件_SOURCE/other.md"}]
        current[0]["source_ids"] = ["SRC-1", "SRC-2"]
        with self.assertRaisesRegex(subject.RefreshError, "target_source_ids_changed"):
            subject.reconcile_records(old, current, self.root,
                                      set(subject.BATCH31_WAIC_TWO_TARGETS),
                                      sources, expected_count=2)
        old[0]["source_ids"] = ["SRC-1", "SRC-2"]
        with self.assertRaisesRegex(subject.RefreshError, "waic_source_ref_drift"):
            subject.reconcile_records(old, current, self.root,
                                      set(subject.BATCH31_WAIC_TWO_TARGETS),
                                      sources, expected_count=2)

    def test_batch31_exact_lineage_refuses_old_digest_and_content_drift(self):
        old_rows, current_rows = self.waic_rows()
        first, second = sorted(subject.BATCH31_WAIC_TWO_TARGETS)
        lineage = {
            first: ("old.md", subject.sha256(b"old"), "new.md", subject.sha256(b"new")),
            second: ("other.md", subject.sha256(b"other"), "new2.md", subject.sha256(b"new2")),
        }
        old = {"ledger_digest": "sha256:fixture", "records": old_rows}
        current = {"documents": current_rows}
        with patch.multiple(subject, BATCH31_WAIC_ASSET="asset",
                            BATCH31_WAIC_PDF_REF="00_知识源文件_SOURCE/source.md",
                            BATCH31_WAIC_PDF_SHA=subject.sha256(b"blank source"),
                            BATCH31_WAIC_OLD_DIGEST="sha256:fixture",
                            BATCH31_WAIC_LINEAGE=lineage):
            subject.verify_batch31_waic_exact_lineage(old, current, self.root)
            wrong = deepcopy(old)
            wrong["ledger_digest"] = "sha256:wrong"
            with self.assertRaisesRegex(subject.RefreshError, "waic_old_digest_drift"):
                subject.verify_batch31_waic_exact_lineage(wrong, current, self.root)
            changed = deepcopy(current)
            changed["documents"][0]["source_ref"] = "00_知识源文件_SOURCE/other.md"
            with self.assertRaisesRegex(subject.RefreshError, "waic_current_lineage_drift"):
                subject.verify_batch31_waic_exact_lineage(old, changed, self.root)
            (self.root / "asset/10_知识文档_KB/new.md").write_text("drift", encoding="utf-8")
            with self.assertRaisesRegex(subject.RefreshError, "waic_current_content_drift"):
                subject.verify_batch31_waic_exact_lineage(old, current, self.root)
            (self.root / "asset/10_知识文档_KB/new.md").write_text("new", encoding="utf-8")
            (self.root / "asset/00_知识源文件_SOURCE/source.md").write_text("drift", encoding="utf-8")
            with self.assertRaisesRegex(subject.RefreshError, "waic_pdf_content_drift"):
                subject.verify_batch31_waic_exact_lineage(old, current, self.root)

    def test_changed_source_ids_are_rejected(self):
        current = deepcopy(self.current)
        current[0]["source_ids"] = ["SRC-1", "SRC-2"]
        sources = [*self.source, {"asset_path": "asset", "source_id": "SRC-2",
                                  "relative_path": "00_知识源文件_SOURCE/source.md"}]
        with self.assertRaisesRegex(subject.RefreshError, "target_source_ids_changed"):
            subject.reconcile_records(self.old, current, self.root, {"TARGET"},
                                      sources, expected_count=2)

    def test_unregistered_source_ref_is_rejected_even_if_file_exists(self):
        (self.root / "asset/00_知识源文件_SOURCE/extra.md").write_text("extra", encoding="utf-8")
        current = deepcopy(self.current)
        current[0]["source_ref"] = "00_知识源文件_SOURCE/extra.md"
        with self.assertRaisesRegex(subject.RefreshError, "target_source_ref_not_registered"):
            self.reconcile(current=current)

    def test_old_digest_tamper_is_rejected(self):
        ledger = {"schema_version": "paishu/full-corpus-disposition-ledger-v1", "records": []}
        ledger["ledger_digest"] = subject.sha256(subject.canonical(ledger))
        subject.verify_old_digest(ledger)
        ledger["records"] = [{"knowledge_id": "injected"}]
        with self.assertRaisesRegex(subject.RefreshError, "old_digest_tamper"):
            subject.verify_old_digest(ledger)

    def test_non_catalog_source_input_hash_drift_is_rejected(self):
        names = ["KNOWLEDGE_INDEX.md", "VERSION_INDEX.md", "catalog.json",
                 "SOURCE_INDEX.md", "TAG_INDEX.md", "INVENTORY_V2.json",
                 "vector-publish-current-manifest.json"]
        for name in names:
            (self.root / name).write_text(name, encoding="utf-8")
        old = {"source_inputs_sha256": {name: subject.sha256((self.root / name).read_bytes())
                                        for name in names}}
        for name in subject.ALLOWED_CHANGED_INPUTS:
            old["source_inputs_sha256"][name] = "sha256:" + "0" * 64
        subject.verify_source_inputs(old, self.root)
        (self.root / "SOURCE_INDEX.md").write_text("drift", encoding="utf-8")
        with self.assertRaisesRegex(subject.RefreshError, "input_drift"):
            subject.verify_source_inputs(old, self.root)

    def test_batch34_only_allows_frozen_source_index_change(self):
        source_path = "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/SOURCE_INDEX.md"
        names = ["KNOWLEDGE_INDEX.md", "VERSION_INDEX.md", "catalog.json",
                 source_path, "TAG_INDEX.md", "INVENTORY_V2.json",
                 "vector-publish-current-manifest.json"]
        for name in names:
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text(name, encoding="utf-8")
        old = {"ledger_digest": subject.BATCH34_OLD_DIGEST,
               "source_inputs_sha256": {name: subject.sha256((self.root / name).read_bytes())
                                        for name in names}}
        for name in subject.ALLOWED_CHANGED_INPUTS | {source_path}:
            old["source_inputs_sha256"][name] = "sha256:" + "0" * 64
        with patch.object(subject, "BATCH34_SOURCE_INDEX_SHA",
                          subject.sha256((self.root / source_path).read_bytes())):
            subject.verify_source_inputs(old, self.root, {subject.BATCH34_TARGET})
            with self.assertRaisesRegex(subject.RefreshError, "input_drift"):
                subject.verify_source_inputs(old, self.root, {"UNRELATED"})
            (self.root / source_path).write_text("different source index", encoding="utf-8")
            with self.assertRaisesRegex(subject.RefreshError, "batch34_source_index_drift"):
                subject.verify_source_inputs(old, self.root, {subject.BATCH34_TARGET})

    def test_batch34_exact_lineage_rejects_source_date_drift(self):
        current = deepcopy(self.current[0])
        current["source_date"] = "2025-10-30"
        source = {**self.source[0], "global_source_key": "asset#SRC-1",
                  "sha256": subject.sha256(b"blank source"),
                  "source_date": "2025-10-30", "access_tier": "internal"}
        old = {"ledger_digest": "sha256:fixture", "records": [self.old[0]]}
        catalog = {"documents": [current], "sources": [source]}
        with patch.multiple(subject, BATCH34_OLD_DIGEST="sha256:fixture",
                            BATCH34_TARGET="TARGET", BATCH34_ASSET="asset",
                            BATCH34_SOURCE_REF="00_知识源文件_SOURCE/source.md",
                            BATCH34_SOURCE_SHA=subject.sha256(b"blank source"),
                            BATCH34_OLD_NAME="old.md", BATCH34_NEW_NAME="new.md",
                            BATCH34_OLD_SHA=subject.sha256(b"old"),
                            BATCH34_NEW_SHA=subject.sha256(b"new")):
            # Patch the frozen source key to match this compact fixture.
            source["global_source_key"] = "asset#SRC-20260917-001-01"
            subject.verify_batch34_exact_lineage(old, catalog, self.root)
            current["source_date"] = "null"
            with self.assertRaisesRegex(subject.RefreshError, "batch34_current_lineage_drift"):
                subject.verify_batch34_exact_lineage(old, catalog, self.root)

    def test_batch34_frozen_lineage_gate_does_not_block_later_revision(self):
        target = {subject.BATCH34_TARGET}
        self.assertTrue(subject.is_batch34_frozen_transition(5, 6, target))
        self.assertFalse(subject.is_batch34_frozen_transition(9, 10, target))
        self.assertFalse(subject.is_batch34_frozen_transition(5, 6, {"OTHER"}))

    def test_batch34_r06_markdown_names_date_without_activation(self):
        old = {"ledger_digest": "old", "records": [self.old[0]]}
        new = {"ledger_digest": "new", "records": [self.record("TARGET", "asset/10_知识文档_KB/new.md")]}
        old_path = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r05__20260925.json"
        out_path = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r06__20260925.json"
        with patch.object(subject, "BATCH34_TARGET", "TARGET"):
            built = subject.build_markdown(old_path, out_path, 5, 6, "20260925",
                                           old, new, ["TARGET"], b"{}\n",
                                           "2026-09-25T20:30:00+08:00").decode()
        self.assertIn("原件明示日期 `2025-10-30`", built)
        self.assertIn("不得据此激活", built)

    def test_partial_json_write_is_removed(self):
        json_path, md_path = self.root / "new.json", self.root / "new.md"

        def fail_first(path, stream, data):
            stream.write(data[:2])
            raise OSError("injected")

        with self.assertRaisesRegex(OSError, "injected"):
            subject.write_new_pair(json_path, b"json", md_path, b"md", fail_first)
        self.assertFalse(json_path.exists())
        self.assertFalse(md_path.exists())

    def test_partial_md_write_removes_both_new_files(self):
        json_path, md_path = self.root / "new.json", self.root / "new.md"

        def fail_second(path, stream, data):
            stream.write(data[:2])
            if path == md_path:
                raise OSError("injected")
            stream.write(data[2:])

        with self.assertRaisesRegex(OSError, "injected"):
            subject.write_new_pair(json_path, b"json", md_path, b"md", fail_second)
        self.assertFalse(json_path.exists())
        self.assertFalse(md_path.exists())

    def test_preexisting_md_is_not_removed_on_exclusive_create_failure(self):
        json_path, md_path = self.root / "new.json", self.root / "new.md"
        md_path.write_bytes(b"user data")
        with self.assertRaises(FileExistsError):
            subject.write_new_pair(json_path, b"json", md_path, b"md")
        self.assertFalse(json_path.exists())
        self.assertEqual(b"user data", md_path.read_bytes())

    def test_version_names_are_sequential_and_r03_markdown_is_dynamic(self):
        base = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__20260925.json"
        base_md = base.with_suffix(".md")
        r02 = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.json"
        r02_md = r02.with_suffix(".md")
        r03 = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.json"
        r03_md = r03.with_suffix(".md")
        moment = datetime.fromisoformat("2026-09-25T17:20:00+08:00")
        self.assertEqual((1, 2, "20260925"), subject.verify_version_transition(
            base, base_md, r02, r02_md, moment))
        self.assertEqual((2, 3, "20260925"), subject.verify_version_transition(
            r02, r02_md, r03, r03_md, moment))
        old = {"ledger_digest": "old", "records": [{"knowledge_id": "TARGET", **self.old[0]}]}
        new = {"ledger_digest": "new", "records": [{"knowledge_id": "TARGET", **self.old[0]}]}
        text = subject.build_markdown(r02, r03, 2, 3, "20260925", old, new,
                                      ["TARGET"], b"{}\n", "2026-09-25T17:20:00+08:00").decode()
        self.assertIn("处置台账 r03", text)
        self.assertIn("`FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.json`", text)
        self.assertIn("旧 `__r02__20260925` 台账", text)

    def test_skipped_revision_and_wrong_date_are_rejected(self):
        r02 = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.json"
        r04 = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.json"
        wrong_date = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r03__20260926.json"
        moment = datetime.fromisoformat("2026-09-25T17:20:00+08:00")
        with self.assertRaisesRegex(subject.RefreshError, "ledger_revision_skip"):
            subject.verify_version_transition(r02, r02.with_suffix(".md"),
                                              r04, r04.with_suffix(".md"), moment)
        with self.assertRaisesRegex(subject.RefreshError, "ledger_business_date_mismatch"):
            subject.verify_version_transition(r02, r02.with_suffix(".md"),
                                              wrong_date, wrong_date.with_suffix(".md"), moment)
        with self.assertRaisesRegex(subject.RefreshError, "new_ledger_pair_mismatch"):
            subject.verify_version_transition(r02, r02.with_suffix(".md"),
                                              wrong_date.with_name("FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.json"),
                                              wrong_date.with_suffix(".md"), moment)

    def test_existing_r02_markdown_rebuilds_byte_identically(self):
        project = Path(__file__).resolve().parents[1]
        base = project / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
        old_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__20260925.json"
        r02_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.json"
        old = json.loads(old_path.read_text(encoding="utf-8"))
        new = json.loads(r02_path.read_text(encoding="utf-8"))
        target = "KB-25-CLIENT-MATERIALS-INTAKE-RAG-CARDS-21DF67F3F845"
        rebuilt = subject.build_markdown(old_path, r02_path, 1, 2, "20260925",
                                         old, new, [target], r02_path.read_bytes(), new["generated_at"])
        self.assertEqual((base / "FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.md").read_bytes(), rebuilt)

    def test_existing_r03_markdown_rebuilds_byte_identically(self):
        project = Path(__file__).resolve().parents[1]
        base = project / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
        old_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.json"
        r03_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.json"
        old = json.loads(old_path.read_text(encoding="utf-8"))
        new = json.loads(r03_path.read_text(encoding="utf-8"))
        target = "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A"
        rebuilt = subject.build_markdown(old_path, r03_path, 2, 3, "20260925",
                                         old, new, [target], r03_path.read_bytes(), new["generated_at"])
        self.assertEqual((base / "FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.md").read_bytes(), rebuilt)

    def test_existing_r04_markdown_rebuilds_byte_identically(self):
        project = Path(__file__).resolve().parents[1]
        base = project / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
        old_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.json"
        r04_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.json"
        old = json.loads(old_path.read_text(encoding="utf-8"))
        new = json.loads(r04_path.read_text(encoding="utf-8"))
        rebuilt = subject.build_markdown(old_path, r04_path, 3, 4, "20260925",
                                         old, new, list(subject.BATCH28_TWO_TARGETS),
                                         r04_path.read_bytes(), new["generated_at"])
        self.assertEqual((base / "FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.md").read_bytes(), rebuilt)

    def test_existing_r05_markdown_rebuilds_byte_identically(self):
        project = Path(__file__).resolve().parents[1]
        base = project / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
        old_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.json"
        r05_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__r05__20260925.json"
        old = json.loads(old_path.read_text(encoding="utf-8"))
        new = json.loads(r05_path.read_text(encoding="utf-8"))
        rebuilt = subject.build_markdown(old_path, r05_path, 4, 5, "20260925",
                                         old, new, list(subject.BATCH31_WAIC_TWO_TARGETS),
                                         r05_path.read_bytes(), new["generated_at"])
        self.assertEqual((base / "FULL_CORPUS_DISPOSITION_LEDGER__r05__20260925.md").read_bytes(), rebuilt)

    def test_existing_r06_markdown_rebuilds_byte_identically(self):
        project = Path(__file__).resolve().parents[1]
        base = project / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
        old_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__r05__20260925.json"
        r06_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__r06__20260925.json"
        old = json.loads(old_path.read_text(encoding="utf-8"))
        new = json.loads(r06_path.read_text(encoding="utf-8"))
        rebuilt = subject.build_markdown(old_path, r06_path, 5, 6, "20260925",
                                         old, new, [subject.BATCH34_TARGET],
                                         r06_path.read_bytes(), new["generated_at"])
        self.assertEqual((base / "FULL_CORPUS_DISPOSITION_LEDGER__r06__20260925.md").read_bytes(), rebuilt)

    def test_existing_r07_markdown_rebuilds_byte_identically(self):
        project = Path(__file__).resolve().parents[1]
        base = project / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
        old_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__r06__20260925.json"
        r07_path = base / "FULL_CORPUS_DISPOSITION_LEDGER__r07__20260925.json"
        old = json.loads(old_path.read_text(encoding="utf-8"))
        new = json.loads(r07_path.read_text(encoding="utf-8"))
        rebuilt = subject.build_markdown(old_path, r07_path, 6, 7, "20260925",
                                         old, new, list(subject.BATCH37_THREE_TARGETS),
                                         r07_path.read_bytes(), new["generated_at"])
        self.assertEqual((base / "FULL_CORPUS_DISPOSITION_LEDGER__r07__20260925.md").read_bytes(), rebuilt)

    def test_batch31_r05_markdown_sorted_and_sequential(self):
        old_rows, _ = self.waic_rows()
        new_rows = deepcopy(old_rows)
        for row in new_rows:
            row["current_document_path"] += ".v11"
            row["current_document_sha256"] = subject.sha256(row["current_document_path"].encode())
        summary = {"category_counts": {
            "active_internal_published": 80, "active_confidential_local": 13,
            "deprecated": 12, "review_health_pdf_missing": 533,
            "review_health_nonpdf_missing": 18, "review_health_pdf_mismatch": 8,
            "review_other": 99},
            "published_internal": 80, "active_confidential_local": 13,
            "cross_flags": {"third_party_insert": 74, "source_access_mismatch": 1}}
        old = {"ledger_digest": "old", "records": old_rows, "summary": summary}
        new = {"ledger_digest": "new", "records": new_rows, "summary": summary}
        old_path = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.json"
        out_path = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r05__20260925.json"
        ids = list(subject.BATCH31_WAIC_TWO_TARGETS)
        self.assertEqual((4, 5, "20260925"), subject.verify_version_transition(
            old_path, old_path.with_suffix(".md"), out_path, out_path.with_suffix(".md"),
            datetime.fromisoformat("2026-09-25T19:50:00+08:00")))
        first = subject.build_markdown(old_path, out_path, 4, 5, "20260925", old, new,
                                       ids, b"{}\n", "2026-09-25T19:50:00+08:00")
        second = subject.build_markdown(old_path, out_path, 4, 5, "20260925", old, new,
                                        list(reversed(ids)), b"{}\n", "2026-09-25T19:50:00+08:00")
        self.assertEqual(first, second)
        self.assertIn("处置台账 r05", first.decode())
        self.assertIn("其余 761", first.decode())

    def test_batch28_exact_current_lineage_and_old_digest(self):
        project = Path(__file__).resolve().parents[1]
        root = project / "knowledge-retrieval"
        base = root / "10_GOVERNANCE/global-markdown-first-catalog"
        old = json.loads((base / "FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.json").read_text())
        current = json.loads((base / "catalog.json").read_text())
        subject.verify_batch28_exact_lineage(old, current, root)
        altered = deepcopy(current)
        for row in altered["documents"]:
            if row["knowledge_id"] in subject.BATCH28_TWO_TARGETS:
                row["source_ref"] = "00_知识源文件_SOURCE/unapproved.md"
                break
        with self.assertRaisesRegex(subject.RefreshError, "two_target_lineage_drift"):
            subject.verify_batch28_exact_lineage(old, altered, root)
        tampered = deepcopy(old)
        tampered["ledger_digest"] = "sha256:" + "0" * 64
        with self.assertRaisesRegex(subject.RefreshError, "two_target_old_digest_drift"):
            subject.verify_batch28_exact_lineage(tampered, current, root)

    def test_batch28_markdown_sorted_and_order_independent(self):
        old_rows, _ = self.dual_rows()
        new_rows = deepcopy(old_rows)
        for row in new_rows:
            row["current_document_path"] += ".v11"
            row["current_document_sha256"] = subject.sha256(row["current_document_path"].encode())
        summary = {"category_counts": {
            "active_internal_published": 80, "active_confidential_local": 13,
            "deprecated": 12, "review_health_pdf_missing": 533,
            "review_health_nonpdf_missing": 18, "review_health_pdf_mismatch": 8,
            "review_other": 99},
            "published_internal": 80, "active_confidential_local": 13,
            "cross_flags": {"third_party_insert": 74, "source_access_mismatch": 1}}
        old = {"ledger_digest": "old", "records": old_rows, "summary": summary}
        new = {"ledger_digest": "new", "records": new_rows, "summary": summary}
        old_path = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.json"
        out_path = self.root / "FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.json"
        ids = list(subject.BATCH28_TWO_TARGETS)
        first = subject.build_markdown(old_path, out_path, 3, 4, "20260925", old, new,
                                       ids, b"{}\n", "2026-09-25T19:00:00+08:00")
        second = subject.build_markdown(old_path, out_path, 3, 4, "20260925", old, new,
                                        list(reversed(ids)), b"{}\n", "2026-09-25T19:00:00+08:00")
        self.assertEqual(first, second)
        text = first.decode()
        ordered = sorted(ids, key=lambda item: item.encode("utf-8"))
        self.assertLess(text.index(ordered[0]), text.index(ordered[1]))
        self.assertIn("其余 761", text)


if __name__ == "__main__":
    unittest.main()
