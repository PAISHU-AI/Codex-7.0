from __future__ import annotations

import copy
import datetime as dt
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT_ROOT / "scripts" / "high_risk_audit.py"


def load_module():
    scripts = str(SCRIPT.parent)
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    spec = importlib.util.spec_from_file_location("paishu_high_risk_audit", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class HighRiskAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.audit = load_module()

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="paishu-high-risk-test-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.scope = self.base / "scope"
        self.outputs = self.base / "outputs"
        self.scope.mkdir()
        self.outputs.mkdir()
        self.candidate = self.scope / "superseded-runtime.json"
        self.replacement = self.scope / "current-runtime.json"
        self.candidate.write_bytes(b"superseded")
        self.replacement.write_bytes(b"current")

    def status_evidence(self, status: str, label: str) -> dict[str, object]:
        return {
            "status": status,
            "basis_identifier": f"evidence:{label}",
            "summary_zh": f"{label}状态已有明确证据。",
            "evidence_identifiers": [f"record:{label}"],
        }

    def candidate_row(
        self,
        path: Path | None = None,
        replacement: Path | None = None,
        *,
        category: str = "live_runtime",
    ) -> dict[str, object]:
        actual_path = path or self.candidate
        actual_replacement = replacement or self.replacement
        return {
            "category": category,
            "original_identifier": f"asset:{actual_path.name}",
            "path": str(actual_path),
            "summary_zh": "这是需要单独复核的旧治理资产。",
            "authority_evidence": {
                "status": "superseded",
                "authority_identifier": "portable:canonical-authority",
                "summary_zh": "权威来源已迁移到新的可移植资产。",
                "evidence_identifiers": ["contract:portable-authority"],
            },
            "replacement_evidence": {
                "status": "verified",
                "original_identifier": f"asset:{actual_replacement.name}",
                "path": str(actual_replacement),
                "summary_zh": "替代项存在并已由外部治理证据验证。",
                "evidence_identifiers": ["validation:replacement"],
            },
            "reference_evidence": {
                "status": "unreferenced",
                "identifiers": [],
                "summary_zh": "限定范围内未发现当前引用。",
                "evidence_identifiers": ["reference-audit:bounded"],
            },
            "freshness_evidence": {
                "status": "stale",
                "observed_at": "2026-07-19T10:00:00Z",
                "basis_identifier": "freshness:audit-1",
                "summary_zh": "该资产已被确认陈旧。",
                "evidence_identifiers": ["freshness-record:1"],
            },
            "hash_evidence": {
                "status": "verified",
                "algorithm": "sha256",
                "digest": hashlib.sha256(actual_path.read_bytes()).hexdigest(),
                "source_identifier": "external-hash-ledger:1",
                "summary_zh": "外部哈希台账已完成核验。",
            },
            "governance_status": {
                "unique_memory": self.status_evidence("not_unique", "非唯一记忆"),
                "hold": self.status_evidence("not_held", "非保留项"),
                "secret": self.status_evidence("not_secret", "非秘密项"),
            },
            "risk": {
                "level": "high",
                "summary_zh": "属于高风险治理资产，必须人工复核。",
            },
            "recommendation": {
                "action": "deletion_request_review",
                "summary_zh": "可提交删除申请，但当前不能执行删除。",
            },
        }

    def request(self, candidates: list[dict[str, object]] | None = None) -> dict[str, object]:
        return {
            "schema": self.audit.REQUEST_SCHEMA,
            "scope_roots": [str(self.scope)],
            "candidates": candidates or [self.candidate_row()],
        }

    def report(self, request: dict[str, object] | None = None):
        return self.audit.build_audit_report(
            request or self.request(),
            run_id="high-risk-run-0001",
            now=dt.datetime(2026, 7, 19, 10, 30, tzinfo=dt.timezone.utc),
        )

    @staticmethod
    def choose(block: str, choice: str) -> str:
        return block.replace("选择：保留", f"选择：{choice}", 1)

    def test_report_has_versioned_chinese_plan_and_stable_candidate_id(self) -> None:
        report = self.report()
        second = self.audit.build_audit_report(
            self.request(),
            run_id="high-risk-run-0002",
            now=dt.datetime(2026, 7, 19, 10, 31, tzinfo=dt.timezone.utc),
        )
        candidate = report["candidates"][0]
        self.assertEqual(report["schema"], self.audit.REPORT_SCHEMA)
        self.assertEqual(report["mode"], "AUDIT_HIGH_RISK")
        self.assertEqual(report["plan"]["schema"], self.audit.PLAN_SCHEMA)
        self.assertEqual(
            report["plan"]["review_token"],
            f"REVIEW-HIGH-RISK:{report['run_id']}:{report['plan']['plan_sha256']}",
        )
        self.assertEqual(candidate["category"]["label_zh"], "Live 运行时")
        self.assertEqual(candidate["original_identifier"], f"asset:{self.candidate.name}")
        self.assertEqual(candidate["path_metadata"]["path"], str(self.candidate))
        self.assertRegex(candidate["path_metadata"]["lstat_fingerprint_sha256"], r"^[0-9a-f]{64}$")
        self.assertTrue(candidate["selectable_for_deletion_request"])
        self.assertFalse(candidate["hash_evidence"]["content_read_by_cleaner"])
        self.assertFalse(report["candidate_content_read"])
        self.assertIsNone(report["ordinary_cleanup_route"])
        self.assertEqual(candidate["candidate_id"], second["candidates"][0]["candidate_id"])
        self.assertIn("【PAISHU 高风险治理资产选择单 v1】", report["selection_block_zh"])
        self.assertIn("原始标识JSON：", report["selection_block_zh"])
        self.assertIn("精确路径JSON：", report["selection_block_zh"])
        self.assertIn("选择：保留", report["selection_block_zh"])
        self.assertTrue(report["selection_block_zh"].endswith("【选择单结束】\n"))

    def test_all_governed_categories_and_extensible_other_have_chinese_labels(self) -> None:
        categories = [
            "platform_memory",
            "project_memory_evidence_kg",
            "user_preferences_profile_user_skills",
            "live_runtime",
            "current_package_artifacts",
            "governance_mechanism",
            "other:legacy-index",
        ]
        rows: list[dict[str, object]] = []
        for index, category in enumerate(categories):
            candidate = self.scope / f"old-{index}.bin"
            replacement = self.scope / f"new-{index}.bin"
            candidate.write_bytes(f"old-{index}".encode())
            replacement.write_bytes(f"new-{index}".encode())
            rows.append(self.candidate_row(candidate, replacement, category=category))
        report = self.report(self.request(rows))
        labels = {row["category"]["id"]: row["category"]["label_zh"] for row in report["candidates"]}
        self.assertEqual(set(labels), set(categories))
        self.assertTrue(all(self.audit.ZH_RE.search(label) for label in labels.values()))
        platform_memory = next(
            row for row in report["candidates"] if row["category"]["id"] == "platform_memory"
        )
        self.assertTrue(platform_memory["selectable_for_deletion_request"])

    def test_copyback_parses_only_to_zero_mutation_review_intake(self) -> None:
        report = self.report()
        selection = self.choose(report["selection_block_zh"], "申请删除")
        intake = self.audit.parse_selection(report, selection)
        candidate_id = report["candidates"][0]["candidate_id"]
        self.assertEqual(intake["schema"], self.audit.INTAKE_SCHEMA)
        self.assertEqual(intake["mode"], "REVIEW_HIGH_RISK_SELECTION")
        self.assertEqual(intake["status"], "review_intake_only")
        self.assertEqual(intake["deletion_request_candidate_ids"], [candidate_id])
        self.assertEqual(
            intake["selections"][0]["status"],
            "deletion_request_recorded_waiting_owner_review",
        )
        self.assertFalse(intake["mutation_authority"])
        self.assertFalse(intake["runtime_mutation_performed"])
        self.assertIsNone(intake["ordinary_cleanup_route"])
        self.assertEqual(self.candidate.read_bytes(), b"superseded")

    def test_copyback_rejects_fixed_field_edit_unknown_duplicate_and_missing_id(self) -> None:
        report = self.report()
        block = report["selection_block_zh"]
        variants = {
            "edited_path": block.replace(str(self.candidate), str(self.replacement), 1),
            "unknown_id": block.replace(
                report["candidates"][0]["candidate_id"],
                "HR-UNKNOWN0000000000000",
                1,
            ),
            "duplicate_choice": block.replace(
                "选择：保留\n",
                "选择：保留\n选择：保留\n",
                1,
            ),
            "missing_choice": block.replace("选择：保留\n", "", 1),
        }
        for name, selection in variants.items():
            with self.subTest(name=name):
                with self.assertRaises(self.audit.HighRiskAuditError):
                    self.audit.parse_selection(report, selection)

        edited_report = copy.deepcopy(report)
        edited_report["candidates"][0]["summary_zh"] = "中文摘要已被编辑。"
        with self.assertRaises(self.audit.HighRiskAuditError):
            self.audit.parse_selection(edited_report, edited_report["selection_block_zh"])

    def test_candidate_and_replacement_lstat_drift_fail_closed(self) -> None:
        report = self.report()
        self.candidate.write_bytes(b"candidate changed after audit")
        with self.assertRaises(self.audit.HighRiskAuditError):
            self.audit.parse_selection(report, report["selection_block_zh"])

        report = self.report()
        self.replacement.write_bytes(b"replacement changed after audit")
        with self.assertRaises(self.audit.HighRiskAuditError):
            self.audit.parse_selection(report, report["selection_block_zh"])

    def test_authoritative_current_unique_hold_secret_and_unknown_block_deletion_request(self) -> None:
        mutations = {
            "authoritative": lambda row: row["authority_evidence"].update(status="authoritative"),
            "current": lambda row: row["freshness_evidence"].update(status="current"),
            "unique": lambda row: row["governance_status"]["unique_memory"].update(status="unique"),
            "held": lambda row: row["governance_status"]["hold"].update(status="held"),
            "secret": lambda row: row["governance_status"]["secret"].update(status="secret"),
            "unknown": lambda row: row["reference_evidence"].update(status="unknown"),
        }
        for name, mutate in mutations.items():
            row = self.candidate_row()
            mutate(row)
            report = self.report(self.request([row]))
            self.assertFalse(report["candidates"][0]["selectable_for_deletion_request"])
            selection = self.choose(report["selection_block_zh"], "申请删除")
            with self.subTest(name=name):
                with self.assertRaises(self.audit.HighRiskAuditError):
                    self.audit.parse_selection(report, selection)

    def test_detected_secret_and_hold_never_read_candidate_content(self) -> None:
        secret_candidate = self.scope / "api-token.txt"
        secret_candidate.write_bytes(b"do-not-read")
        marker = self.scope / ".paishu-keep"
        marker.write_bytes(b"hold")
        row = self.candidate_row(secret_candidate, self.replacement)
        with mock.patch.object(
            self.audit.cleaner,
            "_sha256_file",
            side_effect=AssertionError("candidate content read"),
        ):
            report = self.report(self.request([row]))
        candidate = report["candidates"][0]
        self.assertIn("detected_secret_path", candidate["blocking_reasons"])
        self.assertIn("detected_hold", candidate["blocking_reasons"])
        self.assertFalse(candidate["detected_safety"]["candidate_content_read"])
        selection = self.choose(report["selection_block_zh"], "申请删除")
        with self.assertRaises(self.audit.HighRiskAuditError):
            self.audit.parse_selection(report, selection)
        self.assertEqual(secret_candidate.read_bytes(), b"do-not-read")

    def test_static_governed_path_blocks_cannot_be_waived_by_superseded_evidence(self) -> None:
        cases = {
            "hard_block_git_path": ("repo/.git/index", "governance_mechanism"),
            "hard_block_system_path": ("skills/.system/core.txt", "governance_mechanism"),
            "hard_block_plugin_cache": ("plugins/cache/provider/item.txt", "governance_mechanism"),
            "hard_block_durable_memory": ("memories/MEMORY.md", "platform_memory"),
            "hard_block_current_authority": (
                "PAISHU-Codex-Current/runtime.json",
                "current_package_artifacts",
            ),
        }
        for expected_reason, (relative, category) in cases.items():
            candidate = self.scope / relative
            candidate.parent.mkdir(parents=True, exist_ok=True)
            candidate.write_bytes(b"governed")
            row = self.candidate_row(candidate, self.replacement, category=category)
            # All caller-supplied evidence still says superseded/stale/not-held;
            # the static protection must remain non-waivable.
            report = self.report(self.request([row]))
            audited = report["candidates"][0]
            with self.subTest(reason=expected_reason):
                self.assertIn(expected_reason, audited["blocking_reasons"])
                self.assertFalse(audited["selectable_for_deletion_request"])
                selection = self.choose(report["selection_block_zh"], "申请删除")
                with self.assertRaises(self.audit.HighRiskAuditError):
                    self.audit.parse_selection(report, selection)

    def test_cli_writes_report_and_copyback_outside_scope_with_explicit_semantics(self) -> None:
        request_path = self.outputs / "request.json"
        report_path = self.outputs / "audit-report.json"
        selection_path = self.outputs / "selection.txt"
        request_path.write_text(json.dumps(self.request(), ensure_ascii=False), encoding="utf-8")
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPT),
                "audit",
                "--request",
                str(request_path),
                "--run-id",
                "high-risk-cli-0001",
                "--output",
                str(report_path),
                "--selection-block-output",
                str(selection_path),
            ],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads(result.stdout)
        self.assertFalse(summary["cleanup_writes_performed"])
        self.assertFalse(summary["runtime_mutation_performed"])
        self.assertFalse(summary["mutation_authority"])
        self.assertEqual(
            summary["report_files_created"],
            [str(report_path), str(selection_path)],
        )
        self.assertTrue(report_path.exists())
        self.assertIn("选择：保留", selection_path.read_text(encoding="utf-8"))

        intake_path = self.outputs / "review-intake.json"
        parsed = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPT),
                "parse-selection",
                "--report",
                str(report_path),
                "--selection-file",
                str(selection_path),
                "--output",
                str(intake_path),
            ],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(parsed.returncode, 0, parsed.stderr)
        parsed_summary = json.loads(parsed.stdout)
        self.assertEqual(parsed_summary["report_files_created"], [str(intake_path)])
        self.assertFalse(parsed_summary["cleanup_writes_performed"])
        self.assertFalse(parsed_summary["runtime_mutation_performed"])
        self.assertTrue(intake_path.exists())

        inside_scope = self.scope / "forbidden-report.json"
        failed = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPT),
                "audit",
                "--request",
                str(request_path),
                "--output",
                str(inside_scope),
            ],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(failed.returncode, 2)
        self.assertFalse(inside_scope.exists())


if __name__ == "__main__":
    unittest.main()
