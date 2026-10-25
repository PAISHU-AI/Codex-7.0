#!/usr/bin/env python3
from __future__ import annotations

import copy
import importlib.util
import json
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
EXECUTOR = HERE / "v5_invalid_current_terminal.py"
PLAN = HERE / "V7-V5-INVALID-CURRENT-TERMINAL-PLAN-CANDIDATE.json"


def load_executor():
    spec = importlib.util.spec_from_file_location("v5_invalid_current_terminal_tested", EXECUTOR)
    if spec is None or spec.loader is None:
        raise RuntimeError("executor import failed")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class V5InvalidCurrentTerminalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_executor()

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="v5-invalid-current-terminal-test-")
        self.root = Path(self.temporary.name).resolve()
        self.v5 = self.root / "v5.json"
        shutil.copy2(self.module.V5_QUEUE, self.v5)
        self.v5.chmod(0o600)
        self.plan_path = self.root / "plan.json"
        self.authorization_path = self.root / "authorization.json"

    def tearDown(self):
        self.temporary.cleanup()

    def build_fixture(self):
        plan = self.module.build_plan(
            v5_path=self.v5,
            v11_path=self.module.V11_QUEUE,
            active_path=self.module.ACTIVE_V7_QUEUE,
            enforce_production=False,
        )
        self.plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        self.plan_path.chmod(0o600)
        summary = "Test-only exact authorization for a temporary v5 Queue copy."
        authorization = self.module.authorization_payload(
            plan,
            self.plan_path.resolve(),
            approver="test-owner",
            rationale="Exercise the specialized terminal transaction only on a temporary Queue copy.",
            summary=summary,
            issued_at=datetime.now(timezone.utc).isoformat(),
        )
        self.authorization_path.write_text(
            json.dumps(authorization, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        self.authorization_path.chmod(0o600)
        return plan, authorization

    def test_validate_only_production_plan(self):
        value, _ = self.module.checked_json(PLAN)
        rebuilt = self.module.validate_plan(value, plan_path=PLAN)
        self.assertEqual(rebuilt["bindings"]["v5"]["revision"], 164)
        self.assertEqual(rebuilt["bindings"]["v11"]["revision"], 184)
        self.assertEqual(rebuilt["bindings"]["active_v7"]["revision"], 173)
        self.assertFalse(value["mutation_authority"])
        self.assertFalse(value["execution_performed"])

    def test_success_terminalizes_only_temporary_v5_queue(self):
        plan, _ = self.build_fixture()
        current_before = self.module.current_hashes(plan["bindings"]["current_exact6"]["hashes"])
        receipt = self.module.apply_transaction(
            plan_path=self.plan_path.resolve(),
            authorization_path=self.authorization_path.resolve(),
            enforce_production=False,
        )
        terminal = json.loads(self.v5.read_text(encoding="utf-8"))
        self.assertEqual(receipt["status"], "terminalized")
        self.assertEqual(terminal["state"], "CANCELLED")
        self.assertEqual(terminal["current_stage"], "CLOSEOUT")
        self.assertEqual(terminal["revision"], 165)
        self.assertFalse(terminal["termination"]["runtime_mutation"])
        self.assertFalse(terminal["termination"]["successor_required"])
        self.assertFalse(terminal["termination"]["continuation_allowed"])
        for task_id in plan["terminal_effect"]["cancel_task_ids"]:
            self.assertEqual(terminal["tasks"][task_id]["status"], "CANCELLED")
        self.assertEqual(
            self.module.successful_result_hashes(terminal),
            plan["bindings"]["v5"]["successful_result_hashes"],
        )
        self.assertEqual(
            self.module.current_hashes(plan["bindings"]["current_exact6"]["hashes"]),
            current_before,
        )

    def test_queue_drift_rejects_before_publication(self):
        self.build_fixture()
        drifted = json.loads(self.v5.read_text(encoding="utf-8"))
        drifted["updated_at"] = "2099-01-01T00:00:00+00:00"
        self.v5.write_text(json.dumps(drifted, ensure_ascii=False) + "\n", encoding="utf-8")
        self.v5.chmod(0o600)
        drifted_bytes = self.v5.read_bytes()
        with self.assertRaisesRegex(self.module.TerminalError, "v5 Queue prehash drift|plan current binding drift"):
            self.module.apply_transaction(
                plan_path=self.plan_path.resolve(),
                authorization_path=self.authorization_path.resolve(),
                enforce_production=False,
            )
        self.assertEqual(self.v5.read_bytes(), drifted_bytes)

    def test_authorization_failure_and_atomic_failpoint_preserve_source(self):
        plan, authorization = self.build_fixture()
        source_bytes = self.v5.read_bytes()
        invalid = copy.deepcopy(authorization)
        invalid["v5_queue_sha256"] = "0" * 64
        self.authorization_path.write_text(
            json.dumps(invalid, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        self.authorization_path.chmod(0o600)
        with self.assertRaisesRegex(self.module.TerminalError, "authorization exact binding drift"):
            self.module.apply_transaction(
                plan_path=self.plan_path.resolve(),
                authorization_path=self.authorization_path.resolve(),
                enforce_production=False,
            )
        self.assertEqual(self.v5.read_bytes(), source_bytes)
        self.authorization_path.write_text(
            json.dumps(authorization, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        self.authorization_path.chmod(0o600)
        with self.assertRaisesRegex(self.module.TerminalError, "injected failure"):
            self.module.apply_transaction(
                plan_path=self.plan_path.resolve(),
                authorization_path=self.authorization_path.resolve(),
                enforce_production=False,
                failpoint="before_replace",
            )
        self.assertEqual(self.v5.read_bytes(), source_bytes)
        self.assertEqual(list(self.root.glob("v5.json.*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
