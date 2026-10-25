from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_article_brief.py"
SPEC = importlib.util.spec_from_file_location("validate_article_brief", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def brief() -> dict:
    return {
        "mode": "SHORT",
        "topic": "Why concrete verbs improve writing",
        "central_proposition": "Concrete verbs let readers see change instead of being told it matters.",
        "audience": "new content writers",
        "desired_effect": "understand and revise one paragraph",
        "target_characters": 600,
        "source_facts": [],
        "constraints": [],
        "prohibited_claims": [],
    }


class ArticleBriefTests(unittest.TestCase):
    def test_valid_short_brief(self) -> None:
        self.assertEqual(MODULE.validate(brief()), [])

    def test_long_target_routes_away(self) -> None:
        data = brief()
        data["target_characters"] = 3000
        self.assertIn("target above 2500 must route to master-voice-writer", MODULE.validate(data))

    def test_missing_proposition_is_rejected(self) -> None:
        data = brief()
        data["central_proposition"] = ""
        self.assertIn("central_proposition must be a non-empty string", MODULE.validate(data))

    def test_source_facts_must_be_array(self) -> None:
        data = brief()
        data["source_facts"] = "invent one"
        self.assertIn("source_facts must be an array", MODULE.validate(data))


if __name__ == "__main__":
    unittest.main()

