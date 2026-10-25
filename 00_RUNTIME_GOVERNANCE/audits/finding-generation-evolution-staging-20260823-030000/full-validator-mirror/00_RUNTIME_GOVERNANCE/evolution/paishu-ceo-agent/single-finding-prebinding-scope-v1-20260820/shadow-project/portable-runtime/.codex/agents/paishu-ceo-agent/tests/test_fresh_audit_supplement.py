from __future__ import annotations

import importlib.util
import json
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/generate_fresh_audit_supplement.py"
QUEUE_SCRIPT = AGENT / "scripts/task_queue.py"
VALIDATOR = AGENT / "scripts/validate_audit_artifacts.py"
CATALOG = AGENT / "contracts/executable-task-catalog.json"
EXPECTED_AUDIT_FILES = (
    "GLOBAL-AUDIT-REPORT.md",
    "G01-G15-STATUS.json",
    "FINDINGS.jsonl",
    "EVIDENCE-INDEX.jsonl",
    "INVENTORY-PARITY.json",
    "REMEDIATION-PLAN.md",
    "VALIDATION-SUMMARY.md",
)


def module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(value)
    return value


SUPPLEMENT = module("fresh_audit_supplement_test", SCRIPT)
QUEUE = module("fresh_audit_supplement_queue_test", QUEUE_SCRIPT)
AUDIT_VALIDATOR = module("fresh_audit_supplement_validator_test", VALIDATOR)


def write_source_audit(directory: Path, audit_id: str) -> None:
    directory.mkdir(mode=0o700)
    for name in EXPECTED_AUDIT_FILES:
        path = directory / name
        if name == "G01-G15-STATUS.json":
            path.write_text(json.dumps({"audit_id": audit_id}) + "\n", encoding="utf-8")
        elif name.endswith(".jsonl"):
            path.write_text("", encoding="utf-8")
        else:
            path.write_text(f"synthetic source artifact: {name}\n", encoding="utf-8")


class FreshAuditSupplementTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.queue_path = self.root / "queue.json"
        self.project_root = self.root / "project"
        self.project_root.mkdir()
        self.source_audit = self.root / "PAISHU-Codex-Global-Audit-20260731-010101"
        self.source_post_audit = self.root / "PAISHU-Codex-Global-Audit-20260731-010102"
        source = QUEUE.init_queue(
            CATALOG,
            self.project_root,
            self.queue_path,
            "fresh-audit-supplement-test",
            "REMEDIATE",
            self.source_audit,
            self.source_post_audit,
            queue_id="queue-fresh-supplement-test",
        )
        write_source_audit(self.source_audit, "audit-20260731-010101")
        write_source_audit(self.source_post_audit, "audit-20260731-010102")
        source["audit_lineage"] = QUEUE._audit_lineage(self.source_audit)
        source["post_audit_lineage"] = QUEUE._audit_lineage(self.source_post_audit)
        source["finding_snapshot_sha256"] = QUEUE.sha256_file(
            self.source_audit / "FINDINGS.jsonl"
        )
        catalog = QUEUE.load_catalog(CATALOG)[0]
        protocol = next(
            task for task in catalog["tasks"] if task["id"] == "STATUS-CAPABILITY-SURFACES"
        )["inspection_protocol"]
        source["tasks"]["STATUS-CAPABILITY-SURFACES"]["definition"]["inspection_protocol"] = protocol
        source["audit_supplements"] = []
        for task_id, record in source.get("tasks", {}).items():
            evidence = record.get("command_evidence")
            if (
                record.get("status") == "SUCCEEDED"
                and isinstance(evidence, dict)
                and record.get("definition", {}).get("kind") == "command"
            ):
                evidence["argv"] = QUEUE.handler_argv(source, task_id)
        QUEUE.refresh(source)
        self.queue_path.write_text(json.dumps(source), encoding="utf-8")
        self.queue_path.chmod(stat.S_IRUSR | stat.S_IWUSR)
        self.portable = self.root / "portable-agents"
        self.live = self.root / "live-agents"
        self.portable.mkdir()
        self.live.mkdir()
        for index in range(7):
            relative = Path("paishu-ceo-agent") / "tests" / f"delta-{index}.txt"
            path = self.portable / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"portable-{index}\n", encoding="utf-8")
            if index % 2 == 0:
                target = self.live / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(f"live-{index}\n", encoding="utf-8")
        self.output = self.root / "PAISHU-Codex-Global-Audit-20260723-000124"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def generate(self) -> dict:
        return SUPPLEMENT.generate(self.queue_path, self.output, self.portable, self.live)

    def test_cannot_amend_bound_audit_directories(self) -> None:
        queue = json.loads(self.queue_path.read_text(encoding="utf-8"))
        with self.assertRaises(SUPPLEMENT.SupplementError):
            SUPPLEMENT.preflight(
                self.queue_path, Path(queue["audit_directory"]), self.portable, self.live,
            )

    def test_source_lineage_binding_is_immutable(self) -> None:
        queue = json.loads(self.queue_path.read_text(encoding="utf-8"))
        queue["audit_lineage"]["artifact_set_sha256"] = "0" * 64
        self.queue_path.write_text(json.dumps(queue), encoding="utf-8")
        with self.assertRaises(Exception):
            SUPPLEMENT.preflight(self.queue_path, self.output, self.portable, self.live)

    def test_current_evidence_and_prehashes_are_revalidated_before_queue_record(self) -> None:
        result = self.generate()
        self.assertEqual(result["difference_count"], 7)
        drift = self.live / "paishu-ceo-agent/tests/delta-0.txt"
        drift.write_text("changed-after-audit\n", encoding="utf-8")
        before = self.queue_path.read_bytes()
        with mock.patch.object(QUEUE, "_supplement_roots", return_value=(self.portable, self.live)):
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.record_audit_supplement(self.queue_path, self.output, 131)
        self.assertEqual(before, self.queue_path.read_bytes())

    def test_generated_findings_are_strict_and_tamper_is_rejected(self) -> None:
        result = self.generate()
        self.assertEqual(len(result["finding_ids"]), 7)
        rows = [json.loads(line) for line in (self.output / "FINDINGS.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertTrue(all(row["id"].startswith("G01-CUSTOM-AGENT-PARITY-") for row in rows))
        self.assertTrue(all(row["action_class"] == "approval_required" for row in rows))
        self.assertTrue(AUDIT_VALIDATOR.validate_directory(self.output)["ok"])
        rows[0]["domain"] = "G02"
        (self.output / "FINDINGS.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        self.assertFalse(AUDIT_VALIDATOR.validate_directory(self.output)["ok"])

    def test_recording_is_append_only_and_uses_the_existing_queue(self) -> None:
        self.generate()
        before = json.loads(self.queue_path.read_text(encoding="utf-8"))
        expected_revision = before["revision"]
        with mock.patch.object(QUEUE, "_supplement_roots", return_value=(self.portable, self.live)):
            recorded = QUEUE.record_audit_supplement(self.queue_path, self.output, expected_revision)
            self.assertEqual(recorded["queue_id"], "queue-fresh-supplement-test")
            self.assertEqual(recorded["revision"], expected_revision + 1)
            self.assertEqual(len(recorded["audit_supplements"]), 1)
            QUEUE.validate_queue_data(recorded, path=self.queue_path)


if __name__ == "__main__":
    unittest.main()
