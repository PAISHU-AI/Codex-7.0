import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "build_phase2_high_value_candidate_queue.py"
SPEC = importlib.util.spec_from_file_location("phase2_queue", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


class Phase2QueueTests(unittest.TestCase):
    def fixture(self):
        documents = []
        readiness = []
        closure = []
        for portfolio, prefix, quota in MODULE.PORTFOLIO:
            for index in range(quota + 2):
                path = f"{prefix}zone/10_知识文档_KB/doc-{portfolio}-{index}.md"
                title = f"{portfolio} SOP {index}" if index == 0 else f"{portfolio} {index}"
                documents.append({
                    "document_path": path, "knowledge_id": f"KB-{portfolio}-{index}",
                    "title": title, "asset_path": f"asset-{portfolio}", "owner": "PAISHU",
                    "access_tier": "internal", "knowledge_types": ["action", "judgment"],
                    "source_ids": [f"SRC-{index}"], "source_date": None,
                })
                readiness.append({"document_path": path, "blockers": ["status_not_active"]})
                closure.append({"document_path": path, "decision": "keep_review", "priority": "NO_ONLINE_LEADS"})
        catalog = {"catalog_digest": "abc", "documents": documents}
        return catalog, {"documents": closure}, {"documents": readiness}

    def test_builds_exact_balanced_read_only_queue(self):
        catalog, closure, readiness = self.fixture()
        queue = MODULE.build(catalog, closure, readiness, "2026-09-22T00:00:00+08:00")
        self.assertEqual(30, queue["candidate_count"])
        self.assertFalse(queue["mutation_authority"])
        self.assertFalse(queue["vector_changed"])
        counts = {}
        for row in queue["candidates"]:
            counts[row["portfolio"]] = counts.get(row["portfolio"], 0) + 1
            self.assertFalse(row["activation_authority"])
            self.assertFalse(row["vector_publishable"])
        self.assertEqual(queue["portfolio_quotas"], counts)

    def test_is_deterministic_and_prefers_sop(self):
        catalog, closure, readiness = self.fixture()
        first = MODULE.build(catalog, closure, readiness, "2026-09-22T00:00:00+08:00")
        second = MODULE.build(catalog, closure, readiness, "2026-09-22T00:00:00+08:00")
        self.assertEqual(first["candidate_digest"], second["candidate_digest"])
        chosen_ids = {row["knowledge_id"] for row in first["candidates"]}
        for portfolio, _prefix, _quota in MODULE.PORTFOLIO:
            self.assertIn(f"KB-{portfolio}-0", chosen_ids)

    def test_deduplicates_obvious_title_variants(self):
        catalog, closure, readiness = self.fixture()
        asset_docs = [row for row in catalog["documents"] if row["document_path"].startswith("20-")]
        asset_docs[0]["title"] = "获客文案脚本拆解完整方法论"
        asset_docs[1]["title"] = "获客文案脚本拆解方法论"
        queue = MODULE.build(catalog, closure, readiness, "2026-09-22T00:00:00+08:00")
        chosen = [row["title"] for row in queue["candidates"] if row["portfolio"] == "content_assets"]
        self.assertEqual(1, sum(MODULE.topic_key(title) == "获客文案脚本拆解方法论" for title in chosen))


if __name__ == "__main__":
    unittest.main()
