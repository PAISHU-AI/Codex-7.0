from __future__ import annotations

import copy
import importlib.util
import json
import sys
import unittest
from unittest import mock
from pathlib import Path


HERE = Path(__file__).resolve()
TX = HERE.parents[2]
PROJECT = TX.parents[3]
QUEUE_PATH = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260821-235221-current-g15-successor.json"
ENGINE_PATH = TX / "postimages/scripts/task_queue.py"
BASELINE_ENGINE_PATH = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
sys.path.insert(0, str(BASELINE_ENGINE_PATH.parent))
SPEC = importlib.util.spec_from_file_location("settled_mutation_recovery", ENGINE_PATH)
ENGINE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = ENGINE
SPEC.loader.exec_module(ENGINE)


def source_queue():
    return json.loads(QUEUE_PATH.read_text(encoding="utf-8"))


def mutating_ids(queue):
    return [
        task_id for task_id, record in queue["tasks"].items()
        if isinstance(record.get("result"), dict)
        and record["result"].get("runtime_mutation") is True
    ]


class SettledMutationRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.queue = source_queue()
        self.manifest = "REMEDIATE-REFRESH-MANIFESTS"
        self.slice = next(task for task in mutating_ids(self.queue) if task.startswith("REMEDIATE-SLICE-"))

    def assert_rejected(self, queue):
        with self.assertRaises(ENGINE.QueueError):
            ENGINE.catalog_drift_receipt_hashes(queue)

    def only_mutation(self, task_id):
        queue = copy.deepcopy(self.queue)
        for current in mutating_ids(queue):
            if current != task_id:
                queue["tasks"][current]["result"]["runtime_mutation"] = False
        return queue

    def test_positive_settled_manifest_refresh(self):
        rows = ENGINE.catalog_drift_receipt_hashes(self.only_mutation(self.manifest))
        self.assertIn(self.manifest, {row["task_id"] for row in rows})

    def test_positive_settled_g15_current_slice(self):
        rows = ENGINE.catalog_drift_receipt_hashes(self.only_mutation(self.slice))
        self.assertIn(self.slice, {row["task_id"] for row in rows})

    def test_source_queue_accepts_exact_two_settled_mutations(self):
        self.assertEqual(set(mutating_ids(self.queue)), {self.manifest, self.slice})
        ENGINE.catalog_drift_receipt_hashes(self.queue)

    def test_source_queue_produces_catalog_drift_termination_bindings(self):
        bindings = ENGINE.catalog_drift_successor_termination_bindings(
            self.queue, QUEUE_PATH.resolve(),
        )
        self.assertEqual(bindings["binding_revision"], 177)
        self.assertEqual(bindings["queue_id"], self.queue["queue_id"])

    def test_shadow_historical_engine_validation_and_receipt_binding(self):
        baseline_spec = importlib.util.spec_from_file_location("shadow_task_queue", BASELINE_ENGINE_PATH)
        baseline = importlib.util.module_from_spec(baseline_spec)
        assert baseline_spec and baseline_spec.loader
        sys.path.insert(0, str(BASELINE_ENGINE_PATH.parent))
        baseline_spec.loader.exec_module(baseline)
        historical = ENGINE.settled_catalog_drift_historical_engine_sha256(self.queue)
        with mock.patch.object(baseline, "engine_sha256", return_value=historical):
            baseline.validate_queue_data(
                self.queue,
                path=QUEUE_PATH.resolve(),
                verify_catalog=False,
                _approval_engine_sha256=historical,
                _allow_historical_approval_targets=True,
            )
        rows = ENGINE.catalog_drift_receipt_hashes(self.queue)
        self.assertEqual(len([row for row in rows if row["task_id"] in {self.manifest, self.slice}]), 2)

    def test_wrong_target(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.slice]["definition"]["phase_slice_binding"]["target_realpaths"][0] += ".wrong"
        self.assert_rejected(queue)

    def test_extra_target(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.slice]["definition"]["phase_slice_binding"]["target_realpaths"].append("/tmp/extra")
        self.assert_rejected(queue)

    def test_other_finding(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.slice]["definition"]["phase_slice_binding"]["parent_finding_id"] = "G14-OTHER"
        self.assert_rejected(queue)

    def test_other_phase(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.slice]["definition"]["phase_slice_binding"]["phase"] = "A3"
        self.assert_rejected(queue)

    def test_failed_outcome(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.slice]["result"]["outcome"] = "FAILED"
        self.assert_rejected(queue)

    def test_manual_outcome(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.slice]["result"]["outcome"] = "MANUAL_CHECK"
        self.assert_rejected(queue)

    def test_running_status(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.slice]["status"] = "RUNNING"
        self.assert_rejected(queue)

    def test_active_lease(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.slice]["lease"] = {"token": "held-out"}
        self.assert_rejected(queue)

    def test_missing_verification(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.slice]["result"].pop("verification_evidence")
        self.assert_rejected(queue)

    def test_unknown_mutation_task(self):
        queue = copy.deepcopy(self.queue)
        task_id = next(task for task in queue["tasks"] if queue["tasks"][task].get("result") and task not in {self.manifest, self.slice})
        queue["tasks"][task_id]["result"]["runtime_mutation"] = True
        self.assert_rejected(queue)

    def test_held_out_target_drift_after_freeze(self):
        queue = copy.deepcopy(self.queue)
        queue["project_root"] = str(PROJECT / "drifted-root")
        self.assert_rejected(queue)

    def test_held_out_duplicate_target(self):
        queue = copy.deepcopy(self.queue)
        targets = queue["tasks"][self.slice]["definition"]["phase_slice_binding"]["target_realpaths"]
        targets[-1] = targets[0]
        self.assert_rejected(queue)

    def test_held_out_manifest_wrong_handler(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.manifest]["definition"]["handler"] = "unknown-handler"
        self.assert_rejected(queue)

    def test_held_out_slice_non_a4_definition(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.slice]["definition"]["action_class"] = "A3"
        self.assert_rejected(queue)

    def test_held_out_verification_wrong_digest_shape(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"][self.slice]["result"]["verification_evidence"][0] = "zip-sha256:not-a-digest"
        self.assert_rejected(queue)

    def test_non_mutating_receipts_remain_accepted(self):
        queue = copy.deepcopy(self.queue)
        for task_id in mutating_ids(queue):
            queue["tasks"][task_id]["result"]["runtime_mutation"] = False
        ENGINE.catalog_drift_receipt_hashes(queue)


if __name__ == "__main__":
    unittest.main()
