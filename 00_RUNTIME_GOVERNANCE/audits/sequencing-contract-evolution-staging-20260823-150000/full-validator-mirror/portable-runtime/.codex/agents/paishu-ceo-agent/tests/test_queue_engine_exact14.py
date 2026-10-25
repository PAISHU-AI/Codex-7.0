import copy
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parent
SCRIPT_ROOT = ROOT if (ROOT / "task_queue.py").is_file() else ROOT.parent / "scripts"
CONTRACT_ROOT = ROOT if (ROOT / "executable-task-catalog.json").is_file() else ROOT.parent / "contracts"
PROJECT = next(path for path in ROOT.parents if (path / "portable-runtime").is_dir())
SUPERSEDED_CATALOG_SHA256 = "e929f115e06faef82971b399d70ce8504c8f47c178a0284637d7749b2d238441"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tq = load("candidate_task_queue", SCRIPT_ROOT / "task_queue.py")
tx = load("candidate_exact14", SCRIPT_ROOT / "exact_manifest_transaction.py")
canonical_tq = load(
    "canonical_task_queue",
    PROJECT
    / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py",
)


class QueueEngineExact14Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.project = Path(self.temp.name).resolve()
        (self.project / "AGENTS.md").write_text("fixture\n", encoding="utf-8")
        (self.project / "00_RUNTIME_GOVERNANCE").mkdir()
        self.agent = self.project / "portable-runtime/.codex/agents/paishu-ceo-agent"
        (self.agent / "contracts").mkdir(parents=True)
        (self.agent / "scripts").mkdir()
        (self.agent / "contracts/executable-task-catalog.json").write_bytes(
            (CONTRACT_ROOT / "executable-task-catalog.json").read_bytes()
        )
        (self.agent / "contracts/internal-capability-registry.json").write_bytes(
            (CONTRACT_ROOT / "internal-capability-registry.json").read_bytes()
        )
        (self.agent / "scripts/exact_manifest_transaction.py").write_bytes(
            (SCRIPT_ROOT / "exact_manifest_transaction.py").read_bytes()
        )
        self.targets = []
        for rel in sorted(tx.EXPECTED):
            path = self.project / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("old:" + rel, encoding="utf-8")
            path.chmod(0o644)
            self.targets.append(
                {
                    "relative_path": rel,
                    "pre_sha256": tx.fsha(path),
                    "pre_mode": 0o644,
                }
            )
        self.generator = self.project / "generator.py"
        lines = ["from pathlib import Path", "OUT=Path('.')", "def main():"]
        for rel in sorted(tx.EXPECTED):
            body = rel.removeprefix("00_RUNTIME_GOVERNANCE/")
            content = "{}" if rel.endswith(".json") else "new:" + rel
            lines.append(
                f" p=OUT/{body!r};p.parent.mkdir(parents=True,exist_ok=True);p.write_text({content!r})"
            )
        self.generator.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.queue_path = self.project / "queue.json"
        self.queue = {
            "queue_id": "queue-fixture",
            "revision": 17,
            "project_root": str(self.project),
            "catalog_path": str(self.agent / "contracts/executable-task-catalog.json"),
            "catalog_sha256": tq.sha256_file(
                self.agent / "contracts/executable-task-catalog.json"
            ),
            "audit_lineage": {
                "audit_id": "audit-fixture",
                "artifact_set_sha256": "4" * 64,
            },
            "tasks": {
                "REMEDIATE-REFRESH-MANIFESTS": {
                    "status": "READY",
                    "definition": {
                        "kind": "command",
                        "action_class": "A2",
                        "handler": "generate-runtime-governance-manifests",
                        "timeout_seconds": 30,
                        "command_semantics": "gate",
                        "accepted_exit_codes": [0],
                    },
                }
            },
        }
        self.queue_path.write_text(json.dumps(self.queue), encoding="utf-8")
        binding = {
            "queue_id": self.queue["queue_id"],
            "queue_path": str(self.queue_path),
            "binding_revision": self.queue["revision"],
            "queue_sha256": tq.sha256_file(self.queue_path),
            "catalog_sha256": self.queue["catalog_sha256"],
            "engine_sha256": tq.engine_sha256(),
            "audit_id": self.queue["audit_lineage"]["audit_id"],
            "artifact_set_sha256": self.queue["audit_lineage"]["artifact_set_sha256"],
            "task_id": "REMEDIATE-REFRESH-MANIFESTS",
            "target_set_digest": tq.sha256_bytes(tq.canonical_json(self.targets)),
        }
        self.plan = tx.make_plan(
            self.project,
            self.generator,
            self.targets,
            tx.fsha(self.generator),
            binding,
        )
        auth_root = self.project / "00_RUNTIME_GOVERNANCE/queues/authorizations"
        auth_root.mkdir(parents=True)
        stem = self.queue["queue_id"] + "-REMEDIATE-REFRESH-MANIFESTS"
        self.plan_path = auth_root / (stem + "-plan.json")
        self.auth_path = auth_root / (stem + "-authorization.json")
        self.plan_path.write_text(json.dumps(self.plan), encoding="utf-8")
        self.plan_path.chmod(0o600)
        auth = {
            "schema_version": tx.AUTH,
            "approved": True,
            "plan_id": self.plan["plan_id"],
            "plan_sha256": tx.fsha(self.plan_path),
            "queue_binding": self.plan["queue_binding"],
            "target_realpaths": [
                str(self.project / row["relative_path"])
                for row in self.plan["targets"]
            ],
        }
        self.auth_path.write_text(json.dumps(auth), encoding="utf-8")
        self.auth_path.chmod(0o600)

    def tearDown(self):
        self.temp.cleanup()

    def test_full_catalog_binding_in_formal_layout(self):
        catalog, digest, summary = tq.load_catalog(
            self.agent / "contracts/executable-task-catalog.json"
        )
        self.assertEqual(summary["task_count"], 104)
        self.assertEqual(digest, self.queue["catalog_sha256"])
        task = next(
            item
            for item in catalog["tasks"]
            if item["id"] == "REMEDIATE-REFRESH-MANIFESTS"
        )
        self.assertEqual(
            task["handler"], "generate-runtime-governance-manifests"
        )

    def test_superseded_catalog_hash_cannot_bind_candidate(self):
        with self.assertRaises(tq.QueueError):
            tq.load_queue_bound_catalog(
                self.agent / "contracts/executable-task-catalog.json",
                SUPERSEDED_CATALOG_SHA256,
                allow_complete_legacy=False,
            )

    def test_preclaim_validates_private_queue_bound_plan_and_fixed_argv(self):
        self.assertEqual(
            tq.HANDLER_PREFLIGHTS["generate-runtime-governance-manifests"],
            "project-writer-manifests",
        )
        argv = tq.handler_argv(self.queue, "REMEDIATE-REFRESH-MANIFESTS")
        self.assertEqual(
            argv,
            [
                os.sys.executable,
                "-B",
                str(self.agent / "scripts/exact_manifest_transaction.py"),
                "apply",
                "--plan",
                str(self.plan_path),
                "--authorization",
                str(self.auth_path),
            ],
        )
        tq.preflight_handler_argv(
            self.queue, "REMEDIATE-REFRESH-MANIFESTS", argv, self.queue_path
        )

    def test_queue_bound_agent_wrapper_may_be_outside_project(self):
        external = self.project.parent / (self.project.name + "-bound-agent")
        try:
            (external / "contracts").mkdir(parents=True)
            (external / "scripts").mkdir()
            catalog = external / "contracts/executable-task-catalog.json"
            catalog.write_bytes((CONTRACT_ROOT / "executable-task-catalog.json").read_bytes())
            (external / "contracts/internal-capability-registry.json").write_bytes(
                (CONTRACT_ROOT / "internal-capability-registry.json").read_bytes()
            )
            wrapper = external / "scripts/exact_manifest_transaction.py"
            wrapper.write_bytes((SCRIPT_ROOT / "exact_manifest_transaction.py").read_bytes())
            self.queue["catalog_path"] = str(catalog)
            self.queue_path.write_text(json.dumps(self.queue), encoding="utf-8")
            binding = dict(self.plan["queue_binding"])
            binding["queue_sha256"] = tq.sha256_file(self.queue_path)
            plan = tx.make_plan(
                self.project, self.generator, self.targets, tx.fsha(self.generator), binding
            )
            self.plan_path.write_text(json.dumps(plan), encoding="utf-8")
            self.plan_path.chmod(0o600)
            auth = {
                "schema_version": tx.AUTH,
                "approved": True,
                "plan_id": plan["plan_id"],
                "plan_sha256": tx.fsha(self.plan_path),
                "queue_binding": plan["queue_binding"],
                "target_realpaths": [str(self.project / row["relative_path"]) for row in plan["targets"]],
            }
            self.auth_path.write_text(json.dumps(auth), encoding="utf-8")
            self.auth_path.chmod(0o600)
            argv = tq.handler_argv(self.queue, "REMEDIATE-REFRESH-MANIFESTS")
            self.assertEqual(Path(argv[2]), wrapper)
            tq.preflight_handler_argv(
                self.queue, "REMEDIATE-REFRESH-MANIFESTS", argv, self.queue_path
            )
        finally:
            import shutil
            shutil.rmtree(external, ignore_errors=True)

    def test_wrapper_outside_bound_agent_root_is_rejected(self):
        argv = tq.handler_argv(self.queue, "REMEDIATE-REFRESH-MANIFESTS")
        argv[2] = str(self.generator)
        with self.assertRaises(tq.QueueError):
            tq.preflight_handler_argv(
                self.queue, "REMEDIATE-REFRESH-MANIFESTS", argv, self.queue_path
            )

    def test_preclaim_mode_drift_is_zero_queue_write(self):
        before = self.queue_path.read_bytes()
        self.auth_path.chmod(0o644)
        with self.assertRaises(tq.QueueError):
            tq.preflight_handler_argv(
                self.queue,
                "REMEDIATE-REFRESH-MANIFESTS",
                tq.handler_argv(self.queue, "REMEDIATE-REFRESH-MANIFESTS"),
                self.queue_path,
            )
        self.assertEqual(self.queue_path.read_bytes(), before)

    def test_preclaim_plan_or_authorization_drift_is_zero_queue_write(self):
        before = self.queue_path.read_bytes()
        auth = json.loads(self.auth_path.read_text(encoding="utf-8"))
        auth["queue_binding"]["audit_id"] = "drift"
        self.auth_path.write_text(json.dumps(auth), encoding="utf-8")
        self.auth_path.chmod(0o600)
        with self.assertRaises(tq.QueueError):
            tq._exact14_manifest_preflight(self.project, self.queue, self.queue_path)
        self.assertEqual(self.queue_path.read_bytes(), before)

    def test_strict_receipt_accepts_exact_poststate_and_rejects_extra_field(self):
        receipt = tx.apply(self.plan_path, self.auth_path)
        encoded = json.dumps(receipt).encode("utf-8")
        self.assertEqual(tq.validate_exact14_manifest_receipt(self.queue, encoded), receipt)
        bad = copy.deepcopy(receipt)
        bad["unbound"] = True
        with self.assertRaises(tq.QueueError):
            tq.validate_exact14_manifest_receipt(
                self.queue, json.dumps(bad).encode("utf-8")
            )

    def test_receipt_rejects_legacy_path_and_posthash_drift(self):
        receipt = tx.apply(self.plan_path, self.auth_path)
        first = Path(receipt["targets"][0]["path"])
        first.write_text("drift", encoding="utf-8")
        with self.assertRaises(tq.QueueError):
            tq.validate_exact14_manifest_receipt(
                self.queue, json.dumps(receipt).encode("utf-8")
            )
        (self.project / tx.LEGACY).mkdir(parents=True)
        with self.assertRaises(tq.QueueError):
            tq.validate_exact14_manifest_receipt(
                self.queue, json.dumps(receipt).encode("utf-8")
            )

    def test_nonmanifest_handler_argv_is_unchanged(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"] = {
            "STATUS-RUNTIME-VERSION": {
                "definition": {
                    "kind": "command",
                    "handler": "audit-runtime-version",
                }
            }
        }
        self.assertEqual(
            tq.handler_argv(queue, "STATUS-RUNTIME-VERSION"),
            canonical_tq.handler_argv(queue, "STATUS-RUNTIME-VERSION"),
        )

    def delegated_fixture(self):
        targets = sorted(str(self.project / relative) for relative in tx.EXPECTED)
        binding = {
            "target_realpaths": targets,
            "phase": "A3",
        }
        queue = {
            "queue_id": "queue-fixture",
            "project_root": str(self.project),
            "plan_digest": "1" * 64,
            "target_bindings_digest": "2" * 64,
            "phase_slice_bindings_digest": "3" * 64,
            "finding_snapshot_sha256": "5" * 64,
            "audit_lineage": {
                "audit_id": "audit-fixture",
                "artifact_set_sha256": "4" * 64,
            },
            "tasks": {
                "REMEDIATE-REFRESH-MANIFESTS": {
                    "status": "PENDING",
                    "definition": {
                        "id": "REMEDIATE-REFRESH-MANIFESTS",
                        "kind": "command",
                        "handler": "generate-runtime-governance-manifests",
                    },
                },
                "REMEDIATE-SLICE-fixture": {
                    "status": "RUNNING",
                    "result": None,
                    "definition": {
                        "id": "REMEDIATE-SLICE-fixture",
                        "kind": "finding-remediation-slice",
                        "action_class": "A3",
                        "phase_slice_binding": binding,
                    },
                },
            },
        }
        delegated = {
            "schema_version": tq.DELEGATED_FIXED_TASK_PREREQUISITE_SCHEMA,
            "fixed_task_id": "REMEDIATE-REFRESH-MANIFESTS",
            "fixed_handler": "generate-runtime-governance-manifests",
            "queue_id": queue["queue_id"],
            "audit_id": queue["audit_lineage"]["audit_id"],
            "artifact_set_sha256": queue["audit_lineage"]["artifact_set_sha256"],
            "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
            "plan_digest": queue["plan_digest"],
            "target_bindings_digest": queue["target_bindings_digest"],
            "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
            "target_set_digest": tq.sha256_bytes(tq.canonical_json(targets)),
            "preflight_evidence": ["exact14-plan-bound", "14-prehashes-current"],
            "runtime_mutation": False,
            "finding_closed": False,
            "mutation_authority": False,
            "settlement_receipt_sha256": None,
            "poststate_digest": None,
        }
        result = {
            "schema_version": tq.RESULT_SCHEMA,
            "task_id": "REMEDIATE-SLICE-fixture",
            "outcome": "SUCCEEDED",
            "redacted_summary": "Delegated only to the bound fixed exact14 task.",
            "evidence_refs": ["delegated-fixed-task-prerequisite"],
            "verification_evidence": ["exact14-preflight"],
            "delegated_fixed_task_prerequisite": delegated,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        return queue, result

    def test_delegated_prerequisite_accepts_false_mutation_and_does_not_close_finding(self):
        queue, result = self.delegated_fixture()
        record = queue["tasks"]["REMEDIATE-SLICE-fixture"]
        validated = tq.validate_result(result, result["task_id"], record, queue)
        delegated = validated["delegated_fixed_task_prerequisite"]
        self.assertFalse(delegated["runtime_mutation"])
        self.assertFalse(delegated["finding_closed"])
        self.assertFalse(delegated["mutation_authority"])

    def test_delegated_prerequisite_rejects_generic_handler_digest_and_target_substitution(self):
        for field, value in (
            ("fixed_handler", "generic-handler"),
            ("plan_digest", "0" * 64),
            ("target_set_digest", "0" * 64),
            ("fixed_task_id", "REMEDIATE-SYNC-LIVE"),
        ):
            queue, result = self.delegated_fixture()
            result["delegated_fixed_task_prerequisite"][field] = value
            with self.subTest(field=field), self.assertRaises(tq.QueueError):
                tq.validate_result(
                    result, result["task_id"],
                    queue["tasks"]["REMEDIATE-SLICE-fixture"], queue,
                )

    def test_delegated_prerequisite_rejects_empty_evidence_mutation_authority_and_early_close(self):
        mutations = (
            lambda d: d.__setitem__("preflight_evidence", []),
            lambda d: d.__setitem__("runtime_mutation", True),
            lambda d: d.__setitem__("mutation_authority", True),
            lambda d: d.__setitem__("finding_closed", True),
        )
        for mutate in mutations:
            queue, result = self.delegated_fixture()
            mutate(result["delegated_fixed_task_prerequisite"])
            with self.assertRaises(tq.QueueError):
                tq.validate_result(
                    result, result["task_id"],
                    queue["tasks"]["REMEDIATE-SLICE-fixture"], queue,
                )

    def test_strict_exact14_receipt_settles_delegated_finding_after_poststates(self):
        queue, result = self.delegated_fixture()
        receipt = tx.apply(self.plan_path, self.auth_path)
        queue["tasks"]["REMEDIATE-REFRESH-MANIFESTS"]["status"] = "SUCCEEDED"
        queue["tasks"]["REMEDIATE-REFRESH-MANIFESTS"]["command_evidence"] = {
            "stdout_sha256": tq.exact14_receipt_stdout_digest(receipt),
        }
        queue["tasks"]["REMEDIATE-SLICE-fixture"]["status"] = "SUCCEEDED"
        queue["tasks"]["REMEDIATE-SLICE-fixture"]["result"] = result
        tq.settle_delegated_fixed_task_prerequisites(queue, receipt)
        delegated = result["delegated_fixed_task_prerequisite"]
        self.assertTrue(delegated["finding_closed"])
        self.assertEqual(delegated["poststate_digest"], tq.exact14_poststate_digest(queue))
        tq.validate_result(
            result, result["task_id"],
            queue["tasks"]["REMEDIATE-SLICE-fixture"], queue,
        )

    def test_delegated_settlement_rejects_receipt_or_poststate_drift(self):
        queue, result = self.delegated_fixture()
        receipt = tx.apply(self.plan_path, self.auth_path)
        queue["tasks"]["REMEDIATE-REFRESH-MANIFESTS"]["status"] = "SUCCEEDED"
        queue["tasks"]["REMEDIATE-REFRESH-MANIFESTS"]["command_evidence"] = {
            "stdout_sha256": tq.exact14_receipt_stdout_digest(receipt),
        }
        queue["tasks"]["REMEDIATE-SLICE-fixture"]["status"] = "SUCCEEDED"
        queue["tasks"]["REMEDIATE-SLICE-fixture"]["result"] = result
        tq.settle_delegated_fixed_task_prerequisites(queue, receipt)
        result["delegated_fixed_task_prerequisite"]["settlement_receipt_sha256"] = "0" * 64
        with self.assertRaises(tq.QueueError):
            tq.validate_result(
                result, result["task_id"],
                queue["tasks"]["REMEDIATE-SLICE-fixture"], queue,
            )
        result["delegated_fixed_task_prerequisite"]["settlement_receipt_sha256"] = (
            tq.exact14_receipt_stdout_digest(receipt)
        )
        result["delegated_fixed_task_prerequisite"]["poststate_digest"] = "0" * 64
        with self.assertRaises(tq.QueueError):
            tq.validate_result(
                result, result["task_id"],
                queue["tasks"]["REMEDIATE-SLICE-fixture"], queue,
            )

    def test_postclaim_receipt_failure_clears_lease(self):
        state = copy.deepcopy(self.queue)
        task = state["tasks"]["REMEDIATE-REFRESH-MANIFESTS"]
        task["lease"] = None
        claimed = copy.deepcopy(state)
        claimed_task = claimed["tasks"]["REMEDIATE-REFRESH-MANIFESTS"]
        claimed_task["status"] = "RUNNING"
        claimed_task["lease"] = {
            "worker": "queue-engine",
            "token": "lease-token",
            "claimed_at": "2026-08-22T00:00:00+00:00",
            "expires_at": "2026-08-22T00:01:00+00:00",
        }
        durable = copy.deepcopy(claimed)

        def settle(path, task_id, token, operation):
            self.assertEqual(token, "lease-token")
            operation(durable)
            return durable, None

        completed = mock.Mock(returncode=0, stdout=b"{}", stderr=b"")
        with (
            mock.patch.object(tq, "load_queue", return_value=state),
            mock.patch.object(tq, "preflight_handler_argv"),
            mock.patch.object(tq, "claim_task", return_value=claimed),
            mock.patch.object(tq.subprocess, "run", return_value=completed),
            mock.patch.object(tq, "mutate_owned_lease", side_effect=settle),
        ):
            result = tq.execute_task(
                self.queue_path, "REMEDIATE-REFRESH-MANIFESTS", state["revision"]
            )
        record = result["tasks"]["REMEDIATE-REFRESH-MANIFESTS"]
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])
        self.assertEqual(
            record["command_evidence"]["error_code"], "MANIFEST14_RECEIPT_INVALID"
        )

    def test_interrupt_path_persists_lease_cleanup_before_reraise(self):
        state = copy.deepcopy(self.queue)
        claimed = copy.deepcopy(state)
        record = claimed["tasks"]["REMEDIATE-REFRESH-MANIFESTS"]
        record["status"] = "RUNNING"
        record["lease"] = {
            "worker": "queue-engine",
            "token": "lease-token",
            "claimed_at": "2026-08-22T00:00:00+00:00",
            "expires_at": "2026-08-22T00:01:00+00:00",
        }
        durable = copy.deepcopy(claimed)

        def settle(path, task_id, token, operation):
            operation(durable)
            return durable, None

        with (
            mock.patch.object(tq, "load_queue", return_value=state),
            mock.patch.object(tq, "preflight_handler_argv"),
            mock.patch.object(tq, "claim_task", return_value=claimed),
            mock.patch.object(tq.subprocess, "run", side_effect=KeyboardInterrupt()),
            mock.patch.object(tq, "mutate_owned_lease", side_effect=settle),
        ):
            with self.assertRaises(KeyboardInterrupt):
                tq.execute_task(
                    self.queue_path,
                    "REMEDIATE-REFRESH-MANIFESTS",
                    state["revision"],
                )
        record = durable["tasks"]["REMEDIATE-REFRESH-MANIFESTS"]
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])


if __name__ == "__main__":
    unittest.main()
