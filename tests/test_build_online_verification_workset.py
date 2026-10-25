import json
from pathlib import Path
import tempfile
import unittest

from scripts import build_online_verification_workset as subject


class OnlineVerificationWorksetTests(unittest.TestCase):
    def test_discovers_urls_without_granting_activation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "knowledge"
            asset = root / "70-research" / "71-market" / "sample"
            document = asset / "10_知识文档_KB" / "sample__20260921.md"
            source = asset / "00_知识源文件_SOURCE" / "SRC-1" / "source.md"
            document.parent.mkdir(parents=True)
            source.parent.mkdir(parents=True)
            document.write_text("See https://example.com/rule and http://bg.\n", encoding="utf-8")
            source.write_text("Official https://official.example/page）\n", encoding="utf-8")
            catalog = {
                "schema_version": "paishu/markdown-first-global-catalog-v1",
                "documents": [{
                    "knowledge_id": "KB-1", "title": "Sample",
                    "document_path": str(document.relative_to(root)),
                    "asset_path": str(asset.relative_to(root)),
                    "access_tier": "internal", "status": "review",
                    "source_ids": ["SRC-1"],
                }],
                "sources": [{
                    "asset_path": str(asset.relative_to(root)),
                    "source_id": "SRC-1",
                    "relative_path": str(source.relative_to(asset)),
                    "status": "review; evidence",
                }],
            }
            catalog_path = Path(directory) / "catalog.json"
            catalog_path.write_text(json.dumps(catalog), encoding="utf-8")

            result = subject.build(root, catalog_path)

            self.assertEqual(result["pending_documents"], 1)
            self.assertEqual(result["documents_with_online_leads"], 1)
            self.assertEqual(result["documents_without_online_leads"], 0)
            self.assertFalse(result["documents"][0]["activation_authority"])
            self.assertEqual(result["documents"][0]["domains"],
                             ["example.com", "official.example"])
            self.assertEqual(result["invalid_url_leads"], 1)


if __name__ == "__main__":
    unittest.main()
