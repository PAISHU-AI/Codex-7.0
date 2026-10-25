from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import unittest


AGENT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("candidate_task_queue", AGENT / "scripts/task_queue.py")
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)


def file_row(path: str, digest: str) -> dict:
    return {"path": path, "kind": "file", "sha256": digest, "mode": 0o644, "size": 7}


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


def settlement(before: dict, after: dict, schema: str) -> dict:
    value = {
        "schema_version": schema,
        "agent_runtime_mutation": False,
        "observed_changes": before != after,
        "actor_attribution": "unknown",
        "before": before,
        "after": after,
        "settlement_status": "current_profile_ready",
        "successor_required": False,
        "durable_memory_union_authorized": False,
        "audit_evidence_refs": ["before-proof", "after-proof"],
        "profile_binding": {
            "contract_sha256": QUEUE.SELECTED_CONTRACT_SHA256,
            "source_manifest_sha256": "a" * 64,
            "runtime_manifest_sha256": "b" * 64,
            "note_sha256": "c" * 64,
            "note_size": 1,
        },
    }
    if schema == QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:
        value["source_selection"] = {
            "path": "/tmp/policy.json",
            "sha256": "d" * 64,
            "code_sha256": "e" * 64,
            "selected_inventory_sha256": "f" * 64,
        }
    return value


class TestV4StableMemoryDivergence(unittest.TestCase):
    def setUp(self):
        self.portable = [file_row("shared.md", "1" * 64)]
        self.live = [
            file_row("arbitrary-live-only-preference.md", "2" * 64),
            file_row("shared.md", "1" * 64),
        ]
        self.before = snapshot(self.portable, self.live)

    def test_v4_accepts_stable_cross_root_governed_divergence_and_preserves_raw_diff(self):
        value = settlement(self.before, copy.deepcopy(self.before), QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4)
        raw_before = copy.deepcopy(value["before"]["raw_diff"])
        result = QUEUE.validate_selected_profile_settlement(value, "SUCCEEDED")
        self.assertIs(result, value)
        self.assertFalse(result["before"]["raw_memory_parity"])
        self.assertFalse(result["after"]["raw_memory_parity"])
        self.assertEqual(result["before"]["raw_difference_count"], 1)
        self.assertEqual(result["before"]["raw_diff"], raw_before)
        self.assertEqual(result["after"]["raw_diff"], raw_before)
        self.assertFalse(result["agent_runtime_mutation"])
        self.assertFalse(result["durable_memory_union_authorized"])

    def test_v3_still_rejects_same_stable_cross_root_governed_divergence(self):
        value = settlement(self.before, copy.deepcopy(self.before), QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V3)
        with self.assertRaisesRegex(QUEUE.QueueError, "non-protected memory differs"):
            QUEUE.validate_current_profile_settlement(value, "SUCCEEDED")

    def test_v4_rejects_portable_or_live_change_add_and_delete_during_settlement(self):
        cases = []
        changed_portable = copy.deepcopy(self.portable)
        changed_portable[0]["sha256"] = "3" * 64
        cases.append(("portable-change", changed_portable, self.live))
        changed_live = copy.deepcopy(self.live)
        changed_live[0]["sha256"] = "4" * 64
        cases.append(("live-change", self.portable, changed_live))
        cases.append(("portable-add", self.portable + [file_row("new.md", "5" * 64)], self.live))
        cases.append(("live-add", self.portable, self.live + [file_row("new.md", "6" * 64)]))
        cases.append(("portable-delete", [], self.live))
        cases.append(("live-delete", self.portable, self.live[1:]))
        for label, portable_after, live_after in cases:
            with self.subTest(label=label):
                after = snapshot(portable_after, live_after)
                value = settlement(self.before, after, QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4)
                with self.assertRaisesRegex(QUEUE.QueueError, "within-settlement memory drift"):
                    QUEUE.validate_selected_profile_settlement(value, "SUCCEEDED")

    def test_v4_rejects_hidden_or_forged_raw_diff(self):
        for change in ("drop-line", "claim-parity", "wrong-hash"):
            with self.subTest(change=change):
                after = copy.deepcopy(self.before)
                if change == "drop-line":
                    after["raw_diff"] = []
                    after["raw_difference_count"] = 0
                    after["raw_diff_sha256"] = QUEUE.sha256_bytes(QUEUE.canonical_json([]))
                elif change == "claim-parity":
                    after["raw_memory_parity"] = True
                else:
                    after["raw_diff_sha256"] = "0" * 64
                value = settlement(self.before, after, QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4)
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.validate_selected_profile_settlement(value, "SUCCEEDED")


if __name__ == "__main__":
    unittest.main()
