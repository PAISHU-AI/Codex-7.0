from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import refresh_health_policy_five_ledger as subject
from scripts import refresh_full_corpus_disposition_ledger as prior


class FivePolicyLedgerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.asset = self.root / subject.ASSET
        (self.asset / "10_知识文档_KB").mkdir(parents=True)
        (self.asset / "00_知识源文件_SOURCE/SRC-20260917-001").mkdir(parents=True)
        (self.asset / "00_知识源文件_SOURCE/SRC-20260926-001").mkdir(parents=True)
        self.day = "20260926"
        self.targets = {}
        base_docs, current_docs, base_sources, current_sources = [], [], [], []
        base_versions, current_versions, old_records = [], [], []
        for suffix in subject.SUFFIXES:
            kid = "KB-71-HEALTH-REPORT-" + suffix
            old_path = f"{subject.ASSET}/10_知识文档_KB/{suffix.lower()}__20260917.md"
            new_path = subject.new_document_path(old_path, self.day)
            old_bytes, new_bytes = ("old " + suffix).encode(), ("new " + suffix).encode()
            (self.root / old_path).write_bytes(old_bytes)
            (self.root / new_path).write_bytes(new_bytes)
            old_sid = "SRC-20260917-001-" + suffix[:4]
            new_sid = subject.source_id(suffix, self.day)
            old_ref = f"00_知识源文件_SOURCE/SRC-20260917-001/{suffix}.md"
            new_ref = f"00_知识源文件_SOURCE/SRC-20260926-001/URL_REFERENCE__{suffix}.md"
            source_bytes, ref_bytes = ("source " + suffix).encode(), ("reference " + suffix).encode()
            (self.asset / old_ref).write_bytes(source_bytes)
            (self.asset / new_ref).write_bytes(ref_bytes)
            self.targets[kid] = (suffix, prior.sha256(old_bytes).removeprefix("sha256:"),
                                 old_sid, prior.sha256(source_bytes).removeprefix("sha256:"))
            old_doc = self.document(kid, old_path, [old_sid], old_ref)
            new_doc = self.document(kid, new_path, [old_sid, new_sid], old_ref)
            base_docs.append(old_doc)
            current_docs.append(new_doc)
            old_source = self.source(old_sid, old_ref, prior.sha256(source_bytes))
            new_source = self.source(new_sid, new_ref, prior.sha256(ref_bytes))
            base_sources.append(old_source)
            current_sources.extend((old_source, new_source))
            old_version = self.version(kid, old_path, "1.0", "true", "null", "null", "2026-09-17")
            new_old_version = dict(old_version, is_current="false",
                                   superseded_by=new_path.removeprefix(subject.ASSET + "/"))
            new_version = self.version(kid, new_path, "1.1", "true",
                                       old_path.removeprefix(subject.ASSET + "/"),
                                       "null", "2026-09-26")
            base_versions.append(old_version)
            current_versions.extend((new_old_version, new_version))
            old_records.append(self.record(kid, old_path, [old_sid], old_ref,
                                           prior.sha256(old_bytes)))
        for i in range(758):
            kid = f"OTHER-{i:04d}"
            doc = self.document(kid, f"other/{i}.md", ["FILLER"], "filler.md")
            record = self.record(kid, doc["document_path"], ["FILLER"], "filler.md", "sha256:old")
            base_docs.append(doc)
            current_docs.append(deepcopy(doc))
            old_records.append(record)
        for i in range(848):
            filler = self.source(f"FILLER-{i:04d}", f"source/{i}.md", "sha256:filler")
            base_sources.append(filler)
            current_sources.append(deepcopy(filler))
        for i in range(777):
            version = self.version(f"OTHER-{i:04d}", f"other/{i}.md", "1.0", "true", "null", "null", "2026-09-17")
            base_versions.append(version)
            current_versions.append(deepcopy(version))
        self.baseline = {"documents": base_docs, "sources": base_sources, "versions": base_versions,
                         "document_count": 763, "source_count": 853}
        self.current = {"documents": current_docs, "sources": current_sources, "versions": current_versions,
                        "document_count": 763, "source_count": 858}
        self.old = {"schema_version": "paishu/full-corpus-disposition-ledger-v1", "records": old_records}
        self.old["summary"] = {"category_counts": {"review_health_pdf_missing": 763},
                               "cross_flags": {"third_party_insert": 0, "source_access_mismatch": 0},
                               "flags_by_category": {"review_health_pdf_missing":
                                                     {"third_party_insert": 0, "source_access_mismatch": 0}},
                               "current_knowledge_ids": 763, "published_internal": 80,
                               "active_confidential_local": 13}
        self.old["ledger_digest"] = prior.sha256(prior.canonical(self.old))

    @staticmethod
    def document(kid: str, path: str, source_ids: list[str], source_ref: str) -> dict:
        return {"knowledge_id": kid, "asset_path": subject.ASSET, "document_path": path,
                "status": "review", "freshness_status": "pending_review", "access_tier": "internal",
                "owner": "PAISHU", "source_date": "null", "last_verified_at": "null",
                "source_ids": source_ids, "source_ref": source_ref, "knowledge_types": ["fact", "judgment"],
                "title": kid, "tags": ["待复核"], "review_due_at": "2026-09-17",
                "effective_until": "null", "review_priority": "KR1", "review_reason": "risk"}

    @staticmethod
    def source(sid: str, relative: str, digest: str) -> dict:
        return {"global_source_key": subject.ASSET + "#" + sid, "asset_path": subject.ASSET,
                "source_id": sid, "relative_path": relative, "sha256": digest,
                "access_tier": "internal", "source_date": "null", "status": "review"}

    @staticmethod
    def version(kid: str, path: str, version: str, current: str,
                supersedes: str, superseded_by: str, day: str) -> dict:
        return {"knowledge_id": kid, "asset_path": subject.ASSET,
                "file": path.removeprefix(subject.ASSET + "/"), "version": version,
                "is_current": current, "supersedes": supersedes, "superseded_by": superseded_by,
                "generated_at": day, "updated_at": day}

    @staticmethod
    def record(kid: str, path: str, source_ids: list[str], source_ref: str, digest: str) -> dict:
        return {"knowledge_id": kid, "current_document_path": path,
                "current_document_sha256": digest, "source_ids": source_ids,
                "source_ref": source_ref, "status": "review", "freshness_status": "pending_review",
                "access_tier": "internal", "published_external_id": None,
                "disposition": "review_health_pdf_missing", "flags": {"third_party_insert": False,
                "source_access_mismatch": False}, "current_registered_pdf": False,
                "phase7_historical_disposition": "hold_original_pdf_missing"}

    def run_reconcile(self, current=None):
        with patch.object(subject, "TARGETS", self.targets):
            return subject.reconcile(self.baseline, current or self.current, self.old,
                                     self.root, self.day)

    def test_five_exact_changes_and_758_unchanged(self):
        records, changed = self.run_reconcile()
        self.assertEqual(set(subject.TARGETS), set(changed))
        self.assertEqual(758, sum(a == b for a, b in zip(records, self.old["records"])))
        self.assertTrue(all(row["status"] == "review" for row in records))

    def test_non_target_document_metadata_change_rejected(self):
        current = deepcopy(self.current)
        current["documents"][-1]["title"] = "silently edited"
        with self.assertRaisesRegex(subject.RefreshError, "non_target_catalog_drift"):
            self.run_reconcile(current)

    def test_target_access_and_publish_cannot_change(self):
        current = deepcopy(self.current)
        current["documents"][0]["access_tier"] = "confidential"
        with self.assertRaisesRegex(subject.RefreshError, "target_catalog_governance_drift"):
            self.run_reconcile(current)
        self.old["records"][0]["published_external_id"] = "external"
        self.old["ledger_digest"] = prior.sha256(prior.canonical({k: v for k, v in self.old.items() if k != "ledger_digest"}))
        with self.assertRaisesRegex(subject.RefreshError, "target_governance_prestate"):
            self.run_reconcile()

    def test_source_bytes_and_id_scope_rejected(self):
        first = subject.SUFFIXES[0]
        path = self.asset / f"00_知识源文件_SOURCE/SRC-20260926-001/URL_REFERENCE__{first}.md"
        path.write_text("tamper", encoding="utf-8")
        with self.assertRaisesRegex(subject.RefreshError, "new_source_bytes_drift"):
            self.run_reconcile()
        path.write_bytes(("reference " + first).encode())
        current = deepcopy(self.current)
        current["sources"][-1]["source_id"] = "EXTRA"
        with self.assertRaisesRegex(subject.RefreshError, "historical_source_row_drift|extra_source_identity"):
            self.run_reconcile(current)

    def test_exact_version_chain_and_status_remain_review(self):
        current = deepcopy(self.current)
        current["versions"][0]["superseded_by"] = "1.1"
        with self.assertRaisesRegex(subject.RefreshError, "old_version_chain_drift"):
            self.run_reconcile(current)
        current = deepcopy(self.current)
        current["documents"][0]["status"] = "active"
        with self.assertRaisesRegex(subject.RefreshError, "target_catalog_governance_drift"):
            self.run_reconcile(current)

    def test_old_ledger_tamper_and_baseline_source_row_drift_rejected(self):
        self.old["records"][0]["source_ref"] = "changed.md"
        with self.assertRaisesRegex(prior.RefreshError, "old_digest_tamper"):
            self.run_reconcile()
        self.old["records"][0]["source_ref"] = self.baseline["documents"][0]["source_ref"]
        current = deepcopy(self.current)
        current["sources"][0]["status"] = "active"
        with self.assertRaisesRegex(subject.RefreshError, "historical_source_row_drift"):
            self.run_reconcile(current)

    def test_cross_day_filename_and_marker_exactness(self):
        old = f"{subject.ASSET}/10_知识文档_KB/report__20260917.md"
        self.assertEqual(f"{subject.ASSET}/10_知识文档_KB/report__20260927.md",
                         subject.new_document_path(old, "20260927"))
        self.assertEqual("SRC-20260927-001-0001", subject.source_id(subject.SUFFIXES[0], "20260927"))
        base = {"id": "root", "exclude_globs": ["a"]}
        paths = {kid: {"document_path": f"{kid}.md"} for kid in subject.TARGETS}
        subject.verify_marker(base, {"id": "root", "exclude_globs": ["a", *[f"{kid}.md" for kid in subject.TARGETS]]}, paths)
        with self.assertRaisesRegex(subject.RefreshError, "marker_exact_exclusions_drift"):
            subject.verify_marker(base, {"id": "root", "exclude_globs": ["a", "*.md"]}, paths)

    def test_render_is_deterministic_and_review_only(self):
        records, _ = self.run_reconcile()
        new = deepcopy(self.old)
        new["records"] = records
        new["ledger_digest"] = "sha256:new"
        first = subject.render_markdown(self.old, new, b"{}\n", self.day, "2026-09-26T12:00:00+08:00")
        second = subject.render_markdown(self.old, new, b"{}\n", self.day, "2026-09-26T12:00:00+08:00")
        self.assertEqual(first, second)
        self.assertIn(b"758", first)
        self.assertIn(b"review/pending_review/internal", first)

    def test_target_risk_flag_is_recomputed_not_copied(self):
        self.old["records"][0]["flags"]["third_party_insert"] = True
        self.old["ledger_digest"] = prior.sha256(prior.canonical({k: v for k, v in self.old.items() if k != "ledger_digest"}))
        records, _ = self.run_reconcile()
        self.assertFalse(records[0]["flags"]["third_party_insert"])
        published = []
        for row in records[:80]:
            row["published_external_id"] = row["knowledge_id"] + ".md"
            published.append({"knowledge_id": row["knowledge_id"], "external_id": row["published_external_id"]})
        summary = subject.refreshed_summary(self.old["summary"], records,
                                            {"document_count": 80, "documents": published})
        self.assertEqual(0, summary["cross_flags"]["third_party_insert"])


if __name__ == "__main__":
    unittest.main()
