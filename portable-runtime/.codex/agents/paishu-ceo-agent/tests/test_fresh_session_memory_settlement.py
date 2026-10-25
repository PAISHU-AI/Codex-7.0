#!/usr/bin/env python3
"""Frozen regressions for post-fresh-session memory settlement ordering."""

from __future__ import annotations

import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from _historical_catalog_fixture import materialize_historical_catalog


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/task_queue.py"
CATALOG = AGENT / "contracts/executable-task-catalog.json"
SPEC = importlib.util.spec_from_file_location("fresh_memory_settlement_queue", SCRIPT)
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)

DISCOVERY = "VERIFY-REGISTRY-DISCOVERY"
SETTLEMENT = "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"
BUILD = "VERIFY-BUILD-CURRENT-PACKAGE"
PARITY = "VERIFY-RUNTIME-PARITY"
RESTORE = "VERIFY-RESTORE"
FRESHNESS = "VERIFY-PACKAGE-FRESHNESS"
CHECKSUM = "VERIFY-CHECKSUM"
RELEASE = "VERIFY-RELEASE"


def task_map(catalog: dict) -> dict[str, dict]:
    return {item["id"]: item for item in catalog["tasks"]}


def ancestors(tasks: dict[str, dict], task_id: str) -> set[str]:
    result: set[str] = set()
    pending = list(tasks[task_id]["depends_on"])
    while pending:
        current = pending.pop()
        if current in result:
            continue
        result.add(current)
        pending.extend(tasks[current]["depends_on"])
    return result


def snapshot(digest: str, differences: int | None) -> dict:
    return {
        "portable_digest": digest,
        "live_digest": digest,
        "difference_count": differences,
    }


