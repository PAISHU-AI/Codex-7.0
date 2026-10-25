from __future__ import annotations

import unittest

from scripts import build_markdown_first_core_review_wave as wave


def row(category: str, knowledge_id: str, *, diagnostic: str = "KQ3",
        access: str = "internal", actions: int = 1, characters: int = 100) -> dict:
    return {
        "jd_category": category,
        "knowledge_id": knowledge_id,
        "diagnostic_class": diagnostic,
        "access_tier": access,
        "proposed_actions": ["review"] * actions,
        "characters": characters,
        "asset_path": f"10-Area/{category}-Category/item-{knowledge_id}",
        "owner": "PAISHU",
        "status": "review",
        "freshness_status": "pending_review",
        "decision": "pending",
    }


class CoreReviewWaveTests(unittest.TestCase):
    def test_jd_category_uses_second_numbered_segment(self):
        self.assertEqual("51", wave.jd_category(
            "50-方法论与交付层/51-方法论与已验证规律/example"))
        self.assertIsNone(wave.jd_category("unclassified/example"))

    def test_selection_respects_quota_and_risk_order(self):
        rows = [
            row("11", "KQ2", diagnostic="KQ2", characters=10),
            row("11", "KQ3", diagnostic="KQ3", characters=900),
            row("11", "KQ4", diagnostic="KQ4", characters=1000),
            row("11", "KQ1", diagnostic="KQ1", characters=1),
        ]
        selected = wave.select(rows, {"11": 1})
        self.assertEqual(["KQ4"], [item["knowledge_id"] for item in selected])

    def test_selection_prefers_internal_and_fails_closed_on_shortage(self):
        rows = [
            row("51", "CONF", access="confidential", characters=10),
            row("51", "INT", access="internal", characters=20),
        ]
        self.assertEqual("INT", wave.select(rows, {"51": 1})[0]["knowledge_id"])
        with self.assertRaises(wave.CoreWaveError):
            wave.select(rows, {"51": 3})


if __name__ == "__main__":
    unittest.main()
