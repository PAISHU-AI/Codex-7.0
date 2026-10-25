from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_podcast_packet.py"
SPEC = importlib.util.spec_from_file_location("validate_podcast_packet", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def packet() -> dict:
    return {
        "schema_version": "podcast-production/v1",
        "show": "Operational Practice",
        "episode_id": "EP-1",
        "title": "Review Ownership",
        "objective": "Explain one governed review pattern.",
        "audience": "Operations leaders",
        "format": "interview",
        "duration_minutes": 30,
        "status": "release-ready",
        "guest_release": "approved",
        "sources": [{"id": "S1", "reference": "official/note"}],
        "claims": [{"id": "C1", "text": "Ownership reduces ambiguity.", "status": "qualified", "source_ids": ["S1"]}],
        "segments": [
            {"id": "SEG1", "title": "Opening", "start_min": 0, "end_min": 4, "owner": "host"},
            {"id": "SEG2", "title": "Discussion", "start_min": 4, "end_min": 24, "owner": "host and guest"},
            {"id": "SEG3", "title": "Close", "start_min": 24, "end_min": 30, "owner": "host"},
        ],
        "rights_items": [{"id": "R1", "asset": "guest recording", "use": "episode", "status": "cleared"}],
        "chapters": [{"title": "Opening", "start_min": 0}, {"title": "Pattern", "start_min": 12}],
        "assets": ["transcript", "show-notes", "chapter-map"],
        "reviews": [
            {"gate": "research", "status": "passed", "evidence": "checked"},
            {"gate": "rights", "status": "passed", "evidence": "cleared"},
            {"gate": "editorial", "status": "passed", "evidence": "approved"},
            {"gate": "accessibility", "status": "passed", "evidence": "transcript reviewed"},
        ],
        "unknowns": [],
        "version": "1.0.0",
        "approval_owner": "podcast editor",
    }


class PodcastPacketTests(unittest.TestCase):
    def test_valid_release_ready_packet(self) -> None:
        self.assertEqual(MODULE.validate(packet()), [])

    def test_overlapping_segment_is_rejected(self) -> None:
        data = packet()
        data["segments"][1]["start_min"] = 3
        self.assertIn("segments[1] overlaps the previous segment", MODULE.validate(data))

    def test_pending_rights_block_ready(self) -> None:
        data = packet()
        data["rights_items"][0]["status"] = "pending"
        self.assertIn("ready production packets cannot contain pending or denied rights", MODULE.validate(data))

    def test_unknown_claim_source_is_rejected(self) -> None:
        data = packet()
        data["claims"][0]["source_ids"] = ["S9"]
        self.assertIn("claims[0].source_ids must reference registered sources", MODULE.validate(data))


if __name__ == "__main__":
    unittest.main()

