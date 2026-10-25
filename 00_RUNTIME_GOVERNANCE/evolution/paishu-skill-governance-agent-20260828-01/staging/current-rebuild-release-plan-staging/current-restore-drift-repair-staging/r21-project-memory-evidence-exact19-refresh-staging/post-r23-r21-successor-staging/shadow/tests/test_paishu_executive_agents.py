from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
VALIDATOR = PROJECT / "scripts/validate_paishu_executive_agents.py"
AUTHORITY_PATH = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/authority-hierarchy-registry.json"
CAPABILITY_MAP_PATH = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-skill-capability-map.json"
COLLABORATION_RULES_PATH = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-owner-collaboration-rules.json"
HANDOFF_SCHEMA_PATH = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/schemas/executive-owner-handoff-v1.schema.json"
AUDIT_PATH = PROJECT / "scripts/audit_runtime_version_contract.py"
SPEC = importlib.util.spec_from_file_location("audit_runtime_version_contract", AUDIT_PATH)
assert SPEC and SPEC.loader
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)
ROLE_MESH = (PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md").read_text(encoding="utf-8")


EXECUTIVE_AGENTS = (
    "paishu-cto-agent",
    "paishu-cfo-agent",
    "paishu-cio-agent",
    "paishu-coo-agent",
    "paishu-cro-agent",
    "paishu-cmo-agent",
    "paishu-cdo-agent",
    "paishu-cco-agent",
    "paishu-cbo-agent",
    "paishu-cno-agent",
    "paishu-cqo-agent",
    "paishu-cgo-agent",
)


def contains_marker(text: str, marker: str) -> bool:
    return " ".join(marker.split()) in " ".join(text.split())


class PaishuExecutiveAgentTests(unittest.TestCase):
    def test_portable_validator_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", str(VALIDATOR), "--portable-only"],
            cwd=PROJECT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])

    def test_each_executive_agent_is_custom_agent_not_skill(self) -> None:
        for name in EXECUTIVE_AGENTS:
            toml_path = PROJECT / f"portable-runtime/.codex/agents/{name}.toml"
            root = PROJECT / f"portable-runtime/.codex/agents/{name}"
            data = tomllib.loads(toml_path.read_text(encoding="utf-8"))
            self.assertEqual(data["name"], name)
            self.assertIn("not a Skill", data["description"])
            self.assertIn("CEO -> Owner -> Skill", data["developer_instructions"])
            self.assertTrue(
                contains_marker(data["developer_instructions"], "select, read, and invoke")
            )
            self.assertEqual(data["sandbox_mode"], "read-only")
            self.assertEqual(data["approval_policy"], "on-request")
            self.assertEqual(data["approvals_reviewer"], "user")
            self.assertNotIn("skills", data)
            self.assertNotIn("mcp_servers", data)
            self.assertFalse(list(root.rglob("SKILL.md")))
            self.assertFalse((PROJECT / f"portable-runtime/.codex/skills/{name}").exists())
            self.assertFalse((PROJECT / f"portable-runtime/.agents/skills/{name}").exists())

    def test_authority_registry_declares_executive_agent_boundaries(self) -> None:
        registry = json.loads(AUTHORITY_PATH.read_text(encoding="utf-8"))
        self.assertEqual(registry["registry_version"], "1.4.0")
        rows = {row["agent_name"]: row for row in registry["executive_domain_agents"]}
        self.assertEqual(set(rows), set(EXECUTIVE_AGENTS))
        for name, row in rows.items():
            self.assertTrue(row["domain_owner"])
            self.assertEqual(row["reports_to"], "paishu-ceo-agent")
            self.assertEqual(row["dispatch_path"], ["paishu-ceo-agent", name, "skill"])
            self.assertTrue(row["can_dispatch_skills"])
            for flag in (
                "source_authority",
                "approval_authority",
                "platform_authority",
                "global_router",
                "live_sync_authority",
                "current_rebuild_authority",
                "same_named_skill_allowed",
            ):
                self.assertFalse(row[flag], f"{name}:{flag}")

    def test_executive_skill_capability_map_is_advisory_only(self) -> None:
        capability_map = json.loads(CAPABILITY_MAP_PATH.read_text(encoding="utf-8"))
        self.assertEqual(
            capability_map["schema_version"],
            "paishu-executive-skill-capability-map/v1",
        )
        authority_model = capability_map["authority_model"]
        for field in (
            "advisory_only",
            "does_not_modify_skill_files",
            "does_not_modify_skill_frontmatter",
            "does_not_modify_skill_triggers",
            "does_not_modify_skill_runtime_logic",
            "does_not_create_toml_skill_grants",
            "does_not_change_active_route",
        ):
            self.assertTrue(authority_model[field], field)
        self.assertEqual(authority_model["active_route"], "PAISHU Source Route")
        self.assertIn("shared_core_resolution_rules", capability_map)
        shared_resolution = capability_map["shared_core_resolution_rules"]
        self.assertIn("final artifact", shared_resolution["owner_selection_rule"])
        self.assertIn("bounded support handoff", shared_resolution["shared_core_dispatch_rule"])
        self.assertIn("mutation_authority=false", shared_resolution["handoff_rule"])
        self.assertEqual(set(capability_map["owners"]), set(EXECUTIVE_AGENTS))
        for name in EXECUTIVE_AGENTS:
            owner = capability_map["owners"][name]
            self.assertTrue(owner["core_skills"])
            self.assertTrue(owner["support_skills"])
            self.assertTrue(owner["forbidden_capabilities"])
            self.assertTrue(owner["handoff_owners"])
            self.assertNotIn("skills", owner)
            self.assertNotIn("mcp_servers", owner)

    def test_shared_core_skill_overlap_is_declared_and_bounded(self) -> None:
        capability_map = json.loads(CAPABILITY_MAP_PATH.read_text(encoding="utf-8"))
        observed: dict[str, list[str]] = {}
        for owner, payload in capability_map["owners"].items():
            for skill in payload["core_skills"]:
                observed.setdefault(skill, []).append(owner)
        observed = {
            skill: sorted(owners)
            for skill, owners in observed.items()
            if len(owners) > 1
        }
        declared = capability_map["intentional_shared_core_skills"]
        self.assertEqual(set(observed), set(declared))
        for skill, owners in observed.items():
            row = declared[skill]
            self.assertEqual(row["owners"], owners)
            self.assertIn("final artifact domain", row["primary_owner_rule"])
            self.assertIn("grants no direct Skill dispatch", row["support_rule"])
            self.assertIn("A2 approval", row["support_rule"])

    def test_collaboration_rules_link_current_hashes_and_handoff_schema(self) -> None:
        import hashlib

        rules = json.loads(COLLABORATION_RULES_PATH.read_text(encoding="utf-8"))
        schema = json.loads(HANDOFF_SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertEqual(
            rules["linked_capability_map"]["sha256"],
            hashlib.sha256(CAPABILITY_MAP_PATH.read_bytes()).hexdigest(),
        )
        self.assertEqual(
            rules["linked_handoff_schema"]["sha256"],
            hashlib.sha256(HANDOFF_SCHEMA_PATH.read_bytes()).hexdigest(),
        )
        inline = rules["support_owner_handoff_packet_schema"]
        self.assertEqual(inline["required_fields"], schema["required"])
        self.assertEqual(
            set(inline["return_contract"]),
            set(schema["properties"]["return_contract"]["required"]),
        )
        for field in (
            "handoff_id",
            "primary_owner_decision_basis",
            "support_scope",
            "authority_boundary",
            "action_class",
            "data_boundary",
            "mutation_authority",
            "direct_dispatch",
            "expires_on_scope_or_evidence_drift",
        ):
            self.assertIn(field, schema["required"])

    def test_executive_agent_authority_flags_fail_closed(self) -> None:
        registry = json.loads(AUTHORITY_PATH.read_text(encoding="utf-8"))
        candidate = copy.deepcopy(registry)
        candidate["executive_domain_agents"][0]["source_authority"] = True
        self.assertIn(
            "authority-hierarchy-executive-agent-boundary-invalid",
            AUDIT.validate_authority_hierarchy(candidate, ROLE_MESH),
        )
        candidate = copy.deepcopy(registry)
        candidate["executive_domain_agents"][0]["dispatch_path"] = [
            "paishu-ceo-agent",
            "skill",
        ]
        self.assertIn(
            "authority-hierarchy-executive-agents-invalid",
            AUDIT.validate_authority_hierarchy(candidate, ROLE_MESH),
        )


if __name__ == "__main__":
    unittest.main()
