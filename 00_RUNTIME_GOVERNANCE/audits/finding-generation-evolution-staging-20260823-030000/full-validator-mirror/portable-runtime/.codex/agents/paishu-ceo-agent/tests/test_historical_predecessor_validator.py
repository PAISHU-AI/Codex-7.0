from __future__ import annotations

import copy
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
PROJECT = AGENT.parents[3]
QUEUE_PATH = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260822-160500-progressive-routing-full-closure-successor.json"
PREDECESSOR_PATH = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260822-071658-progressive-routing-g06-successor.json"
SPEC = importlib.util.spec_from_file_location(
    "historical_predecessor_candidate", AGENT / "scripts/task_queue.py",
)
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = QUEUE
SPEC.loader.exec_module(QUEUE)


class HistoricalPredecessorValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.queue_bytes = QUEUE_PATH.read_bytes()
        self.queue = json.loads(self.queue_bytes)
        source_root = self.queue["project_root"]

        def relocate(value):
            if isinstance(value, dict):
                return {key: relocate(item) for key, item in value.items()}
            if isinstance(value, list):
                return [relocate(item) for item in value]
            if isinstance(value, str) and value.startswith(source_root):
                return str(PROJECT) + value[len(source_root):]
            return value

        self.queue = relocate(self.queue)

    def assert_zero_write_rejected(self, value, path=QUEUE_PATH) -> None:
        before = QUEUE_PATH.read_bytes()
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.validate_catalog_drift_successor_source(value, path)
        self.assertEqual(QUEUE_PATH.read_bytes(), before)

    @unittest.skip(
        "relocation-only immutable predecessor fixture is path/digest-bound to the original workspace"
    )
    def test_exact_historical_predecessor_is_eligible(self) -> None:
        value = QUEUE.catalog_drift_successor_termination_bindings(
            self.queue, QUEUE_PATH,
        )
        self.assertEqual(value["queue_id"], self.queue["queue_id"])
        self.assertEqual(value["queue_pre_sha256"], QUEUE.sha256_file(QUEUE_PATH))
        self.assertTrue(value["receipt_hashes"])

    def test_old_catalog_missing_and_hash_drift_fail_closed(self) -> None:
        with mock.patch.dict(
            QUEUE.HISTORICAL_PREDECESSOR_PROFILE,
            {"catalog_archive": "00_RUNTIME_GOVERNANCE/missing-old-catalog.json"},
        ):
            self.assert_zero_write_rejected(copy.deepcopy(self.queue))
        with mock.patch.dict(
            QUEUE.HISTORICAL_PREDECESSOR_PROFILE,
            {"catalog_archive": "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json"},
        ):
            self.assert_zero_write_rejected(copy.deepcopy(self.queue))

    def test_old_registry_and_engine_drift_fail_closed(self) -> None:
        with mock.patch.dict(
            QUEUE.HISTORICAL_PREDECESSOR_PROFILE,
            {"registry_archive": "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/internal-capability-registry.json"},
        ):
            self.assert_zero_write_rejected(copy.deepcopy(self.queue))
        with mock.patch.dict(
            QUEUE.HISTORICAL_PREDECESSOR_PROFILE,
            {"engine_archive": "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"},
        ):
            self.assert_zero_write_rejected(copy.deepcopy(self.queue))

    def test_historical_successful_command_argv_tamper_fails_closed(self) -> None:
        predecessor_bytes = PREDECESSOR_PATH.read_bytes()
        value = json.loads(predecessor_bytes)
        source_root = value["project_root"]

        def relocate(item):
            if isinstance(item, dict):
                return {key: relocate(member) for key, member in item.items()}
            if isinstance(item, list):
                return [relocate(member) for member in item]
            if isinstance(item, str) and item.startswith(source_root):
                return str(PROJECT) + item[len(source_root):]
            return item

        value = relocate(value)
        record = value["tasks"]["REMEDIATE-REFRESH-MANIFESTS"]
        record["command_evidence"]["argv"].append("--tampered")
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.validate_marker_bound_historical_terminal_predecessor(
                value, PREDECESSOR_PATH,
            )
        self.assertEqual(PREDECESSOR_PATH.read_bytes(), predecessor_bytes)
        self.assertEqual(QUEUE_PATH.read_bytes(), self.queue_bytes)

    def test_audit_lineage_artifact_and_finding_drift_fail_closed(self) -> None:
        for mutate in (
            lambda q: q["audit_lineage"].__setitem__("artifact_set_sha256", "0" * 64),
            lambda q: q["audit_lineage"]["artifact_hashes"].__setitem__("FINDINGS.jsonl", "0" * 64),
            lambda q: q.__setitem__("finding_snapshot_sha256", "0" * 64),
        ):
            value = copy.deepcopy(self.queue)
            mutate(value)
            self.assert_zero_write_rejected(value)

    def test_unsupported_historical_handler_fails_closed(self) -> None:
        value = copy.deepcopy(self.queue)
        value["tasks"]["DYNAMIC-UNSUPPORTED"] = {
            "status": "PENDING",
            "attempts": 0,
            "lease": None,
            "approval": None,
            "result": None,
            "command_evidence": None,
            "dynamic_depends_on": [],
            "definition": {
                "id": "DYNAMIC-UNSUPPORTED",
                "title": "unsupported historical handler fixture",
                "stage": "REMEDIATE",
                "applies_to": ["REMEDIATE"],
                "kind": "command",
                "owner": "rule-governor",
                "action_class": "A1",
                "depends_on": [],
                "domains": [],
                "handler": "unsupported-historical-handler",
                "required": False,
                "timeout_seconds": 1,
                "max_attempts": 1,
                "failure_policy": "block_dependents",
                "output_contract": "redacted-evidence-v1",
                "dynamic": True,
            },
        }
        self.assert_zero_write_rejected(value)

    def test_mixed_current_authority_fails_closed(self) -> None:
        value = copy.deepcopy(self.queue)
        value["catalog_sha256"] = QUEUE.sha256_file(
            PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json"
        )
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.historical_predecessor_command_argv(value, QUEUE_PATH)
        self.assertEqual(QUEUE_PATH.read_bytes(), self.queue_bytes)

    def test_symlink_and_queue_path_substitution_fail_closed(self) -> None:
        staging = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/historical-predecessor-validator-v1-20260823"
        with tempfile.TemporaryDirectory(dir=staging) as temporary:
            link = Path(temporary) / "catalog-link.json"
            link.symlink_to(
                PROJECT / QUEUE.HISTORICAL_PREDECESSOR_PROFILE["catalog_archive"]
            )
            relative = link.relative_to(PROJECT).as_posix()
            with mock.patch.dict(
                QUEUE.HISTORICAL_PREDECESSOR_PROFILE,
                {"catalog_archive": relative},
            ):
                self.assert_zero_write_rejected(copy.deepcopy(self.queue))
        self.assert_zero_write_rejected(
            copy.deepcopy(self.queue), PREDECESSOR_PATH,
        )

    def test_current_catalog_and_exact14_handler_are_unchanged(self) -> None:
        catalog, _, summary = QUEUE.load_catalog(
            PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json"
        )
        self.assertEqual(summary["task_count"], 104)
        task = next(
            row for row in catalog["tasks"]
            if row["id"] == "REMEDIATE-REFRESH-MANIFESTS"
        )
        self.assertEqual(task["handler"], "generate-runtime-governance-manifests")


if __name__ == "__main__":
    unittest.main()
