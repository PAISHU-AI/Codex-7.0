from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/lint_human_voice.py"
SPEC = importlib.util.spec_from_file_location("lint_human_voice", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class HumanVoiceLintTests(unittest.TestCase):
    def test_flags_ceremonial_ai_tone(self) -> None:
        findings = MODULE.lint_text("当然可以。首先我们分析，其次我们执行，最后完成。综上所述，希望以上内容对你有所帮助。")
        signals = {item["signal"] for item in findings}
        self.assertIn("ceremonial-opening", signals)
        self.assertIn("transition-stack", signals)
        self.assertIn("universal-closing", signals)

    def test_specific_direct_answer_is_clean(self) -> None:
        self.assertEqual(MODULE.lint_text("问题出在路由表少了一行。补上后重新跑测试即可。"), [])

    def test_linter_does_not_claim_authorship(self) -> None:
        self.assertNotIn("ai-generated", {item["signal"] for item in MODULE.lint_text("赋能业务")})


if __name__ == "__main__":
    unittest.main()

