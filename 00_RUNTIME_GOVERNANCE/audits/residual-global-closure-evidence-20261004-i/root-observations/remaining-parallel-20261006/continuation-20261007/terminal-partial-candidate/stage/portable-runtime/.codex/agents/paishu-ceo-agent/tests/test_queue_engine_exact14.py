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
            Path(tx.__file__).read_bytes()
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
        lines.append(' print(\'{"generator_counts":14}\')')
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

    def test_standalone_generator_keeps_its_original_stdout(self):
        import subprocess, sys
        destination = self.project / "standalone-output"
        code = "import importlib.util,sys;from pathlib import Path;s=importlib.util.spec_from_file_location('standalone_generator',sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);m.OUT=Path(sys.argv[2]);m.main()"
        completed = subprocess.run([sys.executable, "-B", "-c", code, str(self.generator), str(destination)], capture_output=True, text=True, check=False)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(json.loads(completed.stdout), {"generator_counts": 14})
        self.assertEqual(tx._inventory(destination), tx.EXPECTED)

    def test_cli_stdout_is_one_strict_receipt_after_noisy_generator(self):
        import subprocess, sys
        before_queue = self.queue_path.read_bytes()
        completed = subprocess.run([sys.executable, "-B", str(self.agent / "scripts/exact_manifest_transaction.py"), "apply", "--plan", str(self.plan_path), "--authorization", str(self.auth_path)], capture_output=True, text=True, check=False)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        receipt = json.loads(completed.stdout)
        self.assertNotIn("generator_counts", completed.stdout)
        self.assertEqual(completed.stderr, "")
        self.assertEqual(receipt["target_count"], 14)
        self.assertEqual(tq.validate_exact14_manifest_receipt(self.queue, completed.stdout.encode()), receipt)
        for row in receipt["targets"]:
            self.assertEqual(tq.sha256_file(Path(row["path"])), row["post_sha256"])
        self.assertEqual(self.queue_path.read_bytes(), before_queue)
        with self.assertRaises(tq.QueueError):
            tq.validate_exact14_manifest_receipt(self.queue, (completed.stdout + "{}\n").encode())

    def test_noisy_invalid_staging_is_blocked_before_any_target_write(self):
        import subprocess, sys
        before = {row["relative_path"]: (self.project / row["relative_path"]).read_bytes() for row in self.targets}
        self.generator.write_text(self.generator.read_text() + " p=OUT/'unexpected.json';p.write_text('{}')\n")
        self.plan = tx.make_plan(self.project, self.generator, self.targets, tx.fsha(self.generator), self.plan["queue_binding"])
        self.plan_path.write_text(json.dumps(self.plan)); self.plan_path.chmod(0o600)
        auth = {"schema_version": tx.AUTH, "approved": True, "plan_id": self.plan["plan_id"], "plan_sha256": tx.fsha(self.plan_path), "queue_binding": self.plan["queue_binding"], "target_realpaths": [str(self.project / row["relative_path"]) for row in self.plan["targets"]]}
        self.auth_path.write_text(json.dumps(auth)); self.auth_path.chmod(0o600)
        completed = subprocess.run([sys.executable, "-B", str(self.agent / "scripts/exact_manifest_transaction.py"), "apply", "--plan", str(self.plan_path), "--authorization", str(self.auth_path)], capture_output=True, text=True, check=False)
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(json.loads(completed.stdout)["status"], "blocked")
        self.assertNotIn("generator_counts", completed.stdout)
        self.assertEqual(before, {row["relative_path"]: (self.project / row["relative_path"]).read_bytes() for row in self.targets})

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

    def test_post_exact14_recovery_settles_raw_running_queue_without_rerun(self):
        relative = Path(
            "00_RUNTIME_GOVERNANCE/queues/"
            "queue-20260823-partial-closeout-remediation-successor.json"
        )
        fixture_root = next(
            (
                root for root in (PROJECT, *ROOT.parents)
                if (root / relative).is_file()
            ),
            None,
        )
        if fixture_root is None:
            self.skipTest("post-exact14 recovery fixture is unavailable")
        source = (fixture_root / relative).resolve()
        plan_path = fixture_root / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-6b1f72a1c5752c433a764046-REMEDIATE-REFRESH-MANIFESTS-plan.json"
        exact_auth_path = fixture_root / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-6b1f72a1c5752c433a764046-REMEDIATE-REFRESH-MANIFESTS-authorization.json"
        if not source.is_file() or not plan_path.is_file() or not exact_auth_path.is_file():
            self.skipTest("post-exact14 recovery fixture is unavailable")
        raw = tq.read_private_json_with_sha(source)[0]
        if raw.get("revision") != 17 or raw["tasks"][tq.DELEGATED_EXACT14_TASK_ID].get("status") != "RUNNING":
            self.skipTest("post-exact14 recovery fixture is not at rev17 RUNNING")
        queue_path = self.project / "post-exact14-queue.json"
        queue_path.write_bytes(source.read_bytes())
        queue_path.chmod(0o600)
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        exact_auth = json.loads(exact_auth_path.read_text(encoding="utf-8"))
        poststates = [{
            "path": str(Path(plan["project_root"]) / row["relative_path"]),
            "pre_sha256": row["pre_sha256"],
            "post_sha256": tq.sha256_file(Path(plan["project_root"]) / row["relative_path"]),
            "mode": row["pre_mode"],
        } for row in plan["targets"]]
        receipt = {
            "schema_version": "paishu-ceo-agent/exact14-manifest-receipt-v1",
            "status": "applied", "plan_id": plan["plan_id"],
            "plan_digest": plan["plan_digest"],
            "authorization_sha256": tq.sha256_file(exact_auth_path),
            "queue_binding": plan["queue_binding"], "target_count": 14,
            "targets": poststates, "rollback_used": False,
            "legacy_deleted": False, "extra_outputs": 0,
        }
        stdout = (json.dumps(receipt, sort_keys=True) + "\n").encode("utf-8")
        lease = raw["tasks"][tq.DELEGATED_EXACT14_TASK_ID]["lease"]
        authorization = {
            "schema_version": tq.POST_EXACT14_RECOVERY_SCHEMA,
            "operation": tq.POST_EXACT14_RECOVERY_OPERATION,
            "decision": "approved", "queue_id": raw["queue_id"],
            "run_id": raw["run_id"], "queue_path": str(queue_path),
            "queue_revision": raw["revision"],
            "queue_sha256": tq.sha256_file(queue_path),
            "task_id": tq.DELEGATED_EXACT14_TASK_ID,
            "lease_token_sha256": tq.sha256_bytes(lease["token"].encode("utf-8")),
            "lease_expires_at": lease["expires_at"],
            "engine_sha256": tq.engine_sha256(),
            "audit_id": raw["audit_lineage"]["audit_id"],
            "artifact_set_sha256": raw["audit_lineage"]["artifact_set_sha256"],
            "finding_snapshot_sha256": raw["finding_snapshot_sha256"],
            "plan_digest": raw["plan_digest"],
            "target_bindings_digest": raw["target_bindings_digest"],
            "phase_slice_bindings_digest": raw["phase_slice_bindings_digest"],
            "exact14_plan_path": str(plan_path),
            "exact14_plan_sha256": tq.sha256_file(plan_path),
            "exact14_authorization_path": str(exact_auth_path),
            "exact14_authorization_sha256": tq.sha256_file(exact_auth_path),
            "target_set_digest": plan["queue_binding"]["target_set_digest"],
            "poststates": poststates,
            "stdout_sha256": tq.sha256_bytes(stdout),
            "no_generator_rerun": True, "mutation_authority": False,
            "target_mutation_authority": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        authorization_path = self.project / "post-exact14-recovery-auth.json"
        authorization_path.write_text(json.dumps(authorization), encoding="utf-8")
        authorization_path.chmod(0o600)
        recovered = tq.recover_post_exact14_finalization(
            queue_path, authorization_path, raw["revision"],
            tq.sha256_file(queue_path),
        )
        record = recovered["tasks"][tq.DELEGATED_EXACT14_TASK_ID]
        self.assertEqual(record["status"], "SUCCEEDED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["command_evidence"]["stdout_sha256"], authorization["stdout_sha256"])
        delegated = recovered["tasks"][
            "REMEDIATE-SLICE-1b77fb153b91d5e4d86b4d44f7598298"
        ]["result"]["delegated_fixed_task_prerequisite"]
        self.assertTrue(delegated["finding_closed"])

class PermanentExact14NativeFinalizationTests(unittest.TestCase):
    """Real Queue APIs and real transaction subprocesses on owned fixture projects."""
    def native_ready(self):
        from test_queue_e2e import UnifiedQueueE2E, QUEUE, packet, dump
        fixture = UnifiedQueueE2E()
        fixture.setUp()
        fixture.runner_patch.stop()  # Every subsequent command is a real local process.
        self.addCleanup(fixture.doCleanups)
        self.addCleanup(fixture.tearDown)
        for path in fixture.project.rglob('*.mjs'):
            path.write_text('// controlled prerequisite command\n')
        original_approval = fixture.approval
        def approval(queue, task, decision='approved'):
            approval_path = original_approval(queue, task, decision)
            value = json.loads(approval_path.read_text())
            binding = QUEUE.remediation_binding(queue['tasks'][task]['definition'])
            if binding and 'plan_authorization_bundle_path' in value:
                bundle_path = Path(value['plan_authorization_bundle_path'])
                bundle = json.loads(bundle_path.read_text())
                bundle['plan']['targets'] = [{'realpath': target, 'pre_sha256': QUEUE.sha256_file(Path(target)),
                                             'pre_mode': 0o644, 'target_parent_directory': None} for target in binding['target_realpaths']]
                dump(bundle_path, bundle)
                value['plan_authorization_bundle_sha256'] = QUEUE.sha256_file(bundle_path)
            dump(approval_path, value)
            return approval_path
        fixture.approval = approval
        finding = fixture.finding('G14-RESOURCE-DERIVED-METADATA', 'approval_required')
        finding['target_realpaths'] = sorted(str(fixture.project / rel) for rel in QUEUE.MANIFEST_EXACT14_RELATIVE_TARGETS)
        finding['current_pre_hashes'] = {path: QUEUE.sha256_file(Path(path)) for path in finding['target_realpaths']}
        fixture.advance_until('AUDIT-VALIDATE-ARTIFACTS')
        fixture.write_audit([finding])
        fixture.complete('AUDIT-VALIDATE-ARTIFACTS')
        queue = QUEUE.load_queue(fixture.queue_path)
        QUEUE.enqueue_findings(fixture.queue_path, fixture.audit / 'FINDINGS.jsonl', queue['revision'])
        while True:
            queue = QUEUE.load_queue(fixture.queue_path)
            if queue['tasks'][QUEUE.DELEGATED_EXACT14_TASK_ID]['status'] in {'READY', 'WAITING_APPROVAL'}:
                break
            available = [row for row in QUEUE.next_tasks(queue) if row['status'] in {'READY', 'WAITING_APPROVAL'}]
            self.assertTrue(available)
            task = available[0]['task_id']; record = queue['tasks'][task]
            if isinstance(record['definition'].get('phase_slice_binding'), dict) and record['status'] == 'WAITING_APPROVAL':
                QUEUE.approve_task(fixture.queue_path, task, fixture.approval(queue, task, 'approved'), queue['revision'])
                continue
            if isinstance(record['definition'].get('phase_slice_binding'), dict) and record['status'] == 'READY':
                queue = QUEUE.claim_task(fixture.queue_path, task, 'native-fixture-owner', 60, queue['revision'])
                record = queue['tasks'][task]
                result = packet(task); result['runtime_mutation'] = False
                result['delegated_fixed_task_prerequisite'] = {
                    'schema_version': QUEUE.DELEGATED_FIXED_TASK_PREREQUISITE_SCHEMA,
                    'fixed_task_id': QUEUE.DELEGATED_EXACT14_TASK_ID, 'fixed_handler': QUEUE.DELEGATED_EXACT14_HANDLER,
                    'queue_id': queue['queue_id'], 'audit_id': queue['audit_lineage']['audit_id'],
                    'artifact_set_sha256': queue['audit_lineage']['artifact_set_sha256'],
                    'finding_snapshot_sha256': queue['finding_snapshot_sha256'], 'plan_digest': queue['plan_digest'],
                    'target_bindings_digest': queue['target_bindings_digest'], 'phase_slice_bindings_digest': queue['phase_slice_bindings_digest'],
                    'target_set_digest': QUEUE.sha256_bytes(QUEUE.canonical_json(record['definition']['phase_slice_binding']['target_realpaths'])),
                    'runtime_mutation': False, 'mutation_authority': False,
                    'preflight_evidence': ['controlled-native-exact14-source-prestates'], 'finding_closed': False,
                    'settlement_receipt_sha256': None, 'poststate_digest': None}
                path = fixture.root / 'native-delegation-input.json'; dump(path, result)
                QUEUE.complete_task(fixture.queue_path, task, path, queue['revision'])
            else:
                fixture.complete(task)
        self.assertEqual(queue['tasks'][QUEUE.DELEGATED_EXACT14_TASK_ID]['status'], 'READY')
        fixture.prepare_exact14_manifest_authorization(queue)
        return fixture, QUEUE, queue

    def native_applied(self):
        fixture, runtime, ready = self.native_ready()
        plan_path, auth_path = runtime._exact14_manifest_paths(fixture.project, ready)
        authority = (plan_path, runtime.sha256_file(plan_path), auth_path, runtime.sha256_file(auth_path))
        runtime.preflight_handler_argv(ready, runtime.DELEGATED_EXACT14_TASK_ID,
                                      runtime.handler_argv(ready, runtime.DELEGATED_EXACT14_TASK_ID, fixture.queue_path), fixture.queue_path)
        claimed = runtime.claim_task(fixture.queue_path, runtime.DELEGATED_EXACT14_TASK_ID, 'queue-engine', 180, ready['revision'])
        completed = runtime.subprocess.run(runtime.handler_argv(ready, runtime.DELEGATED_EXACT14_TASK_ID, fixture.queue_path),
                                           cwd=fixture.project, capture_output=True, check=False)
        self.assertEqual(completed.returncode, 0, completed.stderr.decode())
        self.assertEqual(runtime.validate_exact14_manifest_receipt(claimed, completed.stdout)['target_count'], 14)
        # This proves the original stale-prehash failure is genuinely present.
        with self.assertRaises(runtime.QueueError):
            runtime.load_queue(fixture.queue_path)
        return fixture, runtime, ready, claimed, completed.stdout, authority

    def test_real_native_execute_settles_exact14_without_prestate_bypass(self):
        fixture, runtime, ready = self.native_ready()
        old = copy.deepcopy(ready)
        settled = runtime.execute_task(fixture.queue_path, runtime.DELEGATED_EXACT14_TASK_ID, ready['revision'])
        self.assertEqual(settled['tasks'][runtime.DELEGATED_EXACT14_TASK_ID]['status'], 'SUCCEEDED')
        self.assertIsNone(settled['tasks'][runtime.DELEGATED_EXACT14_TASK_ID]['lease'])
        self.assertEqual(settled['tasks'][runtime.DELEGATED_EXACT14_TASK_ID]['attempts'], 1)
        delegated = [rec['result']['delegated_fixed_task_prerequisite'] for rec in settled['tasks'].values()
                     if isinstance((rec.get('result') or {}).get('delegated_fixed_task_prerequisite'), dict)]
        self.assertEqual(len(delegated), 1); self.assertTrue(delegated[0]['finding_closed'])
        self.assertEqual(runtime.load_queue(fixture.queue_path), settled)
        self.assertEqual(settled['plan_digest'], old['plan_digest'])
        self.assertTrue(all(rec.get('approval') == old['tasks'][task].get('approval') for task, rec in settled['tasks'].items()))
        before = fixture.queue_path.read_bytes()
        with self.assertRaises(runtime.QueueError):
            runtime.execute_task(fixture.queue_path, runtime.DELEGATED_EXACT14_TASK_ID, settled['revision'])
        self.assertEqual(fixture.queue_path.read_bytes(), before)

    def test_applied_finalize_rejects_queue_receipt_authority_and_lease_drift_zero_write(self):
        fixture, runtime, ready, claimed, stdout, authority = self.native_applied()
        before = fixture.queue_path.read_bytes()
        def finish_should_not_run(_):
            self.fail('rejected proof must not enter completion')
        def reject(current_claim=claimed, current_stdout=stdout, current_authority=authority):
            raw = fixture.queue_path.read_bytes()
            with self.assertRaises(runtime.QueueError):
                runtime.finalize_exact14_owned_lease(fixture.queue_path, ready, current_claim,
                    runtime.sha256_bytes(runtime.canonical_json(current_claim)), current_stdout, *current_authority, finish_should_not_run)
            self.assertEqual(fixture.queue_path.read_bytes(), raw)
        fixture.queue_path.write_bytes(before + b' '); reject(); fixture.queue_path.write_bytes(before)
        receipt = json.loads(stdout); receipt['plan_digest'] = '0' * 64; reject(current_stdout=json.dumps(receipt).encode())
        receipt = json.loads(stdout); receipt['targets'].append(receipt['targets'][0]); reject(current_stdout=json.dumps(receipt).encode())
        plan_path = authority[0]; oldplan = plan_path.read_bytes(); plan_path.write_bytes(oldplan + b' ')
        reject(); plan_path.write_bytes(oldplan)
        authorization_path = authority[2]; oldauth = authorization_path.read_bytes()
        authorization_path.write_bytes(oldauth + b' '); reject(); authorization_path.write_bytes(oldauth)
        generator = fixture.project / 'scripts/generate_runtime_governance_manifests.py'
        original_generator = generator.read_bytes(); generator.write_bytes(original_generator + b'\n# unauthorized drift')
        reject(); generator.write_bytes(original_generator)
        expired = copy.deepcopy(claimed); expired['tasks'][runtime.DELEGATED_EXACT14_TASK_ID]['lease']['expires_at'] = '2020-01-01T00:00:00+00:00'
        runtime.atomic_write(fixture.queue_path, expired); reject(current_claim=expired); fixture.queue_path.write_bytes(before)
        parent = fixture.project / '00_RUNTIME_GOVERNANCE/manifests'
        moved = fixture.root / 'outside-manifest-fixture'; parent.rename(moved); parent.symlink_to(moved, target_is_directory=True)
        reject(); parent.unlink(); moved.rename(parent)
        target = Path(json.loads(stdout)['targets'][0]['path']); target.write_text('unapproved poststate')
        reject()

    def recovery_authorization(self, fixture, runtime, queue, stdout, authority):
        plan = json.loads(authority[0].read_text()); lease = queue['tasks'][runtime.DELEGATED_EXACT14_TASK_ID]['lease']
        result = {'schema_version': runtime.POST_EXACT14_RECOVERY_SCHEMA, 'operation': runtime.POST_EXACT14_RECOVERY_OPERATION,
            'decision': 'approved', 'queue_id': queue['queue_id'], 'run_id': queue['run_id'], 'queue_path': str(fixture.queue_path),
            'queue_revision': queue['revision'], 'queue_sha256': runtime.sha256_file(fixture.queue_path),
            'task_id': runtime.DELEGATED_EXACT14_TASK_ID, 'lease_token_sha256': runtime.sha256_bytes(lease['token'].encode()),
            'lease_expires_at': lease['expires_at'], 'engine_sha256': runtime.engine_sha256(),
            'audit_id': queue['audit_lineage']['audit_id'], 'artifact_set_sha256': queue['audit_lineage']['artifact_set_sha256'],
            'finding_snapshot_sha256': queue['finding_snapshot_sha256'], 'plan_digest': queue['plan_digest'],
            'target_bindings_digest': queue['target_bindings_digest'], 'phase_slice_bindings_digest': queue['phase_slice_bindings_digest'],
            'exact14_plan_path': str(authority[0]), 'exact14_plan_sha256': authority[1],
            'exact14_authorization_path': str(authority[2]), 'exact14_authorization_sha256': authority[3],
            'target_set_digest': plan['queue_binding']['target_set_digest'], 'poststates': json.loads(stdout)['targets'],
            'stdout_sha256': runtime.sha256_bytes(stdout), 'no_generator_rerun': True, 'mutation_authority': False,
            'target_mutation_authority': False, 'sensitive_data_included': False, 'raw_session_content_included': False}
        path = fixture.root / 'native-root-recovery-authorization.json'; runtime.atomic_write(path, result)
        return path

    def test_real_applied_recovery_accepts_actual_approved_plan_and_rejects_live_lease(self):
        fixture, runtime, ready, claimed, stdout, authority = self.native_applied()
        self.assertNotEqual(json.loads(authority[0].read_text())['plan_digest'], 'e554ea6c5edcc9a6d0598517829fadf765e23f4095f7d860c2a05c588a2fe1e5')
        authorization = self.recovery_authorization(fixture, runtime, claimed, stdout, authority)
        before = fixture.queue_path.read_bytes()
        authorized_bytes = authorization.read_bytes(); bad = json.loads(authorized_bytes); bad['engine_sha256'] = '0' * 64
        runtime.atomic_write(authorization, bad)
        with self.assertRaisesRegex(runtime.QueueError, 'Queue lineage drift'):
            runtime.recover_post_exact14_finalization(fixture.queue_path, authorization, claimed['revision'], runtime.sha256_bytes(before))
        self.assertEqual(fixture.queue_path.read_bytes(), before); authorization.write_bytes(authorized_bytes)
        with self.assertRaisesRegex(runtime.QueueError, 'expired RUNNING lease'):
            runtime.recover_post_exact14_finalization(fixture.queue_path, authorization, claimed['revision'], runtime.sha256_bytes(before))
        self.assertEqual(fixture.queue_path.read_bytes(), before)
        expired = copy.deepcopy(claimed); expired['tasks'][runtime.DELEGATED_EXACT14_TASK_ID]['lease']['expires_at'] = '2020-01-01T00:00:00+00:00'
        runtime.atomic_write(fixture.queue_path, expired)
        authorization = self.recovery_authorization(fixture, runtime, expired, stdout, authority)
        frozen_queue = fixture.queue_path.read_bytes()
        parent = fixture.project / '00_RUNTIME_GOVERNANCE/manifests'
        moved = fixture.root / 'outside-recovery-manifest-fixture'; parent.rename(moved); parent.symlink_to(moved, target_is_directory=True)
        with self.assertRaisesRegex(runtime.QueueError, 'target identity drifted'):
            runtime.recover_post_exact14_finalization(fixture.queue_path, authorization, expired['revision'], runtime.sha256_bytes(frozen_queue))
        self.assertEqual(fixture.queue_path.read_bytes(), frozen_queue); parent.unlink(); moved.rename(parent)
        settled = runtime.recover_post_exact14_finalization(fixture.queue_path, authorization, expired['revision'], runtime.sha256_file(fixture.queue_path))
        self.assertEqual(settled['tasks'][runtime.DELEGATED_EXACT14_TASK_ID]['status'], 'SUCCEEDED')
        self.assertEqual(runtime.load_queue(fixture.queue_path), settled)
        self.assertEqual(settled['tasks'][runtime.DELEGATED_EXACT14_TASK_ID]['command_evidence']['stdout_sha256'], runtime.sha256_bytes(stdout))


if __name__ == "__main__":
    unittest.main()
