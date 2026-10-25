from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/task_queue.py"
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

    def complete_audit_queue(self) -> dict:
        queue = self.init("AUDIT")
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

    def test_collector_exit_one_records_drift_and_audit_remains_reachable(self) -> None:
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
            self.assertEqual(queue["tasks"]["STATUS-AGENT-INTEGRITY"]["status"], "SUCCEEDED")
            self.assertEqual(queue["tasks"]["STATUS-AGENT-INTEGRITY"]["command_evidence"]["exit_code"], 1)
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

    def test_global_cancel_is_terminal_and_durable(self) -> None:
        queue = self.init()
        cancelled = QUEUE.cancel(self.queue_path, queue["revision"])
        self.assertEqual(cancelled["state"], "CANCELLED")
        self.assertTrue(all(record["status"] in QUEUE.TERMINAL for record in cancelled["tasks"].values()))
        self.assertEqual(QUEUE.load_queue(self.queue_path)["state"], "CANCELLED")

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


if __name__ == "__main__":
    unittest.main()
