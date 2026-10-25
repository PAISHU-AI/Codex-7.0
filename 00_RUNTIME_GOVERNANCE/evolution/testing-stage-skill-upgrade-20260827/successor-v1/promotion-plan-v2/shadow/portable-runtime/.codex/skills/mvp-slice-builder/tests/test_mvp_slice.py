#!/usr/bin/env python3

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = SKILL_ROOT / "scripts/mvp_slice.py"
VALIDATOR = SKILL_ROOT / "scripts/validate_packet.py"
EXAMPLE = SKILL_ROOT / "examples/customer-routing-notes.md"


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MVP = load_module(SCRIPT, "mvp_slice")


class MvpSliceTests(unittest.TestCase):
    def test_chinese_extraction_keeps_risk_out_of_scope(self) -> None:
        text, source, mapping = MVP.read_source(EXAMPLE)
        packet = MVP.build_packet(text, source, mapping, "slice")
        self.assertEqual(packet["brief"]["target_user"], "客服主管")
        self.assertEqual(packet["risk_tier"], "R2")
        now_text = " ".join(packet["scope"]["now"])
        self.assertIn("CSV", now_text)
        self.assertNotIn("风险", now_text)
        self.assertNotIn("trace 无法审计", packet["brief"]["proof_of_value"])
        self.assertNotIn("ready_for", json.dumps(packet, ensure_ascii=False))

    def test_json_secrets_are_redacted_and_path_is_not_exposed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source_path = Path(tmp) / "private-brief.json"
            source_path.write_text(
                json.dumps(
                    {
                        "project_name": "demo",
                        "target_user": "operator",
                        "job_to_be_done": "route tickets",
                        "proof_of_value": "85% accuracy",
                        "constraints": ["api_key=sk-abcdefghijklmnop"],
                    }
                ),
                encoding="utf-8",
            )
            text, source, mapping = MVP.read_source(source_path)
            packet = MVP.build_packet(text, source, mapping, "slice")
            payload = json.dumps(packet)
            self.assertGreaterEqual(source["redactions"], 1)
            self.assertNotIn("sk-abcdefghijklmnop", payload)
            self.assertNotIn(tmp, payload)
            self.assertEqual(source["name"], "private-brief.json")

    def test_suspicious_zip_member_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "large.zip"
            with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("large.md", "A" * (MVP.MAX_MEMBER_BYTES + 1))
            with self.assertRaisesRegex(ValueError, "exceeds 1 MiB|compression ratio"):
                MVP.read_source(archive)

    def test_end_to_end_packet_validates_and_does_not_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "packet.json"
            run = subprocess.run(
                [sys.executable, str(SCRIPT), str(EXAMPLE), "--mode", "slice", "--output", str(output)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(run.returncode, 0, run.stderr)
            validation = subprocess.run(
                [sys.executable, str(VALIDATOR), str(output)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(validation.returncode, 0, validation.stdout + validation.stderr)
            second = subprocess.run(
                [sys.executable, str(SCRIPT), str(EXAMPLE), "--output", str(output)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(second.returncode, 2)
            self.assertIn("output exists", second.stderr)


if __name__ == "__main__":
    unittest.main()
