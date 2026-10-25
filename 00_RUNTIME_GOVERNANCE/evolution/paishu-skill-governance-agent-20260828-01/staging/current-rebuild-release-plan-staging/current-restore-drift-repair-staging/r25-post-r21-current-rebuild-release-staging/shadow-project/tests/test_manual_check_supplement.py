#!/usr/bin/env python3
"""Regression coverage for the narrow hash-bound MANUAL_CHECK supplement."""

from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = (
    Path(__file__).resolve().parents[1]
    / "portable-runtime/.codex/agents/paishu-ceo-agent"
)
SCRIPT = AGENT / "scripts/task_queue.py"
CATALOG = AGENT / "contracts/executable-task-catalog.json"
SPEC = importlib.util.spec_from_file_location("manual_check_supplement_queue", SCRIPT)
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)


def write_json(path: Path, value: object, *, mode: int | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if mode is not None:
        path.chmod(mode)


def ordinary_result(task_id: str, outcome: str) -> dict[str, object]:
    return {
        "schema_version": QUEUE.RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": outcome,
        "redacted_summary": "Synthetic redacted test evidence.",
        "evidence_refs": ["synthetic:redacted"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }


class ManualCheckSupplementTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="paishu-manual-check-")
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.codex_home = self.root / "codex-home"
        self.portable_memory = self.project / "portable-runtime/.codex/memories"
        self.live_memory = self.codex_home / "memories"
        self.portable_memory.mkdir(parents=True)
        self.live_memory.mkdir(parents=True)
        self.queue_path = self.root / "queue.json"
        self._environment = mock.patch.dict(
            os.environ, {"CODEX_HOME": str(self.codex_home)}, clear=False,
        )
        self._environment.start()
        self._install_fde_tomls()
        self.queue = self._build_terminal_queue()
        self.supplement_path, self.plan_path = self._build_supplement_inputs()

    def tearDown(self) -> None:
        self._environment.stop()
        self.temp.cleanup()

    def _install_fde_tomls(self) -> None:
        text = """name = \"paishu-fde-agent\"\nsandbox_mode = \"read-only\"\ndeveloper_instructions = \"explicit-only paishu-cto-agent\"\n"""
        for path in (
            self.project / "portable-runtime/.codex/agents/paishu-fde-agent.toml",
            self.codex_home / "agents/paishu-fde-agent.toml",
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def _build_terminal_queue(self) -> dict[str, object]:
        queue = QUEUE.init_queue(
            CATALOG,
            self.project,
            self.queue_path,
            "run-manual-check",
            "REMEDIATE",
            self.root / "PAISHU-Codex-Global-Audit-20260807-000001",
            self.root / "PAISHU-Codex-Global-Audit-20260807-000002",
            queue_id="queue-manual-check-test",
        )
        for number in range(6):
            (self.live_memory / f"candidate-{number}.md").write_text(
                f"redacted candidate {number}\n", encoding="utf-8",
            )
        current = QUEUE.current_fresh_memory_snapshot(queue)
        for task_id, record in queue["tasks"].items():
            record["status"] = "SKIPPED"
            record["lease"] = None
            record["result"] = None
            record["command_evidence"] = None
        registry = queue["tasks"][QUEUE.MANUAL_CHECK_REGISTRY_TASK]
        registry["status"] = "MANUAL_CHECK"
        registry["attempts"] = 1
        registry["result"] = ordinary_result(QUEUE.MANUAL_CHECK_REGISTRY_TASK, "MANUAL_CHECK")
        settlement = queue["tasks"][QUEUE.MANUAL_CHECK_SETTLEMENT_TASK]
        settlement["status"] = "MANUAL_CHECK"
        settlement["attempts"] = 1
        settlement["result"] = {
            **ordinary_result(QUEUE.MANUAL_CHECK_SETTLEMENT_TASK, "MANUAL_CHECK"),
            "memory_settlement": {
                "schema_version": QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2,
                "agent_runtime_mutation": False,
                "host_side_effect_observed": False,
                "before": copy.deepcopy(current),
                "after": copy.deepcopy(current),
                "settlement_status": "drift",
                "successor_required": True,
                "durable_memory_union_authorized": False,
                "audit_evidence_refs": ["synthetic:before", "synthetic:after"],
            },
        }
        queue["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]["status"] = "BLOCKED"
        queue["plan_digest"] = "a" * 64
        stamp = QUEUE.now()
        queue["revision"] = 4
        queue["stage_history"] = [
            {"stage": stage, "entered_at": stamp, "revision": index}
            for index, stage in enumerate(QUEUE.STAGES)
        ]
        QUEUE.refresh(queue)
        QUEUE.validate_queue_data(queue, path=self.queue_path)
        QUEUE.atomic_write(self.queue_path, queue)
        return QUEUE.load_queue(self.queue_path)

    @staticmethod
    def _classification_rows(snapshot: dict[str, object]) -> list[dict[str, object]]:
        evidence = snapshot["inventory_evidence"]
        assert isinstance(evidence, dict)
        portable = {item["path_sha256"]: item for item in evidence["portable_entries"]}
        live = {item["path_sha256"]: item for item in evidence["live_entries"]}
        rows = []
        for fingerprint in sorted(set(portable) | set(live)):
            first, second = portable.get(fingerprint), live.get(fingerprint)
            if first == second:
                continue
            rows.append({
                "relative_path_sha256": fingerprint,
                "portable_pre_sha256": "missing" if first is None else first["content_sha256"][7:],
                "live_pre_sha256": "missing" if second is None else second["content_sha256"][7:],
                "portable_mode": None if first is None else first["mode"],
                "live_mode": None if second is None else second["mode"],
                "portable_size": None if first is None else first["size"],
                "live_size": None if second is None else second["size"],
                "classification": "live-intake-candidate",
            })
        return rows

    def _build_supplement_inputs(self) -> tuple[Path, Path]:
        queue = QUEUE.load_queue(self.queue_path)
        current = QUEUE.current_fresh_memory_snapshot(queue)
        memory = {
            "portable_root": str(self.portable_memory),
            "live_root": str(self.live_memory),
            "portable_digest": current["portable_digest"],
            "live_digest": current["live_digest"],
            "difference_count": current["difference_count"],
            "classifications": self._classification_rows(current),
            "union_first_plan_sha256": "0" * 64,
        }
        plan_path = (
            self.project / "00_RUNTIME_GOVERNANCE/remediation/fde-live-current-test"
            / f"A1-REGISTRY-MEMORY-SUCCESSOR-PLAN-REV{queue['revision']}.json"
        )
        lineage = queue.get("audit_lineage") or {}
        post_lineage = queue.get("post_audit_lineage") or {}
        plan = {
            "schema_version": "paishu-ceo-agent/a1-registry-memory-successor-plan-v1",
            "mutation_authority": False,
            "direct_queue_mutation": False,
            "runtime_memory_mutation": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "route_contract": "CEO_SCOPE_V1",
            "mode": "REMEDIATE",
            "scope": "GLOBAL_CONTROL_PLANE",
            "queue_binding": {
                "queue_id": queue["queue_id"],
                "queue_path": str(self.queue_path),
                "queue_revision": queue["revision"],
                "queue_pre_sha256": QUEUE.sha256_file(self.queue_path),
                "queue_state": queue["state"],
                "catalog_sha256": queue["catalog_sha256"],
                "audit_id": lineage.get("audit_id"),
                "audit_artifact_set_sha256": lineage.get("artifact_set_sha256"),
                "post_audit_id": post_lineage.get("audit_id"),
                "post_audit_artifact_set_sha256": post_lineage.get("artifact_set_sha256"),
                "plan_digest": queue["plan_digest"],
                "target_bindings_digest": queue.get("target_bindings_digest"),
                "phase_slices_digest": queue.get("phase_slices_digest"),
            },
            "task_contract": {
                QUEUE.MANUAL_CHECK_REGISTRY_TASK: {
                    "before_status": "MANUAL_CHECK",
                    "desired_evidence_outcome": "SUCCEEDED",
                },
                QUEUE.MANUAL_CHECK_SETTLEMENT_TASK: {
                    "before_status": "MANUAL_CHECK",
                    "desired_evidence_outcome": "MANUAL_CHECK",
                },
                "contract_blocker": "Synthetic narrow supplement fixture.",
            },
            "memory_snapshot": {
                **{key: memory[key] for key in (
                    "portable_root", "live_root", "portable_digest", "live_digest", "difference_count",
                )},
                "decision_policy": "union_first_no_byte_mutation",
            },
            "memory_differences": [{} for _ in range(6)],
            "forbidden_actions_preserved": ["no mutation"],
            "changed_task_ids": [],
            "next_action": "Record only the narrow redacted receipt.",
        }
        write_json(plan_path, plan)
        memory["union_first_plan_sha256"] = QUEUE.sha256_file(plan_path)
        portable_toml = self.project / "portable-runtime/.codex/agents/paishu-fde-agent.toml"
        live_toml = self.codex_home / "agents/paishu-fde-agent.toml"
        supplement = {
            "schema_version": QUEUE.MANUAL_CHECK_SUPPLEMENT_INPUT_SCHEMA,
            "queue_binding": {
                "queue_id": queue["queue_id"],
                "run_id": queue["run_id"],
                "queue_path": str(self.queue_path),
                "queue_revision": queue["revision"],
                "queue_pre_sha256": QUEUE.sha256_file(self.queue_path),
                "catalog_sha256": queue["catalog_sha256"],
                "plan_digest": queue["plan_digest"],
                "lineage_sha256": QUEUE.manual_check_lineage_sha256(queue),
            },
            "registry_discovery": {
                "agent_name": QUEUE.MANUAL_CHECK_FDE_AGENT,
                "primary_owner": QUEUE.MANUAL_CHECK_FDE_OWNER,
                "explicit_only": True,
                "callable_status": QUEUE.MANUAL_CHECK_CALLABLE_STATUS,
                "portable_toml_sha256": QUEUE.sha256_file(portable_toml),
                "live_toml_sha256": QUEUE.sha256_file(live_toml),
                "portable_live_toml_parity": True,
                "root_host_registry_exposed": True,
                "fresh_session_evidence_sha256": "f" * 64,
            },
            "memory_settlement": memory,
            "authority_boundary": {
                field: False for field in QUEUE.MANUAL_CHECK_AUTHORITY_BOUNDARY_FIELDS
            },
        }
        supplement_path = self.root / "manual-check-supplement.json"
        write_json(supplement_path, supplement, mode=0o600)
        return supplement_path, plan_path

    def _apply(self) -> dict[str, object]:
        queue = QUEUE.load_queue(self.queue_path)
        return QUEUE.record_manual_check_supplement(
            self.queue_path,
            self.supplement_path,
            self.plan_path,
            queue["revision"],
            QUEUE.sha256_file(self.queue_path),
        )

    def _install_historical_approval_engine(self) -> dict[str, object]:
        """Make the immutable fixture resemble a pre-engine-upgrade source."""
        queue = QUEUE.read_json(self.queue_path)
        gate = queue["tasks"]["REMEDIATE-APPROVAL-GATE"]
        gate["approval"] = {
            "schema_version": QUEUE.APPROVAL_SCHEMA,
            "task_id": "REMEDIATE-APPROVAL-GATE",
            "engine_sha256": "d" * 64,
            "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        QUEUE.atomic_write(self.queue_path, queue)
        return queue

    def _run_validate_queue_cli(self) -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = QUEUE.main(["validate-queue", "--queue", str(self.queue_path)])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_records_only_receipt_derived_registry_success(self) -> None:
        before = QUEUE.load_queue(self.queue_path)
        settlement_before = copy.deepcopy(
            before["tasks"][QUEUE.MANUAL_CHECK_SETTLEMENT_TASK]["result"]
        )
        after = self._apply()

        self.assertEqual(after["revision"], before["revision"] + 1)
        self.assertEqual(
            after["tasks"][QUEUE.MANUAL_CHECK_REGISTRY_TASK]["status"], "SUCCEEDED",
        )
        self.assertEqual(
            after["tasks"][QUEUE.MANUAL_CHECK_SETTLEMENT_TASK]["status"], "MANUAL_CHECK",
        )
        self.assertEqual(
            after["tasks"][QUEUE.MANUAL_CHECK_SETTLEMENT_TASK]["result"], settlement_before,
        )
        self.assertEqual(after["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]["status"], "BLOCKED")
        self.assertEqual(len(after["manual_check_supplements"]), 1)
        self.assertEqual(
            len([item for item in after["events"] if item["event"] == QUEUE.MANUAL_CHECK_SUPPLEMENT_EVENT]),
            1,
        )
        QUEUE.validate_queue_data(after, path=self.queue_path)

    def test_memory_drift_fails_before_any_queue_write(self) -> None:
        before = self.queue_path.read_bytes()
        (self.live_memory / "seventh-candidate.md").write_text("new drift\n", encoding="utf-8")
        queue = QUEUE.load_queue(self.queue_path)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.record_manual_check_supplement(
                self.queue_path,
                self.supplement_path,
                self.plan_path,
                queue["revision"],
                QUEUE.sha256_file(self.queue_path),
            )
        self.assertEqual(self.queue_path.read_bytes(), before)

    def test_authority_boundary_or_hash_drift_fails_without_queue_write(self) -> None:
        before = self.queue_path.read_bytes()
        input_value = json.loads(self.supplement_path.read_text(encoding="utf-8"))
        input_value["authority_boundary"]["raw_session_content_included"] = True
        write_json(self.supplement_path, input_value, mode=0o600)
        queue = QUEUE.load_queue(self.queue_path)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.record_manual_check_supplement(
                self.queue_path,
                self.supplement_path,
                self.plan_path,
                queue["revision"],
                "e" * 64,
            )
        self.assertEqual(self.queue_path.read_bytes(), before)

    def test_forged_registry_success_without_receipt_is_rejected(self) -> None:
        queue = QUEUE.load_queue(self.queue_path)
        registry = queue["tasks"][QUEUE.MANUAL_CHECK_REGISTRY_TASK]
        registry["status"] = "SUCCEEDED"
        registry["result"] = ordinary_result(QUEUE.MANUAL_CHECK_REGISTRY_TASK, "SUCCEEDED")
        registry["result"]["evidence_refs"] = ["manual-check-supplement:forged"]
        QUEUE.refresh(queue)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.validate_queue_data(queue, path=self.queue_path)

    def test_validate_queue_cli_accepts_only_terminal_historical_manual_source(self) -> None:
        self._install_historical_approval_engine()
        source = QUEUE.read_json(self.queue_path)
        with self.assertRaisesRegex(QUEUE.QueueError, "approval engine identity drifted"):
            QUEUE.validate_queue_data(source, path=self.queue_path)
        before = self.queue_path.read_bytes()
        code, stdout, stderr = self._run_validate_queue_cli()
        self.assertEqual(code, 0, stderr)
        self.assertIn('"ok": true', stdout)
        self.assertEqual(self.queue_path.read_bytes(), before)

    def test_validate_queue_cli_rejects_mutable_historical_engine_queue(self) -> None:
        queue = self._install_historical_approval_engine()
        registry = queue["tasks"][QUEUE.MANUAL_CHECK_REGISTRY_TASK]
        registry["status"] = "PENDING"
        registry["result"] = None
        QUEUE.refresh(queue)
        QUEUE.atomic_write(self.queue_path, queue)
        before = self.queue_path.read_bytes()
        code, _stdout, stderr = self._run_validate_queue_cli()
        self.assertEqual(code, 2)
        self.assertIn("QUEUE_LEDGER_INVALID", stderr)
        self.assertEqual(self.queue_path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
