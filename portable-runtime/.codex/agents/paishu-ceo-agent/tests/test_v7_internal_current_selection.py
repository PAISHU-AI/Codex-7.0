"""Frozen v7 case set: internal Current only, stable raw memory, exact-six prestate."""
from __future__ import annotations

import copy
import datetime
import json
from unittest.mock import patch
import os
import importlib.util
from pathlib import Path
import tempfile
import unittest

AGENT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("v7_queue", AGENT / "scripts/task_queue.py")
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)


def row(path: str, digest: str, mode: int = 0o600) -> dict:
    return {"path": path, "kind": "file", "sha256": digest, "mode": mode, "size": 7}


def snapshot(portable: list[dict], live: list[dict]) -> dict:
    portable = sorted(copy.deepcopy(portable), key=lambda item: item["path"])
    live = sorted(copy.deepcopy(live), key=lambda item: item["path"])
    diff = QUEUE.expected_raw_memory_diffs(portable, live)
    return {"portable_entries": portable, "live_entries": live, "raw_diff": diff,
            "raw_difference_count": len(diff), "raw_diff_sha256": QUEUE.sha256_bytes(QUEUE.canonical_json(diff)),
            "raw_memory_parity": portable == live and not diff}


def settlement(before: dict, prehashes: dict[str, str], after: dict | None = None) -> dict:
    return {"schema_version": QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,
            "agent_runtime_mutation": False, "observed_changes": False,
            "actor_attribution": "unknown", "before": before,
            "after": copy.deepcopy(before) if after is None else after,
            "settlement_status": "current_profile_ready", "successor_required": False,
            "durable_memory_union_authorized": False,
            "audit_evidence_refs": ["independent-before", "independent-after"],
            "profile_binding": {"contract_sha256": QUEUE.V7_SELECTED_CONTRACT_SHA256,
                                "source_manifest_sha256": "a" * 64,
                                "runtime_manifest_sha256": "b" * 64,
                                "note_sha256": "c" * 64, "note_size": 10},
            "source_selection": {"path": "/tmp/internal-policy.json",
                                 "sha256": QUEUE.V7_INTERNAL_POLICY_SHA256,
                                 "code_sha256": QUEUE.V7_RIGHTS_SELECTION_CODE_SHA256,
                                 "v2_code_sha256": QUEUE.V7_RIGHTS_SELECTION_V2_CODE_SHA256,
                                 "base_code_sha256": QUEUE.V7_RIGHTS_SELECTION_BASE_CODE_SHA256,
                                 "selected_inventory_sha256": QUEUE.V7_SELECTED_INVENTORY_SHA256,
                                 "selected_skill_count": QUEUE.V7_SELECTED_SKILL_COUNT,
                                 "scope": "current-internal-only"},
            "current_pre_hashes": prehashes}


