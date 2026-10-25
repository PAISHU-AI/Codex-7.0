from __future__ import annotations

import unittest
import json
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
USER_SKILLS = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills"
ACTIVE_PROMPTS = json.loads((PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text(encoding="utf-8"))["active_prompt_files"]


class DecisionInteractionProtocolTests(unittest.TestCase):
    def test_protocol_is_routed_and_preserves_safe_fallback(self) -> None:
        protocol = USER_SKILLS / "decision-interaction-style.md"
        self.assertTrue(protocol.is_file(), "decision interaction protocol must exist")
        text = protocol.read_text(encoding="utf-8")
        for marker in (
            "request_user_input",
            "原生选择",
            "编号选项",
            "不得伪造",
            "高风险",
        ):
            self.assertIn(marker, text)

        index = (USER_SKILLS / "INDEX.md").read_text(encoding="utf-8")
        routing = (USER_SKILLS / "routing-core.md").read_text(encoding="utf-8")
        runtime = (PROJECT / "skill_system/codex-v5" / ACTIVE_PROMPTS["runtime"]).read_text(encoding="utf-8")
        full = (PROJECT / "skill_system/codex-v5" / ACTIVE_PROMPTS["full"]).read_text(encoding="utf-8")
        for text in (index, routing, runtime, full):
            self.assertIn("decision-interaction-style.md", text)


if __name__ == "__main__":
    unittest.main()
