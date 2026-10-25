from __future__ import annotations

import tomllib
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
AGENTS_ROOT = AGENT_ROOT.parent
TOML_PATH = AGENTS_ROOT / "paishu-content-design-agent.toml"


class AgentDefinitionTests(unittest.TestCase):
    def test_toml_is_bounded_custom_agent(self) -> None:
        data = tomllib.loads(TOML_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["name"], "paishu-content-design-agent")
        self.assertIn("content-production control plane", data["description"])
        self.assertIn("not a Skill", data["developer_instructions"])
        self.assertIn("not a second CEO", data["developer_instructions"])
        self.assertIn("GPT-Image-2-only path", data["developer_instructions"])
        self.assertEqual(data["sandbox_mode"], "read-only")
        self.assertEqual(data["approval_policy"], "on-request")
        self.assertEqual(data["approvals_reviewer"], "user")
        self.assertLessEqual(data["agents"]["max_threads"], 3)
        self.assertEqual(data["agents"]["max_depth"], 1)
        self.assertLessEqual(data["agents"]["job_max_runtime_seconds"], 900)
        self.assertNotIn("model", data)
        self.assertNotIn("skills", data)
        self.assertNotIn("mcp_servers", data)

    def test_runtime_contains_bplus_loop_and_owner_boundary(self) -> None:
        combined = "\n".join(
            path.read_text(encoding="utf-8")
            for path in (
                AGENT_ROOT / "AGENT_RUNTIME.md",
                AGENT_ROOT / "contracts/content-design-control-plane.md",
                AGENT_ROOT / "contracts/bplus-closed-loop-contract.md",
            )
        )
        for marker in (
            "content-brief-v1",
            "knowledge-gate-receipt-v1",
            "owner-handoff-v1",
            "artifact-manifest-v1",
            "qa-evidence-v1",
            "delivery-package-v1",
            "mutation_authority=false",
            "primary_owner",
            "final_owner",
            "GPT-Image-2",
            "not a Skill",
            "not a second CEO",
            "WAITING_INPUT",
        ):
            self.assertIn(marker, combined)

    def test_no_skill_shim_exists(self) -> None:
        self.assertFalse(list(AGENT_ROOT.rglob("SKILL.md")))
        project = AGENT_ROOT.parents[3]
        self.assertFalse((project / "portable-runtime/.codex/skills/paishu-content-design-agent").exists())
        self.assertFalse((project / "portable-runtime/.agents/skills/paishu-content-design-agent").exists())


if __name__ == "__main__":
    unittest.main()
