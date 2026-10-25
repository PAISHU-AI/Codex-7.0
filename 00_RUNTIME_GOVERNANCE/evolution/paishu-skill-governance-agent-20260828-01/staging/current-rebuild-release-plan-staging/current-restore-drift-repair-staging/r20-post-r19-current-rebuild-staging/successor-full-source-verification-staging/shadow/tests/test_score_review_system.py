#!/usr/bin/env python3
"""Regression tests for the read-only PAISHU score review executor."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/score_review_system.py"
FIXTURES = ROOT / "tests/fixtures/score_review_system"
SPEC = importlib.util.spec_from_file_location("score_review_system", SCRIPT)
assert SPEC and SPEC.loader
SCORE_REVIEW = importlib.util.module_from_spec(SPEC)
sys.modules["score_review_system"] = SCORE_REVIEW
SPEC.loader.exec_module(SCORE_REVIEW)


class ScoreReviewSystemTests(unittest.TestCase):
    def test_report_is_read_only_and_contains_required_sections(self) -> None:
        report = SCORE_REVIEW.build_report(ROOT)
        self.assertEqual(report["schema"], "paishu-score-review-report/v1")
        self.assertEqual(report["system_role"], "downstream_score_review_subsystem")
        self.assertEqual(report["upstream_system"], "PAISHU Global Review Diagnosis System")
        self.assertIs(report["trigger_direction"]["global_review_diagnosis_may_trigger_score_review"], True)
        self.assertIs(report["trigger_direction"]["score_review_must_not_trigger_global_review_diagnosis"], True)
        self.assertIs(report["trigger_direction"]["score_review_must_not_trigger_g01_g15_audit"], True)
        self.assertIs(report["mutation_authority"], False)
        self.assertIs(report["direct_dispatch"], False)
        self.assertIs(report["auto_execution_allowed"], False)
        self.assertEqual(report["max_score"], 150)
        self.assertEqual(report["score_model"], "base100_plus_content_ip_brand_commerce_value50")
        self.assertEqual([item["range"] for item in report["full_score_bands"]], ["135-139", "140-144", "145-150"])
        self.assertEqual([item["phase"] for item in report["upgrade_path"]], ["Phase 1", "Phase 2", "Phase 3"])
        self.assertTrue(any("A1/A2" in " ".join(item["required_outputs"]) for item in report["upgrade_path"]))
        self.assertEqual(len(report["dimensions"]), 12)
        self.assertIn(
            report["rating"],
            {
                "标杆级",
                "优秀，可进入正式交付或投放",
                "合格，有明确优化空间",
                "可用但不强",
                "架构可用但证据不足",
                "不建议上线 / 需要重做",
            },
        )
        self.assertIn("create_or_advance_queue", report["forbidden_actions"])
        self.assertIn("trigger_global_review_diagnosis", report["forbidden_actions"])
        self.assertIn("trigger_g01_g15_audit", report["forbidden_actions"])
        for finding in report["top_findings"]:
            self.assertIs(finding["auto_execution_allowed"], False)

    def test_cli_prints_markdown_without_output_argument(self) -> None:
        completed = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--format", "markdown"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("# PAISHU Score Review Report", completed.stdout)
        self.assertIn("总分：", completed.stdout)
        self.assertIn("## 满分段", completed.stdout)
        self.assertIn("## 升级路径", completed.stdout)
        self.assertIn("## 禁止执行项", completed.stdout)
        help_text = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--help"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        self.assertNotIn("--output", help_text)
        self.assertIn("--evidence-json", help_text)
        self.assertIn("--g01-g15-audit-dir", help_text)

    def test_a_level_fixture_upgrades_current_runtime_evidence(self) -> None:
        report = SCORE_REVIEW.build_report(ROOT, FIXTURES / "a_level_runtime_evidence.json")
        self.assertEqual(report["total_score"], 150)
        self.assertEqual(report["rating"], "标杆级")
        self.assertNotIn("PSRS-READY-NO-A-RUNTIME-EVIDENCE", {item["finding_id"] for item in report["top_findings"]})
        self.assertNotIn("PSRS-CTRL-REMEDIATION-IN-PROGRESS", {item["finding_id"] for item in report["top_findings"]})
        ready = next(item for item in report["dimensions"] if item["dimension"] == "Current Runtime Readiness")
        self.assertTrue(any(item["level"] == "A" for item in ready["evidence"]))
        extension_dimensions = {
            "Content Insight And Expression",
            "Brand Identity And Consistency",
            "IP Worldview And Narrative Extensibility",
            "Commerce Conversion And Persuasion",
            "Values User Relationship And Risk",
        }
        for name in extension_dimensions:
            result = next(item for item in report["dimensions"] if item["dimension"] == name)
            self.assertEqual(result["score"], 10)
            self.assertTrue(any(item["level"] == "A" for item in result["evidence"]))

    def test_x_failure_fixture_creates_blocking_finding(self) -> None:
        report = SCORE_REVIEW.build_report(ROOT, FIXTURES / "x_failure_evidence.json")
        self.assertEqual(report["rating"], "不建议上线 / 需要重做")
        finding_ids = {item["finding_id"] for item in report["top_findings"]}
        self.assertIn("PSRS-SEC-EXTERNAL-FAIL-security_boundary_failure", finding_ids)

    def test_blocked_g01_g15_audit_caps_score_review(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            audit_dir = Path(temp) / "PAISHU-Codex-Global-Audit-20260723-040612"
            audit_dir.mkdir()
            status = {
                "overall_verdict": "blocked",
                "domains": [
                    {"id": f"G{number:02d}", "status": "fail" if number == 1 else "pass"}
                    for number in range(1, 16)
                ],
            }
            finding = {
                "id": "G01-CEO-AGENT-SELFTEST",
                "domain": "G01",
                "severity": "blocker",
                "risk": "CEO Agent self-validation failed.",
                "owner": "paishu-ceo-agent",
                "recommended_fix": "Rerun the CEO Agent remediation workflow.",
            }
            (audit_dir / "G01-G15-STATUS.json").write_text(json.dumps(status), encoding="utf-8")
            (audit_dir / "FINDINGS.jsonl").write_text(json.dumps(finding) + "\n", encoding="utf-8")

            report = SCORE_REVIEW.build_report(ROOT, g01_g15_audit_dir=audit_dir)

        self.assertEqual(report["rating"], "不建议上线 / 需要重做")
        self.assertEqual(report["g01_g15_audit_input"], str(audit_dir))
        finding_ids = {item["finding_id"] for item in report["top_findings"]}
        self.assertIn("PSRS-G01G15-BLOCKED-AUDIT", finding_ids)
        ready = next(item for item in report["dimensions"] if item["dimension"] == "Current Runtime Readiness")
        self.assertLessEqual(ready["score"], 6)

    def test_source_does_not_expose_mutation_primitives(self) -> None:
        source = SCRIPT.read_text(encoding="utf-8")
        forbidden = [
            ".write_text(",
            ".write_bytes(",
            ".unlink(",
            ".rename(",
            ".replace(",
            "rmtree(",
            "subprocess.",
            "os.remove",
            "os.rename",
            "shutil.",
        ]
        for needle in forbidden:
            self.assertNotIn(needle, source)


if __name__ == "__main__":
    unittest.main()
