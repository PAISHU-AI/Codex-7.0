"""Additive v5 settlement checks; no Runtime memory or Current build is touched."""

from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import unittest


AGENT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("v5_queue", AGENT / "scripts/task_queue.py")
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)


def file_row(path: str, digest: str, mode: int = 0o600) -> dict:
    return {"path": path, "kind": "file", "sha256": digest, "mode": mode, "size": 7}


def snapshot(portable: list[dict], live: list[dict]) -> dict:
    portable = sorted(copy.deepcopy(portable), key=lambda row: row["path"])
    live = sorted(copy.deepcopy(live), key=lambda row: row["path"])
    raw = QUEUE.expected_raw_memory_diffs(portable, live)
    return {
        "portable_entries": portable,
        "live_entries": live,
        "raw_diff": raw,
        "raw_difference_count": len(raw),
        "raw_diff_sha256": QUEUE.sha256_bytes(QUEUE.canonical_json(raw)),
        "raw_memory_parity": portable == live and not raw,
    }


def settlement(before: dict, after: dict | None = None) -> dict:
    return {
        "schema_version": QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,
        "agent_runtime_mutation": False,
        "observed_changes": False,
        "actor_attribution": "unknown",
        "before": before,
        "after": copy.deepcopy(before) if after is None else after,
        "settlement_status": "current_profile_ready",
        "successor_required": False,
        "durable_memory_union_authorized": False,
        "audit_evidence_refs": ["independent-before", "independent-after"],
        "profile_binding": {
            "contract_sha256": QUEUE.V5_SELECTED_CONTRACT_SHA256,
            "source_manifest_sha256": "a" * 64,
            "runtime_manifest_sha256": "b" * 64,
            "note_sha256": "c" * 64,
            "note_size": 10,
        },
        "source_selection": {
            "path": "/tmp/frozen-policy.json",
            "sha256": "d" * 64,
            "code_sha256": QUEUE.V5_RIGHTS_SELECTION_CODE_SHA256,
            "selected_inventory_sha256": "e" * 64,
        },
    }


class TestV5StableMemoryDivergence(unittest.TestCase):
    def setUp(self):
        self.portable = [file_row("shared.md", "1" * 64), file_row("portable-only.md", "2" * 64)]
        self.live = [file_row("shared.md", "3" * 64), file_row("host-only.md", "4" * 64)]
        self.before = snapshot(self.portable, self.live)

    def test_accepts_stable_divergence_without_claiming_parity_or_authority(self):
        value = settlement(self.before)
        self.assertIs(QUEUE.validate_fresh_memory_settlement(value, "SUCCEEDED"), value)
        self.assertEqual(value["after"]["raw_difference_count"], 3)
        self.assertFalse(value["after"]["raw_memory_parity"])
        self.assertFalse(value["agent_runtime_mutation"])
        self.assertFalse(value["durable_memory_union_authorized"])
        self.assertEqual(QUEUE.selected_build_arguments(value), [
            "--source-selection", "/tmp/frozen-policy.json", "--source-selection-sha256", "d" * 64, "--source-selection-v2",
        ])

    def test_rejects_changes_on_either_root_within_settlement(self):
        changes = (
            (self.portable + [file_row("new.md", "5" * 64)], self.live),
            (self.portable[:-1], self.live),
            (self.portable, [file_row("host-only.md", "4" * 64), file_row("shared.md", "6" * 64)]),
            (self.portable, self.live[:-1]),
            ([file_row("shared.md", "1" * 64, 0o644), self.portable[1]], self.live),
        )
        for portable, live in changes:
            with self.subTest(portable=portable, live=live):
                value = settlement(self.before, snapshot(portable, live))
                with self.assertRaisesRegex(QUEUE.QueueError, "within-settlement memory drift"):
                    QUEUE.validate_v5_profile_settlement(value, "SUCCEEDED")

    def test_rejects_forged_raw_diff_or_false_parity(self):
        for field, replacement in (("raw_diff", []), ("raw_diff_sha256", "0" * 64), ("raw_memory_parity", True)):
            with self.subTest(field=field):
                value = settlement(self.before)
                value["after"][field] = replacement
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.validate_v5_profile_settlement(value, "SUCCEEDED")

    def test_rejects_authority_and_failed_outcome(self):
        for field, replacement in (("agent_runtime_mutation", True), ("durable_memory_union_authorized", True), ("actor_attribution", "host")):
            with self.subTest(field=field):
                value = settlement(self.before)
                value[field] = replacement
                with self.assertRaisesRegex(QUEUE.QueueError, "authority or outcome"):
                    QUEUE.validate_v5_profile_settlement(value, "SUCCEEDED")
        with self.assertRaisesRegex(QUEUE.QueueError, "authority or outcome"):
            QUEUE.validate_v5_profile_settlement(settlement(self.before), "FAILED")

    def test_rejects_old_v4_contract_or_selector_hash(self):
        value = settlement(self.before)
        value["profile_binding"]["contract_sha256"] = QUEUE.SELECTED_CONTRACT_SHA256
        with self.assertRaisesRegex(QUEUE.QueueError, "Current contract binding"):
            QUEUE.validate_v5_profile_settlement(value, "SUCCEEDED")
        value = settlement(self.before)
        value["source_selection"]["code_sha256"] = QUEUE.RIGHTS_SELECTION_CODE_SHA256
        with self.assertRaisesRegex(QUEUE.QueueError, "source selection binding"):
            QUEUE.validate_v5_profile_settlement(value, "SUCCEEDED")

    def test_rejects_missing_independent_evidence_and_negative_note_size(self):
        value = settlement(self.before)
        value["audit_evidence_refs"] = ["single-proof"]
        with self.assertRaisesRegex(QUEUE.QueueError, "independent before and after"):
            QUEUE.validate_v5_profile_settlement(value, "SUCCEEDED")
        value = settlement(self.before)
        value["audit_evidence_refs"] = ["same-proof", "same-proof"]
        with self.assertRaisesRegex(QUEUE.QueueError, "duplicates"):
            QUEUE.validate_v5_profile_settlement(value, "SUCCEEDED")
        value = settlement(self.before)
        value["profile_binding"]["note_size"] = -1
        with self.assertRaisesRegex(QUEUE.QueueError, "note size"):
            QUEUE.validate_v5_profile_settlement(value, "SUCCEEDED")

    def test_v4_historical_pins_and_dispatch_remain_distinct(self):
        self.assertEqual(QUEUE.SELECTED_CONTRACT_SHA256, "fd6298638df69be89f1c9f7dd2d90e7d869a5062f65660860bb9c6dee49b6676")
        self.assertEqual(QUEUE.RIGHTS_SELECTION_CODE_SHA256, "4e0738fac2c06ca93beec4cfa8cf885e5b647a3afc0909d88570306348372ffc")
        self.assertNotEqual(QUEUE.V5_SELECTED_CONTRACT_SHA256, QUEUE.SELECTED_CONTRACT_SHA256)

    def test_current_builder_uses_v2_only_for_v5(self):
        v5 = settlement(self.before)
        v4 = settlement(self.before)
        v4["schema_version"] = QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4
        self.assertIn("--source-selection-v2", QUEUE.selected_build_arguments(v5))
        self.assertNotIn("--source-selection-v2", QUEUE.selected_build_arguments(v4))
        self.assertNotEqual(QUEUE.V5_RIGHTS_SELECTION_CODE_SHA256, QUEUE.RIGHTS_SELECTION_CODE_SHA256)


if __name__ == "__main__":
    unittest.main()
