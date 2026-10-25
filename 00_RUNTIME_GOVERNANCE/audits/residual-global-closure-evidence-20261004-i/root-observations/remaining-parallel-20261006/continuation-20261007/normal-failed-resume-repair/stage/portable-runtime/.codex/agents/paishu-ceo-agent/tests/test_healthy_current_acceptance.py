from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("healthy_candidate", AGENT / "scripts/task_queue.py")
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)


class HealthyCurrentAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.queue_path = self.root / "queue.json"
        self.packet_path = self.root / "packet.json"
        self.queue = self.make_queue()
        self.queue_path.write_text(json.dumps(self.queue) + "\n")
        os.chmod(self.queue_path, 0o600)
        self.package_validation = {
            "source_selection_sha256": "1" * 64,
            "selected_skill_count": 342,
            "excluded_roots": ["a", "b", "c"],
            "zip_sha256": self.hashes[self.targets[0]],
        }

    def tearDown(self):
        self.temp.cleanup()

    def make_queue(self):
        targets = [str((self.project / rel).resolve()) for rel in QUEUE.CURRENT_PACKAGE_TARGETS]
        for index, target in enumerate(targets):
            path = Path(target)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(f"artifact-{index}".encode())
        hashes = {target: hashlib.sha256(Path(target).read_bytes()).hexdigest() for target in targets}
        for sidecar_index, artifact_index in ((1, 0), (3, 2), (5, 4)):
            Path(targets[sidecar_index]).write_text(f"{hashes[targets[artifact_index]]}  {Path(targets[artifact_index]).name}\n")
        hashes = {target: hashlib.sha256(Path(target).read_bytes()).hexdigest() for target in targets}
        self.targets, self.hashes = targets, hashes
        evidence = {
            task_id: {"status": "SUCCEEDED", "result": {"outcome": "SUCCEEDED"}}
            for task_id in QUEUE.HEALTHY_CURRENT_EVIDENCE_TASKS
        }
        settlement = {
            "schema_version": QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4,
            "profile_binding": {"contract_sha256": "2" * 64},
            "source_selection": {
                "path": str(self.root / "policy.json"), "sha256": "1" * 64,
                "code_sha256": "3" * 64, "selected_inventory_sha256": "4" * 64,
            },
        }
        evidence["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"]["memory_settlement"] = settlement
        tasks = dict(evidence)
        for finding_id in ("G01-LIVE-RUNTIME-PARITY-DRIFT", "G08-DURABLE-MEMORY-PARITY"):
            tasks[f"REMEDIATE-FINDING-{finding_id}"] = {
                "definition": {"finding_binding": {"finding_id": finding_id, "finding_action": "approval_required", "targets_bound": False, "target_realpaths": [], "current_pre_hashes": {}, "scope_disposition": "report_only_unbound"}},
                "status": "SKIPPED", "approval": None, "lease": None,
                "result": {"outcome": "SKIPPED", "evidence_refs": ["report_only_unbound"]},
            }
        tasks["REMEDIATE-TARGET-BINDINGS"] = {"status": "SUCCEEDED", "result": {"finding_bindings": []}}
        tasks["VERIFY-BUILD-CURRENT-PACKAGE"] = {"status": "WAITING_APPROVAL", "attempts": 0, "approval": None, "lease": None, "result": None, "definition": {"id": "VERIFY-BUILD-CURRENT-PACKAGE"}}
        queue = {
            "queue_id": "queue-healthy", "run_id": "run-healthy",
            "target_mode": "REMEDIATE",
            "approval_contract_version": QUEUE.APPROVAL_CONTRACT_CURRENT,
            "project_root": str(self.project), "catalog_sha256": "5" * 64,
            "audit_lineage": {"audit_id": "audit-a", "artifact_set_sha256": "6" * 64},
            "post_audit_lineage": {"audit_id": "audit-b", "artifact_set_sha256": "7" * 64},
            "finding_snapshot_sha256": "8" * 64, "post_finding_snapshot_sha256": "9" * 64,
            "plan_digest": "a" * 64, "target_bindings_digest": QUEUE.sha256_bytes(QUEUE.canonical_json([])),
            "phase_slice_bindings": [], "phase_slice_bindings_digest": QUEUE.sha256_bytes(QUEUE.canonical_json([])),
            "prebinding_finding_scope": None, "tasks": tasks, "revision": 157,
        }
        selected = []
        omitted = ["G01-LIVE-RUNTIME-PARITY-DRIFT", "G08-DURABLE-MEMORY-PARITY"]
        queue["prebinding_finding_scope"] = {
            "schema_version": QUEUE.PREBINDING_SCOPE_SCHEMA, "operation": QUEUE.PREBINDING_SCOPE_OPERATION,
            "decision": "scope_selected", "owner_role": "rule-governor", "selected_finding_ids": selected,
            "omitted_finding_ids": omitted, "scope_digest": QUEUE.prebinding_scope_digest(queue, selected, omitted),
            "packet_sha256": "b" * 64, "bound_at": "2026-09-14T00:00:00+00:00",
            "approval_authority": False, "mutation_authority": False,
        }
        return queue

    def packet(self):
        with mock.patch.object(QUEUE, "validate_current_profile_live_binding"), mock.patch.object(QUEUE, "validate_current_profile_zip", return_value=self.package_validation):
            packet = QUEUE.healthy_current_expected(self.queue, self.queue["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"], self.queue_path, "c" * 64, self.queue["revision"])
        packet["issued_at"] = "2026-09-14T00:00:00+00:00"
        return packet

    def validate(self, packet, queue=None):
        queue = queue or self.queue
        with mock.patch.object(QUEUE, "validate_current_profile_live_binding"), mock.patch.object(QUEUE, "validate_current_profile_zip", return_value=self.package_validation):
            return QUEUE.validate_healthy_current_acceptance_receipt(packet, queue, queue["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"])

    def test_accepts_fresh_exact_six_and_atomic_no_mutation_result(self):
        packet = self.packet()
        self.assertEqual(self.validate(packet), packet)
        packet["queue_sha256"] = hashlib.sha256(self.queue_path.read_bytes()).hexdigest()
        self.packet_path.write_text(json.dumps(packet) + "\n")
        os.chmod(self.packet_path, 0o600)
        before = {p: Path(p).read_bytes() for p in self.targets}
        written = {}
        with mock.patch.object(QUEUE, "validate_queue_data"), mock.patch.object(QUEUE, "validate_current_profile_live_binding"), mock.patch.object(QUEUE, "validate_current_profile_zip", return_value=self.package_validation), mock.patch.object(QUEUE, "refresh"), mock.patch.object(QUEUE, "atomic_write", side_effect=lambda p, q: written.setdefault("queue", q)):
            QUEUE.accept_healthy_current(self.queue_path, self.packet_path, self.queue["revision"], hashlib.sha256(self.queue_path.read_bytes()).hexdigest())
        result = written["queue"]["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]["result"]
        self.assertEqual(result["outcome"], "SUCCEEDED")
        self.assertFalse(result["runtime_mutation"])
        self.assertFalse(result["healthy_current_acceptance"]["build_performed"])
        self.assertEqual(before, {p: Path(p).read_bytes() for p in self.targets})

    def test_cli_exposes_only_the_typed_acceptance_packet_operation(self):
        args = QUEUE.parser().parse_args([
            "accept-healthy-current", "--queue", str(self.queue_path),
            "--packet", str(self.packet_path), "--expected-revision", "157",
            "--expected-queue-sha256", "c" * 64,
        ])
        self.assertEqual(args.command, QUEUE.HEALTHY_CURRENT_ACCEPTANCE_OPERATION)

    def test_rejects_missing_target_hash_drift_and_sidecar_drift(self):
        for mode in ("missing", "hash", "sidecar"):
            with self.subTest(mode=mode):
                queue = copy.deepcopy(self.queue); packet = self.packet()
                target = Path(self.targets[0] if mode != "sidecar" else self.targets[1])
                original = target.read_bytes()
                if mode == "missing": target.unlink()
                else: target.write_bytes(b"drift")
                with self.assertRaises(QUEUE.QueueError): self.validate(packet, queue)
                target.write_bytes(original)

    def test_rejects_rights_lineage_and_required_evidence_drift(self):
        packet = self.packet(); packet["source_selection"]["sha256"] = "d" * 64
        with self.assertRaises(QUEUE.QueueError): self.validate(packet)
        for task_id in ("VERIFY-REGISTRY-DISCOVERY", "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"):
            queue = copy.deepcopy(self.queue); queue["tasks"][task_id]["status"] = "PENDING"
            with self.subTest(task_id=task_id), self.assertRaises(QUEUE.QueueError): self.validate(self.packet(), queue)

    def test_rejects_queue_profile_package_and_exact_six_packet_drift(self):
        mutations = (
            ("queue_id", "wrong-queue"),
            ("plan_digest", "0" * 64),
            ("target_realpaths", list(reversed(self.targets))),
            ("current_hashes", {**self.hashes, "/extra": "0" * 64}),
            ("profile_binding", {"contract_sha256": "0" * 64}),
            ("package_validation", {"zip_sha256": "0" * 64}),
        )
        for field, value in mutations:
            packet = self.packet()
            packet[field] = value
            with self.subTest(field=field), self.assertRaises(QUEUE.QueueError):
                self.validate(packet)

    def test_rejects_g15_finding_delegated_slice_and_non_v4(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"]["g15"] = {"definition": {"finding_binding": {"finding_id": "G15-CURRENT-PACKAGE-FRESHNESS"}}}
        with self.assertRaises(QUEUE.QueueError): self.validate(self.packet(), queue)
        queue = copy.deepcopy(self.queue)
        queue["tasks"]["slice"] = {"result": {"delegated_current_build_prerequisite": {}}}
        with self.assertRaises(QUEUE.QueueError): self.validate(self.packet(), queue)
        queue = copy.deepcopy(self.queue)
        queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"]["memory_settlement"]["schema_version"] = QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V3
        with self.assertRaises(QUEUE.QueueError): self.validate(self.packet(), queue)

    def test_empty_scope_is_only_for_g01_g08_without_g15(self):
        actionable = {finding_id: (finding_id, {}) for finding_id in ("G01-LIVE-RUNTIME-PARITY-DR_QUEUEIFT",)}
        with self.assertRaises(QUEUE.QueueError): QUEUE.validate_empty_healthy_current_scope(actionable, [], list(actionable))
        actionable = {finding_id: (finding_id, {}) for finding_id in ("G01-LIVE-RUNTIME-PARITY-DRIFT", "G08-DURABLE-MEMORY-PARITY")}
        QUEUE.validate_empty_healthy_current_scope(actionable, [], sorted(actionable))
        actionable["G15-CURRENT-PACKAGE-FRESHNESS"] = ("g15", {})
        with self.assertRaises(QUEUE.QueueError): QUEUE.validate_empty_healthy_current_scope(actionable, [], sorted(actionable))

    def test_existing_delegated_rebuild_result_cannot_mix_acceptance(self):
        record = {"definition": {"id": "VERIFY-BUILD-CURRENT-PACKAGE", "action_class": "A4"}}
        queue = copy.deepcopy(self.queue)
        queue["tasks"]["slice"] = {"result": {"delegated_current_build_prerequisite": {}}}
        value = {"schema_version": QUEUE.RESULT_SCHEMA, "task_id": "VERIFY-BUILD-CURRENT-PACKAGE", "outcome": "SUCCEEDED", "redacted_summary": "x", "evidence_refs": ["x"], "sensitive_data_included": False, "raw_session_content_included": False, "runtime_mutation": False, "healthy_current_acceptance": self.packet()}
        with self.assertRaises(QUEUE.QueueError): QUEUE.validate_result(value, "VERIFY-BUILD-CURRENT-PACKAGE", record, queue)

    def test_legacy_nondelegated_success_without_acceptance_is_unchanged(self):
        record = {"definition": {"id": "VERIFY-BUILD-CURRENT-PACKAGE", "action_class": "A4"}}
        for mutation in (False, True):
            value = {
                "schema_version": QUEUE.RESULT_SCHEMA,
                "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
                "outcome": "SUCCEEDED",
                "redacted_summary": "Historical nondelegated build result.",
                "evidence_refs": ["legacy-nondelegated"],
                "sensitive_data_included": False,
                "raw_session_content_included": False,
                "runtime_mutation": mutation,
            }
            with self.subTest(mutation=mutation):
                self.assertEqual(
                    QUEUE.validate_result(value, "VERIFY-BUILD-CURRENT-PACKAGE", record, self.queue),
                    value,
                )

    def test_checksum_sidecar_rejects_every_path_bearing_token(self):
        sidecar = Path(self.targets[1])
        artifact = Path(self.targets[0])
        original = sidecar.read_bytes()
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        for raw in (
            f"{digest}  ../{artifact.name}\n",
            f"{digest}  nested/{artifact.name}\n",
            f"{digest}  /tmp/{artifact.name}\n",
            f"{digest}  nested\\{artifact.name}\n",
            f"{digest}  {artifact.name}",
            f"{digest}  {artifact.name} extra\n",
            f"{digest} {artifact.name}\n",
        ):
            with self.subTest(raw=raw):
                sidecar.write_text(raw)
                hashes = {
                    target: hashlib.sha256(Path(target).read_bytes()).hexdigest()
                    for target in self.targets
                }
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.healthy_current_checksum_bindings(self.queue, hashes)
        sidecar.write_bytes(original)

    def test_rejects_between_snapshot_drift_without_atomic_write(self):
        packet = self.packet()
        packet["queue_sha256"] = hashlib.sha256(self.queue_path.read_bytes()).hexdigest()
        self.packet_path.write_text(json.dumps(packet) + "\n")
        os.chmod(self.packet_path, 0o600)
        drifted = dict(self.hashes)
        drifted[self.targets[0]] = "0" * 64
        with mock.patch.object(QUEUE, "validate_queue_data"), mock.patch.object(QUEUE, "validate_current_profile_live_binding"), mock.patch.object(QUEUE, "validate_current_profile_zip", return_value=self.package_validation), mock.patch.object(QUEUE, "healthy_current_hashes", side_effect=[(self.targets, self.hashes), (self.targets, self.hashes), (self.targets, drifted)]), mock.patch.object(QUEUE, "refresh"), mock.patch.object(QUEUE, "atomic_write") as write:
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.accept_healthy_current(self.queue_path, self.packet_path, self.queue["revision"], packet["queue_sha256"])
            write.assert_not_called()


if __name__ == "__main__":
    unittest.main()
