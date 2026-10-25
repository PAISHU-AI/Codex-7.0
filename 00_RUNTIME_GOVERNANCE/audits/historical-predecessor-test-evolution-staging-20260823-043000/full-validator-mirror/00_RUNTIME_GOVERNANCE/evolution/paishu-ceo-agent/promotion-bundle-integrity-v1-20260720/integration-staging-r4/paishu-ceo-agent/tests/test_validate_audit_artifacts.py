from __future__ import annotations

import hashlib
import importlib.util
import json
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


PROJECT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT / "scripts/validate_audit_artifacts.py"
SPEC = importlib.util.spec_from_file_location("validate_audit_artifacts", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows),
        encoding="utf-8",
    )


def evidence() -> dict:
    return {
        "id": "EV-GLOBAL-001",
        "domain": "GLOBAL",
        "timestamp": "2026-07-18T19:30:00+08:00",
        "source": "/project/AGENTS.md",
        "sha256": "sha256:" + "a" * 64,
        "command": "python3 -B scripts/read_only_probe.py",
        "exit_code": 0,
        "command_class": "read_only",
        "redacted_summary": "Read-only probe passed; private values were excluded.",
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def finding(severity: str = "high", status: str = "open") -> dict:
    return {
        "id": "G01-RUNTIME-DRIFT",
        "domain": "G01",
        "severity": severity,
        "status": status,
        "scope": "global-runtime",
        "evidence": ["EV-GLOBAL-001"],
        "risk": "Runtime authority may diverge.",
        "root_cause": "unknown",
        "recommended_fix": "Reconcile only after authorization.",
        "action_class": "approval_required",
        "owner": "ceo-runtime-asset-governance",
        "verification": "Rerun the original parity gate.",
    }


class Bundle:
    def __init__(self, root: Path, stamp: str = "20260718-193000") -> None:
        self.directory = root / f"PAISHU-Codex-Global-Audit-{stamp}"
        self.directory.mkdir()
        self.evidence = [evidence()]
        self.findings: list[dict] = []
        self.status = {
            "schema_version": "paishu-global-audit/status-v1",
            "audit_id": "audit-20260718-193000",
            "generated_at": "2026-07-18T19:30:00+08:00",
            "timezone": "Asia/Shanghai",
            "phase": "EVIDENCE_ONLY",
            "mutation_policy": "AUDITED_ASSETS_READ_ONLY",
            "artifact_write": "ISOLATED_OUTPUT_ONLY",
            "remediation": "FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED",
            "audited_assets_modified": False,
            "state_sync_status": "not_updated_read_only_audit",
            "overall_verdict": "strong",
            "domains": [
                {
                    "id": domain,
                    "name": f"Domain {domain}",
                    "status": "pass",
                    "summary": "Current evidence passed.",
                    "evidence_ids": ["EV-GLOBAL-001"],
                    "critical_runtime": domain in {"G01", "G02", "G05", "G06", "G13", "G15"},
                }
                for domain in MODULE.DOMAINS
            ],
            "maturity_dimensions": [
                {
                    "id": dimension,
                    "status": "pass",
                    "summary": "Current evidence passed.",
                    "evidence_ids": ["EV-GLOBAL-001"],
                }
                for dimension in MODULE.MATURITY_DIMENSIONS
            ],
            "authority_map": [
                {
                    "layer": layer,
                    "authority": "canonical" if layer in {"project", "canonical_portable"} else "derived",
                    "location": f"/audit/{layer}",
                    "state": "current",
                    "evidence_ids": ["EV-GLOBAL-001"],
                }
                for layer in MODULE.AUTHORITY_LAYERS
            ],
            "coverage": {
                "g01_g15": {"completed": 15, "total": 15, "coverage_percent": 100},
                "static_inventory": {
                    "inventoried_assets": 9,
                    "statically_validated_assets": 9,
                    "total_assets": 9,
                    "coverage_percent": 100,
                },
                "safe_runtime": {
                    "tested": 1,
                    "manual_check": 0,
                    "unavailable": 0,
                    "total": 1,
                    "coverage_percent": 100,
                },
            },
        }
        assets = [
            {
                "asset_id": f"ASSET-{index:02d}",
                "layer": layer,
                "asset_type": "governed-runtime-asset",
                "locator": f"/audit/{layer}/asset",
                "state": "current",
                "static_validation": "pass",
                "evidence_ids": ["EV-GLOBAL-001"],
            }
            for index, layer in enumerate(MODULE.AUTHORITY_LAYERS, start=1)
        ]
        self.inventory = {
            "schema_version": "paishu-global-audit/inventory-v1",
            "audit_id": "audit-20260718-193000",
            "generated_at": "2026-07-18T19:30:00+08:00",
            "static_inventory_coverage_percent": 100,
            "layers": [
                {
                    "layer": layer,
                    "inventory_count": 1,
                    "statically_validated_count": 1,
                    "state": "current",
                    "evidence_ids": ["EV-GLOBAL-001"],
                }
                for layer in MODULE.AUTHORITY_LAYERS
            ],
            "assets": assets,
            "parity_summary": {"status": "pass", "evidence_ids": ["EV-GLOBAL-001"]},
        }
        self.write()

    def report(self) -> str:
        lines = [
            "# PAISHU Global Audit",
            f"overall_verdict: {self.status['overall_verdict']}",
            "state_sync_status: not_updated_read_only_audit",
            "audited_assets_modified: false",
        ]
        for number, heading in enumerate(MODULE.REPORT_SECTIONS, start=1):
            lines.append(f"## {number}. {heading}")
            if heading == "G01-G15 Status Matrix":
                lines.extend(f"- {domain}: recorded" for domain in MODULE.DOMAINS)
            else:
                lines.append("Current redacted evidence is recorded in the machine artifacts.")
        lines.extend(f"- {name}" for name in MODULE.EXPECTED_FILES)
        return "\n\n".join(lines) + "\n"

    def write(self) -> None:
        write_json(self.directory / "G01-G15-STATUS.json", self.status)
        write_jsonl(self.directory / "FINDINGS.jsonl", self.findings)
        write_jsonl(self.directory / "EVIDENCE-INDEX.jsonl", self.evidence)
        write_json(self.directory / "INVENTORY-PARITY.json", self.inventory)
        (self.directory / "GLOBAL-AUDIT-REPORT.md").write_text(self.report(), encoding="utf-8")
        active = [row["id"] for row in self.findings if row["status"] in {"open", "manual_check"}]
        (self.directory / "REMEDIATION-PLAN.md").write_text(
            "\n".join(
                [
                    "# Remediation Plan",
                    "phase: EVIDENCE_ONLY",
                    "execution_status: not_executed_read_only_audit",
                    "audited_assets_modified: false",
                    "No remediation was executed.",
                    *(f"- {finding_id}: pending authorization." for finding_id in active),
                    "",
                ]
            ),
            encoding="utf-8",
        )
        safe = self.status["coverage"]["safe_runtime"]
        (self.directory / "VALIDATION-SUMMARY.md").write_text(
            "\n".join(
                [
                    "# Validation Summary",
                    f"overall_verdict: {self.status['overall_verdict']}",
                    "g01_g15_coverage: 15/15",
                    "static_inventory_coverage: 100%",
                    f"safe_runtime_total: {safe['total']}",
                    f"safe_runtime_tested: {safe['tested']}",
                    f"safe_runtime_manual_check: {safe['manual_check']}",
                    f"safe_runtime_unavailable: {safe['unavailable']}",
                    "json_jsonl_parse: pass",
                    "audited_assets_modified: false",
                    "state_sync_status: not_updated_read_only_audit",
                    "",
                ]
            ),
            encoding="utf-8",
        )


class ValidateAuditArtifactsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.bundle = Bundle(Path(self.temp.name))

    def tearDown(self) -> None:
        self.temp.cleanup()

    def result(self) -> dict:
        self.bundle.write()
        return MODULE.validate_directory(self.bundle.directory)

    def assert_error(self, phrase: str) -> None:
        result = MODULE.validate_directory(self.bundle.directory)
        self.assertFalse(result["ok"], result)
        self.assertTrue(any(phrase in error for error in result["errors"]), result["errors"])

    def assert_bundle_error(self, bundle: Bundle, phrase: str) -> None:
        result = MODULE.validate_directory(bundle.directory)
        self.assertFalse(result["ok"], result)
        self.assertTrue(any(phrase in error for error in result["errors"]), result["errors"])

    def queue_evidence_fixture(self) -> tuple[dict, list[str], Path]:
        root = Path(self.temp.name) / "queue-fixture"
        project = root / "project"
        agent = project / "portable-runtime/.codex/agents/paishu-ceo-agent"
        agent.parent.mkdir(parents=True)
        shutil.copytree(PROJECT, agent)
        queue_root = project / "00_RUNTIME_GOVERNANCE/queues"
        queue_root.mkdir(parents=True)
        engine = (agent / "scripts/task_queue.py").resolve(strict=True)
        catalog = (agent / "contracts/executable-task-catalog.json").resolve(strict=True)
        queue_path = (queue_root / "queue-eval-canonical.json").resolve()
        interpreter = Path(sys.executable).resolve(strict=True)
        initialized = subprocess.run(
            [
                str(interpreter), "-B", str(engine), "init", "--catalog",
                str(catalog), "--project-root", str(project), "--output",
                str(queue_path), "--run-id", "run-audit-replay-integration",
                "--target-mode", "STATUS",
            ],
            cwd=project,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=60,
            check=False,
        )
        self.assertEqual(initialized.returncode, 0)
        argv = [
            str(interpreter), "-B", str(engine), "validate-queue", "--queue",
            str(queue_path),
        ]
        row = {
            "id": "EV-GLOBAL-QUEUE",
            "domain": "GLOBAL",
            "timestamp": "2026-07-20T23:40:00+08:00",
            "source": "queue:integration:canonical-replay",
            "sha256": "sha256:" + hashlib.sha256(queue_path.read_bytes()).hexdigest(),
            "command": " ".join(shlex.quote(item) for item in argv),
            "exit_code": 0,
            "command_class": "read_only",
            "redacted_summary": "Canonical absolute Queue validation completed.",
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        return row, argv, interpreter

    def test_valid_bundle_is_read_only(self) -> None:
        before = {
            path.name: (path.stat().st_mtime_ns, hashlib.sha256(path.read_bytes()).hexdigest())
            for path in self.bundle.directory.iterdir()
        }
        result = MODULE.validate_directory(self.bundle.directory)
        after = {
            path.name: (path.stat().st_mtime_ns, hashlib.sha256(path.read_bytes()).hexdigest())
            for path in self.bundle.directory.iterdir()
        }
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual((result["artifact_count"], result["domain_count"]), (7, 15))
        self.assertEqual(before, after)

    def test_queue_replay_uses_recorded_canonical_argv_and_rejects_literal_python(self) -> None:
        row, recorded_argv, interpreter = self.queue_evidence_fixture()
        interpreter_link = Path(self.temp.name) / "python-current"
        interpreter_link.symlink_to(interpreter)
        actual_run = MODULE.subprocess.run
        replayed: list[list[str]] = []

        def capture_run(argv, *args, **kwargs):
            replayed.append(list(argv))
            return actual_run(argv, *args, **kwargs)

        errors: list[str] = []
        with mock.patch.object(MODULE.sys, "executable", str(interpreter_link)):
            with mock.patch.object(MODULE.subprocess, "run", side_effect=capture_run):
                MODULE.validate_evidence([row], errors)
        self.assertEqual(errors, [])
        self.assertEqual(replayed, [recorded_argv])
        self.assertEqual(replayed[0][0], str(interpreter))
        self.assertNotEqual(replayed[0][0], str(interpreter_link))

        literal = dict(row)
        literal_argv = list(recorded_argv)
        literal_argv[0] = "python3"
        literal["command"] = " ".join(shlex.quote(item) for item in literal_argv)
        literal_errors: list[str] = []
        MODULE.validate_evidence([literal], literal_errors)
        self.assertTrue(
            any("interpreter" in item or "absolute" in item for item in literal_errors),
            literal_errors,
        )

    def test_cli_directory_entrypoint(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--directory", str(self.bundle.directory)],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])

    def test_exact_directory_and_seven_file_contract(self) -> None:
        (self.bundle.directory / "extra.txt").write_text("extra", encoding="utf-8")
        self.assert_error("exactly seven")

    def test_strict_json_and_jsonl_parsing(self) -> None:
        (self.bundle.directory / "G01-G15-STATUS.json").write_text(
            '{"schema_version":"a","schema_version":"b"}', encoding="utf-8"
        )
        self.assert_error("duplicate JSON key")
        second = Bundle(Path(self.temp.name), "20260718-193001")
        path = second.directory / "EVIDENCE-INDEX.jsonl"
        path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        self.assert_bundle_error(second, "is blank")

    def test_exact_g01_g15_contract(self) -> None:
        self.bundle.status["domains"][-1] = dict(self.bundle.status["domains"][0])
        self.bundle.write()
        self.assert_error("exactly G01-G15")

    def test_exact_ten_maturity_dimensions(self) -> None:
        self.bundle.status["maturity_dimensions"].pop()
        self.bundle.write()
        self.assert_error("exactly 10")

    def test_exact_nine_authority_layers(self) -> None:
        self.bundle.status["authority_map"].pop()
        self.bundle.write()
        self.assert_error("exactly nine")

    def test_static_and_safe_runtime_coverage(self) -> None:
        self.bundle.status["coverage"]["static_inventory"]["coverage_percent"] = 99
        self.bundle.write()
        self.assert_error("static inventory coverage")

    def test_inventory_item_counts_and_references(self) -> None:
        self.bundle.inventory["layers"][0]["inventory_count"] = 2
        self.bundle.write()
        self.assert_error("inventory_count mismatch")

    def test_finding_root_owner_action_severity_and_evidence(self) -> None:
        scenarios = (
            ("root_cause", None, "root_cause is required"),
            ("owner", "unapproved-owner", "owner is invalid"),
            ("action_class", "self_approve", "action_class is invalid"),
            ("severity", "urgent", "severity is invalid"),
            ("evidence", ["EV-UNKNOWN-001"], "unknown evidence"),
        )
        for index, (field, value, phrase) in enumerate(scenarios, start=2):
            bundle = Bundle(Path(self.temp.name), f"20260718-1930{index:02d}")
            row = finding()
            if value is None:
                row.pop(field)
            else:
                row[field] = value
            bundle.findings = [row]
            bundle.status["overall_verdict"] = "risky"
            bundle.write()
            self.assert_bundle_error(bundle, phrase)

    def test_evidence_timestamp_hash_exit_and_redaction(self) -> None:
        scenarios = (
            ("timestamp", "2026-07-18T11:30:00+00:00", "UTC+08:00"),
            ("sha256", "not-a-hash", "sha256 is invalid"),
            ("exit_code", None, "exit_code must be an integer"),
            ("sensitive_data_included", True, "exclude sensitive data"),
        )
        for index, (field, value, phrase) in enumerate(scenarios, start=10):
            bundle = Bundle(Path(self.temp.name), f"20260718-1930{index:02d}")
            bundle.evidence[0][field] = value
            bundle.write()
            self.assert_bundle_error(bundle, phrase)

    def test_rejects_mutation_secret_and_raw_session_evidence(self) -> None:
        scenarios = (
            ("command", "python3 scripts/build_current_package.py --apply", "command is not read-only"),
            ("redacted_summary", "token=ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZ123456", "secret-like content"),
            ("source", ".codex/sessions/raw.jsonl", "raw session storage"),
            ("raw_session_content_included", True, "exclude raw session content"),
        )
        for index, (field, value, phrase) in enumerate(scenarios, start=20):
            bundle = Bundle(Path(self.temp.name), f"20260718-1930{index:02d}")
            bundle.evidence[0][field] = value
            bundle.write()
            self.assert_bundle_error(bundle, phrase)

    def test_blocked_risky_launchable_strong_rules(self) -> None:
        self.bundle.findings = [finding(severity="blocker", status="manual_check")]
        self.bundle.status["overall_verdict"] = "launchable"
        self.bundle.write()
        self.assert_error("open blocker requires")
        second = Bundle(Path(self.temp.name), "20260718-193030")
        second.status["domains"][0]["status"] = "fail"
        second.status["domains"][0]["summary"] = "Current evidence failed."
        second.status["overall_verdict"] = "launchable"
        second.findings = [finding(severity="medium")]
        second.write()
        self.assert_bundle_error(second, "caps verdict at risky")
        third = Bundle(Path(self.temp.name), "20260718-193031")
        row = third.status["domains"][0]
        row["status"] = "manual_check"
        row["reason"] = "Protected runtime needs owner verification."
        third.write()
        self.assert_bundle_error(third, "caps verdict at launchable")

    def test_strong_requires_maturity_and_safe_runtime_pass(self) -> None:
        row = self.bundle.status["maturity_dimensions"][0]
        row["status"] = "manual_check"
        row["reason"] = "Owner verification is required."
        self.bundle.write()
        self.assert_error("maturity dimension to pass")

    def test_markdown_and_not_updated_read_only_audit_contract(self) -> None:
        self.bundle.status["state_sync_status"] = "updated"
        self.bundle.write()
        self.assert_error("not_updated_read_only_audit")


if __name__ == "__main__":
    unittest.main()