def result_packet(*, outcome: str = "SUCCEEDED", status: str = "parity") -> dict:
    digest = "sha256:" + "a" * 64
    if status == "evidence_incomplete":
        before = snapshot("unavailable", None)
        after = snapshot("unavailable", None)
    elif status == "drift":
        before = snapshot(digest, 0)
        after = {
            "portable_digest": digest,
            "live_digest": "sha256:" + "b" * 64,
            "difference_count": 1,
        }
    else:
        before = snapshot(digest, 0)
        after = snapshot(digest, 0)
    return {
        "schema_version": QUEUE.RESULT_SCHEMA,
        "task_id": SETTLEMENT,
        "outcome": outcome,
        "redacted_summary": "Fresh-session memory settlement evidence is redacted.",
        "evidence_refs": ["fresh-session:probe-pass", "memory-audit:post-discovery"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
        "memory_settlement": {
            "schema_version": QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA,
            "agent_runtime_mutation": False,
            "host_side_effect_observed": status == "drift",
            "before": before,
            "after": after,
            "settlement_status": status,
            "successor_required": status != "parity",
            "durable_memory_union_authorized": False,
            "audit_evidence_refs": [
                "memory-audit:before-discovery",
                "memory-audit:after-discovery",
            ],
        },
    }


class FreshSessionMemorySettlementFrozenTests(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        self.tasks = task_map(self.catalog)
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.historical_catalog = materialize_historical_catalog(Path(scratch.name), AGENT)

    def test_catalog_freezes_discovery_settlement_current_and_release_order(self) -> None:
        self.assertEqual(self.catalog["catalog_version"], "1.4.0")
        self.assertEqual(len(self.catalog["tasks"]), 104)
        settlement = self.tasks[SETTLEMENT]
        self.assertEqual(settlement["depends_on"], [DISCOVERY])
        self.assertEqual((settlement["kind"], settlement["action_class"], settlement["handler"]), ("agent-inspection", "A1", None))
        self.assertTrue({"G08", "G11", "G14", "G15"}.issubset(set(settlement["domains"])))
        self.assertEqual(self.tasks[BUILD]["depends_on"], [SETTLEMENT])
        for task_id in (BUILD, PARITY, RESTORE, FRESHNESS, CHECKSUM, RELEASE):
            with self.subTest(task_id=task_id):
                upstream = ancestors(self.tasks, task_id)
                self.assertIn(DISCOVERY, upstream)
                self.assertIn(SETTLEMENT, upstream)
                if task_id != BUILD:
                    self.assertIn(BUILD, upstream)

    def test_catalog_rejects_missing_bypassed_or_inverted_settlement(self) -> None:
        missing = copy.deepcopy(self.catalog)
        missing["tasks"] = [item for item in missing["tasks"] if item["id"] != SETTLEMENT]
        bypassed = copy.deepcopy(self.catalog)
        task_map(bypassed)[BUILD]["depends_on"] = ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
        inverted = copy.deepcopy(self.catalog)
        task_map(inverted)[SETTLEMENT]["depends_on"] = [BUILD]
        for name, candidate in (("missing", missing), ("bypassed", bypassed), ("inverted", inverted)):
            with self.subTest(name=name), self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_catalog_data(candidate)

    def test_settlement_result_binds_agent_and_host_effects_and_memory_evidence(self) -> None:
        record = {"definition": QUEUE.effective_task(self.tasks[SETTLEMENT], self.catalog["default_task_policy"])}
        valid = QUEUE.validate_result(result_packet(), SETTLEMENT, record)
        self.assertEqual(
            valid["memory_settlement"]["schema_version"],
            QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA,
        )
        self.assertFalse(valid["memory_settlement"]["agent_runtime_mutation"])
        self.assertFalse(valid["memory_settlement"]["host_side_effect_observed"])

        drift = QUEUE.validate_result(
            result_packet(outcome="MANUAL_CHECK", status="drift"), SETTLEMENT, record,
        )
        self.assertTrue(drift["memory_settlement"]["successor_required"])
        self.assertTrue(drift["memory_settlement"]["host_side_effect_observed"])

        incomplete = QUEUE.validate_result(
            result_packet(outcome="MANUAL_CHECK", status="evidence_incomplete"),
            SETTLEMENT,
            record,
        )
        self.assertTrue(incomplete["memory_settlement"]["successor_required"])

        for field, value in (
            ("agent_runtime_mutation", True),
            ("durable_memory_union_authorized", True),
        ):
            packet = result_packet()
            packet["memory_settlement"][field] = value
            with self.subTest(field=field), self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_result(packet, SETTLEMENT, record)

        forged_stable = result_packet()
        forged_stable["memory_settlement"]["host_side_effect_observed"] = True
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.validate_result(forged_stable, SETTLEMENT, record)

        forged_drift = result_packet(outcome="MANUAL_CHECK", status="drift")
        forged_drift["memory_settlement"]["host_side_effect_observed"] = False
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.validate_result(forged_drift, SETTLEMENT, record)

    def test_latest_v2_result_binds_direct_inventory_evidence(self) -> None:
        with tempfile.TemporaryDirectory(prefix="paishu-fresh-memory-v2-") as name:
            root = Path(name).resolve()
            portable = root / "portable"
            live = root / "live"
            portable.mkdir()
            live.mkdir()
            (portable / "common.md").write_text("same\n", encoding="utf-8")
            (live / "common.md").write_text("same\n", encoding="utf-8")
            current = QUEUE.snapshot_fresh_memory_roots(portable, live)
            packet = result_packet()
            packet["memory_settlement"]["schema_version"] = (
                QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2
            )
            packet["memory_settlement"]["before"] = copy.deepcopy(current)
            packet["memory_settlement"]["after"] = copy.deepcopy(current)
            record = {
                "definition": QUEUE.effective_task(
                    self.tasks[SETTLEMENT], self.catalog["default_task_policy"]
                )
            }
            valid = QUEUE.validate_result(packet, SETTLEMENT, record)
            QUEUE.validate_fresh_memory_settlement(
                valid["memory_settlement"], valid["outcome"]
            )
            self.assertEqual(
                valid["memory_settlement"]["after"]["inventory_evidence"]["source"],
                "direct-root-inventory",
            )

    def test_manual_or_drifted_settlement_blocks_current_and_all_consumers(self) -> None:
        with tempfile.TemporaryDirectory(prefix="paishu-fresh-memory-") as name:
            root = Path(name).resolve()
            project = root / "project"
            project.mkdir()
            queue_path = root / "queue.json"
            queue = QUEUE.init_queue(
                CATALOG,
                project,
                queue_path,
                "run-fresh-memory-block",
                "REMEDIATE",
                root / "PAISHU-Codex-Global-Audit-20260720-230001",
                root / "PAISHU-Codex-Global-Audit-20260720-230002",
            )
            guarded = {DISCOVERY, SETTLEMENT, BUILD, PARITY, RESTORE, FRESHNESS, CHECKSUM, RELEASE, "VERIFY-FINAL-STATUS"}
            for task_id, record in queue["tasks"].items():
                if record["definition"]["stage"] in {"STATUS", "AUDIT", "REMEDIATE"}:
                    record["status"] = "SUCCEEDED"
                elif record["definition"]["stage"] == "VERIFY" and task_id not in guarded:
                    record["status"] = "SUCCEEDED"
                else:
                    record["status"] = "PENDING"
                record["lease"] = None
            QUEUE.refresh(queue)
            self.assertEqual(queue["tasks"][DISCOVERY]["status"], "READY")
            self.assertEqual(queue["tasks"][SETTLEMENT]["status"], "PENDING")
            self.assertEqual(queue["tasks"][BUILD]["status"], "PENDING")

            queue["tasks"][DISCOVERY]["status"] = "SUCCEEDED"
            QUEUE.refresh(queue)
            self.assertEqual(queue["tasks"][SETTLEMENT]["status"], "READY")
            self.assertEqual(queue["tasks"][BUILD]["status"], "PENDING")

            queue["tasks"][SETTLEMENT]["status"] = "MANUAL_CHECK"
            QUEUE.refresh(queue)
            for task_id in (BUILD, PARITY, RESTORE, FRESHNESS, CHECKSUM, RELEASE):
                with self.subTest(task_id=task_id):
                    self.assertEqual(queue["tasks"][task_id]["status"], "BLOCKED")

    def test_only_successful_settlement_unlocks_current_then_all_consumers(self) -> None:
        with tempfile.TemporaryDirectory(prefix="paishu-fresh-memory-") as name:
            root = Path(name).resolve()
            project = root / "project"
            project.mkdir()
            queue = QUEUE.init_queue(
                CATALOG,
                project,
                root / "queue.json",
                "run-fresh-memory-pass",
                "REMEDIATE",
                root / "PAISHU-Codex-Global-Audit-20260720-230003",
                root / "PAISHU-Codex-Global-Audit-20260720-230004",
            )
            guarded = {DISCOVERY, SETTLEMENT, BUILD, PARITY, RESTORE, FRESHNESS, CHECKSUM, RELEASE, "VERIFY-FINAL-STATUS"}
            for task_id, record in queue["tasks"].items():
                if record["definition"]["stage"] in {"STATUS", "AUDIT", "REMEDIATE"}:
                    record["status"] = "SUCCEEDED"
                elif record["definition"]["stage"] == "VERIFY" and task_id not in guarded:
                    record["status"] = "SUCCEEDED"
                else:
                    record["status"] = "PENDING"
                record["lease"] = None
            queue["tasks"][DISCOVERY]["status"] = "SUCCEEDED"
            queue["tasks"][SETTLEMENT]["status"] = "SUCCEEDED"
            QUEUE.refresh(queue)
            self.assertEqual(queue["tasks"][BUILD]["status"], "WAITING_APPROVAL")

            queue["tasks"][BUILD]["status"] = "SUCCEEDED"
            QUEUE.refresh(queue)
            for task_id in (PARITY, RESTORE, FRESHNESS):
                self.assertEqual(queue["tasks"][task_id]["status"], "READY")
                queue["tasks"][task_id]["status"] = "SUCCEEDED"
            QUEUE.refresh(queue)
            self.assertEqual(queue["tasks"][CHECKSUM]["status"], "READY")
            queue["tasks"][CHECKSUM]["status"] = "SUCCEEDED"
            QUEUE.refresh(queue)
            self.assertEqual(queue["tasks"][RELEASE]["status"], "READY")

    def test_sealed_terminal_legacy_catalogs_remain_exactly_reconstructable(self) -> None:
        for digest in (
            QUEUE.PREVIOUS_COMPLETE_CATALOG_SHA256,
            QUEUE.LEGACY_COMPLETE_CATALOG_SHA256,
        ):
            with self.subTest(digest=digest):
                _, reconstructed, summary = QUEUE.load_queue_bound_catalog(
                    self.historical_catalog, digest, allow_complete_legacy=True,
                )
                self.assertEqual(reconstructed, digest)
                self.assertEqual(summary["task_count"], 103)

    def test_current_catalog_rejects_historical_reconstruction(self) -> None:
        self.assertNotEqual(QUEUE.sha256_file(CATALOG), QUEUE.sha256_file(self.historical_catalog))
        with self.assertRaisesRegex(QUEUE.QueueError, "current catalog hash mismatch"):
            QUEUE.load_queue_bound_catalog(CATALOG, QUEUE.PREVIOUS_COMPLETE_CATALOG_SHA256, allow_complete_legacy=True)

    def test_sealed_reconstruction_rejects_unknown_digest(self) -> None:
        with self.assertRaisesRegex(QUEUE.QueueError, "catalog hash drift"):
            QUEUE.load_queue_bound_catalog(
                CATALOG, "0" * 64, allow_complete_legacy=True,
            )

    def test_sealed_reconstruction_rejects_delta_digest_drift(self) -> None:
        digest = QUEUE.PREVIOUS_COMPLETE_CATALOG_SHA256
        original = copy.deepcopy(QUEUE.SEALED_RECONSTRUCTION_PROFILES[digest])
        try:
            QUEUE.SEALED_RECONSTRUCTION_PROFILES[digest]["delta_digest"] = "0" * 64
            with self.assertRaisesRegex(
                QUEUE.QueueError, "field delta digest mismatch",
            ):
                QUEUE.load_queue_bound_catalog(
                    self.historical_catalog, digest, allow_complete_legacy=True,
                )
        finally:
            QUEUE.SEALED_RECONSTRUCTION_PROFILES[digest] = original

    def test_sealed_reconstruction_rejects_current_catalog_byte_drift(self) -> None:
        binding = json.loads(self.historical_catalog.read_text(encoding="utf-8"))["capability_registry"]
        registry = AGENT / binding["path"]
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            candidate_catalog = root / "contracts/executable-task-catalog.json"
            candidate_registry = root / binding["path"]
            candidate_catalog.parent.mkdir(parents=True)
            candidate_registry.parent.mkdir(parents=True, exist_ok=True)
            candidate_catalog.write_bytes(self.historical_catalog.read_bytes() + b"\n")
            candidate_registry.write_bytes(registry.read_bytes())
            with self.assertRaisesRegex(
                QUEUE.QueueError, "current catalog hash mismatch",
            ):
                QUEUE.load_queue_bound_catalog(
                    candidate_catalog,
                    QUEUE.PREVIOUS_COMPLETE_CATALOG_SHA256,
                    allow_complete_legacy=True,
                )


if __name__ == "__main__":
    unittest.main()
