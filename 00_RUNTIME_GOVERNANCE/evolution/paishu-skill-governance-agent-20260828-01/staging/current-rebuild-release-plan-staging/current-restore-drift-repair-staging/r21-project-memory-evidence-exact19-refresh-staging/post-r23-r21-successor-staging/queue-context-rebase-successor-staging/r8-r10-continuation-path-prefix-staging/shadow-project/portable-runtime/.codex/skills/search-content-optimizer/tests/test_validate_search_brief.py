from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_search_brief.py"
SPEC = importlib.util.spec_from_file_location("validate_search_brief", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def brief() -> dict:
    return {
        "schema_version": "search-content-brief/v1",
        "status": "ready",
        "asset": "support/reset",
        "audience": "account owners",
        "primary_intent": "recover access safely",
        "target_market": "global English",
        "source_date": "2026-07-18",
        "verified_sources": [{"id": "S1", "reference": "official/reset", "last_checked": "2026-07-18"}],
        "query_clusters": [{"id": "Q1", "intent": "troubleshooting", "questions": ["How do I reset?"]}],
        "entities": ["account", "password"],
        "content_gaps": [{"id": "G1", "gap": "missing delay guidance", "source_ids": ["S1"]}],
        "page_plan": [{"section": "Steps", "purpose": "complete task", "source_ids": ["S1"]}],
        "internal_links": [],
        "structured_data_candidates": [],
        "technical_handoff": [],
        "measurement_plan": ["baseline", "qualified next action"],
        "risks": [],
    }


class SearchBriefTests(unittest.TestCase):
    def test_valid_ready_brief(self) -> None:
        self.assertEqual(MODULE.validate(brief()), [])

    def test_unknown_source_link_is_rejected(self) -> None:
        data = brief()
        data["content_gaps"][0]["source_ids"] = ["S9"]
        self.assertIn("content_gaps[0] references an unknown source id", MODULE.validate(data))

    def test_ready_requires_measurement(self) -> None:
        data = brief()
        data["measurement_plan"] = []
        self.assertIn("ready briefs require a measurement plan", MODULE.validate(data))

    def test_ranking_guarantee_is_rejected(self) -> None:
        data = brief()
        data["risks"] = ["guaranteed ranking in seven days"]
        self.assertIn("brief must not guarantee rankings", MODULE.validate(data))


if __name__ == "__main__":
    unittest.main()

