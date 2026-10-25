#!/usr/bin/env python3
"""Regression tests for the read-only PAISHU global review diagnosis orchestrator."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/global_review_diagnosis.py"
SCORE_FIXTURES = ROOT / "tests/fixtures/score_review_system"
SPEC = importlib.util.spec_from_file_location("global_review_diagnosis", SCRIPT)
assert SPEC and SPEC.loader
GLOBAL_REVIEW = importlib.util.module_from_spec(SPEC)
sys.modules["global_review_diagnosis"] = GLOBAL_REVIEW
SPEC.loader.exec_module(GLOBAL_REVIEW)


class GlobalReviewDiagnosisTests(unittest.TestCase):
    def test_default_report_is_read_only_and_requests_g01_g15_evidence(self) -> None:
        report = GLOBAL_REVIEW.build_report(ROOT)
        self.assertEqual(report["schema"], "paishu-global-review-diagnosis-report/v1")
        self.assertEqual(report["system_role"], "upstream_global_review_diagnosis_orchestrator")
        self.assertIs(report["mutation_authority"], False)
        self.assertIs(report["direct_dispatch"], False)
        self.assertIs(report["queue_authority"], False)
        self.assertIs(report["auto_execution_allowed"], False)
        self.assertEqual(report["orchestration"]["score_review"], "completed_read_only")
        self.assertEqual(report["orchestration"]["g01_g15"], "request_pending")
        self.assertIsNotNone(report["g01_g15"]["ceo_g01_g15_request"])
        self.assertEqual(len(report["g01_g15"]["matrix"]), 15)
        self.assertTrue(all(row["evidence_level"] == "D" for row in report["g01_g15"]["matrix"]))
        self.assertIn("create_or_advance_queue", report["forbidden_actions"])
        self.assertIn("dispatch_agent_or_skill", report["forbidden_actions"])

    def test_score_review_is_embedded_with_optional_evidence(self) -> None:
        report = GLOBAL_REVIEW.build_report(ROOT, SCORE_FIXTURES / "a_level_runtime_evidence.json")
        self.assertEqual(report["score_review"]["schema"], "paishu-score-review-report/v1")
        self.assertEqual(report["score_review"]["total_score"], 150)
        self.assertEqual(report["score_review"]["max_score"], 150)
        self.assertEqual(report["orchestration"]["score_review"], "completed_read_only")
        self.assertEqual(report["rating"], "架构可用但证据不足")

    def test_cli_prints_markdown_without_output_argument(self) -> None:
        completed = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--format", "markdown"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("# PAISHU Global Review Diagnosis Report", completed.stdout)
        self.assertIn("## G01-G15 覆盖矩阵", completed.stdout)
        help_text = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--help"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        self.assertNotIn("--output", help_text)
        self.assertIn("--score-evidence-json", help_text)
        self.assertIn("--g01-g15-audit-dir", help_text)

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
