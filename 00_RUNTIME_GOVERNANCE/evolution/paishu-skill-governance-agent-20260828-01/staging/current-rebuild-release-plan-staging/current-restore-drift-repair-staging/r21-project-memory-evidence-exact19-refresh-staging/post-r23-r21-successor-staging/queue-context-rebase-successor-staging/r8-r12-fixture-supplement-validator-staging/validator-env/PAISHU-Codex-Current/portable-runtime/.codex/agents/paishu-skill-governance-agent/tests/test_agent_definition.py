from __future__ import annotations

import tomllib
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
TOML_PATH = AGENT_ROOT.parent / "paishu-skill-governance-agent.toml"


class AgentDefinitionTests(unittest.TestCase):
    def test_toml_is_bounded_specialized_operator(self) -> None:
        data = tomllib.loads(TOML_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["name"], "paishu-skill-governance-agent")
        instructions = data["developer_instructions"]
        for marker in (
            "explicit-only", "foreground-only", "read-only", "not a thirteenth Executive Owner",
            "not a Rule Governor", "not a router", "paishu-cqo-agent",
            "do not dispatch professional Skills", "typed request to paishu-cqo-agent",
            "skill-runtime-health-workbench", "mutation_authority=false",
        ):
            self.assertIn(marker, instructions)
        self.assertEqual(data["sandbox_mode"], "read-only")
        self.assertEqual(data["agents"]["max_threads"], 1)
        self.assertEqual(data["agents"]["max_depth"], 1)
        for forbidden in ("model", "model_reasoning_effort", "skills", "mcp_servers"):
            self.assertNotIn(forbidden, data)

    def test_no_skill_or_second_route(self) -> None:
        self.assertFalse(list(AGENT_ROOT.rglob("SKILL.md")))
        text = "\n".join(path.read_text(encoding="utf-8") for path in (TOML_PATH, AGENT_ROOT / "AGENT_RUNTIME.md"))
        self.assertNotIn("SKILL_GOVERNANCE_SCOPE_V1 automatic route exists", text)
        self.assertNotIn("skills =", TOML_PATH.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
