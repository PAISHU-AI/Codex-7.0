from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_records_lifecycle_packet.py"
SPEC = importlib.util.spec_from_file_location("validate_records_lifecycle_packet", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def packet() -> dict:
    return {
        "schema_version": "records-lifecycle/v1",
        "status": "authorized-handoff",
        "scope": {"inventory_id": "INV-1", "owner": "records owner", "jurisdiction": "declared market", "effective_date": "2026-07-18", "source_systems": ["shared-drive"]},
        "execution": {"mode": "proposal-only", "remote_action_performed": False},
        "naming_policy": {"pattern": "CLASS-ID-DATE-VERSION", "version_rule": "major.minor", "collision_rule": "stop and review"},
        "record_classes": [
            {"id": "RC-1", "name": "Approved procedures", "business_owner": "operations", "authoritative_copy": "governed repository", "access_tier": "internal", "retention": {"trigger": "supersession", "duration": 7, "unit": "years", "authority": "approved policy", "review_status": "approved"}}
        ],
        "duplicate_candidates": [
            {"id": "DU-1", "record_ids": ["R-1", "R-2"], "authoritative_record": "R-1", "confidence": 1.0, "action": "proposal-only", "review_status": "approved"}
        ],
        "legal_holds": [
            {"id": "H-1", "record_class_ids": ["RC-1"], "status": "released", "authority": "legal owner", "evidence": "release notice"}
        ],
        "disposition_proposals": [
            {"id": "D-1", "record_class_id": "RC-1", "action": "archive", "affected_count": 12, "evidence": "retention review", "approval_status": "approved", "legal_hold_checked": True}
        ],
        "permissions_plan": [
            {"id": "A-1", "principal": "operations group", "scope": "RC-1", "current_access": "read", "target_access": "read", "approval_status": "not-required"}
        ],
        "gates": [
            {"name": "inventory", "status": "passed", "evidence": "inventory manifest"},
            {"name": "retention", "status": "passed", "evidence": "policy review"},
            {"name": "holds", "status": "passed", "evidence": "hold register"},
            {"name": "owner-approval", "status": "passed", "evidence": "decision record"},
            {"name": "handoff", "status": "passed", "evidence": "implementation packet"},
        ],
        "unknowns": [],
    }


class RecordsLifecyclePacketTests(unittest.TestCase):
    def test_valid_authorized_handoff(self) -> None:
        self.assertEqual(MODULE.validate(packet()), [])

    def test_remote_action_is_rejected(self) -> None:
        data = packet()
        data["execution"]["remote_action_performed"] = True
        self.assertIn(
            "execution must remain proposal-only with remote_action_performed false",
            MODULE.validate(data),
        )

    def test_duplicate_auto_action_is_rejected(self) -> None:
        data = packet()
        data["duplicate_candidates"][0]["action"] = "delete"
        self.assertIn("duplicate_candidates[0].action must be proposal-only", MODULE.validate(data))

    def test_active_hold_blocks_disposition(self) -> None:
        data = packet()
        data["legal_holds"][0]["status"] = "active"
        self.assertIn("active legal hold H-1 blocks disposition proposal D-1", MODULE.validate(data))


if __name__ == "__main__":
    unittest.main()
