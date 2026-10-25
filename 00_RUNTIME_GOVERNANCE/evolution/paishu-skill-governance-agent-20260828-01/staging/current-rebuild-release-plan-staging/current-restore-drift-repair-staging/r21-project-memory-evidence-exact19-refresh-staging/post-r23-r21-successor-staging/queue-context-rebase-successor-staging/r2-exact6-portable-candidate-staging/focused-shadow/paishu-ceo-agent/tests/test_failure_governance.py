#!/usr/bin/env python3
"""Permanent regressions for Queue termination and redacted failure governance."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock


AGENT_ROOT = Path(
    os.environ.get("PAISHU_AGENT_ROOT", str(Path(__file__).resolve().parents[1]))
).resolve()
QUEUE_SCRIPT = AGENT_ROOT / "scripts/task_queue.py"
CATALOG = AGENT_ROOT / "contracts/executable-task-catalog.json"


def load_queue():
    spec = importlib.util.spec_from_file_location("failure_governance_queue", QUEUE_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load Queue engine")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


QUEUE = load_queue()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, sort_keys=True) + "\n", encoding="utf-8")
    path.chmod(0o600)


class FailureGovernanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_owner = tempfile.TemporaryDirectory(prefix="paishu-failure-governance-")
        self.root = Path(self.temp_owner.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()

    def tearDown(self) -> None:
        self.temp_owner.cleanup()

    def init(self, name: str, target: str = "STATUS") -> tuple[Path, dict]:
        path = self.root / f"{name}.json"
        audit = (
            self.root / f"PAISHU-Codex-Global-Audit-20260720-{len(list(self.root.glob('*.json'))) + 100001:06d}"
            if target != "STATUS" else None
        )
        post = (
            self.root / f"PAISHU-Codex-Global-Audit-20260720-{len(list(self.root.glob('*.json'))) + 200001:06d}"
            if target == "REMEDIATE" else None
        )
        return path, QUEUE.init_queue(
            CATALOG, self.project, path, f"run-{name}", target, audit, post,
        )

    def supersede_authorization(self, path: Path, state: dict) -> Path:
        bindings = QUEUE.supersede_authorization_bindings(state, path)
        summary = "Synthetic permanent supersede regression approval."
        value = {
            "schema_version": QUEUE.SUPERSEDE_AUTH_SCHEMA,
            "operation": QUEUE.SUPERSEDE_OPERATION,
            "decision": "approved",
            "approver": "rule-governor-test",
            "rationale": "Hash-bound synthetic regression only.",
            **bindings,
            "approval_evidence_summary": summary,
            "approval_evidence_sha256": hashlib.sha256(summary.encode()).hexdigest(),
            "issued_at": QUEUE.now(),
            "expires_on_drift": True,
            "external_side_effect": False,
            "data_leaves_device": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        approval = self.root / "supersede-authorization.json"
        write_json(approval, value)
        return approval

    def test_cancel_supersede_termination_regression(self) -> None:
        cancel_path, cancel_state = self.init("cancel", "REMEDIATE")
        cancelled = QUEUE.cancel(cancel_path, cancel_state["revision"])
        self.assertEqual(cancelled["state"], "CANCELLED")
        self.assertEqual(cancelled["termination"]["disposition"], "cancelled")
        self.assertFalse(cancelled["termination"]["verification_completed"])
        QUEUE.load_queue(cancel_path)

        supersede_path, supersede_state = self.init("supersede", "REMEDIATE")
        approval = self.supersede_authorization(supersede_path, supersede_state)
        before = sha256_file(supersede_path)
        superseded = QUEUE.supersede(
            supersede_path, approval, supersede_state["revision"], before,
        )
        self.assertEqual(superseded["state"], "CANCELLED")
        self.assertEqual(superseded["termination"]["disposition"], "superseded")
        self.assertEqual(superseded["events"][-1]["event"], "QUEUE_SUPERSEDED")
        QUEUE.load_queue(supersede_path)

    def test_supersede_wrong_hash_is_zero_write(self) -> None:
        path, state = self.init("wrong-hash", "REMEDIATE")
        approval = self.supersede_authorization(path, state)
        before = path.read_bytes()
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.supersede(path, approval, state["revision"], "0" * 64)
        self.assertEqual(path.read_bytes(), before)

    def test_failed_command_is_redacted_and_collector_one_is_manual_check(self) -> None:
        path, state = self.init("redacted")
        task_id = "STATUS-RUNTIME-VERSION"
        sentinel = "RAW-SECRET-MUST-NOT-PERSIST"
        builder = lambda p, q: [
            sys.executable, "-c",
            f"import sys;print('{sentinel}');print('{sentinel}',file=sys.stderr);sys.exit(7)",
        ]
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS, {"audit-runtime-version": builder}):
            state = QUEUE.execute_task(path, task_id, state["revision"])
        self.assertNotIn(sentinel, path.read_text(encoding="utf-8"))
        evidence = state["tasks"][task_id]["command_evidence"]
        self.assertEqual(evidence["error_class"], "validator")
        self.assertEqual(evidence["error_code"], "VALIDATOR_EXIT_7")
        self.assertNotIn("argv", evidence)

        signal_path, signal_state = self.init("collector-signal")
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {"audit-runtime-version": lambda p, q: [sys.executable, "-c", "raise SystemExit(1)"]},
        ):
            signal_state = QUEUE.execute_task(
                signal_path, task_id, signal_state["revision"],
            )
        signal = signal_state["tasks"][task_id]["command_evidence"]
        self.assertEqual(signal_state["tasks"][task_id]["status"], "MANUAL_CHECK")
        self.assertTrue(signal["finding_signal"])

    def test_preflight_zero_write_and_postclaim_exception_clears_lease(self) -> None:
        path, state = self.init("preflight")
        task_id = "STATUS-RUNTIME-VERSION"
        before = path.read_bytes()
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {"audit-runtime-version": lambda p, q: [str(self.root / "missing")]},
        ):
            with self.assertRaises(QUEUE.QueueError) as caught:
                QUEUE.execute_task(path, task_id, state["revision"])
        self.assertEqual(caught.exception.error_class, "dependency")
        self.assertEqual(caught.exception.error_code, "EXECUTABLE_NOT_FOUND")
        self.assertEqual(path.read_bytes(), before)

        race_path, race_state = self.init("permission-race")
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {"audit-runtime-version": lambda p, q: [sys.executable, "-c", "pass"]},
        ), mock.patch.object(QUEUE.subprocess, "run", side_effect=PermissionError()):
            race_state = QUEUE.execute_task(
                race_path, task_id, race_state["revision"],
            )
        record = race_state["tasks"][task_id]
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["command_evidence"]["error_class"], "permission")
        self.assertEqual(record["command_evidence"]["error_code"], "COMMAND_PERMISSION_DENIED")

    def test_handler_preflight_registry_and_path_confinement(self) -> None:
        self.assertEqual(set(QUEUE.HANDLER_PREFLIGHTS), set(QUEUE.HANDLER_BUILDERS))
        self.assertEqual(
            QUEUE.HANDLER_PREFLIGHTS["generate-runtime-governance-manifests"],
            "project-writer-manifests",
        )
        path, state = self.init("script-confinement")
        outside = self.root / "outside.py"
        outside.write_text("pass\n", encoding="utf-8")
        scripts = self.project / "scripts"
        scripts.mkdir()
        link = scripts / "audit_runtime_version_contract.py"
        link.symlink_to(outside)
        before = path.read_bytes()
        with self.assertRaises(QUEUE.QueueError) as caught:
            QUEUE.preflight_handler_argv(
                state, "STATUS-RUNTIME-VERSION",
                [sys.executable, "-B", str(link)],
            )
        self.assertEqual(caught.exception.error_code, "HANDLER_INPUT_SYMLINK")
        self.assertEqual(path.read_bytes(), before)

    def test_agent_readonly_preflight_uses_queue_bound_agent_root(self) -> None:
        path, state = self.init("agent-root", "AUDIT")
        before = path.read_bytes()
        agent = self.root / "bound-agent"
        catalog = agent / "contracts/executable-task-catalog.json"
        script = agent / "scripts/knowledge_governance.py"
        catalog.parent.mkdir(parents=True)
        script.parent.mkdir(parents=True)
        catalog.write_text("{}\n", encoding="utf-8")
        script.write_text("# inert agent script\n", encoding="utf-8")
        state["catalog_path"] = str(catalog)

        argv = QUEUE.HANDLER_BUILDERS["audit-knowledge-governance"](
            self.project, state,
        )
        self.assertEqual(argv[2], str(script))
        QUEUE.preflight_handler_argv(state, "AUDIT-KNOWLEDGE", argv)

        outside = self.root / "outside-agent-script.py"
        outside.write_text("# outside\n", encoding="utf-8")
        with self.assertRaises(QUEUE.QueueError) as caught:
            QUEUE.preflight_handler_argv(
                state, "AUDIT-KNOWLEDGE", [sys.executable, "-B", str(outside)],
            )
        self.assertEqual(caught.exception.error_code, "HANDLER_INPUT_OUTSIDE_ROOT")

        script.unlink()
        script.symlink_to(outside)
        with self.assertRaises(QUEUE.QueueError) as caught:
            QUEUE.preflight_handler_argv(
                state, "AUDIT-KNOWLEDGE", [sys.executable, "-B", str(script)],
            )
        self.assertEqual(caught.exception.error_code, "HANDLER_INPUT_SYMLINK")
        self.assertEqual(path.read_bytes(), before)

    def test_compact_receipt_full_opt_in_and_restore_handler(self) -> None:
        path, state = self.init("receipt", "REMEDIATE")
        args = SimpleNamespace(
            full=False, summary=False, task="VERIFY-BUILD-CURRENT-PACKAGE",
            event=None, event_limit=5,
        )
        receipt = QUEUE.queue_receipt(state, path, "inspect", args)
        self.assertEqual(receipt["schema_version"], QUEUE.RECEIPT_SCHEMA)
        self.assertEqual(receipt["queue_sha256"], f"sha256:{sha256_file(path)}")
        self.assertTrue(receipt["selected_task"]["platform_permission_required"])
        args.full = True
        args.task = None
        self.assertIs(QUEUE.queue_receipt(state, path, "inspect", args), state)

        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        self.assertEqual(catalog["catalog_version"], "1.4.0")
        self.assertEqual(len(catalog["tasks"]), 104)
        tasks = {item["id"]: item for item in catalog["tasks"]}
        settlement = tasks["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
        build = tasks["VERIFY-BUILD-CURRENT-PACKAGE"]
        self.assertEqual(
            settlement["depends_on"], ["VERIFY-REGISTRY-DISCOVERY"],
        )
        self.assertEqual(build["depends_on"], [settlement["id"]])
        self.assertEqual(tasks["VERIFY-RUNTIME-PARITY"]["depends_on"], [build["id"]])
        self.assertEqual(tasks["VERIFY-RESTORE"]["depends_on"], [build["id"]])
        self.assertNotIn("V5.5", tasks["VERIFY-RELEASE"]["title"])
        task = next(item for item in catalog["tasks"] if item["id"] == "VERIFY-RESTORE")
        self.assertEqual(task["handler"], "verify-restored-runtime")
        argv = QUEUE.HANDLER_BUILDERS[task["handler"]](self.project, {})
        self.assertEqual(argv, ["bash", str(self.project / "scripts/verify_restored_runtime.sh")])


if __name__ == "__main__":
    unittest.main()
