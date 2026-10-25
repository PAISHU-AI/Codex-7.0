#!/usr/bin/env python3
"""Frozen regressions for VERIFY-RESTORE retry recovery."""

from __future__ import annotations

import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/task_queue.py"
SPEC = importlib.util.spec_from_file_location("restore_retry_queue", SCRIPT)
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)


class RestoreRetryPreflightFrozenTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="paishu-restore-retry-")
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        (self.project / "scripts").mkdir(parents=True)
        (self.project / "scripts/restore_on_new_mac.sh").write_text(
            "#!/usr/bin/env bash\nexit 0\n", encoding="utf-8",
        )
        self.queue_path = self.root / "queue.json"
        self.queue_path.write_bytes(b"immutable-queue-fixture\n")
        self.queue = {
            "revision": 7,
            "project_root": str(self.project),
            "tasks": {
                "VERIFY-RESTORE": {
                    "status": "FAILED",
                    "attempts": 1,
                    "lease": None,
                    "result": {"outcome": "FAILED"},
                    "command_evidence": {"error_code": "RESTORE_EXIT_1"},
                    "approval": None,
                    "dynamic_depends_on": [],
                    "definition": {
                        "id": "VERIFY-RESTORE",
                        "kind": "command",
                        "handler": "verify-restored-runtime",
                        "action_class": "A1",
                        "depends_on": ["VERIFY-BUILD-CURRENT-PACKAGE"],
                        "max_attempts": 2,
                        "timeout_seconds": 30,
                    },
                }
            },
        }
        self.runtime_hashes = {"portable_memories": "a" * 64, "live_memories": "a" * 64}

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_generic_retry_refuses_restore_without_consuming_attempt(self) -> None:
        before = self.queue_path.read_bytes()
        with self.assertRaises(QUEUE.QueueError) as caught:
            QUEUE.retry_task(self.queue_path, "VERIFY-RESTORE", 7)
        self.assertEqual(caught.exception.error_code, "RESTORE_RETRY_PREFLIGHT_REQUIRED")
        self.assertEqual(self.queue_path.read_bytes(), before)
        self.assertEqual(self.queue["tasks"]["VERIFY-RESTORE"]["attempts"], 1)

    def test_not_ready_preflight_preserves_queue_attempt_and_failure_evidence(self) -> None:
        before = self.queue_path.read_bytes()
        record_before = dict(self.queue["tasks"]["VERIFY-RESTORE"])
        completed = subprocess.CompletedProcess(
            args=["bash"],
            returncode=1,
            stdout=b"restore_union_review_required=1\nrestore_dry_run_ready=0\n",
            stderr=b"",
        )
        with (
            mock.patch.object(QUEUE, "load_queue", return_value=self.queue),
            mock.patch.object(QUEUE, "preflight_handler_argv"),
            mock.patch.object(
                QUEUE, "restore_retry_runtime_hashes",
                side_effect=[self.runtime_hashes, self.runtime_hashes],
            ),
            mock.patch.object(QUEUE.subprocess, "run", return_value=completed),
            mock.patch.object(QUEUE, "_retry_task_after_preflight") as retry,
        ):
            with self.assertRaises(QUEUE.QueueError) as caught:
                QUEUE.retry_restore_task(self.queue_path, 7)
        self.assertEqual(caught.exception.error_code, "RESTORE_RETRY_PREFLIGHT_NOT_READY")
        retry.assert_not_called()
        self.assertEqual(self.queue_path.read_bytes(), before)
        self.assertEqual(self.queue["revision"], 7)
        self.assertEqual(self.queue["tasks"]["VERIFY-RESTORE"], record_before)

    def test_preflight_detects_any_runtime_write_before_retry(self) -> None:
        changed = dict(self.runtime_hashes)
        changed["live_memories"] = "b" * 64
        completed = subprocess.CompletedProcess(
            args=["bash"], returncode=0,
            stdout=b"restore_dry_run_ready=1\n", stderr=b"",
        )
        with (
            mock.patch.object(QUEUE, "load_queue", return_value=self.queue),
            mock.patch.object(QUEUE, "preflight_handler_argv"),
            mock.patch.object(
                QUEUE, "restore_retry_runtime_hashes",
                side_effect=[self.runtime_hashes, changed],
            ),
            mock.patch.object(QUEUE.subprocess, "run", return_value=completed),
            mock.patch.object(QUEUE, "_retry_task_after_preflight") as retry,
        ):
            with self.assertRaises(QUEUE.QueueError) as caught:
                QUEUE.retry_restore_task(self.queue_path, 7)
        self.assertEqual(caught.exception.error_code, "RESTORE_RETRY_PREFLIGHT_MUTATED_STATE")
        retry.assert_not_called()
        self.assertEqual(self.queue["tasks"]["VERIFY-RESTORE"]["attempts"], 1)

    def test_ready_preflight_enters_dedicated_retry_gate(self) -> None:
        completed = subprocess.CompletedProcess(
            args=["bash"], returncode=0,
            stdout=b"restore_dry_run_ready=1\nrestore_dry_run_complete=1\n",
            stderr=b"",
        )
        expected = {"state": "RUNNING"}
        with (
            mock.patch.object(QUEUE, "load_queue", return_value=self.queue),
            mock.patch.object(QUEUE, "preflight_handler_argv"),
            mock.patch.object(
                QUEUE, "restore_retry_runtime_hashes",
                side_effect=[self.runtime_hashes, self.runtime_hashes],
            ),
            mock.patch.object(QUEUE.subprocess, "run", return_value=completed),
            mock.patch.object(
                QUEUE, "_retry_task_after_preflight", return_value=expected,
            ) as retry,
        ):
            self.assertIs(QUEUE.retry_restore_task(self.queue_path, 7), expected)
        retry.assert_called_once_with(
            self.queue_path,
            "VERIFY-RESTORE",
            7,
            restore_runtime_snapshot=self.runtime_hashes,
        )

    def test_successful_gate_preserves_attempt_counter_until_execute_claim(self) -> None:
        def fake_mutate(path: Path, revision: int, operation):
            self.assertEqual(path, self.queue_path)
            self.assertEqual(revision, 7)
            operation(self.queue)
            return self.queue, None

        with (
            mock.patch.object(QUEUE, "mutate", side_effect=fake_mutate),
            mock.patch.object(
                QUEUE, "restore_retry_runtime_hashes", return_value=self.runtime_hashes,
            ),
        ):
            QUEUE._retry_task_after_preflight(
                self.queue_path,
                "VERIFY-RESTORE",
                7,
                restore_runtime_snapshot=self.runtime_hashes,
            )
        record = self.queue["tasks"]["VERIFY-RESTORE"]
        self.assertEqual(record["attempts"], 1)
        self.assertEqual(record["status"], "PENDING")
        self.assertIsNone(record["result"])
        self.assertIsNone(record["command_evidence"])


if __name__ == "__main__":
    unittest.main()
