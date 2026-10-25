from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_case_study_packet.py"
SPEC = importlib.util.spec_from_file_location("validate_case_study_packet", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def packet() -> dict:
    return {
        "schema_version": "case-study-proof/v1",
        "case_id": "CASE-1",
        "title": "A Governed Operations Case",
        "subject_display": "Regional services company",
        "audience": "Operations leaders",
        "status": "ready",
        "consent_status": "approved",
        "anonymized": True,
        "sources": [
            {"id": "S1", "reference": "approved/interview"},
            {"id": "S2", "reference": "approved/metrics"},
        ],
        "baselines": [
            {"id": "B1", "metric": "cycle", "value": 5, "unit": "days", "timeframe": "Q1", "source_ids": ["S2"]}
        ],
        "interventions": [
            {"id": "I1", "action": "Defined review ownership.", "owner": "operations", "timeframe": "Q2", "source_ids": ["S1"]}
        ],
        "outcomes": [
            {"id": "O1", "metric": "cycle", "baseline_id": "B1", "result_value": 3, "unit": "days", "timeframe": "Q2", "source_ids": ["S2"], "attribution": "contributing"}
        ],
        "claims": [
            {"id": "C1", "text": "The workflow contributed to a shorter cycle.", "status": "qualified", "source_ids": ["S1", "S2"]}
        ],
        "quotes": [],
        "variants": ["full-case"],
        "approvals": [
            {"gate": "evidence", "status": "passed", "evidence": "reconciled"},
            {"gate": "rights", "status": "passed", "evidence": "release approved"},
            {"gate": "editorial", "status": "passed", "evidence": "v1 approved"},
        ],
        "unknowns": [],
        "version": "1.0.0",
        "approval_owner": "case owner",
    }


class CaseStudyPacketTests(unittest.TestCase):
    def test_valid_ready_packet(self) -> None:
        self.assertEqual(MODULE.validate(packet()), [])

    def test_unknown_source_is_rejected(self) -> None:
        data = packet()
        data["claims"][0]["source_ids"] = ["S9"]
        self.assertIn("claims[0].source_ids must reference registered sources", MODULE.validate(data))

    def test_pending_quote_blocks_ready(self) -> None:
        data = packet()
        data["quotes"] = [{"id": "Q1", "text": "Approved later.", "source_id": "S1", "authorization": "pending"}]
        self.assertIn("ready packets cannot contain unauthorized quotes", MODULE.validate(data))

    def test_unknown_attribution_blocks_ready(self) -> None:
        data = packet()
        data["outcomes"][0]["attribution"] = "unknown"
        self.assertIn("ready packets cannot contain unknown outcome attribution", MODULE.validate(data))


if __name__ == "__main__":
    unittest.main()

