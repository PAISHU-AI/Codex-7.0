#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
EXECUTOR_PATH = HERE / "verifier_contract_current_exact6_executor.py"


def load_executor():
    spec = importlib.util.spec_from_file_location("verifier_contract_current_exact6_executor_tested", EXECUTOR_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("executor import failed")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class FakeEngine:
    def __init__(self, real, *, complete_failure: bool = False):
        self.real = real
        self.complete_failure = complete_failure
        self.RESULT_SCHEMA = real.RESULT_SCHEMA
        self.CURRENT_BUILD_SETTLEMENT_RECEIPT_SCHEMA = real.CURRENT_BUILD_SETTLEMENT_RECEIPT_SCHEMA

    def validate_result(self, *args, **kwargs):
        return self.real.validate_result(*args, **kwargs)

    def append_event(self, *args, **kwargs):
        return self.real.append_event(*args, **kwargs)

    def complete_task(self, queue_path, task_id, result_path, revision):
        if self.complete_failure:
            raise RuntimeError("forced canonical complete_task failure")
        queue = json.loads(Path(queue_path).read_text(encoding="utf-8"))
        result = json.loads(Path(result_path).read_text(encoding="utf-8"))
        record = queue["tasks"][task_id]
        self.real.validate_result(result, task_id, record, queue)
        record["status"] = result["outcome"]
        record["result"] = result
        record["lease"] = None
        self.real.settle_delegated_current_build_prerequisites(queue)
        queue["revision"] = revision + 1
        Path(queue_path).write_text(json.dumps(queue, ensure_ascii=False) + "\n", encoding="utf-8")
        return queue

    def mutate_owned_lease(self, queue_path, task_id, lease_token, operation):
        queue = json.loads(Path(queue_path).read_text(encoding="utf-8"))
        record = queue["tasks"][task_id]
        if record["status"] != "RUNNING" or record["lease"]["token"] != lease_token:
            raise RuntimeError("lease drift")
        operation(queue)
        queue["revision"] += 1
        Path(queue_path).write_text(json.dumps(queue, ensure_ascii=False) + "\n", encoding="utf-8")
        return queue, None


class CurrentExact6ExecutorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.executor = load_executor()
        cls.real_engine = cls.executor.load_engine()

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="current-exact6-executor-test-")
        self.root = Path(self.temporary.name).resolve()
        self.result_directory = self.root / "results"
        self.result_directory.mkdir()
        self.rows = []
        prehashes = {}
        targets = []
        for index, relative in enumerate(self.real_engine.CURRENT_PACKAGE_TARGETS, 1):
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            old = f"old-{index}".encode("utf-8")
            new = f"new-{index}".encode("utf-8")
            target.write_bytes(old)
            target.chmod(0o644)
            candidate = self.root / "candidates" / Path(relative).name
            candidate.parent.mkdir(parents=True, exist_ok=True)
            candidate.write_bytes(new)
            candidate.chmod(0o644)
            row = {
                "name": Path(relative).name,
                "target": str(target),
                "pre_sha256": self.executor.sha_bytes(old),
                "pre_mode": 0o644,
                "candidate_path": str(candidate),
                "candidate_post_sha256": self.executor.sha_bytes(new),
                "candidate_mode": 0o644,
                "candidate_bytes": len(new),
            }
            self.rows.append(row)
            targets.append(str(target))
            prehashes[str(target)] = row["pre_sha256"]
        self.queue_path = self.root / "queue.json"
        self.queue = {
            "project_root": str(self.root),
            "revision": 172,
            "events": [],
            "tasks": {
                self.executor.TASK_ID: {
                    "status": "RUNNING",
                    "definition": {
                        "id": self.executor.TASK_ID,
                        "kind": "queue-operation",
                        "action_class": "A4",
                        "handler": None,
                        "required": True,
                        "exact_project_targets": self.real_engine.CURRENT_PACKAGE_TARGETS,
                    },
                    "approval": {
                        "target_realpaths": targets,
                        "current_pre_hashes": prehashes,
                    },
                    "lease": {"token": "test-lease"},
                    "result": None,
                    "command_evidence": None,
                },
                self.executor.DELEGATED_TASK_ID: {
                    "status": "SUCCEEDED",
                    "definition": {"id": self.executor.DELEGATED_TASK_ID},
                    "approval": None,
                    "lease": None,
                    "result": {
                        "delegated_current_build_prerequisite": {
                            "finding_closed": False,
                            "settlement_state": "deferred",
                        }
                    },
                },
            },
        }
        self.queue_path.write_text(json.dumps(self.queue, ensure_ascii=False) + "\n", encoding="utf-8")
        self.queue_path.chmod(0o600)

    def tearDown(self):
        self.temporary.cleanup()

    def assert_preimages(self):
        for index, row in enumerate(self.rows, 1):
            self.assertEqual(Path(row["target"]).read_bytes(), f"old-{index}".encode("utf-8"))
            self.assertEqual(os.stat(row["target"]).st_mode & 0o777, 0o644)

    def assert_failed_and_clear(self):
        queue = json.loads(self.queue_path.read_text(encoding="utf-8"))
        record = queue["tasks"][self.executor.TASK_ID]
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["result"]["outcome"], "FAILED")
        self.assertNotIn("current_build_settlement_receipt", record["result"])

    def test_validate_only_production_bindings(self):
        context = self.executor.validate_only()
        self.assertEqual(context["queue"]["revision"], 173)
        self.assertEqual(len(context["rows"]), 6)
        self.assertEqual(context["delegated_task_id"], self.executor.DELEGATED_TASK_ID)

    def test_success_temp_queue_and_current_uses_current_result_validator(self):
        engine = FakeEngine(self.real_engine)
        queue = self.executor.execute_after_claim(
            engine=engine,
            queue_path=self.queue_path,
            result_directory=self.result_directory,
            rows=self.rows,
            lease_token="test-lease",
            claimed_revision=172,
        )
        record = queue["tasks"][self.executor.TASK_ID]
        self.assertEqual(record["status"], "SUCCEEDED")
        self.assertIsNone(record["lease"])
        self.assertIn("current_build_settlement_receipt", record["result"])
        delegated = queue["tasks"][self.executor.DELEGATED_TASK_ID]["result"]["delegated_current_build_prerequisite"]
        self.assertTrue(delegated["finding_closed"])
        self.assertEqual(delegated["settlement_state"], "settled")
        for index, row in enumerate(self.rows, 1):
            self.assertEqual(Path(row["target"]).read_bytes(), f"new-{index}".encode("utf-8"))

    def test_mid_publish_failure_rolls_back_and_clears_lease(self):
        with self.assertRaisesRegex(self.executor.CurrentExecutionError, "mid-publish"):
            self.executor.execute_after_claim(
                engine=FakeEngine(self.real_engine),
                queue_path=self.queue_path,
                result_directory=self.result_directory,
                rows=self.rows,
                lease_token="test-lease",
                claimed_revision=172,
                fail_after_publish=3,
            )
        self.assert_preimages()
        self.assert_failed_and_clear()

    def test_complete_task_failure_rolls_back_and_clears_lease(self):
        with self.assertRaisesRegex(RuntimeError, "complete_task"):
            self.executor.execute_after_claim(
                engine=FakeEngine(self.real_engine, complete_failure=True),
                queue_path=self.queue_path,
                result_directory=self.result_directory,
                rows=self.rows,
                lease_token="test-lease",
                claimed_revision=172,
            )
        self.assert_preimages()
        self.assert_failed_and_clear()

    def test_result_write_failure_rolls_back_and_clears_lease(self):
        with self.assertRaisesRegex(self.executor.CurrentExecutionError, "result-write"):
            self.executor.execute_after_claim(
                engine=FakeEngine(self.real_engine),
                queue_path=self.queue_path,
                result_directory=self.result_directory,
                rows=self.rows,
                lease_token="test-lease",
                claimed_revision=172,
                fail_result_write=True,
            )
        self.assert_preimages()
        self.assert_failed_and_clear()

    def test_candidate_drift_fails_and_clears_lease_without_write(self):
        Path(self.rows[0]["candidate_path"]).write_bytes(b"drift")
        with self.assertRaisesRegex(self.executor.CurrentExecutionError, "candidate drift"):
            self.executor.execute_after_claim(
                engine=FakeEngine(self.real_engine),
                queue_path=self.queue_path,
                result_directory=self.result_directory,
                rows=self.rows,
                lease_token="test-lease",
                claimed_revision=172,
            )
        self.assert_preimages()
        self.assert_failed_and_clear()


if __name__ == "__main__":
    unittest.main()
