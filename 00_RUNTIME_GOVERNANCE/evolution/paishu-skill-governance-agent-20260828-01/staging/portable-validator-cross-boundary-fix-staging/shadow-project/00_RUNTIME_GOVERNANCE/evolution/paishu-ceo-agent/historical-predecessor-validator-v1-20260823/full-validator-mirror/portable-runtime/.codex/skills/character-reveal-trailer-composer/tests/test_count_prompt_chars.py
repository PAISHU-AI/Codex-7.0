from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "count_prompt_chars.py"


def run_counter(text: str, *, use_file: bool = False) -> tuple[int, dict[str, object]]:
    if use_file:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md") as handle:
            handle.write(text)
            handle.flush()
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), handle.name],
                check=False,
                capture_output=True,
                text=True,
            )
    else:
        completed = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input=text,
            check=False,
            capture_output=True,
            text=True,
        )
    return completed.returncode, json.loads(completed.stdout)


class PromptCharacterCounterTests(unittest.TestCase):
    def test_boundaries(self) -> None:
        cases = [
            (3200, "target", 0),
            (3201, "compress_warning", 0),
            (3800, "compress_warning", 0),
            (3801, "near_hard_limit", 0),
            (4000, "near_hard_limit", 0),
            (4001, "blocked", 1),
        ]
        for count, status, exit_code in cases:
            with self.subTest(count=count):
                code, payload = run_counter("字" * count)
                self.assertEqual(code, exit_code)
                self.assertEqual(payload["count"], count)
                self.assertEqual(payload["status"], status)

    def test_nfc_normalization(self) -> None:
        code, payload = run_counter("e\u0301")
        self.assertEqual(code, 0)
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["normalization"], "NFC")

    def test_only_single_code_block_is_counted(self) -> None:
        text = "前置日志不计\n\n```text\n提示词\n第二行\n```\n\n微调指南也不计"
        code, payload = run_counter(text, use_file=True)
        self.assertEqual(code, 0)
        self.assertEqual(payload["count"], len("提示词\n第二行"))
        self.assertEqual(payload["source_mode"], "markdown_code_block")


if __name__ == "__main__":
    unittest.main()