class TestV7InternalCurrentSelection(unittest.TestCase):
    def setUp(self):
        self.portable = [row(f"p{i:02d}.md", f"{i:064x}") for i in range(50)]
        self.before = snapshot(self.portable, [])
        self.prehashes = {f"/tmp/Current/target{i}": f"{i+100:064x}" for i in range(6)}

    def test_accepts_stable_50_path_divergence_and_v3_only_builder_args(self):
        value = settlement(self.before, self.prehashes)
        self.assertIs(QUEUE.validate_fresh_memory_settlement(value, "SUCCEEDED"), value)
        self.assertEqual(value["after"]["raw_difference_count"], 50)
        self.assertFalse(value["after"]["raw_memory_parity"])
        self.assertEqual(QUEUE.selected_build_arguments(value), [
            "--source-selection", "/tmp/internal-policy.json",
            "--source-selection-sha256", QUEUE.V7_INTERNAL_POLICY_SHA256,
            "--source-selection-v3"])

    def test_rejects_new_removed_modified_or_mode_changed_memory_path(self):
        variants = [
            self.portable + [row("new.md", "d" * 64)],
            self.portable[:-1],
            [row("p00.md", "e" * 64)] + self.portable[1:],
            [row("p00.md", self.portable[0]["sha256"], 0o644)] + self.portable[1:],
        ]
        for entries in variants:
            with self.subTest(entries=len(entries), first=entries[0]):
                value = settlement(self.before, self.prehashes, snapshot(entries, []))
                with self.assertRaisesRegex(QUEUE.QueueError, "within-settlement memory drift"):
                    QUEUE.validate_v7_profile_settlement(value, "SUCCEEDED")

    def test_rejects_public_scope_v1_v2_hashes_count_and_inventory_drift(self):
        for key, replacement in [
            ("scope", "current-and-public-delivery"),
            ("code_sha256", QUEUE.RIGHTS_SELECTION_CODE_SHA256),
            ("v2_code_sha256", QUEUE.V5_RIGHTS_SELECTION_CODE_SHA256),
            ("base_code_sha256", "f" * 64),
            ("selected_inventory_sha256", "f" * 64),
            ("selected_skill_count", 349),
            ("sha256", "f" * 64),
        ]:
            with self.subTest(key=key):
                value = settlement(self.before, self.prehashes)
                value["source_selection"][key] = replacement
                with self.assertRaisesRegex(QUEUE.QueueError, "internal source binding"):
                    QUEUE.validate_v7_profile_settlement(value, "SUCCEEDED")

    def test_rejects_forged_diff_parity_and_extra_authority(self):
        for field, replacement in [("raw_diff", []), ("raw_diff_sha256", "0" * 64),
                                   ("raw_memory_parity", True)]:
            with self.subTest(field=field):
                value = settlement(self.before, self.prehashes)
                value["after"][field] = replacement
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.validate_v7_profile_settlement(value, "SUCCEEDED")
        for field in ("agent_runtime_mutation", "durable_memory_union_authorized"):
            value = settlement(self.before, self.prehashes)
            value[field] = True
            with self.assertRaisesRegex(QUEUE.QueueError, "authority or outcome"):
                QUEUE.validate_v7_profile_settlement(value, "SUCCEEDED")

    def test_exact_six_prestate_drift_rejected_before_builder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            targets = [root / relative for relative in QUEUE.CURRENT_PACKAGE_TARGETS]
            for index, path in enumerate(targets):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(f"target-{index}".encode())
            hashes = {str(path): QUEUE.sha256_file(path) for path in targets}
            queue = {"project_root": str(root)}
            value = {"current_pre_hashes": hashes}
            self.assertEqual(QUEUE.validate_v7_current_prestate(queue, value, hashes), hashes)
            wrong = dict(hashes); wrong[str(targets[0])] = "f" * 64
            with self.assertRaisesRegex(QUEUE.QueueError, "approval drift"):
                QUEUE.validate_v7_current_prestate(queue, value, wrong)
            targets[0].write_text("changed")
            with self.assertRaisesRegex(QUEUE.QueueError, "prestate drift"):
                QUEUE.validate_v7_current_prestate(queue, value, hashes)

    def test_exact_v10_policy_is_immutable_and_rejects_current_source_drift(self):
        project = Path(os.environ["PAISHU_PROJECT_ROOT"]).resolve() if "PAISHU_PROJECT_ROOT" in os.environ else AGENT.parents[3]
        policy_path = project / QUEUE.V7_INTERNAL_POLICY_RELATIVE
        self.assertTrue(policy_path.is_file())
        self.assertEqual(QUEUE.sha256_file(policy_path), QUEUE.V7_INTERNAL_POLICY_SHA256)
        self.assertEqual(QUEUE.V7_SELECTED_SKILL_COUNT, 354)
        value = settlement(self.before, self.prehashes)
        value["source_selection"]["path"] = str(policy_path)
        # Current V8 source is newer than the immutable V7 implementation pins.
        # Exercise that real guard first, then isolate the unchanged policy's
        # counts and expiry checks through its actual Selection parser.
        with self.assertRaisesRegex(QUEUE.QueueError, "implementation drift"):
            QUEUE.v7_selected_policy(project, value)
        import sys
        sys.path.insert(0, str(project / "scripts"))
        try:
            from rights_source_selection_v3 import Selection
        finally:
            sys.path.pop(0)
        # This is the frozen historical v10 policy, not the current source set.
        # New Root-reviewed source counts use additive V8 coverage separately.
        historical = json.loads(policy_path.read_text())
        issued = datetime.datetime.fromisoformat(historical["issued_at"])
        expires = datetime.datetime.fromisoformat(historical["expires_at"])
        active_time = issued + (expires - issued) / 2
        real_datetime = datetime.datetime

        class HistoricalPolicyClock(real_datetime):
            @classmethod
            def now(cls, tz=None):
                return active_time.astimezone(tz) if tz else active_time.replace(tzinfo=None)

        # Test-only clock: the unchanged immutable fixture was valid at this time.
        # Keep the counts guard assertion independent of today's wall clock.
        with patch.object(datetime, "datetime", HistoricalPolicyClock):
            with self.assertRaisesRegex(ValueError, "rights_counts"):
                Selection(project, policy_path, QUEUE.V7_INTERNAL_POLICY_SHA256)

        class ExpiredPolicyClock(real_datetime):
            @classmethod
            def now(cls, tz=None):
                return expires.astimezone(tz) if tz else expires.replace(tzinfo=None)

        # The exact original fixture must also reject at its real expiry boundary.
        with patch.object(datetime, "datetime", ExpiredPolicyClock):
            with self.assertRaisesRegex(ValueError, "rights_expiry"):
                Selection(project, policy_path, QUEUE.V7_INTERNAL_POLICY_SHA256)

    def test_v4_v5_builder_flags_remain_distinct(self):
        value = settlement(self.before, self.prehashes)
        v5 = copy.deepcopy(value); v5["schema_version"] = QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V5
        v4 = copy.deepcopy(value); v4["schema_version"] = QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4
        self.assertIn("--source-selection-v3", QUEUE.selected_build_arguments(value))
        self.assertIn("--source-selection-v2", QUEUE.selected_build_arguments(v5))
        self.assertNotIn("--source-selection-v3", QUEUE.selected_build_arguments(v5))
        self.assertNotIn("--source-selection-v2", QUEUE.selected_build_arguments(v4))


if __name__ == "__main__":
    unittest.main()
