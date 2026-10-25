from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/task_queue.py"
CATALOG = AGENT / "contracts/executable-task-catalog.json"
SPEC = importlib.util.spec_from_file_location("task_queue_persistence", SCRIPT)
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)


class QueuePersistenceSafetyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.queue_path = self.root / "queue.json"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def init(self) -> dict:
        return QUEUE.init_queue(
            CATALOG,
            self.project,
            self.queue_path,
            "run-persistence-safety",
            "STATUS",
            None,
            None,
        )

    @staticmethod
    def invalidate(value: dict, field: str) -> None:
        value[field] = {
            "schema_version": "BOGUS",
            "project_root": "relative",
            "catalog_sha256": "bad",
        }[field]

    def test_mutate_validates_before_atomic_write(self) -> None:
        for field in ("schema_version", "project_root", "catalog_sha256"):
            with self.subTest(field=field):
                if self.queue_path.exists():
                    self.queue_path.unlink()
                state = self.init()
                before = self.queue_path.read_bytes()
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.mutate(
                        self.queue_path,
                        state["revision"],
                        lambda value, selected=field: self.invalidate(
                            value, selected
                        ),
                    )
                self.assertEqual(self.queue_path.read_bytes(), before)
                QUEUE.load_queue(self.queue_path)

    def test_owned_lease_mutation_validates_before_atomic_write(self) -> None:
        state = self.init()
        task_id = "STATUS-AGENT-INTEGRITY"
        claimed = QUEUE.claim_task(
            self.queue_path,
            task_id,
            "persistence-test",
            60,
            state["revision"],
        )
        token = claimed["tasks"][task_id]["lease"]["token"]
        before = self.queue_path.read_bytes()
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.mutate_owned_lease(
                self.queue_path,
                task_id,
                token,
                lambda value: self.invalidate(value, "schema_version"),
            )
        self.assertEqual(self.queue_path.read_bytes(), before)
        QUEUE.load_queue(self.queue_path)

    def test_init_validates_before_first_publish(self) -> None:
        with mock.patch.object(
            QUEUE,
            "validate_queue_data",
            side_effect=QUEUE.QueueError("synthetic validation failure"),
        ):
            with self.assertRaises(QUEUE.QueueError):
                self.init()
        self.assertFalse(self.queue_path.exists())

    def test_partial_closeout_successor_fails_before_publish_on_reused_run_id(self) -> None:
        relative = Path(
            "00_RUNTIME_GOVERNANCE/queues/"
            "queue-20260823-finding-generator-fresh-audit-successor.json"
        )
        predecessor = None
        project_root = None
        for root in (AGENT, *AGENT.parents):
            candidate = root / relative
            if candidate.is_file():
                predecessor = candidate.resolve()
                project_root = root.resolve()
                break
        if predecessor is None or project_root is None:
            self.skipTest("bound partial-closeout predecessor fixture is unavailable")
        source_before = predecessor.read_bytes()
        source = QUEUE.read_private_json_with_sha(predecessor)[0]
        output = self.root / "should-not-exist.json"
        post_audit = self.root / "PAISHU-Codex-Global-Audit-20260823-190001"
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.create_remediation_successor_from_partial_closeout(
                predecessor,
                CATALOG,
                project_root,
                output,
                source["run_id"],
                post_audit,
            )
        self.assertFalse(output.exists())
        self.assertEqual(predecessor.read_bytes(), source_before)

    def test_post_exact14_recovery_drift_is_zero_queue_write(self) -> None:
        source = None
        relative = Path(
            "00_RUNTIME_GOVERNANCE/queues/"
            "queue-20260823-partial-closeout-remediation-successor.json"
        )
        for root in (AGENT, *AGENT.parents):
            candidate = root / relative
            if candidate.is_file():
                source = candidate.resolve()
                break
        if source is None:
            self.skipTest("post-exact14 recovery fixture is unavailable")
        queue_path = self.root / "post-exact14-drift.json"
        queue_path.write_bytes(source.read_bytes())
        queue_path.chmod(0o600)
        before = queue_path.read_bytes()
        authorization = self.root / "post-exact14-bogus-auth.json"
        authorization.write_text(
            '{"schema_version":"bogus","decision":"approved"}',
            encoding="utf-8",
        )
        authorization.chmod(0o600)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.recover_post_exact14_finalization(
                queue_path,
                authorization,
                17,
                QUEUE.sha256_file(queue_path),
            )
        self.assertEqual(queue_path.read_bytes(), before)

    def test_partial_successor_fake_predecessor_blocks_cleanup_completion_zero_write(self) -> None:
        relative = Path(
            "00_RUNTIME_GOVERNANCE/queues/"
            "queue-20260823-partial-closeout-remediation-successor.json"
        )
        source = next(
            (
                (root / relative).resolve()
                for root in (AGENT, *AGENT.parents)
                if (root / relative).is_file()
            ),
            None,
        )
        if source is None:
            self.skipTest("claimed cleanup fixture is unavailable")
        value = QUEUE.read_private_json_with_sha(source)[0]
        if value.get("revision") != 20:
            self.skipTest("claimed cleanup fixture is not revision 20")
        value["predecessor"]["predecessor_queue_id"] = "queue-cross-run-forgery"
        queue_path = self.root / "fake-predecessor-cleanup.json"
        QUEUE.atomic_write(queue_path, value, create=True)
        result = self.root / "cleanup-result.json"
        result.write_text(
            '{"schema_version":"paishu-ceo-agent/task-result-v1",'
            '"task_id":"REMEDIATE-SAFE-CLEANUP","outcome":"SUCCEEDED",'
            '"redacted_summary":"no-op","evidence_refs":["no-op"],'
            '"sensitive_data_included":false,"raw_session_content_included":false,'
            '"runtime_mutation":false}',
            encoding="utf-8",
        )
        before = queue_path.read_bytes()
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.complete_task(
                queue_path, "REMEDIATE-SAFE-CLEANUP", result, 20,
            )
        self.assertEqual(queue_path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
