from __future__ import annotations

import unittest
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from scripts import build_markdown_first_vector_projection as projection


class MarkdownFirstVectorProjectionTests(unittest.TestCase):
    def test_safe_name_is_stable_markdown(self):
        self.assertEqual("KB-21-ONE.md", projection.safe_name("KB-21-ONE"))

    def test_safe_name_rejects_empty_value(self):
        with self.assertRaises(ValueError):
            projection.safe_name("***")

    def test_additional_ids_are_supported_by_contract(self):
        self.assertEqual("KB-EXTRA.md", projection.safe_name("KB-EXTRA"))

    def fixture(self, directory):
        root = Path(directory)
        kb = root / "asset" / "10_知识文档_KB"
        kb.mkdir(parents=True)
        rows = []
        for index in range(21):
            kid = f"KB-INTERNAL-{index:02d}"
            path = kb / f"{kid}.md"
            path.write_text(f"Synthetic internal fixture {index}\n", encoding="utf-8")
            rows.append({"knowledge_id": kid, "document_path": path.relative_to(root).as_posix(),
                         "status": "active", "freshness_status": "current",
                         "owner": "PAISHU", "access_tier": "internal"})
        activation = root / "activation.json"
        activation.write_text(json.dumps({"ok": True, "activated_documents": 21,
                                          "knowledge_ids": [r["knowledge_id"] for r in rows]}))
        return root, rows, activation

    def test_all_active_selects_only_internal_documents(self):
        with tempfile.TemporaryDirectory() as directory:
            root, rows, activation = self.fixture(directory)
            for tier in ("confidential", "restricted", "public", None, "unknown"):
                path = root / "asset" / "10_知识文档_KB" / f"extra-{tier}.md"
                path.write_text("Synthetic excluded fixture\n", encoding="utf-8")
                rows.append({"knowledge_id": f"KB-EXTRA-{tier}",
                             "document_path": path.relative_to(root).as_posix(),
                             "status": "active", "freshness_status": "current",
                             "owner": "PAISHU", "access_tier": tier})
            for field, value in (("status", "review"), ("freshness_status", "pending_review"),
                                 ("owner", "OTHER")):
                row = dict(rows[0], knowledge_id=f"KB-EXCLUDED-{field}")
                row[field] = value
                rows.append(row)
            catalog = root / "catalog.json"
            catalog.write_text(json.dumps({"documents": rows}))
            result = projection.build(root, catalog, activation, root / "projection",
                                      root / "manifest.json", select_all_active_current=True)
            self.assertEqual(21, result["document_count"])
            self.assertTrue(all(r["knowledge_id"].startswith("KB-INTERNAL-")
                                for r in result["documents"]))
            self.assertEqual(21, len(list((root / "projection").iterdir())))
            for row in result["documents"]:
                self.assertEqual((root / row["canonical_document"]).read_bytes(),
                                 (root / "projection" / row["projection_file"]).read_bytes())

    def test_non_internal_explicit_selection_rejected_before_any_copy(self):
        for tier in ("confidential", "restricted", "public", None, "unknown", "missing"):
            for selection in ("additional", "activation"):
                with self.subTest(tier=tier, selection=selection), tempfile.TemporaryDirectory() as directory:
                    root, rows, activation = self.fixture(directory)
                    kid = "KB-EXPLICIT-NON-INTERNAL"
                    rows.append({"knowledge_id": kid, "document_path": "not-read.md",
                                 "status": "active", "freshness_status": "current",
                                 "owner": "PAISHU", "access_tier": tier})
                    if tier == "missing":
                        rows[-1].pop("access_tier")
                    if selection == "activation":
                        payload = json.loads(activation.read_text())
                        payload["knowledge_ids"][-1] = kid
                        activation.write_text(json.dumps(payload))
                    catalog = root / "catalog.json"
                    catalog.write_text(json.dumps({"documents": rows}))
                    with patch.object(projection.shutil, "copyfile") as copy_file:
                        with self.assertRaisesRegex(ValueError, "not internal"):
                            projection.build(root, catalog, activation, root / "projection",
                                             root / "manifest.json",
                                             {kid} if selection == "additional" else None)
                        copy_file.assert_not_called()
                    self.assertFalse((root / "projection").exists())
                    self.assertFalse((root / "manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
