from __future__ import annotations

import copy
import datetime as dt
import importlib.util
import json
import shutil
import stat
import tempfile
import unittest
from pathlib import Path


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/generate_audit_artifacts.py"


def project_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "portable-runtime/.codex/agents/paishu-ceo-agent").is_dir():
            return parent
    raise RuntimeError("project root fixture is unavailable")


PROJECT = project_root()
CANONICAL_AGENT = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent"
QUEUE_SOURCE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260726-audit-artifact-lease-successor.json"
VALIDATOR = CANONICAL_AGENT / "scripts/validate_audit_artifacts.py"
SPEC = importlib.util.spec_from_file_location("generate_audit_artifacts", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)
MODULE.QUEUE_SCRIPT = CANONICAL_AGENT / "scripts/task_queue.py"
MODULE.VALIDATOR_SCRIPT = VALIDATOR
VALIDATOR_SPEC = importlib.util.spec_from_file_location("validate_audit_artifacts", VALIDATOR)
VALIDATOR_MODULE = importlib.util.module_from_spec(VALIDATOR_SPEC)
assert VALIDATOR_SPEC and VALIDATOR_SPEC.loader
VALIDATOR_SPEC.loader.exec_module(VALIDATOR_MODULE)
CATALOG = CANONICAL_AGENT / "contracts/executable-task-catalog.json"


class GenerateAuditArtifactsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.queue_path = self.root / "queue.json"
        queue = json.loads(QUEUE_SOURCE.read_text(encoding="utf-8"))
        queue["catalog_sha256"] = MODULE.load_module(
            "generate_audit_artifacts_catalog_hash", MODULE.QUEUE_SCRIPT
        ).sha256_file(CATALOG)
        queue_module = MODULE.load_module("generate_audit_artifacts_queue", MODULE.QUEUE_SCRIPT)
        current_template = queue_module.init_queue(
            CATALOG,
            self.root,
            self.root / "current-definition-template.json",
            "run-generator-fixture-template",
            "REMEDIATE",
            self.root / "PAISHU-Codex-Global-Audit-20260810-010101",
            self.root / "PAISHU-Codex-Global-Audit-20260810-010102",
        )
        current_definitions = {
            task_id: record["definition"]
            for task_id, record in current_template["tasks"].items()
        }
        self.assertTrue(set(queue["tasks"]).issubset(current_definitions))
        # This checked-in ledger is historical evidence.  The fixture uses a
        # temporary copy, so align each fixed definition with the current
        # catalog before exercising the current generator/Queue validator.
        # The historical Queue itself remains byte-for-byte unchanged.
        for task_id, record in queue["tasks"].items():
            record["definition"] = copy.deepcopy(current_definitions[task_id])
        self.historical_post_audit_lineage = queue["post_audit_lineage"]
        queue["post_audit_directory"] = str(self.root / "PAISHU-Codex-Global-Audit-20260726-220001")
        # A new queue-bound post-audit output has no lineage until all seven
        # artifacts have been created and strictly validated.  Retaining the
        # copied historical lineage would correctly make load_queue() reject
        # this empty fixture directory as tampered/incomplete.
        queue["post_audit_lineage"] = None
        # The checked-in source ledger is historical.  Its successful command
        # evidence recorded the interpreter path that ran that old Queue, while
        # the current validator correctly requires the current bound argv.
        # Keep the fixture's immutable result hashes, but normalize only its
        # synthetic argv values before testing the generator's preflight.
        for task_id, record in queue["tasks"].items():
            if (
                record.get("status") == "SUCCEEDED"
                and record.get("definition", {}).get("kind") == "command"
                and isinstance(record.get("command_evidence"), dict)
            ):
                record["command_evidence"]["argv"] = queue_module.handler_argv(queue, task_id)
                if record["command_evidence"].get("exit_code") not in (None, 0):
                    # The current Queue contract records a nonzero collector
                    # exit as MANUAL_CHECK rather than a successful command.
                    record["status"] = "MANUAL_CHECK"
                    record["result"]["outcome"] = "MANUAL_CHECK"
                    record["command_evidence"]["finding_signal"] = True
        # Reconstruct the last legal VERIFY snapshot before post-audit
        # generation.  The checked-in source ledger subsequently reached
        # CLOSEOUT, so its terminal state cannot exercise the generator.
        queue["stage_history"] = queue["stage_history"][:4]
        generator = queue["tasks"]["VERIFY-POST-AUDIT-GENERATE-ARTIFACTS"]
        generator.update({"status": "READY", "attempts": 0, "lease": None,
                          "result": None, "command_evidence": None,
                          "approval": None})
        for record in queue["tasks"].values():
            if record["definition"]["stage"] == "CLOSEOUT":
                record.update({"status": "PENDING", "attempts": 0, "lease": None,
                               "result": None, "command_evidence": None,
                               "approval": None})
        queue_module.refresh(queue)
        self.queue_path.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        self.queue_path.chmod(stat.S_IRUSR | stat.S_IWUSR)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def mark_post_audit_generator_running(self) -> None:
        queue = json.loads(self.queue_path.read_text(encoding="utf-8"))
        queue_module = MODULE.load_module("generate_audit_artifacts_running_lease", MODULE.QUEUE_SCRIPT)
        generator = queue["tasks"]["VERIFY-POST-AUDIT-GENERATE-ARTIFACTS"]
        claimed_at = dt.datetime.now(dt.timezone.utc)
        generator.update({
            "status": "RUNNING",
            "attempts": 1,
            "lease": {
                "worker": "test-worker",
                "token": "0123456789abcdef0123456789abcdef",
                "claimed_at": claimed_at.isoformat(timespec="seconds"),
                "expires_at": (claimed_at + dt.timedelta(minutes=5)).isoformat(timespec="seconds"),
            },
        })
        queue_module.refresh(queue)
        self.queue_path.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def audit_target_queue_at_generation(self) -> Path:
        queue_module = MODULE.load_module("generate_audit_artifacts_audit_queue", MODULE.QUEUE_SCRIPT)
        project = self.root / "project"
        project.mkdir()
        queue_path = self.root / "audit-queue.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260723-010101"
        queue = queue_module.init_queue(
            CATALOG, project, queue_path, "run-audit-target", "AUDIT",
            audit_directory, None,
        )
        empty_hash = queue_module.sha256_bytes(b"")

        def mark_succeeded(task_id: str) -> None:
            record = queue["tasks"][task_id]
            if record["status"] == "SUCCEEDED":
                return
            record["status"] = "SUCCEEDED"
            record["attempts"] = max(1, record["attempts"])
            record["lease"] = None
            record["result"] = {
                "schema_version": queue_module.RESULT_SCHEMA,
                "task_id": task_id,
                "outcome": "SUCCEEDED",
                "redacted_summary": "Synthetic redacted prerequisite evidence.",
                "evidence_refs": ["EV-SYNTHETIC"],
                "sensitive_data_included": False,
                "raw_session_content_included": False,
                "runtime_mutation": False,
            }
            if record["definition"]["kind"] == "command":
                record["command_evidence"] = {
                    "handler": record["definition"]["handler"],
                    "argv": queue_module.handler_argv(queue, task_id),
                    "exit_code": 0,
                    "stdout_bytes": 0,
                    "stderr_bytes": 0,
                    "stdout_sha256": empty_hash,
                    "stderr_sha256": empty_hash,
                    "finding_signal": False,
                }

        def complete_dependencies(task_id: str) -> None:
            for dependency in queue["tasks"][task_id]["definition"]["depends_on"]:
                complete_dependencies(dependency)
                mark_succeeded(dependency)

        complete_dependencies("AUDIT-GENERATE-ARTIFACTS")
        queue_module.refresh(queue)
        stamp = queue_module.now()
        queue["revision"] += 1
        queue["updated_at"] = stamp
        queue["stage_history"].append({
            "stage": "AUDIT",
            "entered_at": stamp,
            "revision": queue["revision"],
        })
        queue_module.validate_queue_data(queue, path=queue_path)
        queue_module.atomic_write(queue_path, queue)
        return queue_path

    def test_generates_current_queue_bound_artifacts_that_strictly_validate(self) -> None:
        self.mark_post_audit_generator_running()
        result = MODULE.generate(self.queue_path)
        directory = Path(result["directory"])
        self.assertEqual(result["audit_id"], "audit-20260726-220001")
        self.assertEqual(len(result["artifact_hashes"]), 7)
        validated = VALIDATOR_MODULE.validate_directory(directory)
        self.assertTrue(validated["ok"], validated["errors"])

    def test_audit_target_queue_generates_initial_artifacts(self) -> None:
        queue_path = self.audit_target_queue_at_generation()
        queue, task_prefix, directory = MODULE.preflight(queue_path)
        self.assertEqual(queue["target_mode"], "AUDIT")
        self.assertEqual(queue["current_stage"], "AUDIT")
        self.assertEqual(task_prefix, "AUDIT-")
        self.assertFalse(directory.exists())

        result = MODULE.generate(queue_path)
        directory = Path(result["directory"])
        self.assertEqual(result["audit_id"], "audit-20260723-010101")
        self.assertEqual(len(result["artifact_hashes"]), 7)
        validated = VALIDATOR_MODULE.validate_directory(directory)
        self.assertTrue(validated["ok"], validated["errors"])

    def test_explicit_manual_drift_is_emitted_as_actionable_findings(self) -> None:
        queue_path = self.audit_target_queue_at_generation()
        queue = json.loads(queue_path.read_text(encoding="utf-8"))
        for domain, summary, signal in (
            ("G01", "Live runtime drift is pending repair.", "finding-signal:drift"),
            ("G05", "Reviewed Live user-skill conflict requires overlay.", "finding-signal:conflict"),
            ("G08", "Durable-memory differences require promotion.", "finding-signal:differences"),
            ("G15", "Current ZIP is stale and requires rebuild.", "finding-signal:stale"),
        ):
            queue["tasks"][f"AUDIT-{domain}"]["result"]["redacted_summary"] = summary
            queue["tasks"][f"AUDIT-{domain}"]["result"]["evidence_refs"] = [signal]
        evidence_ids = {f"G{number:02d}": f"EV-G{number:02d}" for number in range(1, 16)}
        findings = MODULE.findings_from_current_evidence(queue, "AUDIT-", evidence_ids)
        self.assertEqual(
            [row["id"] for row in findings],
            [
                "G01-LIVE-RUNTIME-PARITY-DRIFT",
                "G05-LIVE-USER-SKILL-PARITY",
                "G08-DURABLE-MEMORY-PARITY",
                "G15-CURRENT-PACKAGE-FRESHNESS",
            ],
        )
        self.assertTrue(all(row["action_class"] == "approval_required" for row in findings))

    def test_structured_g01_approval_required_review_is_emitted_as_finding(self) -> None:
        queue_path = self.audit_target_queue_at_generation()
        queue = json.loads(queue_path.read_text(encoding="utf-8"))
        result = queue["tasks"]["AUDIT-G01"]["result"]
        result["redacted_summary"] = "Current source review remains approval-required."
        result["evidence_refs"] = [
            "generic-memory-source-review-sha256:" + "a" * 64,
            "review-classification:redacted-approval-required",
        ]
        evidence_ids = {f"G{number:02d}": f"EV-G{number:02d}" for number in range(1, 16)}

        findings = MODULE.findings_from_current_evidence(queue, "AUDIT-", evidence_ids)

        self.assertEqual([row["id"] for row in findings], ["G01-LIVE-RUNTIME-PARITY-DRIFT"])
        self.assertEqual(findings[0]["action_class"], "approval_required")

    def test_generated_plan_names_each_emitted_finding(self) -> None:
        queue_path = self.audit_target_queue_at_generation()
        queue = json.loads(queue_path.read_text(encoding="utf-8"))
        queue["tasks"]["AUDIT-G08"]["result"]["redacted_summary"] = "Durable-memory differences require promotion."
        queue["tasks"]["AUDIT-G08"]["result"]["evidence_refs"] = ["finding-signal:differences"]
        evidence_ids = {f"G{number:02d}": f"EV-G{number:02d}" for number in range(1, 16)}
        findings = MODULE.findings_from_current_evidence(queue, "AUDIT-", evidence_ids)
        plan = ["# Remediation Plan", "phase: EVIDENCE_ONLY"]
        plan.extend(f"- {row['id']}: {row['recommended_fix']}" for row in findings)
        self.assertIn("G08-DURABLE-MEMORY-PARITY", "\n".join(plan))

    def test_negated_summary_and_false_signal_do_not_emit_finding(self) -> None:
        queue_path = self.audit_target_queue_at_generation()
        queue = json.loads(queue_path.read_text(encoding="utf-8"))
        result = queue["tasks"]["AUDIT-G05"]["result"]
        result["redacted_summary"] = "No new Skill install or source-route conflict was observed."
        result["evidence_refs"] = [
            "STATUS-SKILL-LIFECYCLE:SUCCEEDED",
            "AUDIT-SKILL-TIERS:SUCCEEDED",
        ]
        queue["tasks"]["STATUS-SKILL-LIFECYCLE"]["command_evidence"]["finding_signal"] = False
        queue["tasks"]["AUDIT-SKILL-TIERS"]["command_evidence"]["finding_signal"] = False
        evidence_ids = {f"G{number:02d}": f"EV-G{number:02d}" for number in range(1, 16)}

        findings = MODULE.findings_from_current_evidence(queue, "AUDIT-", evidence_ids)

        self.assertNotIn("G05-LIVE-USER-SKILL-PARITY", [row["id"] for row in findings])

    def test_prose_keywords_quotes_and_logs_do_not_emit_findings(self) -> None:
        queue_path = self.audit_target_queue_at_generation()
        base_queue = json.loads(queue_path.read_text(encoding="utf-8"))
        evidence_ids = {f"G{number:02d}": f"EV-G{number:02d}" for number in range(1, 16)}
        summaries = (
            "Conflict keyword is present but structured evidence is false.",
            "The report states no drift and no conflict.",
            "Quoted text: 'drift requires repair'.",
            "log: stale conflict require overlay",
        )
        for summary in summaries:
            with self.subTest(summary=summary):
                queue = copy.deepcopy(base_queue)
                result = queue["tasks"]["AUDIT-G05"]["result"]
                result["redacted_summary"] = summary
                result["evidence_refs"] = []
                findings = MODULE.findings_from_current_evidence(queue, "AUDIT-", evidence_ids)
                self.assertNotIn("G05-LIVE-USER-SKILL-PARITY", [row["id"] for row in findings])

    def test_unknown_signal_token_does_not_emit_finding(self) -> None:
        queue_path = self.audit_target_queue_at_generation()
        queue = json.loads(queue_path.read_text(encoding="utf-8"))
        queue["tasks"]["AUDIT-G05"]["result"]["evidence_refs"] = ["finding-signal:unknown"]
        evidence_ids = {f"G{number:02d}": f"EV-G{number:02d}" for number in range(1, 16)}

        findings = MODULE.findings_from_current_evidence(queue, "AUDIT-", evidence_ids)

        self.assertNotIn("G05-LIVE-USER-SKILL-PARITY", [row["id"] for row in findings])

    def test_referenced_true_command_signal_emits_finding(self) -> None:
        queue_path = self.audit_target_queue_at_generation()
        queue = json.loads(queue_path.read_text(encoding="utf-8"))
        result = queue["tasks"]["AUDIT-G05"]["result"]
        result["redacted_summary"] = "Structured collector evidence requires review."
        result["evidence_refs"] = ["AUDIT-SKILL-TIERS:SUCCEEDED"]
        queue["tasks"]["AUDIT-SKILL-TIERS"]["command_evidence"]["finding_signal"] = True
        evidence_ids = {f"G{number:02d}": f"EV-G{number:02d}" for number in range(1, 16)}

        findings = MODULE.findings_from_current_evidence(queue, "AUDIT-", evidence_ids)

        self.assertIn("G05-LIVE-USER-SKILL-PARITY", [row["id"] for row in findings])

    def test_current_fresh_audit_g05_replay_emits_only_bound_positive_findings(self) -> None:
        queue_path = self.audit_target_queue_at_generation()
        queue = json.loads(queue_path.read_text(encoding="utf-8"))
        replay = {
            "G01": (
                "Live runtime parity drift is current.",
                ["portable-engine:68927167655036e4", "live-engine:2ba617e8f921b826", "finding-signal:drift"],
            ),
            "G05": (
                "G05 Skill lifecycle and route evidence is current; no new Skill install or source-route conflict was observed.",
                ["STATUS-SKILL-LIFECYCLE:SUCCEEDED", "AUDIT-SKILL-TIERS:SUCCEEDED"],
            ),
            "G08": (
                "Durable-memory differences require privacy-scanned review.",
                ["AUDIT-GLOBAL-MEMORY:MANUAL_CHECK", "finding-signal:differences"],
            ),
            "G15": (
                "Current package is stale relative to latest Portable.",
                ["AUDIT-PACKAGE-FRESHNESS:MANUAL_CHECK", "finding-signal:stale"],
            ),
        }
        for domain, (summary, refs) in replay.items():
            result = queue["tasks"][f"AUDIT-{domain}"]["result"]
            result["redacted_summary"] = summary
            result["evidence_refs"] = refs
        queue["tasks"]["STATUS-SKILL-LIFECYCLE"]["command_evidence"]["finding_signal"] = False
        queue["tasks"]["AUDIT-SKILL-TIERS"]["command_evidence"]["finding_signal"] = False
        evidence_ids = {f"G{number:02d}": f"EV-G{number:02d}" for number in range(1, 16)}

        findings = MODULE.findings_from_current_evidence(queue, "AUDIT-", evidence_ids)

        self.assertEqual(
            [row["id"] for row in findings],
            [
                "G01-LIVE-RUNTIME-PARITY-DRIFT",
                "G08-DURABLE-MEMORY-PARITY",
                "G15-CURRENT-PACKAGE-FRESHNESS",
            ],
        )

    def test_tampering_is_rejected_by_the_strict_validator(self) -> None:
        self.mark_post_audit_generator_running()
        directory = Path(MODULE.generate(self.queue_path)["directory"])
        evidence = directory / "EVIDENCE-INDEX.jsonl"
        evidence.write_text(evidence.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        self.assertFalse(VALIDATOR_MODULE.validate_directory(directory)["ok"])

    def test_existing_or_historical_audit_directory_is_rejected(self) -> None:
        self.mark_post_audit_generator_running()
        directory = Path(json.loads(self.queue_path.read_text(encoding="utf-8"))["post_audit_directory"])
        directory.mkdir()
        self.assertRaises(MODULE.GenerationError, MODULE.generate, self.queue_path)

    def test_current_verify_path_preflights_without_writing_artifacts(self) -> None:
        self.mark_post_audit_generator_running()
        queue, task_prefix, directory = MODULE.preflight(self.queue_path)
        self.assertEqual(queue["current_stage"], "VERIFY")
        self.assertEqual(task_prefix, "VERIFY-POST-AUDIT-")
        self.assertFalse(directory.exists())

    def test_verify_rejects_ready_or_unleased_generator(self) -> None:
        for status, lease in (("READY", None), ("RUNNING", None)):
            with self.subTest(status=status, lease=lease):
                queue = json.loads(self.queue_path.read_text(encoding="utf-8"))
                queue["tasks"]["VERIFY-POST-AUDIT-GENERATE-ARTIFACTS"].update({
                    "status": status,
                    "lease": lease,
                })
                queue_module = MODULE.load_module("generate_audit_artifacts_rejected_lease", MODULE.QUEUE_SCRIPT)
                queue_module.refresh(queue)
                self.queue_path.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                with self.assertRaises(MODULE.GenerationError):
                    MODULE.preflight(self.queue_path)

    def test_verify_rejects_expired_generator_lease(self) -> None:
        self.mark_post_audit_generator_running()
        queue = json.loads(self.queue_path.read_text(encoding="utf-8"))
        queue["tasks"]["VERIFY-POST-AUDIT-GENERATE-ARTIFACTS"]["lease"]["expires_at"] = "2020-01-01T00:00:00+00:00"
        queue_module = MODULE.load_module("generate_audit_artifacts_expired_lease", MODULE.QUEUE_SCRIPT)
        queue_module.refresh(queue)
        self.queue_path.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        with self.assertRaises(MODULE.GenerationError):
            MODULE.preflight(self.queue_path)

    def test_audit_generator_running_task_is_rejected(self) -> None:
        queue_path = self.audit_target_queue_at_generation()
        queue = json.loads(queue_path.read_text(encoding="utf-8"))
        queue["tasks"]["AUDIT-GENERATE-ARTIFACTS"].update({
            "status": "RUNNING",
            "lease": {
                "worker": "test-worker",
                "token": "0123456789abcdef0123456789abcdef",
                "claimed_at": "2026-07-25T22:00:00+00:00",
                "expires_at": "2026-07-25T23:00:00+00:00",
            },
        })
        queue_module = MODULE.load_module("generate_audit_artifacts_rejected_task", MODULE.QUEUE_SCRIPT)
        queue_module.refresh(queue)
        queue_path.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        with self.assertRaises(MODULE.GenerationError):
            MODULE.preflight(queue_path)

    def test_declared_post_audit_lineage_still_requires_complete_artifacts(self) -> None:
        queue = json.loads(self.queue_path.read_text(encoding="utf-8"))
        queue["post_audit_lineage"] = self.historical_post_audit_lineage
        self.queue_path.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        queue_module = MODULE.load_module("generate_audit_artifacts_queue_integrity", MODULE.QUEUE_SCRIPT)
        with self.assertRaises(queue_module.QueueError):
            queue_module.load_queue(self.queue_path)


if __name__ == "__main__":
    unittest.main()
