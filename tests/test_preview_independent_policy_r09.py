from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from scripts import refresh_full_corpus_disposition_ledger as prior
from scripts import preview_independent_policy_r09 as preview
from tests import test_audit_independent_policy_catalog_delta as delta_test_support


class IndependentPolicyR09PreviewTests(unittest.TestCase):
    def fixture(self, root: Path):
        before, after = delta_test_support.IndependentPolicyCatalogDeltaTests().fixture(root)
        before["business_date"] = "2026-09-25"
        after["business_date"] = "2026-09-26"
        old = {
            "schema_version": "paishu/full-corpus-disposition-ledger-v1",
            "generated_at": "2026-09-25T20:00:00+08:00",
            "records": [{"knowledge_id": "KB-EXISTING", "status": "active",
                         "disposition": "active_internal_published"}],
            "summary": {"current_knowledge_ids": 1,
                        "category_counts": {"active_internal_published": 1,
                                            "review_other": 0}},
            "source_inputs_sha256": {
                "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/catalog.json": "sha256:" + "a" * 64,
                "knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json": "sha256:" + "b" * 64,
            },
        }
        old["ledger_digest"] = prior.sha256(prior.canonical(old))
        inputs = deepcopy(old["source_inputs_sha256"])
        inputs["knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/catalog.json"] = "sha256:" + "c" * 64
        return old, before, after, inputs

    def test_adds_five_review_rows_without_changing_old_row(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            old, before, after, inputs = self.fixture(root)
            result = preview.compose(old, before, after, root,
                                     "2026-09-26T13:00:00+08:00", inputs)
            self.assertEqual(6, result["summary"]["current_knowledge_ids"])
            self.assertEqual(5, result["summary"]["category_counts"]["review_other"])
            self.assertEqual(old["records"][0], next(row for row in result["records"]
                                                    if row["knowledge_id"] == "KB-EXISTING"))
            self.assertEqual(5, sum(row["disposition"] == "review_other" for row in result["records"]))
            prior.verify_old_digest(result)

    def test_rejects_protected_input_change(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            old, before, after, inputs = self.fixture(root)
            inputs["knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json"] = "sha256:" + "d" * 64
            with self.assertRaisesRegex(preview.PreviewError, "protected_input_drift"):
                preview.compose(old, before, after, root, "2026-09-26T13:00:00+08:00", inputs)

    def test_rejects_wrong_business_day(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            old, before, after, inputs = self.fixture(root)
            with self.assertRaisesRegex(preview.PreviewError, "catalog_business_date_drift"):
                preview.compose(old, before, after, root, "2026-09-27T01:00:00+08:00", inputs)

    def test_rejects_new_card_with_third_party_insert(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            old, before, after, inputs = self.fixture(root)
            path = root / after["documents"][1]["document_path"]
            path.write_text(path.read_text(encoding="utf-8") + "添加客服\n", encoding="utf-8")
            with self.assertRaisesRegex(preview.PreviewError, "new_card_risk_flag"):
                preview.compose(old, before, after, root, "2026-09-26T13:00:00+08:00", inputs)

    def test_rejects_old_ledger_tamper(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            old, before, after, inputs = self.fixture(root)
            old["summary"]["current_knowledge_ids"] = 2
            with self.assertRaisesRegex(prior.RefreshError, "old_digest_tamper"):
                preview.compose(old, before, after, root, "2026-09-26T13:00:00+08:00", inputs)


if __name__ == "__main__":
    unittest.main()
