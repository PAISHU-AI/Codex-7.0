import importlib.util
import json
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT / "scripts/build_phase4_governance_queue.py"
SPEC = importlib.util.spec_from_file_location("phase4", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class Phase4QueueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = PROJECT / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
        cls.catalog = json.loads((base / "catalog.json").read_text(encoding="utf-8"))
        cls.ledger = json.loads(
            (base / "phase3-governance/PHASE3_DISPOSITION_LEDGER.json").read_text(encoding="utf-8")
        )
        cls.result = MODULE.build(
            PROJECT / "knowledge-retrieval",
            cls.catalog,
            cls.ledger,
            "2026-09-23T10:30:00+08:00",
        )
        cls.frozen = json.loads(
            (base / "phase4-governance/queue.json").read_text(encoding="utf-8")
        )

    def test_queue_is_bounded_and_access_capped(self):
        self.assertLessEqual(self.result["next_wave_count"], 25)
        self.assertLessEqual(self.result["access_counts"].get("internal", 0), 20)
        self.assertLessEqual(self.result["access_counts"].get("confidential", 0), 5)

    def test_queue_excludes_phase3_and_non_review_documents(self):
        phase3_ids = {row["knowledge_id"] for row in self.ledger["documents"]}
        catalog = {row["knowledge_id"]: row for row in self.catalog["documents"]}
        selected = {row["knowledge_id"] for row in self.result["next_wave"]}
        self.assertFalse(selected & phase3_ids)
        self.assertTrue(all(catalog[knowledge_id]["status"] == "review" for knowledge_id in selected))

    def test_frozen_queue_digest_remains_self_consistent_after_apply(self):
        payload = {
            "source_catalog_digest": self.frozen["source_catalog_digest"],
            "phase3_ledger_digest": self.frozen["phase3_ledger_digest"],
            "review_population": self.frozen["review_population"],
            "next_wave": self.frozen["next_wave"],
            "portfolio_quotas": self.frozen["portfolio_quotas"],
        }
        self.assertEqual(MODULE.digest(payload), self.frozen["queue_digest"])


if __name__ == "__main__":
    unittest.main()
