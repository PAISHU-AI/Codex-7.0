from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import importlib.util
import json
import os
import plistlib
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = Path(os.environ.get("PAISHU_QUEUE_ENGINE_UNDER_TEST", AGENT / "scripts/task_queue.py")).resolve()
DURABLE_ENGINE_SHA256 = "sha256:" + hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
CATALOG = AGENT / "contracts/executable-task-catalog.json"
REGISTRY = AGENT / "contracts/internal-capability-registry.json"
SPEC = importlib.util.spec_from_file_location("task_queue", SCRIPT)
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)


def dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def result(task_id: str, outcome: str = "SUCCEEDED", *, mutation: bool = False, verification: bool = False) -> dict:
    value = {
        "schema_version": QUEUE.RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": outcome,
        "redacted_summary": "Synthetic redacted result.",
        "evidence_refs": ["EV-SYNTHETIC"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": mutation,
    }
    if verification:
        value["verification_evidence"] = ["EV-VERIFY"]
    return value


class QueueCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.install_preflight_fixture_files()
        self.queue_path = self.root / "queue.json"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def install_preflight_fixture_files(self) -> None:
        """Provide fixed, inert scripts required by the production preflight."""
        relatives = {
            "scripts/validate_paishu_ceo_agent.py",
            "scripts/audit_runtime_version_contract.py",
            "scripts/audit_portable_runtime.py",
            "scripts/audit_role_activation_contract.py",
            "scripts/audit_skill_lifecycle.py",
            "scripts/audit_project_memory_evidence.py",
            "scripts/audit_skill_execution_tiers.py",
            "scripts/audit_skill_frontmatter_yaml.py",
            "scripts/generate_skill_source_review.py",
            "scripts/audit_commercial_pack_content.py",
            "scripts/restore_on_new_mac.sh",
            "scripts/verify_restored_runtime.sh",
            "scripts/audit_asset_pack_freshness.py",
            "scripts/generate_runtime_governance_manifests.py",
            "scripts/verify_colleague_pack_checksum.sh",
            "scripts/final_release_check.sh",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-agents.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-memory.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs",
            "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        }
        for relative in relatives:
            path = self.project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# inert preflight fixture\n", encoding="utf-8")
        (self.project / "00_RUNTIME_GOVERNANCE").mkdir()

    def init(self, target: str = "STATUS") -> dict:
        audit = self.root / "PAISHU-Codex-Global-Audit-20260718-200000" if target != "STATUS" else None
        post = self.root / "PAISHU-Codex-Global-Audit-20260718-200001" if target == "REMEDIATE" else None
        return QUEUE.init_queue(CATALOG, self.project, self.queue_path, "run-test", target, audit, post)

    def complete(self, task_id: str, outcome: str = "SUCCEEDED", **kwargs: bool) -> dict:
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.claim_task(self.queue_path, task_id, "test-worker", 60, queue["revision"])
        queue = QUEUE.load_queue(self.queue_path)
        packet = self.root / "result.json"
        dump(packet, result(task_id, outcome, **kwargs))
        return QUEUE.complete_task(self.queue_path, task_id, packet, queue["revision"])

    def supersede_status_queue(self) -> dict:
        """Create the smallest strictly valid superseded predecessor fixture."""
        queue = self.init()
        bindings = QUEUE.supersede_authorization_bindings(queue, self.queue_path)
        summary = "Synthetic successor predecessor authorization."
        authorization = {
            "schema_version": QUEUE.SUPERSEDE_AUTH_SCHEMA,
            "operation": QUEUE.SUPERSEDE_OPERATION,
            "decision": "approved",
            "approver": "rule-governor-test",
            "rationale": "Synthetic terminal predecessor fixture.",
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
        authorization_path = self.root / "supersede-authorization.json"
        dump(authorization_path, authorization)
        authorization_path.chmod(0o600)
        return QUEUE.supersede(
            self.queue_path, authorization_path, queue["revision"],
            QUEUE.sha256_file(self.queue_path),
        )

    def write_audit_artifacts(self, directory: Path) -> None:
        directory.mkdir()
        for name in QUEUE.EXPECTED_AUDIT_FILES:
            path = directory / name
            if name == "G01-G15-STATUS.json":
                dump(path, {"audit_id": "audit-unit-continuation"})
            elif name == "FINDINGS.jsonl":
                path.write_text("", encoding="utf-8")
            elif name.endswith(".json"):
                dump(path, {})
            else:
                path.write_text("redacted synthetic audit artifact\n", encoding="utf-8")

    def complete_audit_queue(
        self, queue: dict | None = None, queue_path: Path | None = None,
    ) -> dict:
        if queue is None:
            queue = self.init("AUDIT")
        else:
            if queue_path is None:
                raise AssertionError("an existing Queue fixture requires its path")
            self.queue_path = queue_path
        self.write_audit_artifacts(Path(queue["audit_directory"]))
        while queue["state"] != "COMPLETE":
            available = QUEUE.next_tasks(queue)
            ready = [item["task_id"] for item in available if item["status"] == "READY"]
            self.assertTrue(ready, f"AUDIT fixture stalled: {available}")
            task_id = ready[0]
            record = queue["tasks"][task_id]
            if record["definition"]["kind"] == "command":
                queue = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
                continue
            queue = QUEUE.claim_task(
                self.queue_path, task_id, "audit-fixture", 60, queue["revision"]
            )
            value = result(task_id)
            if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE"):
                value["iteration_route"] = "reject"
            if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF"):
                value["outcome"] = "SKIPPED"
            packet = self.root / "audit-result.json"
            dump(packet, value)
            queue = QUEUE.complete_task(
                self.queue_path, task_id, packet, queue["revision"]
            )
        return queue

    def continuation_authorization(
        self, queue: dict, post_audit: Path, **overrides: object,
    ) -> Path:
        value = {
            "schema_version": QUEUE.CONTINUATION_AUTH_SCHEMA,
            "operation": QUEUE.CONTINUATION_OPERATION,
            "decision": "approved",
            "approver": "test-rule-governor",
            "rationale": "Synthetic ledger-only continuation approval.",
            **QUEUE.continuation_authorization_bindings(
                queue, post_audit, self.queue_path,
            ),
            "remediation_authority": False,
            "plan_digest": None,
            "target_bindings_digest": None,
            "issued_at": QUEUE.now(),
            "expires_on_drift": True,
            "external_side_effect": False,
            "data_leaves_device": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        value.update(overrides)
        path = self.root / "continuation-authorization.json"
        dump(path, value)
        path.chmod(0o600)
        return path

    def test_canonical_catalog_is_complete(self) -> None:
        data, digest, summary = QUEUE.load_catalog(CATALOG)
        self.assertEqual(data["catalog_version"], "1.4.0")
        self.assertEqual(data["stage_order"], list(QUEUE.STAGES))
        self.assertEqual(summary["task_count"], 104)
        self.assertEqual(summary["domain_owner_count"], 15)
        self.assertRegex(digest, r"^[0-9a-f]{64}$")

    def test_new_remediate_ledgers_require_persisted_a3_bundle_consumption(self) -> None:
        queue = self.init("REMEDIATE")
        self.assertEqual(queue["approval_contract_version"], QUEUE.APPROVAL_CONTRACT_CURRENT)
        self.assertEqual(QUEUE.APPROVAL_CONTRACT_CURRENT, 3)
        self.assertTrue(QUEUE.approval_requires_persisted_plan_bundle(
            queue, {"action_class": "A3", "kind": "finding-remediation-slice"},
        ))
        self.assertFalse(QUEUE.approval_requires_persisted_plan_bundle(
            queue, {"action_class": "A3", "kind": "queue-operation"},
        ))
        self.assertFalse(QUEUE.approval_requires_persisted_plan_bundle(
            queue, {"action_class": "A4", "kind": "finding-remediation-slice"},
        ))
        queue["approval_contract_version"] = QUEUE.APPROVAL_CONTRACT_PHASE_SLICES
        self.assertFalse(QUEUE.approval_requires_persisted_plan_bundle(
            queue, {"action_class": "A3", "kind": "finding-remediation-slice"},
        ))

    def phase_slice_fixture(self, *, phase: str, include_user_action: bool) -> tuple[dict, dict, dict]:
        target = (self.project / "portable-phase-slice.txt").resolve()
        target.write_text("portable phase slice\n", encoding="utf-8")
        parent = {
            "audit_id": "audit-compat", "artifact_set_sha256": "a" * 64,
            "finding_snapshot_sha256": "b" * 64, "finding_id": "G01-COMPAT",
            "domain": "G01", "severity": "high", "owner": "runtime-owner",
            "root_cause": "compatibility", "recommended_fix": "bind exact phase",
            "finding_action": "approval_required", "verification": "focused test",
            "target_realpaths": [str(target)],
            "current_pre_hashes": {str(target): QUEUE.sha256_path(target)},
            "compensation_scope": "reversible", "targets_bound": True,
            "finding_plan_digest": "c" * 64, "prehash_digest": "d" * 64,
            "idempotency_key": "e" * 64,
        }
        queue = {
            "queue_id": "queue-compat", "catalog_sha256": "f" * 64,
            "project_root": str(self.project),
        }
        parent_task_id = "REMEDIATE-FINDING-G01-COMPAT"
        parent_digest = QUEUE.parent_finding_binding_digest(parent)
        binding = {
            "schema_version": QUEUE.PHASE_SLICE_SCHEMA,
            "queue_id": queue["queue_id"], "catalog_sha256": queue["catalog_sha256"],
            "parent_finding_id": parent["finding_id"], "parent_task_id": parent_task_id,
            "slice_id": QUEUE.stable_phase_slice_id(parent["finding_id"], parent_digest, phase, [str(target)]),
            "phase": phase, "target_realpaths": [str(target)],
            "current_pre_hashes": parent["current_pre_hashes"],
            "compensation_scope": parent["compensation_scope"],
            "parent_binding_digest": parent_digest, "slice_plan_digest": "",
            "slice_prehash_digest": "", "idempotency_key": "",
            "audit_id": parent["audit_id"],
            "artifact_set_sha256": parent["artifact_set_sha256"],
            "finding_snapshot_sha256": parent["finding_snapshot_sha256"],
            "created_at": QUEUE.now(),
        }
        if include_user_action:
            binding["user_action_class"] = QUEUE.user_facing_action_for_legacy_phase(phase)
        binding["slice_plan_digest"] = QUEUE.phase_slice_plan_digest(binding)
        binding["slice_prehash_digest"] = QUEUE.sha256_bytes(
            QUEUE.canonical_json(binding["current_pre_hashes"])
        )
        binding["idempotency_key"] = QUEUE.phase_slice_idempotency_key(binding)
        return queue, parent, binding

    def test_user_facing_phase_mapping_is_deterministic(self) -> None:
        self.assertEqual(QUEUE.legacy_phase_for_user_facing_action("A1"), "A3")
        self.assertEqual(QUEUE.legacy_phase_for_user_facing_action("A2"), "A4")
        self.assertEqual(QUEUE.user_facing_action_for_legacy_phase("A3"), "A1")
        self.assertEqual(QUEUE.user_facing_action_for_legacy_phase("A4"), "A2")

    def test_legacy_a3_a4_bindings_remain_acceptable(self) -> None:
        for phase in ("A3", "A4"):
            with self.subTest(phase=phase):
                queue, parent, binding = self.phase_slice_fixture(
                    phase=phase, include_user_action=False,
                )
                QUEUE.validate_phase_slice_binding_v1(
                    queue, binding["parent_task_id"], parent, binding,
                )

    def test_inconsistent_mixed_phase_slice_actions_fail_closed(self) -> None:
        raw = {
            "phase": "A3", "user_action_class": "A2",
            "target_realpaths": [str((self.project / "target").resolve())],
        }
        with self.assertRaisesRegex(QUEUE.QueueError, "conflicts"):
            QUEUE.normalize_phase_slice_request_action(raw, label="test slice")

    def test_phase_slice_approval_requires_translated_user_action(self) -> None:
        queue, parent, binding = self.phase_slice_fixture(phase="A4", include_user_action=True)
        task_id = QUEUE.phase_slice_task_id(binding["parent_finding_id"], binding["slice_id"])
        queue.update({
            "target_mode": "REMEDIATE", "revision": 7, "plan_digest": "1" * 64,
            "target_bindings_digest": "2" * 64,
            "approval_contract_version": QUEUE.APPROVAL_CONTRACT_CURRENT,
            "phase_slice_bindings_digest": "3" * 64,
            "tasks": {task_id: {"definition": {"action_class": "A4", "phase_slice_binding": binding}}},
        })
        approval = {
            "schema_version": QUEUE.APPROVAL_SCHEMA, "task_id": task_id,
            "decision": "approved", "approver": "test-governor", "rationale": "exact A2 Live slice",
            "queue_id": queue["queue_id"], "catalog_sha256": queue["catalog_sha256"],
            "target_mode": "REMEDIATE", "binding_revision": queue["revision"],
            "plan_digest": queue["plan_digest"], "target_bindings_digest": queue["target_bindings_digest"],
            "issued_at": QUEUE.now(), "sensitive_data_included": False,
            "raw_session_content_included": False, "audit_id": binding["audit_id"],
            "artifact_set_sha256": binding["artifact_set_sha256"],
            "finding_snapshot_sha256": binding["finding_snapshot_sha256"],
            "idempotency_key": binding["idempotency_key"], "parent_finding_id": binding["parent_finding_id"],
            "slice_id": binding["slice_id"], "phase": "A4",
            "user_action_class": "A2", "parent_binding_digest": binding["parent_binding_digest"],
            "slice_plan_digest": binding["slice_plan_digest"],
            "slice_prehash_digest": binding["slice_prehash_digest"],
            "target_realpaths": binding["target_realpaths"],
            "current_pre_hashes": binding["current_pre_hashes"],
            "engine_sha256": QUEUE.engine_sha256(),
            "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        }
        with mock.patch.object(QUEUE, "validate_current_lineage"), mock.patch.object(QUEUE, "validate_current_prehashes"):
            self.assertEqual(QUEUE.validate_approval(approval, queue, task_id)["user_action_class"], "A2")
            inconsistent = dict(approval); inconsistent["user_action_class"] = "A1"
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_approval(inconsistent, queue, task_id)

    def test_bind_phase_slice_request_normalizes_user_facing_a2_to_a4(self) -> None:
        raw = {
            "user_action_class": "A2",
            "target_realpaths": [str((self.project / "live-target").resolve())],
        }
        self.assertEqual(
            QUEUE.normalize_phase_slice_request_action(raw, label="test slice"),
            ("A4", "A2"),
        )

    def test_status_direct_evidence_and_collector_semantics(self) -> None:
        data, _, _ = QUEUE.load_catalog(CATALOG); tasks = {item["id"]: item for item in data["tasks"]}
        for task_id in ("STATUS-USER-PREFERENCES", "STATUS-RESTORE-READINESS", "STATUS-PACKAGE-FRESHNESS"):
            self.assertIn(task_id, tasks["STATUS-AUTHORITY-DRIFT-FRESHNESS"]["depends_on"])
        for task in tasks.values():
            if task["kind"] == "command" and task["stage"] in {"STATUS", "AUDIT"}:
                if task["id"] == "AUDIT-VALIDATE-ARTIFACTS":
                    self.assertEqual((task["command_semantics"], task["accepted_exit_codes"]), ("gate", [0]))
                else:
                    self.assertEqual((task["command_semantics"], task["accepted_exit_codes"]), ("collector", [0, 1]))

    def test_privacy_handler_and_target_binding_order(self) -> None:
        data, _, _ = QUEUE.load_catalog(CATALOG); tasks = {item["id"]: item for item in data["tasks"]}
        self.assertEqual(tasks["AUDIT-PRIVACY"]["handler"], "audit-portable-runtime")
        self.assertEqual(tasks["AUDIT-COMMERCIAL-CONTENT"]["handler"], "audit-commercial-content")
        self.assertEqual(tasks["REMEDIATE-APPROVAL-GATE"]["depends_on"], ["REMEDIATE-TARGET-BINDINGS"])

    def test_strict_post_audit_has_distinct_directory_and_fifteen_domains(self) -> None:
        data, _, _ = QUEUE.load_catalog(CATALOG); tasks = {item["id"]: item for item in data["tasks"]}
        ids = {f"VERIFY-POST-AUDIT-G{index:02d}" for index in range(1, 16)}
        self.assertTrue(ids.issubset(tasks))
        self.assertEqual(tasks["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]["handler"], "validate-post-audit-artifacts")
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.init_queue(CATALOG, self.project, self.queue_path, "run-post", "REMEDIATE", self.root / "PAISHU-Codex-Global-Audit-20260718-204000", self.root / "PAISHU-Codex-Global-Audit-20260718-204000")

    def test_strict_validator_handlers_use_the_declared_directory_flag(self) -> None:
        queue = self.init("REMEDIATE")
        audit_argv = QUEUE.handler_argv(queue, "AUDIT-VALIDATE-ARTIFACTS")
        post_argv = QUEUE.handler_argv(queue, "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS")
        self.assertEqual(audit_argv[-2:], ["--directory", queue["audit_directory"]])
        self.assertEqual(post_argv[-2:], ["--directory", queue["post_audit_directory"]])

    def test_fresh_memory_settlement_precedes_exact_target_current_build(self) -> None:
        data, _, _ = QUEUE.load_catalog(CATALOG); tasks = {item["id"]: item for item in data["tasks"]}; build = tasks["VERIFY-BUILD-CURRENT-PACKAGE"]
        settlement = tasks["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
        self.assertEqual((settlement["action_class"], settlement["kind"], settlement["handler"]), ("A1", "agent-inspection", None))
        self.assertEqual(settlement["depends_on"], ["VERIFY-REGISTRY-DISCOVERY"])
        self.assertTrue({"G08", "G11", "G14", "G15"}.issubset(set(settlement["domains"])))
        self.assertEqual((build["action_class"], build["kind"], build["handler"]), ("A4", "queue-operation", None))
        self.assertEqual(build["exact_project_targets"], QUEUE.CURRENT_PACKAGE_TARGETS)
        self.assertEqual(
            QUEUE.CURRENT_PACKAGE_TARGETS,
            [
                "输出/资产包工作区/Current/PAISHU-Codex-Current.zip",
                "输出/资产包工作区/Current/PAISHU-Codex-Current.SHA256.txt",
                "输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh",
                "输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh.SHA256.txt",
                "输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt",
                "输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt",
            ],
        )
        self.assertEqual(build["depends_on"], [settlement["id"]])
        self.assertEqual(tasks["VERIFY-PACKAGE-FRESHNESS"]["depends_on"], ["VERIFY-BUILD-CURRENT-PACKAGE"])

    def test_remediation_pipeline_refreshes_manifests_and_closeout_chains(self) -> None:
        data, _, _ = QUEUE.load_catalog(CATALOG); tasks = {item["id"]: item for item in data["tasks"]}
        refresh = tasks["REMEDIATE-REFRESH-MANIFESTS"]
        self.assertEqual((refresh["kind"], refresh["handler"], refresh["command_semantics"]), ("command", "generate-runtime-governance-manifests", "gate"))
        for mode in QUEUE.TARGETS:
            prefix = f"{mode}-CLOSEOUT"
            chain = [f"{prefix}-FINGERPRINT", f"{prefix}-REPETITION-RECORD", f"{prefix}-REPETITION-QUERY", f"{prefix}-ITERATION-ROUTE", f"{prefix}-CANDIDATE-HANDOFF", prefix]
            for previous, current in zip(chain, chain[1:]):
                self.assertEqual(tasks[current]["depends_on"], [previous])

    def test_iteration_route_and_handoff_result_contract(self) -> None:
        route = {"definition": {"required": True, "action_class": "A1"}}
        good = result("STATUS-CLOSEOUT-ITERATION-ROUTE"); good["iteration_route"] = "new-skill"
        self.assertEqual(QUEUE.validate_result(good, good["task_id"], route)["iteration_route"], "new-skill")
        bad = dict(good); bad["iteration_route"] = "self-promote"
        with self.assertRaises(QUEUE.QueueError): QUEUE.validate_result(bad, bad["task_id"], route)
        handoff = {"definition": {"required": False, "action_class": "A2"}}
        good = result("STATUS-CLOSEOUT-CANDIDATE-HANDOFF"); good["handoff_mode"] = "SKILL_FACTORY"
        self.assertEqual(QUEUE.validate_result(good, good["task_id"], handoff)["handoff_mode"], "SKILL_FACTORY")
        skipped = result("STATUS-CLOSEOUT-CANDIDATE-HANDOFF", "SKIPPED")
        self.assertEqual(QUEUE.validate_result(skipped, skipped["task_id"], handoff)["outcome"], "SKIPPED")

    def test_catalog_rejects_unknown_handler_cycle_domain_gap_and_unsafe_command(self) -> None:
        source = json.loads(CATALOG.read_text(encoding="utf-8"))
        cases = []
        unknown = json.loads(json.dumps(source)); unknown["tasks"][1]["handler"] = "shell"; cases.append(unknown)
        cycle = json.loads(json.dumps(source)); cycle["tasks"][8]["depends_on"].append("STATUS-NEXT-TASK"); cases.append(cycle)
        owner = json.loads(json.dumps(source)); next(item for item in owner["tasks"] if item["id"] == "AUDIT-G15")["domain_owner"] = False; cases.append(owner)
        gap = json.loads(json.dumps(source)); next(item for item in gap["tasks"] if item["id"] == "STATUS-AGENT-INTEGRITY")["applies_to"] = ["STATUS"]; cases.append(gap)
        unsafe = json.loads(json.dumps(source)); unsafe["tasks"][1]["action_class"] = "A3"; cases.append(unsafe)
        unsafe_codes = json.loads(json.dumps(source)); unsafe_codes["tasks"][1]["accepted_exit_codes"] = [0, 2]; unsafe_codes["tasks"][1]["command_semantics"] = "collector"; cases.append(unsafe_codes)
        for catalog in cases:
            with self.subTest(case=cases.index(catalog)), self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_catalog_data(catalog)

    def test_strict_json_rejects_duplicates_and_nonfinite(self) -> None:
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.strict_json_text('{"a":1,"a":2}', "duplicate")
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.strict_json_text('{"a":NaN}', "nan")

    def test_canonical_finding_intake_does_not_require_remediation_targets(self) -> None:
        path = self.root / "FINDINGS.jsonl"
        row = {
            "id": "G01-CANONICAL", "domain": "G01", "severity": "high", "status": "open",
            "scope": "global-runtime", "evidence": ["EV-1"], "risk": "risk",
            "root_cause": "root cause", "recommended_fix": "plan the fix",
            "action_class": "approval_required", "owner": "runtime-owner", "verification": "verify",
        }
        path.write_text(json.dumps(row) + "\n", encoding="utf-8")
        self.assertEqual(QUEUE._read_findings(path)[0]["id"], "G01-CANONICAL")

    def test_a3_phase_target_stays_in_project_and_excludes_current_delivery(self) -> None:
        portable_target = self.project / "portable-target.txt"
        portable_target.write_text("portable\n", encoding="utf-8")
        QUEUE.validate_a3_project_target(self.project, str(portable_target.resolve()))

        live_target = self.root / "simulated-live-target.txt"
        live_target.write_text("live\n", encoding="utf-8")
        with self.assertRaisesRegex(QUEUE.QueueError, "outside the project root"):
            QUEUE.validate_a3_project_target(self.project, str(live_target.resolve()))

        current_target = self.project / "PAISHU-Codex-Current"
        current_target.mkdir()
        with self.assertRaisesRegex(QUEUE.QueueError, "Current delivery target"):
            QUEUE.validate_a3_project_target(self.project, str(current_target.resolve()))

    def test_init_filters_target_is_0600_and_never_overwrites(self) -> None:
        queue = self.init("STATUS")
        self.assertEqual(queue["tasks"]["QUEUE-INIT"]["status"], "SUCCEEDED")
        self.assertIn("STATUS-CLOSEOUT", queue["tasks"])
        self.assertNotIn("AUDIT-PREFLIGHT", queue["tasks"])
        self.assertEqual(stat.S_IMODE(self.queue_path.stat().st_mode), 0o600)
        self.assertTrue(QUEUE.next_tasks(queue))
        with self.assertRaises(QUEUE.QueueError):
            self.init("STATUS")

    def test_queue_and_lock_symlinks_are_rejected(self) -> None:
        target = self.root / "real.json"; target.write_text("{}\n", encoding="utf-8")
        queue_link = self.root / "queue-link.json"; queue_link.symlink_to(target)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.load_queue(queue_link)
        queue = self.init()
        lock_link = self.queue_path.with_name(self.queue_path.name + ".lock")
        lock_link.symlink_to(target)
        with self.assertRaises(OSError):
            QUEUE.cancel(self.queue_path, queue["revision"])

    def test_audit_and_remediate_always_include_status_prefix(self) -> None:
        for target, expected_closeout in (("AUDIT", "AUDIT-CLOSEOUT"), ("REMEDIATE", "REMEDIATE-CLOSEOUT")):
            with self.subTest(target=target):
                path = self.root / f"{target}.json"
                audit = self.root / f"PAISHU-Codex-Global-Audit-20260718-{'201000' if target == 'AUDIT' else '202000'}"
                post = self.root / "PAISHU-Codex-Global-Audit-20260718-202001" if target == "REMEDIATE" else None
                queue = QUEUE.init_queue(CATALOG, self.project, path, "run-chain", target, audit, post)
                self.assertIn("STATUS-AGENT-INTEGRITY", queue["tasks"])
                self.assertIn("STATUS-NEXT-TASK", queue["tasks"])
                self.assertIn("AUDIT-PREFLIGHT", queue["tasks"])
                self.assertIn(expected_closeout, queue["tasks"])

    def test_claim_complete_and_revision_cas(self) -> None:
        queue = self.init()
        task_id = "STATUS-CAPABILITY-SURFACES"
        claimed = QUEUE.claim_task(self.queue_path, task_id, "worker-1", 30, queue["revision"])
        self.assertEqual(claimed["tasks"][task_id]["status"], "RUNNING")
        self.assertEqual(claimed["tasks"][task_id]["attempts"], 1)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.cancel(self.queue_path, queue["revision"], task_id)
        packet = self.root / "result.json"; dump(packet, result(task_id))
        finished = QUEUE.complete_task(self.queue_path, task_id, packet, claimed["revision"])
        self.assertEqual(finished["tasks"][task_id]["status"], "SUCCEEDED")

    def test_capability_surface_inspection_protocol_is_bound(self) -> None:
        queue = self.init()
        definition = queue["tasks"]["STATUS-CAPABILITY-SURFACES"]["definition"]
        self.assertEqual(definition["kind"], "agent-inspection")
        self.assertEqual(definition["domains"], ["G11", "G12"])
        self.assertEqual(
            definition["inspection_protocol"]["empty_stdout_error_code"],
            "CAPABILITY_MATRIX_EMPTY_OUTPUT",
        )

    def test_capability_inspection_persists_validator_receipts(self) -> None:
        queue = self.init()
        task_id = "STATUS-CAPABILITY-SURFACES"
        passed = {
            "schema_version": QUEUE.CAPABILITY_MATRIX_RECEIPT_SCHEMA,
            "ok": True,
            "task_id": task_id,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        completed = subprocess.CompletedProcess(
            [sys.executable], 0, json.dumps(passed).encode(), b"validator stderr",
        )
        with mock.patch.object(QUEUE, "run_capability_matrix_process", return_value=completed):
            finished = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        record = finished["tasks"][task_id]
        self.assertEqual(record["status"], "SUCCEEDED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["command_evidence"]["exit_code"], 0)
        self.assertGreater(record["command_evidence"]["stdout_bytes"], 0)
        self.assertGreater(record["command_evidence"]["stderr_bytes"], 0)

    def test_capability_inspection_empty_stdout_fails_closed(self) -> None:
        queue = self.init()
        task_id = "STATUS-CAPABILITY-SURFACES"
        completed = subprocess.CompletedProcess([sys.executable], 0, b"", b"wrapper stderr")
        with mock.patch.object(QUEUE, "run_capability_matrix_process", return_value=completed):
            failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        record = failed["tasks"][task_id]
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["command_evidence"]["exit_code"], 3)
        self.assertEqual(record["command_evidence"]["error_code"], "CAPABILITY_MATRIX_EMPTY_OUTPUT")

    def test_capability_inspection_controlled_failure_persists_receipt(self) -> None:
        queue = self.init()
        task_id = "STATUS-CAPABILITY-SURFACES"
        failed_receipt = {
            "schema_version": QUEUE.CAPABILITY_MATRIX_RECEIPT_SCHEMA,
            "ok": False,
            "task_id": task_id,
            "error_class": "validation",
            "error_code": "CAPABILITY_MATRIX_STATUS_TASK_DRIFT",
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        completed = subprocess.CompletedProcess(
            [sys.executable], 1, json.dumps(failed_receipt).encode(), b"",
        )
        with mock.patch.object(QUEUE, "run_capability_matrix_process", return_value=completed):
            failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        record = failed["tasks"][task_id]
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["command_evidence"]["exit_code"], 1)
        self.assertEqual(record["command_evidence"]["error_code"], "CAPABILITY_MATRIX_STATUS_TASK_DRIFT")

    def test_capability_inspection_timeout_persists_receipt_and_releases_lease(self) -> None:
        queue = self.init()
        task_id = "STATUS-CAPABILITY-SURFACES"
        timeout = subprocess.TimeoutExpired(
            [sys.executable], 1, output=b"partial", stderr=b"timeout",
        )
        with mock.patch.object(QUEUE, "run_capability_matrix_process", side_effect=timeout):
            failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        record = failed["tasks"][task_id]
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["command_evidence"]["exit_code"], 124)
        self.assertEqual(record["command_evidence"]["error_class"], "timeout")
        self.assertEqual(record["command_evidence"]["error_code"], "COMMAND_TIMEOUT")

    def test_result_rejects_raw_content_and_a1_mutation(self) -> None:
        queue = self.init(); task_id = "STATUS-CAPABILITY-SURFACES"
        claimed = QUEUE.claim_task(self.queue_path, task_id, "worker", 30, queue["revision"])
        for field, value in (("raw_session_content_included", True), ("runtime_mutation", True)):
            packet = result(task_id); packet[field] = value
            path = self.root / f"{field}.json"; dump(path, packet)
            with self.subTest(field=field), self.assertRaises(QUEUE.QueueError):
                QUEUE.complete_task(self.queue_path, task_id, path, claimed["revision"])

    def test_result_cannot_skip_or_bypass_command_executor(self) -> None:
        queue = self.init()
        inspection = "STATUS-CAPABILITY-SURFACES"
        claimed = QUEUE.claim_task(self.queue_path, inspection, "worker", 30, queue["revision"])
        path = self.root / "skip.json"; dump(path, result(inspection, "SKIPPED"))
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.complete_task(self.queue_path, inspection, path, claimed["revision"])
        # Use a fresh queue because the rejected completion correctly leaves
        # the original inspection lease intact.
        other = self.root / "command-queue.json"
        queue = QUEUE.init_queue(CATALOG, self.project, other, "run-command", "STATUS", None)
        task_id = "STATUS-AGENT-INTEGRITY"
        claimed = QUEUE.claim_task(other, task_id, "worker", 30, queue["revision"])
        path = self.root / "command-result.json"; dump(path, result(task_id))
        with self.assertRaisesRegex(QUEUE.QueueError, "only by execute"):
            QUEUE.complete_task(other, task_id, path, claimed["revision"])

    def test_only_optional_task_result_may_skip(self) -> None:
        required = {"definition": {"required": True, "action_class": "A1"}}
        optional = {"definition": {"required": False, "action_class": "A1"}}
        packet = result("OPTIONAL", "SKIPPED")
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.validate_result(packet, "OPTIONAL", required)
        self.assertEqual(QUEUE.validate_result(packet, "OPTIONAL", optional)["outcome"], "SKIPPED")

    def test_execute_hashes_output_without_persisting_it(self) -> None:
        queue = self.init(); task_id = "STATUS-AGENT-INTEGRITY"
        secret = "RAW-SENTINEL-MUST-NOT-PERSIST"
        probe = self.project / "probe.py"
        probe.write_text(f"import sys\nprint({secret!r})\nprint('err', file=sys.stderr)\n", encoding="utf-8")
        builder = lambda project, state: [sys.executable, str(probe)]
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS, {"validate-ceo-agent": builder}):
            finished = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        evidence = finished["tasks"][task_id]["command_evidence"]
        self.assertEqual(evidence["exit_code"], 0)
        self.assertGreater(evidence["stdout_bytes"], 0)
        self.assertRegex(evidence["stdout_sha256"], r"^[0-9a-f]{64}$")
        self.assertNotIn(secret, self.queue_path.read_text(encoding="utf-8"))

    def test_execute_lease_safely_merges_unrelated_revision(self) -> None:
        queue = self.init(); command = "STATUS-AGENT-INTEGRITY"; other = "STATUS-CAPABILITY-SURFACES"
        def concurrent_run(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess:
            current = QUEUE.load_queue(self.queue_path)
            QUEUE.claim_task(self.queue_path, other, "other-worker", 60, current["revision"])
            current = QUEUE.load_queue(self.queue_path)
            path = self.root / "other-result.json"; dump(path, result(other))
            QUEUE.complete_task(self.queue_path, other, path, current["revision"])
            return subprocess.CompletedProcess(argv, 0, b"ok\n", b"")
        import subprocess
        with mock.patch.object(QUEUE.subprocess, "run", side_effect=concurrent_run):
            finished = QUEUE.execute_task(self.queue_path, command, queue["revision"])
        self.assertEqual(finished["tasks"][command]["status"], "SUCCEEDED")
        self.assertEqual(finished["tasks"][other]["status"], "SUCCEEDED")
        self.assertEqual(finished["revision"], 4)

    def test_execute_empty_finalization_return_fails_closed_with_receipt(self) -> None:
        queue = self.init()
        task_id = "STATUS-AGENT-INTEGRITY"
        original = QUEUE.mutate_owned_lease
        calls = 0

        def empty_once(*args: object, **kwargs: object) -> tuple[dict, None]:
            nonlocal calls
            calls += 1
            if calls == 1:
                return {}, None
            return original(*args, **kwargs)

        with mock.patch.object(QUEUE, "mutate_owned_lease", side_effect=empty_once):
            failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])

        record = failed["tasks"][task_id]
        self.assertEqual(calls, 2)
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["result"]["outcome"], "FAILED")
        self.assertEqual(record["command_evidence"]["error_class"], "validator")
        self.assertEqual(record["command_evidence"]["error_code"], "COMMAND_FINALIZATION_INVALID")
        self.assertNotIn("argv", record["command_evidence"])
        self.assertEqual(record["command_evidence"]["stdout_bytes"], 0)
        self.assertEqual(record["command_evidence"]["stderr_bytes"], 0)
        self.assertEqual(QUEUE.load_queue(self.queue_path)["tasks"][task_id]["lease"], None)

    def test_execute_exception_or_empty_command_result_fails_closed(self) -> None:
        for mode in ("raises", "empty"):
            with self.subTest(mode=mode):
                if self.queue_path.exists():
                    self.queue_path.unlink()
                queue = self.init()
                task_id = "STATUS-AGENT-INTEGRITY"
                run = (
                    mock.patch.object(QUEUE.subprocess, "run", side_effect=RuntimeError("synthetic"))
                    if mode == "raises"
                    else mock.patch.object(QUEUE.subprocess, "run", return_value=None)
                )
                with run:
                    failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])

                record = failed["tasks"][task_id]
                self.assertEqual(record["status"], "FAILED")
                self.assertIsNone(record["lease"])
                self.assertEqual(record["result"]["outcome"], "FAILED")
                self.assertEqual(record["command_evidence"]["error_class"], "internal")
                self.assertEqual(record["command_evidence"]["error_code"], "COMMAND_INTERNAL_ERROR")
                self.assertNotIn("argv", record["command_evidence"])

    def test_collector_exit_one_records_manual_check_and_audit_remains_reachable(self) -> None:
        catalog_value = json.loads(CATALOG.read_text(encoding="utf-8"))
        collector = next(item for item in catalog_value["tasks"] if item["id"] == "STATUS-AGENT-INTEGRITY")
        collector["command_semantics"] = "collector"
        collector["accepted_exit_codes"] = [0, 1]
        catalog_dir = self.root / "contracts"
        catalog_dir.mkdir()
        catalog = catalog_dir / "collector-catalog.json"; dump(catalog, catalog_value)
        (catalog_dir / REGISTRY.name).write_bytes(REGISTRY.read_bytes())
        queue_path = self.root / "collector-queue.json"
        audit = self.root / "PAISHU-Codex-Global-Audit-20260718-203000"
        queue = QUEUE.init_queue(catalog, self.project, queue_path, "run-collector", "AUDIT", audit)
        builder = lambda p, q: [sys.executable, "-c", "pass"]
        patch_map = {name: builder for name in QUEUE.HANDLER_BUILDERS}
        patch_map["validate-ceo-agent"] = lambda p, q: [sys.executable, "-c", "raise SystemExit(1)"]
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS, patch_map):
            queue = QUEUE.execute_task(queue_path, "STATUS-AGENT-INTEGRITY", queue["revision"])
            record = queue["tasks"]["STATUS-AGENT-INTEGRITY"]
            self.assertEqual(record["status"], "MANUAL_CHECK")
            self.assertEqual(record["command_evidence"]["exit_code"], 1)
            self.assertTrue(record["command_evidence"]["finding_signal"])
            self.assertTrue(QUEUE.validate_queue_data(queue, path=queue_path)["ok"])
            pseudo_success = json.loads(json.dumps(queue))
            pseudo = pseudo_success["tasks"]["STATUS-AGENT-INTEGRITY"]
            pseudo["status"] = "SUCCEEDED"
            pseudo["result"]["outcome"] = "SUCCEEDED"
            with self.assertRaisesRegex(QUEUE.QueueError, "successful command has nonzero exit code"):
                QUEUE.validate_queue_data(pseudo_success, path=queue_path)
            dump(queue_path, pseudo_success)
            stderr = io.StringIO()
            relative_queue = os.path.relpath(queue_path, Path.cwd())
            self.assertFalse(Path(relative_queue).is_absolute())
            with mock.patch("sys.stderr", stderr):
                self.assertEqual(
                    QUEUE.main(["validate-queue", "--queue", relative_queue]),
                    2,
                )
            self.assertEqual(
                json.loads(stderr.getvalue())["error_code"],
                "QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS",
            )
            dump(queue_path, queue)
            self.assertEqual(
                QUEUE.classify_queue_validation_error(
                    QUEUE.QueueError("successful command has nonzero exit code: STATUS-AGENT-INTEGRITY")
                ),
                ("validation", "QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS"),
            )
            receipt = QUEUE.error_receipt(
                argparse.Namespace(command="validate-queue"),
                QUEUE.QueueError("successful command has nonzero exit code: STATUS-AGENT-INTEGRITY"),
            )
            self.assertEqual(receipt["error_code"], "QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS")
            # Complete the remaining STATUS prefix synthetically. Command
            # handlers remain allowlisted; implementations are isolated from
            # project-wide audits for this queue-only test.
            while True:
                queue = QUEUE.load_queue(queue_path)
                if queue["tasks"]["AUDIT-PREFLIGHT"]["status"] == "READY":
                    break
                ready = [item["task_id"] for item in QUEUE.next_tasks(queue) if item["status"] == "READY"]
                self.assertTrue(ready)
                task_id = ready[0]
                if queue["tasks"][task_id]["definition"]["kind"] == "command":
                    QUEUE.execute_task(queue_path, task_id, queue["revision"])
                else:
                    QUEUE.claim_task(queue_path, task_id, "worker", 30, queue["revision"])
                    queue = QUEUE.load_queue(queue_path); result_path = self.root / "collector-result.json"; dump(result_path, result(task_id))
                    QUEUE.complete_task(queue_path, task_id, result_path, queue["revision"])
            self.assertEqual(queue["tasks"]["AUDIT-PREFLIGHT"]["status"], "READY")

    def test_cli_relative_path_reports_nonzero_pseudosuccess(self) -> None:
        queue_path = self.root / "cli-pseudosuccess.json"
        queue = QUEUE.init_queue(
            CATALOG, self.project, queue_path, "run-cli-pseudosuccess", "STATUS", None,
        )
        task_id = "STATUS-RUNTIME-VERSION"
        record = queue["tasks"][task_id]
        empty_hash = QUEUE.sha256_bytes(b"")
        record["status"] = "SUCCEEDED"
        record["attempts"] = 1
        record["lease"] = None
        record["command_evidence"] = {
            "handler": record["definition"]["handler"],
            "exit_code": 1,
            "stdout_bytes": 0,
            "stderr_bytes": 0,
            "stdout_sha256": empty_hash,
            "stderr_sha256": empty_hash,
            "argv": QUEUE.handler_argv(queue, task_id),
            "finding_signal": True,
        }
        record["result"] = {
            "schema_version": QUEUE.RESULT_SCHEMA,
            "task_id": task_id,
            "outcome": "SUCCEEDED",
            "redacted_summary": "Synthetic nonzero pseudo-success receipt.",
            "evidence_refs": [],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        QUEUE.append_event(
            queue, "COMMAND_COMPLETED", task_id,
            f"handler={record['definition']['handler']}; exit_code=1; outcome=SUCCEEDED",
        )
        QUEUE.refresh(queue)
        QUEUE.atomic_write(queue_path, queue)
        before = queue_path.read_bytes()
        relative_queue = os.path.relpath(queue_path, Path.cwd())
        completed = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT), "validate-queue",
                "--queue", relative_queue,
            ],
            cwd=Path.cwd(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 2)
        self.assertEqual(
            json.loads(completed.stderr)["error_code"],
            "QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS",
        )
        self.assertEqual(queue_path.read_bytes(), before)

    def test_catalog_hash_drift_blocks_queue(self) -> None:
        catalog_dir = self.root / "contracts"
        catalog_dir.mkdir()
        copied = catalog_dir / "catalog.json"
        copied.write_text(CATALOG.read_text(encoding="utf-8"), encoding="utf-8")
        (catalog_dir / REGISTRY.name).write_bytes(REGISTRY.read_bytes())
        QUEUE.init_queue(copied, self.project, self.queue_path, "run-drift", "STATUS", None)
        payload = json.loads(copied.read_text(encoding="utf-8")); payload["queue_name"] = "STATUS-AUDIT-REMEDIATE-DRIFT"; dump(copied, payload)
        with self.assertRaisesRegex(QUEUE.QueueError, "catalog hash drift"):
            QUEUE.load_queue(self.queue_path)

    def test_expired_lease_reconciles_then_exhaustion_blocks(self) -> None:
        queue = self.init(); task_id = "STATUS-CAPABILITY-SURFACES"
        claimed = QUEUE.claim_task(self.queue_path, task_id, "worker", 30, queue["revision"])
        claimed["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        QUEUE.atomic_write(self.queue_path, claimed)
        reconciled = QUEUE.reconcile(self.queue_path, claimed["revision"], dt.datetime.now(dt.timezone.utc))
        self.assertEqual(reconciled["tasks"][task_id]["status"], "READY")
        claimed = QUEUE.claim_task(self.queue_path, task_id, "worker", 30, reconciled["revision"])
        claimed["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        QUEUE.atomic_write(self.queue_path, claimed)
        reconciled = QUEUE.reconcile(self.queue_path, claimed["revision"], dt.datetime.now(dt.timezone.utc))
        self.assertEqual(reconciled["tasks"][task_id]["status"], "BLOCKED")

    def test_retry_and_cancel(self) -> None:
        queue = self.init(); task_id = "STATUS-CAPABILITY-SURFACES"
        QUEUE.claim_task(self.queue_path, task_id, "worker", 30, queue["revision"])
        current = QUEUE.load_queue(self.queue_path); packet = self.root / "failed.json"; dump(packet, result(task_id, "FAILED"))
        failed = QUEUE.complete_task(self.queue_path, task_id, packet, current["revision"])
        retried = QUEUE.retry_task(self.queue_path, task_id, failed["revision"])
        self.assertEqual(retried["tasks"][task_id]["status"], "READY")
        cancelled = QUEUE.cancel(self.queue_path, retried["revision"], task_id)
        self.assertEqual(cancelled["tasks"][task_id]["status"], "CANCELLED")

    def test_retry_unblocks_transitive_dependency_failures(self) -> None:
        queue = self.init()
        task_id = "STATUS-AGENT-INTEGRITY"
        builder = lambda project, state: [sys.executable, "-c", "raise SystemExit(2)"]
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS, {"validate-ceo-agent": builder}):
            failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        self.assertEqual(failed["tasks"][task_id]["status"], "FAILED")
        self.assertEqual(
            failed["tasks"]["STATUS-AUTHORITY-DRIFT-FRESHNESS"]["status"],
            "BLOCKED",
        )
        self.assertEqual(failed["tasks"]["STATUS-NEXT-TASK"]["status"], "BLOCKED")

        retried = QUEUE.retry_task(self.queue_path, task_id, failed["revision"])
        self.assertEqual(retried["tasks"][task_id]["status"], "READY")
        self.assertEqual(
            retried["tasks"]["STATUS-AUTHORITY-DRIFT-FRESHNESS"]["status"],
            "PENDING",
        )
        self.assertEqual(retried["tasks"]["STATUS-NEXT-TASK"]["status"], "PENDING")

    def test_retry_rewinds_promoted_closeout_stage_after_verify_failure(self) -> None:
        queue = {
            "target_mode": "REMEDIATE",
            "continuation": {"source": "synthetic"},
            "current_stage": "VERIFY",
            "revision": 100,
            "stage_history": [
                {"stage": "STATUS", "entered_at": "t", "revision": 1},
                {"stage": "AUDIT", "entered_at": "t", "revision": 2},
                {"stage": "CLOSEOUT", "entered_at": "t", "revision": 3},
                {"stage": "REMEDIATE", "entered_at": "t", "revision": 4},
                {"stage": "VERIFY", "entered_at": "t", "revision": 5},
                {"stage": "CLOSEOUT", "entered_at": "t", "revision": 6},
            ],
        }
        crossed = QUEUE.record_stage_progression(queue, "CLOSEOUT", "now")
        self.assertEqual(crossed, 0)
        self.assertEqual(
            [entry["stage"] for entry in queue["stage_history"]],
            ["STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE", "VERIFY"],
        )

    def test_promoted_forward_closeout_does_not_rewind_to_audit_closeout(self) -> None:
        queue = {
            "target_mode": "REMEDIATE",
            "continuation": {"source": "synthetic"},
            "current_stage": "CLOSEOUT",
            "revision": 100,
            "stage_history": [
                {"stage": "STATUS", "entered_at": "t", "revision": 1},
                {"stage": "AUDIT", "entered_at": "t", "revision": 2},
                {"stage": "CLOSEOUT", "entered_at": "t", "revision": 3},
                {"stage": "REMEDIATE", "entered_at": "t", "revision": 4},
            ],
        }
        crossed = QUEUE.record_stage_progression(queue, "REMEDIATE", "now")
        self.assertEqual(crossed, 2)
        self.assertEqual(
            [entry["stage"] for entry in queue["stage_history"]],
            ["STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE", "VERIFY", "CLOSEOUT"],
        )

    def test_global_cancel_is_terminal_and_durable(self) -> None:
        queue = self.init()
        cancelled = QUEUE.cancel(self.queue_path, queue["revision"])
        self.assertEqual(cancelled["state"], "CANCELLED")
        self.assertTrue(all(record["status"] in QUEUE.TERMINAL for record in cancelled["tasks"].values()))
        self.assertEqual(QUEUE.load_queue(self.queue_path)["state"], "CANCELLED")

    def test_successor_from_terminated_restarts_status_audit_without_carryover(self) -> None:
        predecessor = self.supersede_status_queue()
        predecessor_bytes = self.queue_path.read_bytes()
        successor_path = self.root / "successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120000"

        successor = QUEUE.successor_from_terminated(
            self.queue_path, CATALOG, self.project, successor_path,
            "run-successor", audit_directory,
        )

        self.assertEqual(successor["queue_id"], predecessor["queue_id"])
        self.assertEqual(successor["run_id"], "run-successor")
        self.assertEqual(successor["target_mode"], "AUDIT")
        self.assertEqual(successor["revision"], 0)
        self.assertEqual(successor["current_stage"], "STATUS")
        self.assertEqual(successor["state"], "RUNNING")
        self.assertEqual(successor["predecessor"]["predecessor_queue_path"], str(self.queue_path))
        self.assertEqual(successor["predecessor"]["predecessor_queue_sha256"], QUEUE.sha256_file(self.queue_path))
        self.assertEqual(successor["predecessor"]["predecessor_revision"], predecessor["revision"])
        self.assertEqual(successor["predecessor"]["termination_marker"], predecessor["termination"])
        self.assertEqual(successor["events"][0]["event"], QUEUE.SUCCESSOR_EVENT)
        self.assertEqual(self.queue_path.read_bytes(), predecessor_bytes)
        self.assertTrue(QUEUE.validate_queue_data(successor, path=successor_path)["ok"])
        self.assertIsNone(successor["plan_digest"])
        self.assertIsNone(successor["target_bindings_digest"])
        self.assertEqual(successor["phase_slice_bindings"], [])
        for task_id, record in successor["tasks"].items():
            self.assertIsNone(record["approval"])
            self.assertIsNone(record["lease"])
            self.assertIsNone(record["result"])
            self.assertIsNone(record["command_evidence"])
            self.assertEqual(record["attempts"], 0)
            self.assertEqual(
                record["status"],
                "SUCCEEDED" if task_id == "QUEUE-INIT" else "READY"
                if record["definition"]["depends_on"] == ["QUEUE-INIT"] else "PENDING",
            )

    def test_successor_reaches_remediate_only_after_bound_continuation(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            predecessor = self.supersede_status_queue()
            successor_path = self.root / "successor-continuation.json"
            successor = QUEUE.successor_from_terminated(
                self.queue_path,
                CATALOG,
                self.project,
                successor_path,
                "run-successor-continuation",
                self.root / "PAISHU-Codex-Global-Audit-20260726-120001",
            )
            self.assertEqual(successor["target_mode"], "AUDIT")
            self.assertEqual(successor["predecessor"]["predecessor_revision"], predecessor["revision"])

            unmarked = json.loads(json.dumps(successor))
            unmarked["target_mode"] = "REMEDIATE"
            unmarked["post_audit_directory"] = str(
                self.root / "PAISHU-Codex-Global-Audit-20260726-120002"
            )
            with self.assertRaisesRegex(
                QUEUE.QueueError,
                "successor REMEDIATE Queue requires a continuation marker",
            ):
                QUEUE.validate_queue_data(unmarked)

            successor = self.complete_audit_queue(
                queue=successor,
                queue_path=successor_path,
            )
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260726-120003"
            frozen = successor_path.read_bytes()
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    successor_path,
                    post_audit,
                    self.root / "missing-continuation-authorization.json",
                    successor["revision"],
                )
            self.assertEqual(successor_path.read_bytes(), frozen)
            self.assertFalse(post_audit.exists())

            authorization = self.continuation_authorization(successor, post_audit)
            continued = QUEUE.continue_to_remediate(
                successor_path, post_audit, authorization, successor["revision"],
            )
            self.assertEqual(continued["target_mode"], "REMEDIATE")
            self.assertEqual(continued["continuation"]["source_target_mode"], "AUDIT")
            self.assertTrue(QUEUE.validate_queue_data(continued, path=successor_path)["ok"])

            predecessor_drift = json.loads(json.dumps(continued))
            predecessor_drift["predecessor"]["predecessor_revision"] += 1
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_queue_data(predecessor_drift)

            catalog_drift = json.loads(json.dumps(continued))
            catalog_drift["continuation"]["catalog_sha256"] = "0" * 64
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_queue_data(catalog_drift)

    def test_successor_from_terminated_runs_status_before_audit(self) -> None:
        self.supersede_status_queue()
        successor_path = self.root / "successor-status-audit.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120003"
        successor = QUEUE.successor_from_terminated(
            self.queue_path, CATALOG, self.project, successor_path,
            "run-successor-status-audit", audit_directory,
        )

        first_status_handler = "STATUS-AGENT-INTEGRITY"
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        builders = {name: builder for name in QUEUE.HANDLER_BUILDERS}
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS, builders):
            successor = QUEUE.execute_task(
                successor_path, first_status_handler, successor["revision"],
            )
            self.assertEqual(successor["current_stage"], "STATUS")
            self.assertEqual(successor["tasks"][first_status_handler]["status"], "SUCCEEDED")

            while successor["current_stage"] == "STATUS":
                ready = [
                    item["task_id"] for item in QUEUE.next_tasks(successor)
                    if item["status"] == "READY"
                    and successor["tasks"][item["task_id"]]["definition"]["stage"] == "STATUS"
                ]
                self.assertTrue(ready, "STATUS prefix stalled before AUDIT")
                task_id = ready[0]
                record = successor["tasks"][task_id]
                if record["definition"]["kind"] == "command":
                    successor = QUEUE.execute_task(
                        successor_path, task_id, successor["revision"],
                    )
                    continue
                successor = QUEUE.claim_task(
                    successor_path, task_id, "successor-test", 60, successor["revision"],
                )
                packet = self.root / f"{task_id}.json"
                dump(packet, result(task_id))
                successor = QUEUE.complete_task(
                    successor_path, task_id, packet, successor["revision"],
                )

            self.assertEqual(successor["current_stage"], "AUDIT")
            self.assertIn(
                "AUDIT-PREFLIGHT",
                [item["task_id"] for item in QUEUE.next_tasks(successor)],
            )
            self.assertTrue(QUEUE.validate_queue_data(successor, path=successor_path)["ok"])

    def test_successor_from_terminated_cli_uses_the_official_entrypoint(self) -> None:
        predecessor = self.supersede_status_queue()
        successor_path = self.root / "cli-successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120002"
        stdout = io.StringIO()
        with mock.patch("sys.stdout", stdout):
            status = QUEUE.main([
                "successor-from-terminated", "--predecessor", str(self.queue_path),
                "--catalog", str(CATALOG), "--project-root", str(self.project),
                "--output", str(successor_path), "--run-id", "run-cli-successor",
                "--audit-directory", str(audit_directory), "--summary",
            ])
        self.assertEqual(status, 0)
        receipt = json.loads(stdout.getvalue())
        self.assertEqual(receipt["operation"], "successor-from-terminated")
        self.assertEqual(receipt["queue_id"], predecessor["queue_id"])
        self.assertEqual(QUEUE.load_queue(successor_path)["target_mode"], "AUDIT")

    def test_successor_from_complete_audit_preserves_source_and_binds_lineage(self) -> None:
        predecessor = self.complete_audit_queue()
        predecessor_bytes = self.queue_path.read_bytes()
        successor_path = self.root / "complete-audit-successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120020"

        successor = QUEUE.successor_from_complete_audit(
            self.queue_path, CATALOG, self.project, successor_path,
            "run-complete-audit-successor", audit_directory,
        )

        link = successor["predecessor"]
        self.assertEqual(link["schema_version"], QUEUE.COMPLETE_AUDIT_SUCCESSOR_LINK_SCHEMA)
        self.assertEqual(link["predecessor_queue_sha256"], QUEUE.sha256_file(self.queue_path))
        self.assertEqual(link["predecessor_revision"], predecessor["revision"])
        self.assertEqual(link["predecessor_audit_lineage"], predecessor["audit_lineage"])
        self.assertEqual(link["predecessor_finding_snapshot_sha256"], predecessor["finding_snapshot_sha256"])
        self.assertEqual(successor["queue_id"], predecessor["queue_id"])
        self.assertEqual(successor["run_id"], "run-complete-audit-successor")
        self.assertEqual(successor["target_mode"], "AUDIT")
        self.assertEqual(successor["revision"], 0)
        self.assertEqual(successor["events"][0]["event"], QUEUE.COMPLETE_AUDIT_SUCCESSOR_EVENT)
        self.assertEqual(self.queue_path.read_bytes(), predecessor_bytes)
        self.assertTrue(QUEUE.validate_queue_data(successor, path=successor_path)["ok"])

    def test_terminal_complete_audit_successor_accepts_its_bound_historical_engine(self) -> None:
        predecessor = self.complete_audit_queue()
        successor_path = self.root / "complete-audit-terminal-historical-engine.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120023"
        successor = QUEUE.successor_from_complete_audit(
            self.queue_path, CATALOG, self.project, successor_path,
            "run-complete-audit-terminal-historical-engine", audit_directory,
        )
        bound_engine = successor["predecessor"]["successor_engine_sha256"]
        evolved_engine = "a" * 64
        self.assertNotEqual(bound_engine, evolved_engine)

        # Active validation remains bound to the current engine after evolution.
        with mock.patch.object(QUEUE, "engine_sha256", return_value=evolved_engine):
            with self.assertRaisesRegex(
                QUEUE.QueueError, "complete-audit successor identity binding drifted",
            ):
                QUEUE.validate_queue_data(successor, path=successor_path)

            # Only the terminal supersede/cancel source path may validate the
            # frozen identity carried by the immutable successor link.
            QUEUE.validate_queue_termination_source(successor, successor_path)

            invalid = json.loads(json.dumps(successor))
            invalid["predecessor"]["successor_engine_sha256"] = "not-a-sha256"
            with self.assertRaisesRegex(QUEUE.QueueError, "successor engine override"):
                QUEUE.validate_queue_termination_source(invalid, successor_path)

            # The same bounded historical identity is used by terminal
            # publication.  It does not rehabilitate the active form above.
            QUEUE._termination_marker(
                successor, successor_path, QUEUE.sha256_file(successor_path),
                disposition="superseded",
                reason_code="test-terminal-engine-history",
                authorization_sha256="b" * 64,
                approval_evidence_sha256="c" * 64,
                preserved_successful_result_hashes=QUEUE.successful_result_hashes(successor),
            )
            published = QUEUE._write_terminated_queue(successor_path, successor)
            self.assertEqual(published["state"], "CANCELLED")
            fresh_path = self.root / "fresh-from-terminal-historical-engine.json"
            fresh_audit = self.root / "PAISHU-Codex-Global-Audit-20260726-120024"
            fresh = QUEUE.successor_from_terminated(
                successor_path, CATALOG, self.project, fresh_path,
                "run-fresh-from-terminal-historical-engine", fresh_audit,
            )
            self.assertEqual(fresh["target_mode"], "AUDIT")
            self.assertEqual(fresh["predecessor"]["predecessor_queue_path"], str(successor_path))

    def test_successor_from_complete_audit_rejects_incomplete_or_nonnew_targets(self) -> None:
        source = self.init("AUDIT")
        source_bytes = self.queue_path.read_bytes()
        successor_path = self.root / "rejected-complete-audit-successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120021"
        with self.assertRaisesRegex(QUEUE.QueueError, "immutable COMPLETE AUDIT/CLOSEOUT source"):
            QUEUE.successor_from_complete_audit(
                self.queue_path, CATALOG, self.project, successor_path,
                "run-incomplete-audit-successor", audit_directory,
            )
        self.assertEqual(self.queue_path.read_bytes(), source_bytes)
        self.assertFalse(successor_path.exists())

        source = self.complete_audit_queue(queue=source, queue_path=self.queue_path)
        audit_directory.mkdir()
        with self.assertRaisesRegex(QUEUE.QueueError, "audit directory must be an absent canonical path"):
            QUEUE.successor_from_complete_audit(
                self.queue_path, CATALOG, self.project, successor_path,
                "run-existing-audit-directory", audit_directory,
            )
        self.assertEqual(QUEUE.load_queue(self.queue_path)["revision"], source["revision"])
        self.assertFalse(successor_path.exists())

    def test_successor_from_complete_audit_cli_uses_the_official_entrypoint(self) -> None:
        predecessor = self.complete_audit_queue()
        successor_path = self.root / "cli-complete-audit-successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120022"
        stdout = io.StringIO()
        with mock.patch("sys.stdout", stdout):
            status = QUEUE.main([
                "successor-from-complete-audit", "--predecessor", str(self.queue_path),
                "--catalog", str(CATALOG), "--project-root", str(self.project),
                "--output", str(successor_path), "--run-id", "run-cli-complete-audit-successor",
                "--audit-directory", str(audit_directory), "--summary",
            ])
        self.assertEqual(status, 0)
        receipt = json.loads(stdout.getvalue())
        self.assertEqual(receipt["operation"], "successor-from-complete-audit")
        self.assertEqual(receipt["queue_id"], predecessor["queue_id"])
        self.assertEqual(QUEUE.load_queue(successor_path)["target_mode"], "AUDIT")

    def test_catalog_drift_successor_termination_is_hash_bound_and_restartable(self) -> None:
        self.supersede_status_queue()
        contracts = self.root / "contracts"; contracts.mkdir()
        catalog = contracts / "executable-task-catalog.json"
        registry = contracts / "internal-capability-registry.json"
        shutil.copy2(CATALOG, catalog); shutil.copy2(REGISTRY, registry)
        successor_path = self.root / "catalog-drift-successor.json"
        successor = QUEUE.successor_from_terminated(
            self.queue_path, catalog, self.project, successor_path,
            "run-catalog-drift", self.root / "PAISHU-Codex-Global-Audit-20260726-130000",
        )
        catalog.write_text(catalog.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        bindings = QUEUE.catalog_drift_successor_termination_bindings(successor, successor_path)
        summary = "Synthetic catalog-drift successor-only terminal authorization."
        authorization = {
            "schema_version": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_SCHEMA,
            "operation": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_OPERATION,
            "decision": "approved", "approver": "rule-governor-test",
            "rationale": "Catalog changed after successor initialization.",
            **bindings, "approval_evidence_summary": summary,
            "approval_evidence_sha256": hashlib.sha256(summary.encode()).hexdigest(),
            "issued_at": QUEUE.now(), "expires_on_drift": True,
            "external_side_effect": False, "data_leaves_device": False,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        authorization_path = self.root / "catalog-drift-authorization.json"
        dump(authorization_path, authorization); authorization_path.chmod(0o600)
        terminated = QUEUE.terminate_catalog_drift_successor(
            successor_path, authorization_path, successor["revision"],
            QUEUE.sha256_file(successor_path),
        )
        self.assertEqual(terminated["state"], "CANCELLED")
        self.assertEqual(terminated["termination"]["disposition"], "superseded")
        self.assertEqual(terminated["termination"]["reason_code"], "catalog-drift-successor")
        self.assertTrue(all(record["status"] in QUEUE.TERMINAL and record["lease"] is None for record in terminated["tasks"].values()))

        restarted = QUEUE.successor_from_terminated(
            successor_path, catalog, self.project, self.root / "catalog-drift-restarted.json",
            "run-catalog-drift-restarted", self.root / "PAISHU-Codex-Global-Audit-20260726-130001",
        )
        self.assertEqual(restarted["revision"], 0)
        self.assertTrue(all(record["result"] is None and record["approval"] is None for record in restarted["tasks"].values()))

    def test_catalog_drift_successor_chain_uses_terminal_marker_history(self) -> None:
        self.supersede_status_queue()
        contracts = self.root / "contracts"; contracts.mkdir()
        catalog = contracts / "executable-task-catalog.json"
        registry = contracts / "internal-capability-registry.json"
        shutil.copy2(CATALOG, catalog); shutil.copy2(REGISTRY, registry)

        first_path = self.root / "catalog-drift-chain-first.json"
        first = QUEUE.successor_from_terminated(
            self.queue_path, catalog, self.project, first_path,
            "run-catalog-drift-chain-first",
            self.root / "PAISHU-Codex-Global-Audit-20260726-130010",
        )
        catalog.write_text(catalog.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        first_bindings = QUEUE.catalog_drift_successor_termination_bindings(first, first_path)
        first_summary = "Synthetic first catalog-drift chain authorization."
        first_authorization = {
            "schema_version": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_SCHEMA,
            "operation": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_OPERATION,
            "decision": "approved", "approver": "rule-governor-test",
            "rationale": "Seal the first drifted successor.",
            **first_bindings, "approval_evidence_summary": first_summary,
            "approval_evidence_sha256": hashlib.sha256(first_summary.encode()).hexdigest(),
            "issued_at": QUEUE.now(), "expires_on_drift": True,
            "external_side_effect": False, "data_leaves_device": False,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        first_authorization_path = self.root / "catalog-drift-chain-first-authorization.json"
        dump(first_authorization_path, first_authorization); first_authorization_path.chmod(0o600)
        first = QUEUE.terminate_catalog_drift_successor(
            first_path, first_authorization_path, first["revision"],
            QUEUE.sha256_file(first_path),
        )

        second_path = self.root / "catalog-drift-chain-second.json"
        second = QUEUE.successor_from_terminated(
            first_path, catalog, self.project, second_path,
            "run-catalog-drift-chain-second",
            self.root / "PAISHU-Codex-Global-Audit-20260726-130011",
        )
        catalog.write_text(catalog.read_text(encoding="utf-8") + "\n", encoding="utf-8")

        original_link = json.loads(json.dumps(second["predecessor"]))
        original_event_detail = second["events"][0]["detail"]
        missing_marker_path = self.root / "catalog-drift-chain-missing-marker.json"
        missing_marker = json.loads(first_path.read_text(encoding="utf-8"))
        missing_marker.pop("termination")
        dump(missing_marker_path, missing_marker); missing_marker_path.chmod(0o600)
        second["predecessor"]["predecessor_queue_path"] = str(missing_marker_path)
        second["predecessor"]["predecessor_queue_sha256"] = QUEUE.sha256_file(missing_marker_path)
        second["predecessor"]["termination_marker"]["queue_path"] = str(missing_marker_path)
        second["events"][0]["detail"] = QUEUE.successor_link_detail(second["predecessor"])
        with self.assertRaisesRegex(QUEUE.QueueError, "terminal marker"):
            QUEUE.catalog_drift_successor_termination_bindings(second, second_path)
        second["predecessor"] = original_link
        second["events"][0]["detail"] = original_event_detail

        second_bindings = QUEUE.catalog_drift_successor_termination_bindings(second, second_path)
        second_summary = "Synthetic second catalog-drift chain authorization."
        second_authorization = {
            "schema_version": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_SCHEMA,
            "operation": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_OPERATION,
            "decision": "approved", "approver": "rule-governor-test",
            "rationale": "Seal the chained drifted successor.",
            **second_bindings, "approval_evidence_summary": second_summary,
            "approval_evidence_sha256": hashlib.sha256(second_summary.encode()).hexdigest(),
            "issued_at": QUEUE.now(), "expires_on_drift": True,
            "external_side_effect": False, "data_leaves_device": False,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        second_authorization_path = self.root / "catalog-drift-chain-second-authorization.json"
        dump(second_authorization_path, second_authorization); second_authorization_path.chmod(0o600)
        terminated = QUEUE.terminate_catalog_drift_successor(
            second_path, second_authorization_path, second["revision"],
            QUEUE.sha256_file(second_path),
        )
        self.assertEqual(terminated["state"], "CANCELLED")
        self.assertEqual(terminated["termination"]["disposition"], "superseded")
        self.assertEqual(terminated["termination"]["reason_code"], "catalog-drift-successor")
        self.assertEqual(
            terminated["predecessor"]["termination_marker"]["authorization_sha256"],
            first["termination"]["authorization_sha256"],
        )
        self.assertTrue(all(
            record["lease"] is None
            and (record["result"] is None or record["result"]["runtime_mutation"] is False)
            for record in terminated["tasks"].values()
        ))

    def test_catalog_drift_successor_termination_rejects_ordinary_mutating_and_leased_queues(self) -> None:
        ordinary = self.init()
        catalog = CATALOG
        with self.assertRaisesRegex(QUEUE.QueueError, "ordinary Queue"):
            QUEUE.catalog_drift_successor_termination_bindings(ordinary, self.queue_path)
        self.queue_path.unlink()

        self.supersede_status_queue()
        contracts = self.root / "contracts"; contracts.mkdir()
        catalog = contracts / "executable-task-catalog.json"
        registry = contracts / "internal-capability-registry.json"
        shutil.copy2(CATALOG, catalog); shutil.copy2(REGISTRY, registry)
        successor_path = self.root / "candidate-successor.json"
        successor = QUEUE.successor_from_terminated(
            self.queue_path, catalog, self.project, successor_path,
            "run-candidate-successor", self.root / "PAISHU-Codex-Global-Audit-20260726-130002",
        )
        with self.assertRaisesRegex(QUEUE.QueueError, "hash mismatch"):
            QUEUE.catalog_drift_successor_termination_bindings(successor, successor_path)
        task_id = "STATUS-CAPABILITY-SURFACES"
        capability_script = self.root / "scripts/validate_capability_matrix.py"
        capability_script.parent.mkdir(parents=True, exist_ok=True)
        capability_script.write_text("# inert capability fixture\n", encoding="utf-8")
        receipt = {
            "schema_version": QUEUE.CAPABILITY_MATRIX_RECEIPT_SCHEMA,
            "ok": True, "task_id": task_id, "sensitive_data_included": False,
            "raw_session_content_included": False, "runtime_mutation": False,
        }
        completed = subprocess.CompletedProcess([sys.executable], 0, json.dumps(receipt).encode(), b"")
        with mock.patch.object(QUEUE, "run_capability_matrix_process", return_value=completed):
            successor = QUEUE.execute_task(successor_path, task_id, successor["revision"])
        catalog.write_text(catalog.read_text(encoding="utf-8") + "\n", encoding="utf-8")

        successor["tasks"][task_id]["result"]["runtime_mutation"] = True
        with self.assertRaisesRegex(QUEUE.QueueError, "Runtime mutation"):
            QUEUE.catalog_drift_successor_termination_bindings(successor, successor_path)
        successor["tasks"][task_id]["result"]["runtime_mutation"] = False
        successor["tasks"]["STATUS-AGENT-INTEGRITY"]["lease"] = {"token": "lease", "expires_at": "2099-01-01T00:00:00+00:00", "worker": "test"}
        with self.assertRaisesRegex(QUEUE.QueueError, "lease"):
            QUEUE.catalog_drift_successor_termination_bindings(successor, successor_path)

    def test_catalog_drift_receipts_admit_only_settled_manifest_and_exact_g15_current_slice(self) -> None:
        root = self.project
        targets = [str((root / relative).resolve()) for relative in QUEUE.CURRENT_PACKAGE_TARGETS]
        manifest_id = "REMEDIATE-REFRESH-MANIFESTS"
        slice_id = "REMEDIATE-SLICE-0123456789abcdef"
        verification = [
            f"{label}:{'a' * 64}" for label in sorted({
                "zip-sha256", "zip-sidecar-sha256", "installer-sha256",
                "installer-sidecar-sha256", "prompt-sha256", "prompt-sidecar-sha256",
            })
        ]
        queue = {
            "project_root": str(root),
            "tasks": {
                manifest_id: {
                    "status": "SUCCEEDED", "lease": None,
                    "definition": {"id": manifest_id, "kind": "command", "handler": "generate-runtime-governance-manifests"},
                    "result": result(manifest_id, mutation=True),
                },
                slice_id: {
                    "status": "SUCCEEDED", "lease": None,
                    "definition": {
                        "id": slice_id, "kind": "finding-remediation-slice", "action_class": "A4",
                        "phase_slice_binding": {
                            "phase": "A4", "user_action_class": "A2",
                            "parent_finding_id": "G15-CURRENT-PACKAGE-FRESHNESS",
                            "target_realpaths": targets,
                        },
                    },
                    "result": {**result(slice_id, mutation=True), "verification_evidence": verification},
                },
            },
        }
        self.assertEqual(len(QUEUE.catalog_drift_receipt_hashes(queue)), 2)
        mutations = (
            lambda q: q["tasks"][slice_id]["definition"]["phase_slice_binding"]["target_realpaths"].append("/tmp/extra"),
            lambda q: q["tasks"][slice_id]["definition"]["phase_slice_binding"].__setitem__("parent_finding_id", "G14-OTHER"),
            lambda q: q["tasks"][slice_id]["result"].pop("verification_evidence"),
            lambda q: q["tasks"][slice_id].__setitem__("lease", {"token": "active"}),
        )
        for mutate in mutations:
            rejected = json.loads(json.dumps(queue))
            mutate(rejected)
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.catalog_drift_receipt_hashes(rejected)

    def test_successor_from_terminated_rejects_nonterminal_invalid_and_non_superseded_sources(self) -> None:
        ordinary = self.init()
        output = self.root / "rejected-successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120001"
        ordinary_bytes = self.queue_path.read_bytes()
        with self.assertRaisesRegex(QUEUE.QueueError, "superseded terminal Queue"):
            QUEUE.successor_from_terminated(
                self.queue_path, CATALOG, self.project, output,
                "run-successor", audit_directory,
            )
        self.assertEqual(self.queue_path.read_bytes(), ordinary_bytes)
        self.assertFalse(output.exists())

        cancelled = QUEUE.cancel(self.queue_path, ordinary["revision"])
        cancelled_bytes = self.queue_path.read_bytes()
        with self.assertRaisesRegex(QUEUE.QueueError, "superseded terminal Queue"):
            QUEUE.successor_from_terminated(
                self.queue_path, CATALOG, self.project, output,
                "run-successor", audit_directory,
            )
        self.assertEqual(self.queue_path.read_bytes(), cancelled_bytes)
        self.assertFalse(output.exists())

        invalid_path = self.root / "invalid-terminal.json"
        invalid_path.write_bytes(cancelled_bytes.replace(b'"CANCELLED"', b'"BROKEN"', 1))
        invalid_path.chmod(0o600)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.successor_from_terminated(
                invalid_path, CATALOG, self.project, output,
                "run-successor", audit_directory,
            )
        self.assertFalse(output.exists())

    def test_continue_to_remediate_preserves_prefix_and_adds_exact_boundary(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            source_tasks = json.loads(json.dumps(source["tasks"]))
            source_events = json.loads(json.dumps(source["events"]))
            source_stages = json.loads(json.dumps(source["stage_history"]))
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220001"
            approval = self.continuation_authorization(source, post_audit)
            continued = QUEUE.continue_to_remediate(
                self.queue_path, post_audit, approval, source["revision"]
            )

            self.assertEqual((len(source_tasks), len(continued["tasks"])), (52, 98))
            for task_id, record in source_tasks.items():
                self.assertEqual(continued["tasks"][task_id], record)
            self.assertEqual(continued["events"][:len(source_events)], source_events)
            self.assertEqual(continued["stage_history"][:len(source_stages)], source_stages)
            self.assertEqual(len(continued["events"]), len(source_events) + 1)
            self.assertEqual(len(continued["stage_history"]), len(source_stages) + 1)
            self.assertEqual(continued["revision"], source["revision"] + 1)
            self.assertEqual(continued["target_mode"], "REMEDIATE")
            self.assertEqual(continued["current_stage"], "REMEDIATE")
            self.assertEqual(continued["state"], "RUNNING")
            self.assertEqual(
                [item["task_id"] for item in QUEUE.next_tasks(continued)],
                ["REMEDIATE-INGEST-FINDINGS"],
            )
            self.assertIsNone(continued["plan_digest"])
            self.assertIsNone(continued["target_bindings_digest"])
            self.assertIsNone(continued["post_audit_lineage"])
            self.assertFalse(continued["continuation"]["remediation_authority"])
            self.assertFalse(post_audit.exists())
            for record in continued["tasks"].values():
                if record["definition"]["action_class"] in {"A3", "A4"}:
                    self.assertIsNone(record["approval"])
            self.assertTrue(QUEUE.validate_queue_data(continued, path=self.queue_path)["ok"])

            frozen = self.queue_path.read_bytes()
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval, continued["revision"]
                )
            self.assertEqual(self.queue_path.read_bytes(), frozen)

    def test_continuation_replays_audit_prefix_after_remediate_failure_summary(self) -> None:
        """A derived REMEDIATE failure summary must not alter the AUDIT prefix."""
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220013"
            approval = self.continuation_authorization(source, post_audit)
            continued = QUEUE.continue_to_remediate(
                self.queue_path, post_audit, approval, source["revision"],
            )

            task_id = "REMEDIATE-REFRESH-MANIFESTS"
            record = continued["tasks"][task_id]
            record["status"] = "FAILED"
            record["attempts"] = 1
            record["lease"] = None
            empty_hash = QUEUE.sha256_bytes(b"")
            record["command_evidence"] = {
                "handler": record["definition"]["handler"],
                "exit_code": 1,
                "stdout_bytes": 0,
                "stderr_bytes": 0,
                "stdout_sha256": empty_hash,
                "stderr_sha256": empty_hash,
                "error_class": "command",
                "error_code": "COMMAND_EXIT_1",
            }
            record["result"] = {
                "schema_version": QUEUE.RESULT_SCHEMA,
                "task_id": task_id,
                "outcome": "FAILED",
                "redacted_summary": "Synthetic redacted command failure.",
                "evidence_refs": [],
                "sensitive_data_included": False,
                "raw_session_content_included": False,
                "runtime_mutation": False,
            }
            QUEUE.append_event(continued, "TASK_COMPLETED", task_id, "outcome=FAILED")
            QUEUE.refresh(continued)

            self.assertIn("failure_summary", continued)
            self.assertEqual(
                continued["failure_summary"]["last_failed_task"], task_id,
            )
            self.assertTrue(
                QUEUE.validate_queue_data(continued, path=self.queue_path)["ok"]
            )

    def test_continuation_authorization_tampering_fails_without_ledger_mutation(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220002"
            approval = self.continuation_authorization(source, post_audit)
            baseline = json.loads(approval.read_text(encoding="utf-8"))
            bad_values = {
                "decision": "denied",
                "queue_id": "queue-wrong",
                "run_id": "run-wrong",
                "queue_path": str(self.root / "wrong-queue.json"),
                "binding_revision": source["revision"] + 1,
                "source_target_mode": "STATUS",
                "target_mode": "AUDIT",
                "audit_id": "audit-wrong",
                "audit_artifact_set_sha256": "f" * 64,
                "finding_snapshot_sha256": "e" * 64,
                "queue_prefix_sha256": "d" * 64,
                "event_prefix_sha256": "c" * 64,
                "engine_sha256": "b" * 64,
                "idempotency_key": "a" * 64,
                "remediation_authority": True,
                "expires_on_drift": False,
                "plan_digest": "a" * 64,
            }
            frozen = self.queue_path.read_bytes()
            for field, bad in bad_values.items():
                with self.subTest(field=field):
                    value = json.loads(json.dumps(baseline))
                    value[field] = bad
                    dump(approval, value)
                    approval.chmod(0o600)
                    with self.assertRaises(QUEUE.QueueError):
                        QUEUE.continue_to_remediate(
                            self.queue_path, post_audit, approval, source["revision"]
                        )
                    self.assertEqual(self.queue_path.read_bytes(), frozen)
                    self.assertFalse(post_audit.exists())

            missing = json.loads(json.dumps(baseline))
            missing.pop("idempotency_key")
            dump(approval, missing)
            approval.chmod(0o600)
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval, source["revision"]
                )
            self.assertEqual(self.queue_path.read_bytes(), frozen)

    def test_continuation_rejects_unsafe_paths_and_drift_without_mutation(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220003"
            approval = self.continuation_authorization(source, post_audit)
            frozen = self.queue_path.read_bytes()

            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, Path("relative-post-audit"), approval, source["revision"]
                )
            existing = self.root / "PAISHU-Codex-Global-Audit-20260718-220004"
            existing.mkdir()
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, existing, approval, source["revision"]
                )
            linked = self.root / "PAISHU-Codex-Global-Audit-20260718-220005"
            linked.symlink_to(existing, target_is_directory=True)
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, linked, approval, source["revision"]
                )
            nested = self.root / "nested"
            nested.mkdir()
            noncanonical = nested / ".." / "PAISHU-Codex-Global-Audit-20260718-220008"
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, noncanonical, approval, source["revision"]
                )
            real_parent = self.root / "real-audit-parent"
            real_parent.mkdir()
            linked_parent = self.root / "linked-audit-parent"
            linked_parent.symlink_to(real_parent, target_is_directory=True)
            ancestor_linked = linked_parent / "PAISHU-Codex-Global-Audit-20260718-220009"
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, ancestor_linked, approval, source["revision"]
                )
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path,
                    Path(source["audit_directory"]),
                    approval,
                    source["revision"],
                )
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval, source["revision"] + 1
                )

            approval.chmod(0o644)
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval, source["revision"]
                )
            approval.chmod(0o600)
            approval_link = self.root / "approval-link.json"
            approval_link.symlink_to(approval)
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval_link, source["revision"]
                )
            self.assertEqual(self.queue_path.read_bytes(), frozen)
            self.assertFalse(post_audit.exists())

    def test_continuation_rejects_prefix_artifact_registry_and_engine_drift(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220006"
            approval = self.continuation_authorization(source, post_audit)
            source_bytes = self.queue_path.read_bytes()

            variants = []
            event_drift = json.loads(json.dumps(source))
            event_drift["events"][0]["detail"] += ";tampered"
            variants.append(("event-prefix", event_drift))
            stage_drift = json.loads(json.dumps(source))
            stage_drift["stage_history"][0]["entered_at"] = "2026-01-01T00:00:00+00:00"
            variants.append(("stage-prefix", stage_drift))
            task_drift = json.loads(json.dumps(source))
            task_drift["tasks"]["AUDIT-CLOSEOUT"]["result"]["redacted_summary"] += " drift"
            variants.append(("task-prefix", task_drift))
            missing_task = json.loads(json.dumps(source))
            missing_task["tasks"].pop("AUDIT-CLOSEOUT-CANDIDATE-HANDOFF")
            missing_task["counts"]["SKIPPED"] -= 1
            variants.append(("missing-fixed-task", missing_task))
            for name, variant in variants:
                with self.subTest(name=name):
                    QUEUE.atomic_write(self.queue_path, variant)
                    before = self.queue_path.read_bytes()
                    with self.assertRaises(QUEUE.QueueError):
                        QUEUE.continue_to_remediate(
                            self.queue_path, post_audit, approval, source["revision"]
                        )
                    self.assertEqual(self.queue_path.read_bytes(), before)
                    QUEUE.atomic_write(self.queue_path, source)

            findings = Path(source["audit_directory"]) / "FINDINGS.jsonl"
            original_findings = findings.read_bytes()
            findings.write_bytes(original_findings + b"\n")
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval, source["revision"]
                )
            findings.write_bytes(original_findings)
            self.assertEqual(self.queue_path.read_bytes(), source_bytes)

            with mock.patch.object(QUEUE, "engine_sha256", return_value="f" * 64):
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.continue_to_remediate(
                        self.queue_path, post_audit, approval, source["revision"]
                    )
            with mock.patch.object(
                QUEUE, "capability_registry_sha256", return_value="e" * 64
            ):
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.continue_to_remediate(
                        self.queue_path, post_audit, approval, source["revision"]
                    )
            self.assertEqual(self.queue_path.read_bytes(), source_bytes)
            self.assertFalse(post_audit.exists())

    def test_continuation_rejects_nonterminal_cancelled_leased_and_extra_task_sources(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220007"
            approval = self.continuation_authorization(source, post_audit)
            catalog, _, summary = QUEUE.load_catalog(CATALOG)

            nonterminal = json.loads(json.dumps(source))
            closeout = nonterminal["tasks"]["AUDIT-CLOSEOUT"]
            closeout["status"] = "PENDING"
            closeout["attempts"] = 0
            closeout["result"] = None
            QUEUE.refresh(nonterminal)

            cancelled = json.loads(json.dumps(source))
            cancelled["cancel_requested"] = True
            QUEUE.refresh(cancelled)

            leased = json.loads(json.dumps(source))
            leased["tasks"]["AUDIT-CLOSEOUT"]["lease"] = {
                "worker": "stale-worker",
                "token": "a" * 32,
                "claimed_at": QUEUE.now(),
                "expires_at": "2099-01-01T00:00:00+00:00",
            }

            extra = json.loads(json.dumps(source))
            raw = next(
                task for task in catalog["tasks"]
                if task["id"] == "REMEDIATE-INGEST-FINDINGS"
            )
            definition = QUEUE.effective_task(raw, catalog["default_task_policy"])
            extra["tasks"][definition["id"]] = QUEUE.task_record(definition)
            QUEUE.refresh(extra)

            for name, variant in (
                ("nonterminal", nonterminal),
                ("cancelled", cancelled),
                ("leased", leased),
                ("unexpected-fixed", extra),
            ):
                with self.subTest(name=name):
                    QUEUE.atomic_write(self.queue_path, variant)
                    before = self.queue_path.read_bytes()
                    with self.assertRaises(QUEUE.QueueError):
                        QUEUE.continue_to_remediate(
                            self.queue_path, post_audit, approval, source["revision"]
                        )
                    self.assertEqual(self.queue_path.read_bytes(), before)
                    QUEUE.atomic_write(self.queue_path, source)
            self.assertFalse(post_audit.exists())

    def test_continuation_rejects_source_shape_carryover_and_replay(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220010"
            approval = self.continuation_authorization(source, post_audit)

            variants: list[tuple[str, dict]] = []
            non_audit = json.loads(json.dumps(source))
            non_audit["target_mode"] = "STATUS"
            variants.append(("non-audit", non_audit))
            non_complete = json.loads(json.dumps(source))
            non_complete["state"] = "RUNNING"
            variants.append(("non-complete", non_complete))
            non_closeout = json.loads(json.dumps(source))
            non_closeout["current_stage"] = "AUDIT"
            variants.append(("non-closeout", non_closeout))
            dynamic = json.loads(json.dumps(source))
            dynamic["tasks"]["AUDIT-CLOSEOUT"]["definition"]["dynamic"] = True
            variants.append(("dynamic", dynamic))
            old_plan = json.loads(json.dumps(source))
            old_plan["plan_digest"] = "a" * 64
            variants.append(("old-plan", old_plan))
            old_bindings = json.loads(json.dumps(source))
            old_bindings["target_bindings_digest"] = "b" * 64
            variants.append(("old-target-bindings", old_bindings))
            old_approval = json.loads(json.dumps(source))
            old_approval["tasks"]["AUDIT-CLOSEOUT"]["approval"] = {
                "schema_version": QUEUE.APPROVAL_SCHEMA,
                "task_id": "AUDIT-CLOSEOUT",
                "sensitive_data_included": False,
                "raw_session_content_included": False,
            }
            variants.append(("old-task-approval", old_approval))

            for name, variant in variants:
                with self.subTest(name=name):
                    QUEUE.atomic_write(self.queue_path, variant)
                    before = self.queue_path.read_bytes()
                    with self.assertRaises(QUEUE.QueueError):
                        QUEUE.continue_to_remediate(
                            self.queue_path, post_audit, approval, source["revision"]
                        )
                    self.assertEqual(self.queue_path.read_bytes(), before)
                    QUEUE.atomic_write(self.queue_path, source)

            clone_path = self.root / "cloned-audit-queue.json"
            shutil.copyfile(self.queue_path, clone_path)
            clone_path.chmod(0o600)
            clone_before = clone_path.read_bytes()
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    clone_path, post_audit, approval, source["revision"]
                )
            self.assertEqual(clone_path.read_bytes(), clone_before)

    def test_continuation_rejects_a_real_status_queue_with_a_controlled_error(self) -> None:
        queue = self.init("STATUS")
        post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220012"
        missing_authorization = self.root / "missing-continuation-authorization.json"
        frozen = self.queue_path.read_bytes()

        with self.assertRaisesRegex(
            QUEUE.QueueError,
            "only a non-cancelled COMPLETE AUDIT/CLOSEOUT queue may continue",
        ):
            QUEUE.continue_to_remediate(
                self.queue_path,
                post_audit,
                missing_authorization,
                queue["revision"],
            )

        self.assertEqual(self.queue_path.read_bytes(), frozen)
        self.assertFalse(post_audit.exists())

    def test_continuation_rejects_fd_swap_path_race_and_unmarked_reopen(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220011"
            approval = self.continuation_authorization(source, post_audit)
            alternate = self.root / "alternate-authorization.json"
            shutil.copyfile(approval, alternate)
            alternate.chmod(0o600)
            real_open = os.open
            swapped = False

            def swap_before_open(path: object, flags: int, *args: object) -> int:
                nonlocal swapped
                if not swapped and os.fspath(path) == os.fspath(approval):
                    swapped = True
                    os.replace(alternate, approval)
                return real_open(path, flags, *args)

            with mock.patch.object(QUEUE.os, "open", side_effect=swap_before_open):
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.read_private_json(approval)

            approval = self.continuation_authorization(source, post_audit)
            original_validator = QUEUE.validate_new_post_audit_directory
            calls = 0

            def create_between_checks(path: Path, **kwargs: object) -> Path:
                nonlocal calls
                calls += 1
                if calls == 2:
                    path.mkdir()
                return original_validator(path, **kwargs)

            frozen = self.queue_path.read_bytes()
            with mock.patch.object(
                QUEUE,
                "validate_new_post_audit_directory",
                side_effect=create_between_checks,
            ):
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.continue_to_remediate(
                        self.queue_path, post_audit, approval, source["revision"]
                    )
            self.assertEqual(self.queue_path.read_bytes(), frozen)
            post_audit.rmdir()

            continued = QUEUE.continue_to_remediate(
                self.queue_path, post_audit, approval, source["revision"]
            )
            unmarked = json.loads(json.dumps(continued))
            unmarked.pop("continuation")
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_queue_data(unmarked)
            repeated = json.loads(json.dumps(continued))
            repeated["revision"] += 1
            repeated["stage_history"].append({
                "stage": "REMEDIATE",
                "entered_at": QUEUE.now(),
                "revision": repeated["revision"],
            })
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_queue_data(repeated)

    def test_cli_validate_catalog_and_queue(self) -> None:
        queue = self.init()
        self.assertEqual(QUEUE.main(["validate-catalog", "--catalog", str(CATALOG)]), 0)
        self.assertEqual(QUEUE.main(["validate-queue", "--queue", str(self.queue_path)]), 0)
        self.assertEqual(queue["revision"], 0)

    def test_cli_validate_queue_reports_specific_ledger_error_code(self) -> None:
        queue = self.init()
        queue["catalog_sha256"] = "0" * 64
        dump(self.queue_path, queue)
        stderr = io.StringIO()
        with mock.patch("sys.stderr", stderr):
            self.assertEqual(
                QUEUE.main(["validate-queue", "--queue", str(self.queue_path)]),
                2,
            )
        receipt = json.loads(stderr.getvalue())
        self.assertEqual(receipt["schema_version"], QUEUE.ERROR_RECEIPT_SCHEMA)
        self.assertEqual(receipt["operation"], "validate-queue")
        self.assertEqual(receipt["error_class"], "validation")
        self.assertEqual(receipt["error_code"], "QUEUE_CATALOG_HASH_DRIFT")
        self.assertIsNone(receipt["last_failed_task"])


class TypedResourceCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.config = root / "service.env"
        self.config.write_text(
            "DATABASE_URL=postgresql://paishu_kb:private@127.0.0.1:5432/paishu_knowledge\n",
            encoding="utf-8",
        )
        self.migration = root / "003_knowledge_os_2.sql"
        self.migration.write_text("-- frozen test migration identity\n", encoding="utf-8")
        self.test_home = root.resolve() / "home"
        runtime_target = root / "python-runtime"
        runtime_target.write_bytes(b"#!/bin/sh\nexit 0\n")
        runtime_target.chmod(0o700)
        self.runtime = self.test_home / "Library/Application Support/PAISHU/knowledge-service/venv/bin/python"
        self.runtime.parent.mkdir(parents=True)
        self.runtime.symlink_to(runtime_target)
        resolved = self.runtime.resolve(strict=True)
        state = QUEUE._typed_resource_module()
        self.pg = {
            "schema_version": state.SCHEMA, "resource_id": "paishu-knowledge-schema",
            "resource_type": "postgresql_schema",
            "identity": {
                "config_realpath": str(self.config.resolve()),
                "runtime_python_path": str(self.runtime),
                "runtime_python_resolved_realpath": str(resolved),
                "runtime_python_target_sha256": hashlib.sha256(resolved.read_bytes()).hexdigest(),
                "database_name": "paishu_knowledge", "schema_name": "public",
                "migration_table": "schema_migrations",
                "migration_source_realpath": str(self.migration.resolve()),
                "migration_source_sha256": hashlib.sha256(self.migration.read_bytes()).hexdigest(),
                "tracked_tables": ["kb_chunks", "kb_documents", "schema_migrations"],
                "tracked_indexes": ["kb_documents_external_id_idx", "kb_documents_metadata_relationship_idx"],
                "expected_document_count": 1323,
                "expected_enabled_document_count": 91,
                "expected_active_chunk_count": 24577,
            },
            "current_state_hash": "a" * 64,
        }

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_typed_postgresql_identity_rejects_sql(self) -> None:
        state = QUEUE._typed_resource_module()
        state.validate_binding(self.pg, trusted_home=self.test_home)
        bad = json.loads(json.dumps(self.pg))
        bad["identity"]["sql"] = "DROP TABLE kb_documents"
        with self.assertRaises(state.ResourceStateError):
            state.validate_binding(bad, trusted_home=self.test_home)

    def test_typed_receipt_excludes_secret_and_raw_output(self) -> None:
        state = QUEUE._typed_resource_module()
        normalized = {
            "database_name": "paishu_knowledge", "schema_name": "public",
            "migrations": ["001_initial.sql"], "columns": [], "indexes": [],
            "document_count": 1323, "enabled_document_count": 91,
            "active_chunk_count": 24577,
        }
        with (
            mock.patch("pathlib.Path.home", return_value=self.test_home),
            mock.patch.object(state, "_postgres_state", return_value=normalized),
        ):
            receipt = state.sample_binding(self.pg)
        self.assertNotIn("private", json.dumps(receipt, sort_keys=True))
        self.assertFalse(receipt["sensitive_data_included"])
        self.assertFalse(receipt["raw_output_included"])

    def test_typed_precondition_rejects_resource_drift(self) -> None:
        state = QUEUE._typed_resource_module()
        with (
            mock.patch("pathlib.Path.home", return_value=self.test_home),
            mock.patch.object(state, "sample_binding", return_value={"state_hash": "b" * 64}),
        ):
            with self.assertRaises(state.ResourceStateError):
                state.validate_bindings([self.pg], sample_current=True)

    def launchd_fixture(self, pid: int = 35782) -> tuple[dict, dict]:
        state = QUEUE._typed_resource_module()
        plist_path = self.test_home / "Library/LaunchAgents/com.paishu.vector-knowledge-service.plist"
        plist_path.parent.mkdir(parents=True, exist_ok=True)
        args = ["/usr/bin/true", "--serve"]
        plist_path.write_bytes(plistlib.dumps({
            "Label": "com.paishu.vector-knowledge-service", "ProgramArguments": args,
        }))
        binding = {
            "schema_version": state.SCHEMA, "resource_id": "launchd-service",
            "resource_type": "launchd_service",
            "identity": {
                "domain": f"gui/{os.getuid()}", "label": "com.paishu.vector-knowledge-service",
                "plist_realpath": str(plist_path.resolve()),
                "expected_plist_sha256": hashlib.sha256(plist_path.read_bytes()).hexdigest(),
                "expected_program_arguments_sha256": QUEUE._typed_sha(args),
            },
            "current_state_hash": "0" * 64,
        }
        summary = {
            "domain": binding["identity"]["domain"], "label": binding["identity"]["label"],
            "state": "running", "pid": pid,
            "plist_sha256": binding["identity"]["expected_plist_sha256"],
            "program_arguments_sha256": binding["identity"]["expected_program_arguments_sha256"],
            "launchctl_path_sha256": hashlib.sha256(b"service-path").hexdigest(),
            "launchctl_program_sha256": hashlib.sha256(b"service-program").hexdigest(),
        }
        identity_hash = QUEUE._typed_sha(binding["identity"])
        receipt = {
            "schema_version": state.RECEIPT_SCHEMA, "resource_id": binding["resource_id"],
            "resource_type": binding["resource_type"], "identity_sha256": identity_hash,
            "state_hash": QUEUE._typed_sha({
                "resource_id": binding["resource_id"], "resource_type": binding["resource_type"],
                "identity_sha256": identity_hash, "state": summary,
            }),
            "state_summary": summary, "sensitive_data_included": False,
            "raw_output_included": False,
        }
        binding["current_state_hash"] = receipt["state_hash"]
        return binding, receipt

    def test_typed_precondition_accepts_launchd_pid_only_drift(self) -> None:
        state = QUEUE._typed_resource_module()
        binding, _ = self.launchd_fixture(pid=35782)
        _, current = self.launchd_fixture(pid=1267)
        with (
            mock.patch("pathlib.Path.home", return_value=self.test_home),
            mock.patch.object(state, "sample_binding", return_value=current),
        ):
            self.assertEqual(state.validate_bindings([binding], sample_current=True), [binding])

    def test_typed_precondition_rejects_launchd_stable_field_drift(self) -> None:
        state = QUEUE._typed_resource_module()
        binding, _ = self.launchd_fixture(pid=35782)
        cases = {
            "domain": "gui/999", "label": "com.paishu.changed-service",
            "state": "waiting", "plist_sha256": "1" * 64,
            "program_arguments_sha256": "2" * 64,
            "launchctl_path_sha256": "3" * 64,
            "launchctl_program_sha256": "4" * 64,
        }
        for field, changed in cases.items():
            with self.subTest(field=field):
                _, current = self.launchd_fixture(pid=1267)
                current["state_summary"][field] = changed
                current["state_hash"] = QUEUE._typed_sha({
                    "resource_id": current["resource_id"],
                    "resource_type": current["resource_type"],
                    "identity_sha256": current["identity_sha256"],
                    "state": current["state_summary"],
                })
                with (
                    mock.patch("pathlib.Path.home", return_value=self.test_home),
                    mock.patch.object(state, "sample_binding", return_value=current),
                ):
                    with self.assertRaises(state.ResourceStateError):
                        state.validate_bindings([binding], sample_current=True)

    def test_typed_precondition_rejects_unbounded_launchd_pid(self) -> None:
        state = QUEUE._typed_resource_module()
        binding, _ = self.launchd_fixture(pid=35782)
        _, current = self.launchd_fixture(pid=state.LAUNCHD_PID_MAX + 1)
        with (
            mock.patch("pathlib.Path.home", return_value=self.test_home),
            mock.patch.object(state, "sample_binding", return_value=current),
        ):
            with self.assertRaises(state.ResourceStateError):
                state.validate_bindings([binding], sample_current=True)

    def test_typed_postcondition_allows_controlled_hash_change(self) -> None:
        state = QUEUE._typed_resource_module()
        post = {
            "schema_version": state.RECEIPT_SCHEMA, "resource_id": self.pg["resource_id"],
            "resource_type": self.pg["resource_type"], "identity_sha256": "c" * 64,
            "state_hash": "d" * 64,
            "state_summary": {
                "database_name": "paishu_knowledge", "schema_name": "public",
                "migrations": ["001_initial.sql", "003_knowledge_os_2.sql"], "columns": [],
                "indexes": [
                    {"name": "kb_documents_external_id_idx", "definition_sha256": "e" * 64},
                    {"name": "kb_documents_metadata_relationship_idx", "definition_sha256": "f" * 64},
                ],
                "document_count": 1323, "enabled_document_count": 91,
                "active_chunk_count": 24577,
            },
            "sensitive_data_included": False, "raw_output_included": False,
        }
        with mock.patch.object(QUEUE, "_typed_resource_module") as module:
            module.return_value.validate_bindings.side_effect = lambda values, sample_current: values
            module.return_value.sample_binding.return_value = post
            QUEUE.validate_resource_postconditions([self.pg], [post])

    def test_typed_postcondition_requires_003(self) -> None:
        state = QUEUE._typed_resource_module()
        post = {
            "schema_version": state.RECEIPT_SCHEMA, "resource_id": self.pg["resource_id"],
            "resource_type": self.pg["resource_type"], "identity_sha256": "c" * 64,
            "state_hash": "d" * 64,
            "state_summary": {
                "migrations": ["001_initial.sql"], "indexes": [],
                "document_count": 1323, "enabled_document_count": 91,
                "active_chunk_count": 24577,
            },
            "sensitive_data_included": False, "raw_output_included": False,
        }
        with mock.patch.object(QUEUE, "_typed_resource_module") as module:
            module.return_value.validate_bindings.side_effect = lambda values, sample_current: values
            module.return_value.sample_binding.return_value = post
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_resource_postconditions([self.pg], [post])

    def test_typed_launchd_rejects_arbitrary_identity(self) -> None:
        state = QUEUE._typed_resource_module()
        binding = {
            "schema_version": state.SCHEMA, "resource_id": "launchd-service",
            "resource_type": "launchd_service",
            "identity": {"domain": f"gui/{os.getuid()}", "label": "evil.service", "plist_realpath": str(self.config.resolve())},
            "current_state_hash": "a" * 64,
        }
        with self.assertRaises(state.ResourceStateError):
            state.validate_binding(binding, trusted_home=self.test_home)

    def test_typed_launchd_postcondition_binds_plist_and_program_but_not_pid(self) -> None:
        state = QUEUE._typed_resource_module()
        plist_path = self.test_home / "Library/LaunchAgents/com.paishu.vector-knowledge-service.plist"
        plist_path.parent.mkdir(parents=True)
        args = ["/usr/bin/true", "--serve"]
        plist_path.write_bytes(plistlib.dumps({
            "Label": "com.paishu.vector-knowledge-service", "ProgramArguments": args,
        }))
        binding = {
            "schema_version": state.SCHEMA, "resource_id": "launchd-service",
            "resource_type": "launchd_service",
            "identity": {
                "domain": f"gui/{os.getuid()}", "label": "com.paishu.vector-knowledge-service",
                "plist_realpath": str(plist_path.resolve()),
                "expected_plist_sha256": hashlib.sha256(plist_path.read_bytes()).hexdigest(),
                "expected_program_arguments_sha256": QUEUE._typed_sha(args),
            },
            "current_state_hash": "a" * 64,
        }
        state.validate_binding(binding, trusted_home=self.test_home)
        receipt = {
            "schema_version": state.RECEIPT_SCHEMA, "resource_id": "launchd-service",
            "resource_type": "launchd_service", "identity_sha256": "b" * 64,
            "state_hash": "c" * 64,
            "state_summary": {
                "domain": binding["identity"]["domain"], "label": binding["identity"]["label"],
                "state": "running", "pid": 9999,
                "plist_sha256": binding["identity"]["expected_plist_sha256"],
                "program_arguments_sha256": binding["identity"]["expected_program_arguments_sha256"],
                "launchctl_path_sha256": "d" * 64, "launchctl_program_sha256": "e" * 64,
            },
            "sensitive_data_included": False, "raw_output_included": False,
        }
        with mock.patch.object(QUEUE, "_typed_resource_module") as module:
            module.return_value.validate_bindings.side_effect = lambda values, sample_current: values
            module.return_value.sample_binding.return_value = receipt
            QUEUE.validate_resource_postconditions([binding], [receipt])
            drifted = json.loads(json.dumps(receipt))
            drifted["state_summary"]["plist_sha256"] = "f" * 64
            module.return_value.sample_binding.return_value = drifted
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_resource_postconditions([binding], [drifted])

    def test_engine_resume_exclusions_are_fail_closed(self) -> None:
        self.assertEqual(QUEUE.ENGINE_RESUME_EXCLUSIONS, sorted(QUEUE.ENGINE_RESUME_EXCLUSIONS))
        self.assertEqual(
            set(QUEUE.ENGINE_RESUME_EXCLUSIONS),
            {"cleanup", "current", "external_embedding", "legacy_auto_reclassification", "provider_reindex"},
        )

    def test_compatible_resume_preserves_queue_lineage(self) -> None:
        queue_path = Path(self.temp.name) / "queue.json"
        queue_path.write_text("{}\n", encoding="utf-8")
        queue_hash = QUEUE.sha256_file(queue_path)
        original = {
            "queue_id": "queue-d443fa523502d1c2a5f6142e", "revision": 93,
            "catalog_sha256": "8fe9a402be56eb229143df789612a794b925d797217092971f1c4b661ea232fe",
            "audit_lineage": {"audit_id": "audit-20260812-205758"},
            "finding_snapshot_sha256": "795b28a9ef825f6cd40554e3a7de320cd0a56b0bcf11a6a43ca962b7f0667206",
            "plan_digest": "57dd83069caac9b32f8666e413c817dbb6bb6822e86ca5beaa348f15341f20e3",
            "target_mode": "REMEDIATE", "current_stage": "REMEDIATE",
            "tasks": {"REMEDIATE-TARGET-BINDINGS": {"status": "READY", "lease": None, "approval": None}},
            "events": [],
        }
        authorization = {
            "schema_version": QUEUE.ENGINE_RESUME_SCHEMA, "operation": "compatible-resume",
            "decision": "approved", "approver": "user", "rationale": "exact A2 extension",
            "queue_id": original["queue_id"], "queue_path": str(queue_path.resolve()),
            "queue_revision": 93, "queue_pre_sha256": queue_hash,
            "catalog_sha256": original["catalog_sha256"],
            "audit_id": original["audit_lineage"]["audit_id"],
            "finding_snapshot_sha256": original["finding_snapshot_sha256"],
            "plan_digest": original["plan_digest"],
            "old_engine_sha256": next(iter(QUEUE.COMPATIBLE_ENGINE_PREDECESSORS)),
            "new_engine_sha256": QUEUE.engine_sha256(), "approval_evidence_sha256": "e" * 64,
            "excluded_actions": QUEUE.ENGINE_RESUME_EXCLUSIONS,
            "issued_at": "2026-08-12T12:00:00+00:00", "expires_on_drift": True,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        authorization_path = Path(self.temp.name) / "authorization.json"
        authorization_path.write_text(json.dumps(authorization), encoding="utf-8")
        authorization_path.chmod(0o600)

        def fake_mutate(path, revision, operation, **kwargs):
            self.assertEqual(revision, 93)
            operation(original)
            original["revision"] += 1
            return original, None

        with mock.patch.object(QUEUE, "mutate", side_effect=fake_mutate):
            resumed = QUEUE.compatible_resume_engine(queue_path, authorization_path, 93, queue_hash)
        self.assertEqual(resumed["queue_id"], authorization["queue_id"])
        self.assertEqual(resumed["catalog_sha256"], authorization["catalog_sha256"])
        self.assertEqual(resumed["finding_snapshot_sha256"], authorization["finding_snapshot_sha256"])
        self.assertEqual(resumed["plan_digest"], authorization["plan_digest"])
        self.assertEqual(resumed["engine_transitions"][0]["old_engine_sha256"], authorization["old_engine_sha256"])
        self.assertEqual(resumed["engine_transitions"][0]["new_engine_sha256"], authorization["new_engine_sha256"])

    def pid_recovery_fixture(self) -> tuple[Path, Path, dict, dict, dict]:
        state = QUEUE._typed_resource_module()
        launchd, _ = self.launchd_fixture(pid=35782)
        _, launchd_current = self.launchd_fixture(pid=1267)
        postgres = json.loads(json.dumps(self.pg))
        postgres["current_state_hash"] = "8" * 64
        postgres_current = {
            "schema_version": state.RECEIPT_SCHEMA,
            "resource_id": postgres["resource_id"],
            "resource_type": postgres["resource_type"],
            "identity_sha256": QUEUE._typed_sha(postgres["identity"]),
            "state_hash": postgres["current_state_hash"],
            "state_summary": {}, "sensitive_data_included": False,
            "raw_output_included": False,
        }
        old_engine = "37b8be6a8210e058b6222fde2b1ecd558b6612a00d814f2cf88d7a1f901f3bbc"
        prior = {
            "schema_version": QUEUE.ENGINE_RESUME_SCHEMA,
            "new_engine_sha256": old_engine,
        }
        queue_path = Path(self.temp.name).resolve() / "queue-rev101.json"
        queue = {
            "schema_version": QUEUE.QUEUE_SCHEMA,
            "queue_id": "queue-d443fa523502d1c2a5f6142e", "run_id": "run-shadow",
            "target_mode": "REMEDIATE", "project_root": str(Path(self.temp.name).resolve()),
            "catalog_path": str(CATALOG.resolve()), "catalog_sha256": "a" * 64,
            "audit_directory": str(Path(self.temp.name).resolve() / "PAISHU-Codex-Global-Audit-20260812-205758"),
            "post_audit_directory": str(Path(self.temp.name).resolve() / "PAISHU-Codex-Global-Audit-20260812-205759"),
            "audit_lineage": {"audit_id": "audit-20260812-205758"},
            "finding_snapshot_sha256": "b" * 64, "findings": [],
            "plan_digest": "c" * 64, "finding_bindings": [],
            "target_bindings_digest": "d" * 64,
            "phase_slices_digest": "e" * 64, "phase_slice_bindings": [],
            "phase_slice_bindings_digest": "f" * 64,
            "approval_contract_version": QUEUE.APPROVAL_CONTRACT_CURRENT,
            "revision": 101, "state": "PARTIAL", "current_stage": "CLOSEOUT",
            "cancel_requested": False, "events": [],
            "engine_transitions": [prior],
            "stage_history": [
                {"stage": "STATUS", "entered_at": "2026-08-12T12:00:00+00:00", "revision": 0},
                {"stage": "AUDIT", "entered_at": "2026-08-12T12:01:00+00:00", "revision": 24},
                {"stage": "REMEDIATE", "entered_at": "2026-08-12T12:02:00+00:00", "revision": 90},
                {"stage": "VERIFY", "entered_at": "2026-08-12T12:03:00+00:00", "revision": 100},
                {"stage": "CLOSEOUT", "entered_at": "2026-08-12T12:03:00+00:00", "revision": 101},
            ],
            "tasks": {}, "counts": {},
        }
        def record(task_id, status, depends, action="A1", result_value=None, approval=None):
            return {
                "definition": {
                    "id": task_id, "stage": "REMEDIATE", "depends_on": depends,
                    "action_class": action,
                },
                "status": status, "attempts": 1 if task_id == "REMEDIATE-PREHASH-CHECK" else 0,
                "lease": None, "approval": approval, "result": result_value,
                "command_evidence": None, "dynamic_depends_on": [],
            }
        target_result = result("REMEDIATE-TARGET-BINDINGS")
        target_result["finding_bindings"] = [{"resource_bindings": [launchd, postgres]}]
        gate_result = result("REMEDIATE-APPROVAL-GATE")
        failure_result = result("REMEDIATE-PREHASH-CHECK", "FAILED")
        failure_result["redacted_summary"] = "PID-only prehash drift; no runtime mutation."
        failure_result["evidence_refs"] = [
            f"launchd-expected-state-sha256:{launchd['current_state_hash']}",
            f"launchd-current-state-sha256:{launchd_current['state_hash']}",
            f"postgresql-current-state-sha256:{postgres_current['state_hash']}",
            "audit-evidence:EV-GLOBAL-KNOWLEDGE-OS-2-PREHASH",
        ]
        queue["tasks"] = {
            "REMEDIATE-TARGET-BINDINGS": record("REMEDIATE-TARGET-BINDINGS", "SUCCEEDED", [], result_value=target_result),
            "REMEDIATE-APPROVAL-GATE": record(
                "REMEDIATE-APPROVAL-GATE", "SUCCEEDED", ["REMEDIATE-TARGET-BINDINGS"],
                action="A4", result_value=gate_result, approval={"engine_sha256": old_engine},
            ),
            "REMEDIATE-PREHASH-CHECK": record(
                "REMEDIATE-PREHASH-CHECK", "FAILED", ["REMEDIATE-APPROVAL-GATE"],
                result_value=failure_result,
            ),
            "REMEDIATE-APPLY-BARRIER": record(
                "REMEDIATE-APPLY-BARRIER", "BLOCKED", ["REMEDIATE-PREHASH-CHECK"],
            ),
        }
        queue["counts"] = {
            state: sum(record["status"] == state for record in queue["tasks"].values())
            for state in sorted(QUEUE.TASK_STATES)
        }
        queue_path.write_bytes(QUEUE.canonical_json(queue))
        queue_path.chmod(0o600)
        queue_hash = QUEUE.sha256_file(queue_path)
        preserved = QUEUE.sha256_bytes(QUEUE.canonical_json(QUEUE._pid_recovery_preserved_prefix(queue)))
        authorization = {
            "schema_version": QUEUE.PID_PREHASH_ENGINE_RECOVERY_SCHEMA,
            "operation": "recover-pid-prehash-engine", "decision": "approved",
            "approver": "user", "rationale": "Exact A2 PID-only engine recovery.",
            "queue_id": queue["queue_id"], "queue_path": str(queue_path),
            "queue_revision": 101, "queue_pre_sha256": queue_hash,
            "catalog_sha256": queue["catalog_sha256"],
            "audit_id": queue["audit_lineage"]["audit_id"],
            "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
            "plan_digest": queue["plan_digest"],
            "target_bindings_digest": queue["target_bindings_digest"],
            "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
            "old_engine_sha256": old_engine, "new_engine_sha256": QUEUE.engine_sha256(),
            "prior_transition_sha256": QUEUE.sha256_bytes(QUEUE.canonical_json(prior)),
            "preserved_prefix_sha256": preserved,
            "failed_task_id": "REMEDIATE-PREHASH-CHECK",
            "expected_launchd_state_sha256": launchd["current_state_hash"],
            "current_launchd_state_sha256": launchd_current["state_hash"],
            "postgresql_state_sha256": postgres_current["state_hash"],
            "approval_evidence_sha256": "9" * 64,
            "excluded_actions": QUEUE.ENGINE_RESUME_EXCLUSIONS,
            "issued_at": "2026-08-12T15:00:00+00:00", "expires_on_drift": True,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        authorization_path = Path(self.temp.name).resolve() / "authorization.json"
        dump(authorization_path, authorization)
        authorization_path.chmod(0o600)
        receipts = {"launchd_service": launchd_current, "postgresql_schema": postgres_current}
        return queue_path, authorization_path, queue, authorization, receipts

    def test_pid_prehash_engine_recovery_positive(self) -> None:
        queue_path, authorization_path, source, authorization, receipts = self.pid_recovery_fixture()
        with (
            mock.patch.object(QUEUE, "validate_queue_data", return_value={"ok": True}),
            mock.patch.object(QUEUE, "validate_resource_bindings", side_effect=lambda values, sample_current: values),
            mock.patch.object(
                QUEUE._TYPED_RESOURCE_STATE, "sample_binding",
                side_effect=lambda binding: receipts[binding["resource_type"]],
            ),
        ):
            recovered = QUEUE.recover_pid_prehash_engine(
                queue_path, authorization_path, 101, QUEUE.sha256_file(queue_path),
            )
        self.assertEqual(recovered["queue_id"], source["queue_id"])
        self.assertEqual(recovered["revision"], 102)
        self.assertEqual(recovered["current_stage"], "REMEDIATE")
        self.assertEqual(recovered["state"], "WAITING_APPROVAL")
        self.assertEqual(recovered["tasks"]["REMEDIATE-APPROVAL-GATE"]["status"], "WAITING_APPROVAL")
        self.assertIsNone(recovered["tasks"]["REMEDIATE-APPROVAL-GATE"]["approval"])
        self.assertIsNone(recovered["tasks"]["REMEDIATE-APPROVAL-GATE"]["result"])
        self.assertEqual(recovered["tasks"]["REMEDIATE-PREHASH-CHECK"]["status"], "PENDING")
        self.assertEqual(len(recovered["engine_transitions"]), 2)
        self.assertEqual(recovered["engine_transitions"][1]["old_engine_sha256"], authorization["old_engine_sha256"])
        self.assertEqual(recovered["engine_transitions"][1]["new_engine_sha256"], authorization["new_engine_sha256"])

    def test_pid_prehash_engine_recovery_rev101_shadow(self) -> None:
        queue_path, authorization_path, source, _authorization, receipts = self.pid_recovery_fixture()
        source_hash = QUEUE.sha256_file(queue_path)
        with (
            mock.patch.object(QUEUE, "validate_queue_data", return_value={"ok": True}),
            mock.patch.object(QUEUE, "validate_resource_bindings", side_effect=lambda values, sample_current: values),
            mock.patch.object(
                QUEUE._TYPED_RESOURCE_STATE, "sample_binding",
                side_effect=lambda binding: receipts[binding["resource_type"]],
            ),
        ):
            recovered = QUEUE.recover_pid_prehash_engine(
                queue_path, authorization_path, 101, source_hash,
            )
        for field in (
            "queue_id", "catalog_sha256", "audit_lineage", "finding_snapshot_sha256",
            "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest",
        ):
            self.assertEqual(recovered[field], source[field])
        self.assertEqual(recovered["tasks"]["REMEDIATE-TARGET-BINDINGS"], source["tasks"]["REMEDIATE-TARGET-BINDINGS"])

    def test_pid_prehash_engine_recovery_rejects(self) -> None:
        cases = {
            "scope": lambda q, a, r: a.update(excluded_actions=[]),
            "engine": lambda q, a, r: a.update(old_engine_sha256="7" * 64),
            "second-transition": lambda q, a, r: q["engine_transitions"].append(dict(q["engine_transitions"][0])),
            "additional-failure": lambda q, a, r: q["tasks"]["REMEDIATE-APPLY-BARRIER"].update(status="FAILED"),
            "lease": lambda q, a, r: q["tasks"]["REMEDIATE-PREHASH-CHECK"].update(lease={"token": "x"}),
            "runtime-mutation": lambda q, a, r: q["tasks"]["REMEDIATE-PREHASH-CHECK"]["result"].update(runtime_mutation=True),
            "postgres-drift": lambda q, a, r: r["postgresql_schema"].update(state_hash="6" * 64),
            "launchd-stable-drift": lambda q, a, r: r["launchd_service"]["state_summary"].update(label="changed.service"),
        }
        for name, mutate_case in cases.items():
            with self.subTest(name=name):
                queue_path, authorization_path, queue, authorization, receipts = self.pid_recovery_fixture()
                mutate_case(queue, authorization, receipts)
                queue_path.write_bytes(QUEUE.canonical_json(queue))
                queue_path.chmod(0o600)
                authorization["queue_pre_sha256"] = QUEUE.sha256_file(queue_path)
                authorization["queue_revision"] = queue["revision"]
                authorization["preserved_prefix_sha256"] = QUEUE.sha256_bytes(
                    QUEUE.canonical_json(QUEUE._pid_recovery_preserved_prefix(queue)),
                )
                dump(authorization_path, authorization)
                authorization_path.chmod(0o600)
                before = queue_path.read_bytes()
                with (
                    mock.patch.object(QUEUE, "validate_queue_data", return_value={"ok": True}),
                    mock.patch.object(QUEUE, "validate_resource_bindings", side_effect=lambda values, sample_current: values),
                    mock.patch.object(
                        QUEUE._TYPED_RESOURCE_STATE, "sample_binding",
                        side_effect=lambda binding: receipts[binding["resource_type"]],
                    ),
                ):
                    with self.assertRaises(QUEUE.QueueError):
                        QUEUE.recover_pid_prehash_engine(
                            queue_path, authorization_path, queue["revision"],
                            QUEUE.sha256_file(queue_path),
                        )
                self.assertEqual(queue_path.read_bytes(), before)


class PrebindingFindingScopeRegression(unittest.TestCase):
    IDS = ("G01-SCOPE-A", "G05-SCOPE-B")

    def queue(self):
        tasks = {}
        for fid in self.IDS:
            tid = f"REMEDIATE-FINDING-{fid}"
            binding = {"audit_id":"audit-current","artifact_set_sha256":"a"*64,"finding_snapshot_sha256":"b"*64,"finding_id":fid,"domain":"G01","severity":"medium","owner":"owner","root_cause":"cause","recommended_fix":"fix","finding_action":"approval_required","verification":"verify","target_realpaths":[],"current_pre_hashes":{},"compensation_scope":"scope","targets_bound":False,"finding_plan_digest":"c"*64,"prehash_digest":QUEUE.sha256_bytes(QUEUE.canonical_json({})),"idempotency_key":"d"*64}
            tasks[tid] = {"definition":{"id":tid,"finding_binding":binding,"required":True},"status":"PENDING","lease":None,"approval":None,"result":None}
        tasks["REMEDIATE-APPLY-BARRIER"] = {"dynamic_depends_on":[f"REMEDIATE-FINDING-{fid}" for fid in self.IDS]}
        return {"queue_id":"queue-testscope","run_id":"run-testscope","target_mode":"REMEDIATE","approval_contract_version":QUEUE.APPROVAL_CONTRACT_CURRENT,"catalog_sha256":"e"*64,"audit_lineage":{"audit_id":"audit-current","artifact_set_sha256":"a"*64},"finding_snapshot_sha256":"b"*64,"tasks":tasks,"phase_slice_bindings":[],"phase_slice_bindings_digest":QUEUE.sha256_bytes(QUEUE.canonical_json([]))}

    def bind_scope(self, queue, selected=None, omitted=None):
        selected = selected or [self.IDS[0]]; omitted = omitted if omitted is not None else [self.IDS[1]]
        queue["prebinding_finding_scope"] = {"schema_version":QUEUE.PREBINDING_SCOPE_SCHEMA,"operation":QUEUE.PREBINDING_SCOPE_OPERATION,"decision":"scope_selected","owner_role":"rule-governor","selected_finding_ids":selected,"omitted_finding_ids":omitted,"scope_digest":QUEUE.prebinding_scope_digest(queue,selected,omitted),"packet_sha256":"f"*64,"approval_authority":False,"mutation_authority":False,"bound_at":"2026-08-20T00:00:00+00:00"}
        for fid in omitted:
            record=queue["tasks"][f"REMEDIATE-FINDING-{fid}"]; record["definition"]["finding_binding"]["scope_disposition"]="report_only_unbound"; record["definition"]["required"]=False; record["status"]="SKIPPED"; record["result"]={"outcome":"SKIPPED","evidence_refs":["report_only_unbound"]}; queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"].remove(f"REMEDIATE-FINDING-{fid}")

    def test_default_still_requires_all_actionable_findings(self):
        queue=self.queue()
        with tempfile.TemporaryDirectory() as td:
            target=(Path(td)/"target"); target.write_text("x"); target=target.resolve(); row={"finding_id":self.IDS[0],"target_realpaths":[str(target)],"current_pre_hashes":{str(target):QUEUE.sha256_path(target)},"compensation_scope":"one"}
            with self.assertRaisesRegex(QUEUE.QueueError,"cover every actionable Finding"):
                QUEUE.apply_target_bindings(queue,[row])

    def test_selected_only_binding_keeps_omitted_report_only(self):
        queue=self.queue(); self.bind_scope(queue)
        with tempfile.TemporaryDirectory() as td:
            target=(Path(td)/"target"); target.write_text("x"); target=target.resolve(); row={"finding_id":self.IDS[0],"target_realpaths":[str(target)],"current_pre_hashes":{str(target):QUEUE.sha256_path(target)},"compensation_scope":"one"}; QUEUE.apply_target_bindings(queue,[row])
        omitted=queue["tasks"][f"REMEDIATE-FINDING-{self.IDS[1]}"]; self.assertEqual(omitted["status"],"SKIPPED"); self.assertIsNone(omitted["approval"]); self.assertIsNone(omitted["lease"]); self.assertNotIn(f"REMEDIATE-FINDING-{self.IDS[1]}",queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"])

    def test_scope_partition_replay_legacy_and_authority_fail_closed(self):
        queue=self.queue(); self.bind_scope(queue); self.assertIsNotNone(QUEUE.validate_prebinding_finding_scope(queue)); queue["prebinding_finding_scope"]["selected_finding_ids"]=[self.IDS[0],self.IDS[1]]
        with self.assertRaises(QUEUE.QueueError): QUEUE.validate_prebinding_finding_scope(queue)
        queue=self.queue(); self.bind_scope(queue); queue["approval_contract_version"]=QUEUE.APPROVAL_CONTRACT_LEGACY
        with self.assertRaisesRegex(QUEUE.QueueError,"current REMEDIATE queue"): QUEUE.validate_prebinding_finding_scope(queue)


class PrebindingPublicOperationRegression(unittest.TestCase):
    def test_public_packet_binding_and_fail_closed_matrix(self):
        helper=PrebindingFindingScopeRegression("test_default_still_requires_all_actionable_findings")
        def attempt(mutator=None, mode=0o600, symlink=False):
            with tempfile.TemporaryDirectory() as td:
                root=Path(td).resolve(); qpath=root/"queue.json"; ppath=root/"packet.json"; queue=helper.queue(); queue.update({"schema_version":QUEUE.QUEUE_SCHEMA,"revision":7,"current_stage":"REMEDIATE","state":"RUNNING","plan_digest":None,"target_bindings_digest":None,"prebinding_finding_scope":None,"events":[],"stage_history":[],"counts":{},"project_root":"/tmp","catalog_path":"/tmp/catalog"}); queue["tasks"]["REMEDIATE-INGEST-FINDINGS"]={"status":"SUCCEEDED"}; queue["tasks"]["REMEDIATE-PLAN"]={"status":"READY"}; dump(qpath,queue); qpath.chmod(0o600)
                packet={"schema_version":QUEUE.PREBINDING_SCOPE_SCHEMA,"operation":QUEUE.PREBINDING_SCOPE_OPERATION,"decision":"scope_selected","owner_role":"rule-governor","rationale":"bounded","queue_id":queue["queue_id"],"run_id":queue["run_id"],"queue_path":str(qpath),"binding_revision":7,"queue_sha256":QUEUE.sha256_file(qpath),"catalog_sha256":queue["catalog_sha256"],"engine_sha256":QUEUE.engine_sha256(),"audit_id":"audit-current","artifact_set_sha256":"a"*64,"finding_snapshot_sha256":"b"*64,"selected_finding_ids":[helper.IDS[0]],"omitted_finding_ids":[helper.IDS[1]],"issued_at":"2026-08-20T00:00:00+00:00","expires_on_drift":True,"mutation_authority":False,"approval_authority":False,"sensitive_data_included":False,"raw_session_content_included":False}; mutator and mutator(packet); dump(ppath,packet); ppath.chmod(mode)
                if symlink:
                    real=root/"real.json"; real.write_bytes(ppath.read_bytes()); real.chmod(0o600); ppath.unlink(); ppath.symlink_to(real)
                before=qpath.read_bytes()
                def atomic(path,value,**kwargs): path.write_bytes(QUEUE.canonical_json(value)); path.chmod(0o600)
                try:
                    with mock.patch.object(QUEUE,"validate_queue_data",return_value={}),mock.patch.object(QUEUE,"refresh",return_value=None),mock.patch.object(QUEUE,"record_stage_progression",return_value=0),mock.patch.object(QUEUE,"atomic_write",side_effect=atomic): result=QUEUE.bind_prebinding_scope(qpath,ppath,7)
                    return True,before,qpath.read_bytes(),result
                except Exception: return False,before,qpath.read_bytes(),None
        ok,_,_,result=attempt(); self.assertTrue(ok); self.assertEqual(result["prebinding_finding_scope"]["decision"],"scope_selected")
        mutations=[lambda p:p.update(binding_revision=6),lambda p:p.update(queue_sha256="0"*64),lambda p:p.update(catalog_sha256="0"*64),lambda p:p.update(engine_sha256="0"*64),lambda p:p.update(audit_id="audit-wrong"),lambda p:p.update(artifact_set_sha256="0"*64),lambda p:p.update(finding_snapshot_sha256="0"*64),lambda p:p.update(decision="approved"),lambda p:p.update(owner_role="other"),lambda p:p.update(approval_authority=True),lambda p:p.update(selected_finding_ids=[]),lambda p:p.update(omitted_finding_ids=[]),lambda p:p.update(selected_finding_ids=[helper.IDS[0],helper.IDS[1]],omitted_finding_ids=[helper.IDS[1]])]
        for mutate in mutations:
            ok,before,after,_=attempt(mutate); self.assertFalse(ok); self.assertEqual(after,before)
        for kwargs in ({"mode":0o644},{"symlink":True}):
            ok,before,after,_=attempt(**kwargs); self.assertFalse(ok); self.assertEqual(after,before)


class PrebindingFullQueueIntegration(QueueCase):
    def write_audit_artifacts(self, directory: Path) -> None:
        super().write_audit_artifacts(directory)
        rows=[]
        for fid,domain in (("G01-SCOPE-A","G01"),("G05-SCOPE-B","G05")):
            rows.append({"id":fid,"domain":domain,"severity":"medium","status":"open","scope":"global-runtime","evidence":["EV-SYNTHETIC"],"risk":"risk","root_cause":"cause","recommended_fix":"fix","action_class":"approval_required","owner":"owner","verification":"verify"})
        (directory/"FINDINGS.jsonl").write_text("".join(json.dumps(row)+"\n" for row in rows),encoding="utf-8")

    def test_full_queue_roundtrip_and_failure_atomicity(self):
        builder=lambda project,state:[sys.executable,"-c","pass"]
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS,{name:builder for name in QUEUE.HANDLER_BUILDERS}):
            audit=self.complete_audit_queue()
            post=self.root/"PAISHU-Codex-Global-Audit-20260718-230001"; authorization=self.continuation_authorization(audit,post); queue=QUEUE.continue_to_remediate(self.queue_path,post,authorization,audit["revision"])
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS,{name:builder for name in QUEUE.HANDLER_BUILDERS}):
            queue=QUEUE.enqueue_findings(self.queue_path,Path(queue["audit_directory"])/"FINDINGS.jsonl",queue["revision"])
            packet={"schema_version":QUEUE.PREBINDING_SCOPE_SCHEMA,"operation":QUEUE.PREBINDING_SCOPE_OPERATION,"decision":"scope_selected","owner_role":"rule-governor","rationale":"single finding","queue_id":queue["queue_id"],"run_id":queue["run_id"],"queue_path":str(self.queue_path),"binding_revision":queue["revision"],"queue_sha256":QUEUE.sha256_file(self.queue_path),"catalog_sha256":queue["catalog_sha256"],"engine_sha256":QUEUE.engine_sha256(),"audit_id":queue["audit_lineage"]["audit_id"],"artifact_set_sha256":queue["audit_lineage"]["artifact_set_sha256"],"finding_snapshot_sha256":queue["finding_snapshot_sha256"],"selected_finding_ids":["G01-SCOPE-A"],"omitted_finding_ids":["G05-SCOPE-B"],"issued_at":QUEUE.now(),"expires_on_drift":True,"mutation_authority":False,"approval_authority":False,"sensitive_data_included":False,"raw_session_content_included":False}; packet_path=self.root/"scope.json";dump(packet_path,packet);packet_path.chmod(0o600)
            frozen=self.queue_path.read_bytes(); stale=dict(packet);stale["binding_revision"]-=1;stale_path=self.root/"stale.json";dump(stale_path,stale);stale_path.chmod(0o600)
            with self.assertRaises(QUEUE.QueueError):QUEUE.bind_prebinding_scope(self.queue_path,stale_path,queue["revision"])
            self.assertEqual(self.queue_path.read_bytes(),frozen)
            queue=QUEUE.bind_prebinding_scope(self.queue_path,packet_path,queue["revision"]);self.assertTrue(QUEUE.validate_queue_for_readonly_cli(self.queue_path)["ok"]);self.assertEqual(queue["revision"],audit["revision"]+3);self.assertEqual(queue["events"][-1]["event"],"PREBINDING_FINDING_SCOPE_BOUND")
            omitted=queue["tasks"]["REMEDIATE-FINDING-G05-SCOPE-B"];self.assertEqual(omitted["status"],"SKIPPED");self.assertNotIn("REMEDIATE-FINDING-G05-SCOPE-B",queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"])
            for operation in (lambda:QUEUE.claim_task(self.queue_path,"REMEDIATE-FINDING-G05-SCOPE-B","x",10,queue["revision"]),lambda:QUEUE.execute_task(self.queue_path,"REMEDIATE-FINDING-G05-SCOPE-B",queue["revision"])):
                with self.assertRaises(QUEUE.QueueError):operation()
            queue=self.complete("REMEDIATE-PLAN");target=(self.root/"target");target.write_text("x");target=target.resolve();result_path=self.root/"bindings.json";value=result("REMEDIATE-TARGET-BINDINGS");value["finding_bindings"]=[{"finding_id":"G01-SCOPE-A","target_realpaths":[str(target)],"current_pre_hashes":{str(target):QUEUE.sha256_path(target)},"compensation_scope":"one"}];QUEUE.claim_task(self.queue_path,"REMEDIATE-TARGET-BINDINGS","x",60,queue["revision"]);queue=QUEUE.load_queue(self.queue_path);dump(result_path,value);queue=QUEUE.complete_task(self.queue_path,"REMEDIATE-TARGET-BINDINGS",result_path,queue["revision"]);self.assertTrue(QUEUE.validate_queue_for_readonly_cli(self.queue_path)["ok"]);self.assertTrue(queue["tasks"]["REMEDIATE-FINDING-G01-SCOPE-A"]["definition"]["finding_binding"]["targets_bound"])


class PrebindingApprovalGateIntegration(PrebindingFullQueueIntegration):
    def setUp(self):
        super().setUp()
        self.handler_patch=None

    def tearDown(self):
        if self.handler_patch is not None:
            self.handler_patch.stop()
        super().tearDown()

    def prepare_scoped_queue(self, *, bind_slice=True):
        builder=lambda project,state:[sys.executable,"-c","pass"]
        self.handler_patch=mock.patch.dict(QUEUE.HANDLER_BUILDERS,{name:builder for name in QUEUE.HANDLER_BUILDERS})
        self.handler_patch.start()
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS,{name:builder for name in QUEUE.HANDLER_BUILDERS}):
            audit=self.complete_audit_queue();post=self.root/"PAISHU-Codex-Global-Audit-20260718-230001";authorization=self.continuation_authorization(audit,post);queue=QUEUE.continue_to_remediate(self.queue_path,post,authorization,audit["revision"]);queue=QUEUE.enqueue_findings(self.queue_path,Path(queue["audit_directory"])/"FINDINGS.jsonl",queue["revision"])
        packet={"schema_version":QUEUE.PREBINDING_SCOPE_SCHEMA,"operation":QUEUE.PREBINDING_SCOPE_OPERATION,"decision":"scope_selected","owner_role":"rule-governor","rationale":"single finding","queue_id":queue["queue_id"],"run_id":queue["run_id"],"queue_path":str(self.queue_path),"binding_revision":queue["revision"],"queue_sha256":QUEUE.sha256_file(self.queue_path),"catalog_sha256":queue["catalog_sha256"],"engine_sha256":QUEUE.engine_sha256(),"audit_id":queue["audit_lineage"]["audit_id"],"artifact_set_sha256":queue["audit_lineage"]["artifact_set_sha256"],"finding_snapshot_sha256":queue["finding_snapshot_sha256"],"selected_finding_ids":["G01-SCOPE-A"],"omitted_finding_ids":["G05-SCOPE-B"],"issued_at":QUEUE.now(),"expires_on_drift":True,"mutation_authority":False,"approval_authority":False,"sensitive_data_included":False,"raw_session_content_included":False};packet_path=self.root/"scope.json";dump(packet_path,packet);packet_path.chmod(0o600);queue=QUEUE.bind_prebinding_scope(self.queue_path,packet_path,queue["revision"]);queue=self.complete("REMEDIATE-PLAN");target=(self.root/"target");target.write_text("x");target=target.resolve();bindings=result("REMEDIATE-TARGET-BINDINGS");bindings["finding_bindings"]=[{"finding_id":"G01-SCOPE-A","target_realpaths":[str(target)],"current_pre_hashes":{str(target):QUEUE.sha256_path(target)},"compensation_scope":"one"}];bindings_path=self.root/"bindings.json";dump(bindings_path,bindings);queue=QUEUE.claim_task(self.queue_path,"REMEDIATE-TARGET-BINDINGS","x",60,queue["revision"]);queue=QUEUE.complete_task(self.queue_path,"REMEDIATE-TARGET-BINDINGS",bindings_path,queue["revision"])
        if bind_slice:
            parent=queue["tasks"]["REMEDIATE-FINDING-G01-SCOPE-A"]["definition"]["finding_binding"]
            request={"schema_version":QUEUE.PHASE_SLICE_REQUEST_SCHEMA,"queue_id":queue["queue_id"],"binding_revision":queue["revision"],"plan_digest":queue["plan_digest"],"target_bindings_digest":queue["target_bindings_digest"],"engine_sha256":QUEUE.engine_sha256(),"parent_finding_id":"G01-SCOPE-A","parent_binding_digest":QUEUE.parent_finding_binding_digest(parent),"creator":"rule-governor","rationale":"selected A4 slice","issued_at":QUEUE.now(),"remediation_authority":False,"sensitive_data_included":False,"raw_session_content_included":False,"slices":[{"phase":"A4","user_action_class":"A2","target_realpaths":[str(target)],"resource_ids":[]}]};request_path=self.root/"slices.json";dump(request_path,request);request_path.chmod(0o600);queue,_=QUEUE.bind_phase_slices(self.queue_path,request_path,queue["revision"])
        return queue,target

    def approval(self, queue):
        engine=Path(QUEUE.__file__).resolve();bundle={"schema_version":QUEUE.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"plan":{"schema_version":QUEUE.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"operation":"approve-selected-scope","action_class":"A3","plan_digest":queue["plan_digest"],"queue_binding":{"queue_id":queue["queue_id"],"queue_path":str(self.queue_path),"queue_revision":queue["revision"],"queue_sha256":QUEUE.sha256_file(self.queue_path),"catalog_sha256":queue["catalog_sha256"],"queue_plan_digest":queue["plan_digest"],"queue_target_bindings_digest":queue["target_bindings_digest"],"phase_slice_bindings_digest":queue["phase_slice_bindings_digest"]},"scope":{"portable_only":True,"live":False,"memory":False,"current":False,"delete":False,"install":False,"sync":False,"queue_mutation":False,"remediation_apply":False,"post_audit_generator":False},"targets":[{"realpath":str(engine),"pre_sha256":QUEUE.sha256_file(engine),"pre_mode":stat.S_IMODE(engine.stat().st_mode),"target_parent_directory":None}],"implementation":["record selected plan"],"verification":["selected scope only"]},"authorization":{"status":"approved","decision":"approved","reason":"test","plan_digest":queue["plan_digest"],"authorization_digest":"a"*64}};bundle_path=self.root/"bundle.json";dump(bundle_path,bundle);bundle_path.chmod(0o600);approval={"schema_version":QUEUE.APPROVAL_SCHEMA,"task_id":"REMEDIATE-APPROVAL-GATE","decision":"approved","approver":"rule-governor","rationale":"selected scope","queue_id":queue["queue_id"],"catalog_sha256":queue["catalog_sha256"],"target_mode":"REMEDIATE","binding_revision":queue["revision"],"plan_digest":queue["plan_digest"],"target_bindings_digest":queue["target_bindings_digest"],"issued_at":QUEUE.now(),"sensitive_data_included":False,"raw_session_content_included":False,"engine_sha256":QUEUE.engine_sha256(),"phase_slice_bindings_digest":queue["phase_slice_bindings_digest"],"plan_authorization_bundle_path":str(bundle_path),"plan_authorization_bundle_sha256":QUEUE.sha256_file(bundle_path)};approval_path=self.root/"approval.json";dump(approval_path,approval);approval_path.chmod(0o600);return approval_path

    def test_selected_approval_gate_passes_with_omitted_report_only(self):
        queue,_=self.prepare_scoped_queue();child=queue["phase_slice_bindings"][0];child_task=QUEUE.phase_slice_task_id(child["parent_finding_id"],child["slice_id"]);partial={"schema_version":QUEUE.PARTIAL_REMEDIATION_SCOPE_SCHEMA,"finding_ids":["G01-SCOPE-A"],"phase_slice_task_ids":[child_task]};validated=QUEUE.validate_partial_remediation_scope(partial,queue);self.assertEqual(validated["finding_ids"],["G01-SCOPE-A"])
        with self.assertRaises(QUEUE.QueueError):QUEUE.validate_partial_remediation_scope({"schema_version":QUEUE.PARTIAL_REMEDIATION_SCOPE_SCHEMA,"finding_ids":["G05-SCOPE-B"],"phase_slice_task_ids":[]},queue)
        approval=self.approval(queue);self.assertEqual(approval.read_text().count(queue["plan_digest"]),1);self.assertEqual(approval.read_text().count(queue["target_bindings_digest"]),1);queue=QUEUE.approve_task(self.queue_path,"REMEDIATE-APPROVAL-GATE",approval,queue["revision"]);self.assertEqual(queue["tasks"]["REMEDIATE-APPROVAL-GATE"]["status"],"SUCCEEDED");self.assertEqual(len(queue["phase_slice_bindings"]),1);self.assertEqual(queue["phase_slice_bindings"][0]["parent_finding_id"],"G01-SCOPE-A");self.assertFalse(any(row["parent_finding_id"]=="G05-SCOPE-B" for row in queue["phase_slice_bindings"]));self.assertTrue(QUEUE.validate_queue_for_readonly_cli(self.queue_path)["ok"])

    def test_selected_still_requires_phase_slice(self):
        queue,_=self.prepare_scoped_queue(bind_slice=False);before=self.queue_path.read_bytes();approval=self.approval(queue)
        with self.assertRaises(QUEUE.QueueError):QUEUE.approve_task(self.queue_path,"REMEDIATE-APPROVAL-GATE",approval,queue["revision"])
        self.assertEqual(before,self.queue_path.read_bytes());self.assertEqual(queue["revision"],QUEUE.load_queue(self.queue_path)["revision"])

    def test_omitted_public_entrypoints_and_barrier_fail_closed(self):
        queue,_=self.prepare_scoped_queue();omitted="REMEDIATE-FINDING-G05-SCOPE-B";self.assertNotIn(omitted,queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]);before=self.queue_path.read_bytes()
        for call in (lambda:QUEUE.claim_task(self.queue_path,omitted,"x",10,queue["revision"]),lambda:QUEUE.execute_task(self.queue_path,omitted,queue["revision"]),lambda:QUEUE.approve_task(self.queue_path,omitted,self.approval(queue),queue["revision"])):
            with self.assertRaises(QUEUE.QueueError):call()
            self.assertEqual(before,self.queue_path.read_bytes())

    def test_post_audit_preserves_omitted_evidence(self):
        queue,_=self.prepare_scoped_queue();approval=self.approval(queue);queue=QUEUE.approve_task(self.queue_path,"REMEDIATE-APPROVAL-GATE",approval,queue["revision"]);omitted=queue["tasks"]["REMEDIATE-FINDING-G05-SCOPE-B"];self.assertEqual(omitted["definition"]["finding_binding"]["scope_disposition"],"report_only_unbound");self.assertIn("report_only_unbound",omitted["result"]["evidence_refs"]);self.assertEqual(queue["prebinding_finding_scope"]["omitted_finding_ids"],["G05-SCOPE-B"])

    def test_default_and_tampered_scope_fail_closed(self):
        helper=PrebindingFindingScopeRegression("test_default_still_requires_all_actionable_findings");queue=helper.queue();self.assertEqual(set(QUEUE.selected_actionable_finding_records(queue)),set(helper.IDS));helper.bind_scope(queue);self.assertEqual(set(QUEUE.selected_actionable_finding_records(queue)),{helper.IDS[0]});queue["prebinding_finding_scope"]["selected_finding_ids"]=[helper.IDS[0],helper.IDS[1]]
        with self.assertRaises(QUEUE.QueueError):QUEUE.selected_actionable_finding_records(queue)


class ExternalReceiptAdoptionIntegration(PrebindingApprovalGateIntegration):
    def setup_adoption(self, *, apply_post=True):
        queue,target=self.prepare_scoped_queue();gate=self.approval(queue);queue=QUEUE.approve_task(self.queue_path,"REMEDIATE-APPROVAL-GATE",gate,queue["revision"]);queue=self.complete("REMEDIATE-PREHASH-CHECK");child_id=next(k for k in queue["tasks"] if k.startswith("REMEDIATE-SLICE-"));binding=queue["tasks"][child_id]["definition"]["phase_slice_binding"]
        approval={"schema_version":QUEUE.APPROVAL_SCHEMA,"task_id":child_id,"decision":"approved","approver":"rule-governor","rationale":"external apply","queue_id":queue["queue_id"],"catalog_sha256":queue["catalog_sha256"],"target_mode":"REMEDIATE","binding_revision":queue["revision"],"plan_digest":queue["plan_digest"],"target_bindings_digest":queue["target_bindings_digest"],"issued_at":QUEUE.now(),"sensitive_data_included":False,"raw_session_content_included":False,"engine_sha256":QUEUE.engine_sha256(),"phase_slice_bindings_digest":queue["phase_slice_bindings_digest"],"audit_id":binding["audit_id"],"artifact_set_sha256":binding["artifact_set_sha256"],"finding_snapshot_sha256":binding["finding_snapshot_sha256"],"idempotency_key":binding["idempotency_key"],"parent_finding_id":binding["parent_finding_id"],"slice_id":binding["slice_id"],"phase":binding["phase"],"user_action_class":binding["user_action_class"],"parent_binding_digest":binding["parent_binding_digest"],"slice_plan_digest":binding["slice_plan_digest"],"slice_prehash_digest":binding["slice_prehash_digest"],"target_realpaths":binding["target_realpaths"],"current_pre_hashes":binding["current_pre_hashes"]};ap=self.root/"slice-approval.json";dump(ap,approval);ap.chmod(0o600);queue=QUEUE.approve_task(self.queue_path,child_id,ap,queue["revision"])
        source=self.root/"portable-source";source.write_text("post");source.chmod(0o600);auth=self.root/"external-auth.json";dump(auth,{"approved":True,"targets":[str(target)]});auth.chmod(0o600);post={"target_realpath":str(target),"post_sha256":QUEUE.sha256_file(source),"post_mode":0o600,"post_size":source.stat().st_size};receipt=self.root/"receipt.json";dump(receipt,{"schema_version":QUEUE.EXTERNAL_RECEIPT_SCHEMA,"authorization_sha256":QUEUE.sha256_file(auth),"queue_id":queue["queue_id"],"target_bindings_digest":queue["target_bindings_digest"],"live_mutated":True,"global_agents_mutated":False,"other_agent_files_mutated":False,"skills_mutated":False,"memory_mutated":False,"current_mutated":False,"cleanup_mutated":False,"targets":[post]});receipt.chmod(0o600)
        if apply_post:target.write_bytes(source.read_bytes());target.chmod(0o600)
        packet={"schema_version":QUEUE.EXTERNAL_RECEIPT_ADOPTION_SCHEMA,"operation":QUEUE.EXTERNAL_RECEIPT_ADOPTION_OPERATION,"decision":"evidence_adopted","queue_id":queue["queue_id"],"queue_path":str(self.queue_path),"binding_revision":queue["revision"],"queue_sha256":QUEUE.sha256_file(self.queue_path),"catalog_sha256":queue["catalog_sha256"],"engine_sha256":QUEUE.engine_sha256(),"audit_id":queue["audit_lineage"]["audit_id"],"artifact_set_sha256":queue["audit_lineage"]["artifact_set_sha256"],"finding_snapshot_sha256":queue["finding_snapshot_sha256"],"plan_digest":queue["plan_digest"],"target_bindings_digest":queue["target_bindings_digest"],"phase_slice_bindings_digest":queue["phase_slice_bindings_digest"],"task_id":child_id,"slice_id":binding["slice_id"],"slice_plan_digest":binding["slice_plan_digest"],"slice_prehash_digest":binding["slice_prehash_digest"],"original_pre_hashes":binding["current_pre_hashes"],"current_posts":[post],"portable_sources":[{"target_realpath":str(target),"source_realpath":str(source),"source_sha256":QUEUE.sha256_file(source),"source_mode":0o600,"source_size":source.stat().st_size}],"approval_sha256":QUEUE.sha256_bytes(QUEUE.canonical_json(queue["tasks"][child_id]["approval"])),"external_executor_sha256":"e"*64,"authorization_path":str(auth),"authorization_sha256":QUEUE.sha256_file(auth),"receipt_path":str(receipt),"receipt_sha256":QUEUE.sha256_file(receipt),"receipt_schema":QUEUE.EXTERNAL_RECEIPT_SCHEMA,"platform_permission_evidence_sha256":"p".replace("p","f")*64,"one_time":True,"replay_key":"","approval_authority":False,"mutation_authority":False,"sensitive_data_included":False,"raw_session_content_included":False};packet["replay_key"]=QUEUE.sha256_bytes(QUEUE.canonical_json({"queue_id":queue["queue_id"],"revision":queue["revision"],"task_id":child_id,"receipt_sha256":packet["receipt_sha256"],"authorization_sha256":packet["authorization_sha256"]}));pp=self.root/"adopt.json";dump(pp,packet);pp.chmod(0o600);return queue,child_id,pp,target,packet

    def test_positive_exact_adoption(self):
        queue,child,packet,_,_=self.setup_adoption();queue=QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"]);self.assertEqual(queue["tasks"][child]["status"],"SUCCEEDED");self.assertIn(queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["status"],{"READY","SUCCEEDED"});self.assertTrue(QUEUE.validate_queue_for_readonly_cli(self.queue_path)["ok"])
    def test_binding_and_evidence_drift_fail_closed(self):
        queue,_,packet,_,value=self.setup_adoption();before=self.queue_path.read_bytes()
        for field in ("queue_sha256","receipt_sha256","authorization_sha256","task_id"):
            altered=dict(value);altered[field]="0"*64;dump(packet,altered);packet.chmod(0o600)
            with self.assertRaises(QUEUE.QueueError):QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"])
            self.assertEqual(before,self.queue_path.read_bytes())
    def test_target_state_fail_closed(self):
        queue,_,packet,target,_=self.setup_adoption(apply_post=False);before=self.queue_path.read_bytes()
        with self.assertRaises(QUEUE.QueueError):QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"])
        self.assertEqual(before,self.queue_path.read_bytes());target.write_text("third-party")
        with self.assertRaises(QUEUE.QueueError):QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"])
    def test_lease_result_replay_fail_closed(self):
        queue,_,packet,_,_=self.setup_adoption();queue=QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"]);before=self.queue_path.read_bytes()
        with self.assertRaises(QUEUE.QueueError):QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"])
        self.assertEqual(before,self.queue_path.read_bytes())
    def test_omitted_and_default_scope_invariants(self):
        queue,_,_,_,_=self.setup_adoption();omitted=queue["tasks"]["REMEDIATE-FINDING-G05-SCOPE-B"];self.assertEqual(omitted["status"],"SKIPPED");self.assertIsNone(omitted["approval"]);helper=PrebindingFindingScopeRegression("test_default_still_requires_all_actionable_findings");self.assertEqual(set(QUEUE.selected_actionable_finding_records(helper.queue())),set(helper.IDS))


class CurrentProfileMemoryV3Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name).resolve()
        self.portable = self.project / "portable-runtime/.codex/memories"
        self.live = self.project / "live/memories"
        for root in (self.portable, self.live):
            (root / "extensions/ad_hoc/notes").mkdir(parents=True)
            (root / "extensions/ad_hoc/notes/approved.md").write_text("governed note\n")
        (self.portable / "MEMORY.md").write_text("portable aggregate bytes\n")
        (self.live / "MEMORY.md").write_text("live aggregate bytes\n")
        self.env = mock.patch.dict(os.environ, {"CODEX_HOME": str(self.live.parent)})
        self.env.start(); self.addCleanup(self.env.stop)
        source_project = Path(os.environ.get("PAISHU_CURRENT_PROFILE_SOURCE_ROOT", AGENT.parents[3])).resolve()
        for relative in ("scripts/current_package_contract.py", "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json", "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"):
            target = self.project / relative; target.parent.mkdir(parents=True, exist_ok=True)
            source = Path(os.environ["PAISHU_CURRENT_PROFILE_TEST_SOURCE"]) if relative == "scripts/current_package_contract.py" and os.environ.get("PAISHU_CURRENT_PROFILE_TEST_SOURCE") else source_project / relative
            shutil.copy2(source, target)
        self.queue = {"project_root": str(self.project)}
        self.snapshot = QUEUE.current_profile_memory_snapshot(self.queue)
        self.value = {"schema_version": QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,
            "agent_runtime_mutation": False, "observed_changes": False, "actor_attribution": "unknown",
            "before": self.snapshot, "after": self.snapshot, "settlement_status": "current_profile_ready",
            "successor_required": False, "durable_memory_union_authorized": False,
            "audit_evidence_refs": ["before-proof", "after-proof"],
            "profile_binding": QUEUE.current_memory_profile_binding(self.project)}

    def write_zip(self, extra=None):
        import zipfile
        namespace = {"__name__": "profile_for_test"}
        exec((self.project / "scripts/current_package_contract.py").read_text(), namespace)
        runtime = json.loads((self.project / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json").read_text())
        note = namespace["render_condensed_runtime_memory"](runtime)
        archive = self.project / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
        archive.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive, "w") as bundle:
            bundle.writestr("PAISHU-Codex-Current/" + QUEUE.CURRENT_MEMORY_NOTE, note)
            for name, content in extra or []:
                bundle.writestr("PAISHU-Codex-Current/" + name, content)
        return archive

    def test_v3_preserves_raw_drift_and_unknown_actor_without_memory_mutation(self):
        before = {p: p.read_bytes() for root in (self.portable, self.live) for p in root.rglob("*") if p.is_file()}
        QUEUE.validate_fresh_memory_settlement(self.value, "SUCCEEDED")
        QUEUE.validate_current_settlement_snapshot(self.queue, self.value, "SUCCEEDED")
        self.assertFalse(self.value["after"]["raw_memory_parity"])
        self.assertEqual(self.value["after"]["raw_difference_count"], 1)
        self.assertEqual(self.value["actor_attribution"], "unknown")
        self.assertEqual(before, {p: p.read_bytes() for root in (self.portable, self.live) for p in root.rglob("*") if p.is_file()})

    def test_v3_note_change_delete_and_new_unknown_diff_rejected(self):
        for operation in ("change", "delete", "unknown"):
            target = self.live / ("unknown.md" if operation == "unknown" else "extensions/ad_hoc/notes/approved.md")
            original = target.read_bytes() if target.exists() else None
            if operation == "delete": target.unlink()
            else: target.write_text("changed\n")
            with self.assertRaises(QUEUE.QueueError): QUEUE.validate_current_settlement_snapshot(self.queue, self.value, "SUCCEEDED")
            if original is None: target.unlink()
            else: target.write_bytes(original)

    def test_v3_same_note_change_on_both_sides_still_requires_new_evidence(self):
        for root in (self.portable, self.live): (root / "extensions/ad_hoc/notes/approved.md").write_text("both changed\n")
        current = QUEUE.current_profile_memory_snapshot(self.queue)
        changed = dict(self.value, after=current, observed_changes=True)
        with self.assertRaisesRegex(QUEUE.QueueError, "non-protected"): QUEUE.validate_fresh_memory_settlement(changed, "SUCCEEDED")

    def test_v3_symlink_and_parent_symlink_rejected(self):
        path = self.live / "rollout_summaries"; path.symlink_to(self.portable, target_is_directory=True)
        with self.assertRaises(QUEUE.QueueError): QUEUE.current_profile_memory_snapshot(self.queue)
        path.unlink(); alias = self.project / "alias"; alias.symlink_to(self.live.parent, target_is_directory=True)
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(alias)}), self.assertRaises(QUEUE.QueueError): QUEUE.current_profile_memory_snapshot(self.queue)

    def test_v3_raw_count_zero_or_omitted_line_is_rejected(self):
        import copy
        for rewrite_hash in (False, True):
            value = copy.deepcopy(self.value)
            for name in ("before", "after"):
                value[name]["raw_diff"] = []; value[name]["raw_difference_count"] = 0
                if rewrite_hash: value[name]["raw_diff_sha256"] = QUEUE.sha256_bytes(QUEUE.canonical_json([]))
            with self.assertRaises(QUEUE.QueueError): QUEUE.validate_fresh_memory_settlement(value, "SUCCEEDED")

    def test_v3_before_build_ignores_missing_or_stale_old_zip(self):
        QUEUE.validate_current_profile_live_binding(self.queue, self.value)
        archive = self.write_zip([("nested/MEMORY.md", "old history")])
        QUEUE.validate_current_profile_live_binding(self.queue, self.value)
        with self.assertRaises(QUEUE.QueueError): QUEUE.validate_current_profile_zip(self.queue, self.value)
        self.assertTrue(archive.exists())

    def test_v3_after_build_checks_exact_current_member_and_relocated_history(self):
        self.write_zip(); self.assertEqual(QUEUE.validate_current_profile_zip(self.queue, self.value)["memory_members"], ["PAISHU-Codex-Current/" + QUEUE.CURRENT_MEMORY_NOTE])
        for extra in [[("nested/MEMORY.md", "history")], [("other/copied-data.txt", (self.live / "MEMORY.md").read_bytes())], [("other/rollout_summaries/a.md", "history")], [("portable-runtime/.codex/memories/extra.md", "history")], [("nested/.codex/memories/CURRENT_PACKAGE_RUNTIME.md", "forged")]]:
            self.write_zip(extra)
            with self.assertRaises(QUEUE.QueueError): QUEUE.validate_current_profile_zip(self.queue, self.value)

    def test_v3_profile_code_or_manifest_drift_rejected(self):
        for relative in ("scripts/current_package_contract.py", "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"):
            path = self.project / relative; original = path.read_bytes(); path.write_bytes(original + b"\n")
            with self.assertRaises(QUEUE.QueueError): QUEUE.validate_current_profile_live_binding(self.queue, self.value)
            path.write_bytes(original)

    def test_v3_host_attribution_and_union_authorization_rejected(self):
        for field, value in [("actor_attribution", "Host"), ("durable_memory_union_authorized", True), ("agent_runtime_mutation", True)]:
            with self.assertRaises(QUEUE.QueueError): QUEUE.validate_fresh_memory_settlement(dict(self.value, **{field: value}), "SUCCEEDED")

    def test_v3_explicit_runtime_gate_requires_actual_running_queue(self):
        queue = dict(self.queue, current_stage="VERIFY", tasks={})
        path = self.project / "queue.json"
        with mock.patch.object(QUEUE, "load_queue", return_value=queue), self.assertRaises(QUEUE.QueueError): QUEUE.current_profile_exit_gate(path, self.project)

    def test_v3_default_handler_unchanged_and_explicit_v3_adds_only_bound_flag(self):
        queue = {"project_root": str(self.project), "tasks": {"VERIFY-RUNTIME-PARITY": {"definition": {"kind": "command", "handler": "audit-portable-runtime"}}}}
        raw = QUEUE.handler_argv(queue, "VERIFY-RUNTIME-PARITY")
        self.assertNotIn("--current-memory-profile-queue", raw)
        queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"] = {"result": {"memory_settlement": self.value}}
        path = self.project / "queue.json"
        self.assertEqual(QUEUE.handler_argv(queue, "VERIFY-RUNTIME-PARITY", path), raw + ["--current-memory-profile-queue", str(path)])
        with self.assertRaises(QUEUE.QueueError): QUEUE.handler_argv(queue, "VERIFY-RUNTIME-PARITY")

    def build_fixture(self, schema):
        targets = [str(self.project / rel) for rel in QUEUE.CURRENT_PACKAGE_TARGETS]
        queue = dict(self.queue, current_stage="VERIFY", revision=50, queue_id="q", catalog_sha256="catalog", target_mode="REMEDIATE", plan_digest="plan", target_bindings_digest="bindings")
        approval = {key: queue[key] for key in ("queue_id", "catalog_sha256", "target_mode", "plan_digest", "target_bindings_digest")}
        approval.update(decision="approved", task_id="VERIFY-BUILD-CURRENT-PACKAGE", target_realpaths=targets, current_pre_hashes={p: "missing" for p in targets})
        queue["tasks"] = {"VERIFY-BUILD-CURRENT-PACKAGE": {"status": "RUNNING", "lease": {"token": "fixture"}, "definition": {"action_class": "A4"}, "approval": approval}, "VERIFY-POST-FRESH-MEMORY-SETTLEMENT": {"status": "SUCCEEDED", "result": {"memory_settlement": {"schema_version": schema}}}}
        return queue

    def test_current_build_helper_returns_approved_map_without_recapturing(self):
        for schema in (QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2, QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V3):
            queue = self.build_fixture(schema)
            with tempfile.TemporaryDirectory() as tmp, mock.patch.object(QUEUE, "load_queue", return_value=queue), mock.patch.object(QUEUE, "sha256_path", side_effect=AssertionError("must not recapture authorization")):
                target = Path(tmp).resolve() / "approved-map.json"
                result = QUEUE.current_build_invocation(self.project / "queue.json", target)
                self.assertEqual(result["expected_prestate"], queue["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]["approval"]["current_pre_hashes"])
                self.assertEqual(result["argv"][-2:], ["--expected-prestate", str(target)])
                self.assertFalse(target.exists()); self.assertFalse(result["execute_performed"])

    def test_current_build_helper_rejects_missing_map_and_nonrunning_task(self):
        for change in ("missing_map", "not_running", "not_approved"):
            queue = self.build_fixture(QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V3)
            record = queue["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]
            if change == "missing_map": record["approval"]["current_pre_hashes"] = {}
            elif change == "not_running": record["status"] = "READY"
            else: record["approval"]["decision"] = "not_applicable"
            with tempfile.TemporaryDirectory() as tmp, mock.patch.object(QUEUE, "load_queue", return_value=queue), self.assertRaises(QUEUE.QueueError):
                QUEUE.current_build_invocation(self.project / "queue.json", Path(tmp).resolve() / "map.json")


if __name__ == "__main__":
    unittest.main()
