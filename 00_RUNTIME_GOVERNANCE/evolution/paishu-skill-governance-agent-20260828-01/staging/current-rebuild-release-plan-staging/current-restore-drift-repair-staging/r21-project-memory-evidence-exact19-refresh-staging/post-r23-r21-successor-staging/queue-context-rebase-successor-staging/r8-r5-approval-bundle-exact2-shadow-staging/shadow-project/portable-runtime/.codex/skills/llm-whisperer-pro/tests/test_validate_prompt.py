from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts/validate_prompt.py"
SPEC = importlib.util.spec_from_file_location("validate_prompt", MODULE_PATH)
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class ValidatePromptTests(unittest.TestCase):
    def test_valid_json(self) -> None:
        self.assertEqual([], VALIDATOR.validate_json('{"ok": true}'))

    def test_invalid_json(self) -> None:
        self.assertTrue(VALIDATOR.validate_json('{"ok": }'))

    def test_valid_xml(self) -> None:
        self.assertEqual([], VALIDATOR.validate_xml_like("<Root><Item /></Root>"))

    def test_invalid_xml(self) -> None:
        self.assertTrue(VALIDATOR.validate_xml_like("<Root><Item></Root>"))

    def test_text_placeholder_gate(self) -> None:
        self.assertTrue(VALIDATOR.validate_text("{{待确认}}"))

    def test_cli_reads_local_file_only(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            prompt = Path(temp_dir) / "prompt.json"
            prompt.write_text('{"result": "ok"}', encoding="utf-8")
            self.assertEqual("json", VALIDATOR.detect_format(prompt.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
