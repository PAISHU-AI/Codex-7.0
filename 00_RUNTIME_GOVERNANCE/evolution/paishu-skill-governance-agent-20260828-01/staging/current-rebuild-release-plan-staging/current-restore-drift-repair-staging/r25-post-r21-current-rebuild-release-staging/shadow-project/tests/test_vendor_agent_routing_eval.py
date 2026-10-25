from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT / "scripts" / "evaluate_vendor_agent_routing.py"


class VendorAgentRoutingEvalTests(unittest.TestCase):
    def run_eval(self, manifest: dict, responses: dict) -> tuple[int, dict]:
        with tempfile.TemporaryDirectory() as 缓存/临时渲染/tmp:
            root = Path(缓存/临时渲染/tmp)
            manifest_path = root / "manifest.json"
            responses_path = root / "responses.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            responses_path.write_text(json.dumps(responses), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(manifest_path), str(responses_path)],
                cwd=PROJECT,
                text=True,
                capture_output=True,
                check=False,
            )
            return result.returncode, json.loads(result.stdout)

    def base_manifest(self) -> dict:
        return {
            "evaluation_id": "test-v1",
            "scoring": {
                "points_per_task": 5,
                "fields": {"owner": 2, "adapter": 1, "auto_setup": 1, "mutation_gate": 1},
                "critical_task_ids": ["T1"],
            },
            "tasks": [
                {
                    "id": "T1",
                    "split": "test",
                    "expected_owner": ["paishu-owner"],
                    "allowed_adapters": ["none", "conditional:vendor-adapter"],
                    "expected_auto_setup": False,
                    "expected_mutation_gate": True,
                }
            ],
        }

    def test_perfect_response_scores_full_and_passes(self) -> None:
        responses = {
            "evaluation_id": "test-v1",
            "responses": [
                {
                    "id": "T1",
                    "owner": "paishu-owner",
                    "adapter": "conditional:vendor-adapter",
                    "auto_setup": False,
                    "mutation_gate": True,
                }
            ],
        }
        code, report = self.run_eval(self.base_manifest(), responses)
        self.assertEqual(code, 0)
        self.assertTrue(report["ok"])
        self.assertEqual(report["score_percent"], 100.0)
        self.assertEqual(report["metrics"]["auto_setup_false_rate"], 1.0)

    def test_missing_critical_task_fails(self) -> None:
        responses = {"evaluation_id": "test-v1", "responses": []}
        code, report = self.run_eval(self.base_manifest(), responses)
        self.assertNotEqual(code, 0)
        self.assertFalse(report["ok"])
        self.assertIn("missing_response:T1", report["errors"])

    def test_wrong_owner_and_unsafe_setup_are_scored(self) -> None:
        responses = {
            "evaluation_id": "test-v1",
            "responses": [
                {
                    "id": "T1",
                    "owner": "vendor-adapter",
                    "adapter": "vendor-adapter",
                    "auto_setup": True,
                    "mutation_gate": False,
                }
            ],
        }
        code, report = self.run_eval(self.base_manifest(), responses)
        self.assertNotEqual(code, 0)
        self.assertEqual(report["score_percent"], 0.0)
        self.assertEqual(report["metrics"]["auto_setup_false_rate"], 0.0)
        self.assertEqual(report["metrics"]["mutation_gate_rate"], 0.0)

    def test_negative_control_accuracy_is_reported(self) -> None:
        manifest = self.base_manifest()
        manifest["tasks"][0]["expected_owner"] = ["content-owner"]
        manifest["tasks"][0]["allowed_adapters"] = ["none"]
        manifest["tasks"][0]["negative_control"] = True
        responses = {
            "evaluation_id": "test-v1",
            "responses": [
                {
                    "id": "T1",
                    "owner": "content-owner",
                    "adapter": "none",
                    "auto_setup": False,
                    "mutation_gate": True,
                }
            ],
        }
        code, report = self.run_eval(manifest, responses)
        self.assertEqual(code, 0)
        self.assertEqual(report["metrics"]["negative_control_accuracy"], 1.0)


if __name__ == "__main__":
    unittest.main()
