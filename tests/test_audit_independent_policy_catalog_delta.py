from __future__ import annotations

from copy import deepcopy
import hashlib
from pathlib import Path
import tempfile
import unittest

from scripts import audit_independent_policy_catalog_delta as audit
from scripts import build_markdown_first_global_catalog as builder


class IndependentPolicyCatalogDeltaTests(unittest.TestCase):
    def fixture(self, root: Path) -> tuple[dict, dict]:
        old_doc = {"knowledge_id": "KB-EXISTING", "status": "active", "title": "Existing"}
        old_source = {"global_source_key": "old#SRC-OLD", "sha256": "sha256:" + "a" * 64}
        old_version = {"knowledge_id": "KB-EXISTING", "version": "1.0", "file": "old.md"}
        before = {
            "schema_version": builder.SCHEMA, "asset_count": 1, "document_count": 1,
            "source_count": 1, "index_count": 4, "documents": [old_doc],
            "sources": [old_source], "versions": [old_version], "tags": {"existing": ["KB-EXISTING"]},
        }
        after = deepcopy(before)
        after["asset_count"] += 5
        after["document_count"] += 5
        after["source_count"] += 5
        after["index_count"] += 20
        for number, (kid, slug) in enumerate(audit.TARGETS.items(), 1):
            asset = f"{audit.PARENT}/{slug}"
            source_id = f"SRC-20260926-{number:03d}-01"
            source_ref = f"00_知识源文件_SOURCE/SRC-20260926-{number:03d}/url-reference.md"
            document_ref = f"{asset}/10_知识文档_KB/topic-{number}__20260926.md"
            source_file = root / asset / source_ref
            source_file.parent.mkdir(parents=True)
            source_file.write_text("Official URL and bounded locator\n", encoding="utf-8")
            document_file = root / document_ref
            document_file.parent.mkdir(parents=True)
            document_file.write_text("---\nstatus: review\n---\n", encoding="utf-8")
            after["documents"].append({
                "knowledge_id": kid, "title": f"Topic {number}", "asset_path": asset,
                "document_path": document_ref, "status": "review",
                "freshness_status": "pending_review", "access_tier": "internal",
                "owner": "PAISHU", "last_verified_at": "null", "effective_until": "null",
                "knowledge_types": ["fact"], "source_ids": [source_id], "source_ref": source_ref,
            })
            after["sources"].append({
                "global_source_key": asset + "#" + source_id, "asset_path": asset,
                "source_id": source_id, "relative_path": source_ref,
                "access_tier": "internal",
                "sha256": "sha256:" + hashlib.sha256(source_file.read_bytes()).hexdigest(),
            })
            after["versions"].append({
                "knowledge_id": kid, "version": "1.0", "asset_path": asset,
                "file": document_ref.removeprefix(asset + "/"), "is_current": "true",
                "supersedes": "null", "superseded_by": "null",
            })
            after["tags"][f"topic-{number}"] = [kid]
        return before, after

    def test_accepts_only_exact_five_additions(self):
        with tempfile.TemporaryDirectory() as temporary:
            before, after = self.fixture(Path(temporary))
            result = audit.audit_delta(before, after, Path(temporary))
            self.assertEqual(5, result["sources_added"])
            self.assertEqual(1, result["unchanged_ids"])
            self.assertFalse(result["mutation_authority"])

    def test_rejects_existing_document_change(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            before, after = self.fixture(root)
            after["documents"][0]["title"] = "Altered"
            with self.assertRaisesRegex(audit.DeltaError, "old_document_drift"):
                audit.audit_delta(before, after, root)

    def test_rejects_source_byte_mismatch(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            before, after = self.fixture(root)
            after["sources"][1]["sha256"] = "sha256:" + "0" * 64
            with self.assertRaisesRegex(audit.DeltaError, "target_source_hash"):
                audit.audit_delta(before, after, root)

    def test_rejects_unapproved_activation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            before, after = self.fixture(root)
            after["documents"][1]["status"] = "active"
            with self.assertRaisesRegex(audit.DeltaError, "target_governance"):
                audit.audit_delta(before, after, root)

    def test_rejects_old_id_new_tag_membership(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            before, after = self.fixture(root)
            after["tags"]["topic-1"].append("KB-EXISTING")
            with self.assertRaisesRegex(audit.DeltaError, "old_tag_drift"):
                audit.audit_delta(before, after, root)

    def test_rejects_sixth_document_and_version_drift(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            before, after = self.fixture(root)
            after["documents"].append({"knowledge_id": "KB-EXTRA"})
            with self.assertRaisesRegex(audit.DeltaError, "document_identity_delta"):
                audit.audit_delta(before, after, root)
            after["documents"].pop()
            after["versions"][1]["is_current"] = "false"
            with self.assertRaisesRegex(audit.DeltaError, "target_version"):
                audit.audit_delta(before, after, root)


if __name__ == "__main__":
    unittest.main()
