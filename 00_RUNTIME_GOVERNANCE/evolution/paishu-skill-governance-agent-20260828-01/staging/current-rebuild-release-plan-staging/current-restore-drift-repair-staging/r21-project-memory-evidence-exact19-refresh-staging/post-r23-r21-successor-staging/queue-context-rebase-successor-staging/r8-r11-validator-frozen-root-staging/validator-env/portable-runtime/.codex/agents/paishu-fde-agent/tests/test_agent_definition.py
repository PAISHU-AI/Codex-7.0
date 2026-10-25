from __future__ import annotations

import tomllib
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
AGENTS_ROOT = AGENT_ROOT.parent
TOML_PATH = AGENTS_ROOT / "paishu-fde-agent.toml"


class AgentDefinitionTests(unittest.TestCase):
    def test_toml_is_bounded_explicit_custom_agent(self) -> None:
        data = tomllib.loads(TOML_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["name"], "paishu-fde-agent")
        self.assertIn("Forward Deployed Engineer", data["description"])
        instructions = data["developer_instructions"]
        for marker in (
            "not a Skill",
            "not a thirteenth Executive Owner",
            "Version 1 creates no FDE_SCOPE_V1",
            "paishu-cto-agent",
            "do not dispatch professional Skills",
            "PRODUCTIZATION_REVIEW",
            "promotion_authority",
        ):
            self.assertIn(marker, instructions)
        self.assertEqual(data["sandbox_mode"], "read-only")
        self.assertEqual(data["approval_policy"], "on-request")
        self.assertEqual(data["approvals_reviewer"], "user")
        self.assertLessEqual(data["agents"]["max_threads"], 3)
        self.assertEqual(data["agents"]["max_depth"], 1)
        self.assertLessEqual(data["agents"]["job_max_runtime_seconds"], 900)
        for forbidden in ("model", "model_reasoning_effort", "skills", "mcp_servers"):
            self.assertNotIn(forbidden, data)

    def test_runtime_contract_has_closed_loop_and_authority_boundaries(self) -> None:
        combined = "\n".join(
            path.read_text(encoding="utf-8")
            for path in (
                AGENT_ROOT / "AGENT_RUNTIME.md",
                AGENT_ROOT / "contracts/fde-delivery-contract.md",
            )
        )
        for marker in (
            "FIELD_DISCOVERY",
            "MVP_SLICE",
            "VERIFY",
            "DISTILL",
            "PRODUCTIZATION_REVIEW",
            "E0",
            "E1",
            "E2",
            "E3",
            "engagement-brief-v1",
            "delivery-ledger-v1",
            "productization-candidate-v1",
            "delivery-closeout-v1",
            "mutation_authority=false",
            "skill_dispatch_authority=false",
            "product_promotion_authority=false",
        ):
            self.assertIn(marker, combined)

    def test_no_same_named_skill_or_skill_file_exists(self) -> None:
        self.assertFalse(list(AGENT_ROOT.rglob("SKILL.md")))
        project = AGENT_ROOT.parents[3]
        self.assertFalse(
            (project / "portable-runtime/.codex/skills/paishu-fde-agent").exists()
        )
        self.assertFalse(
            (project / "portable-runtime/.agents/skills/paishu-fde-agent").exists()
        )


if __name__ == "__main__":
    unittest.main()
