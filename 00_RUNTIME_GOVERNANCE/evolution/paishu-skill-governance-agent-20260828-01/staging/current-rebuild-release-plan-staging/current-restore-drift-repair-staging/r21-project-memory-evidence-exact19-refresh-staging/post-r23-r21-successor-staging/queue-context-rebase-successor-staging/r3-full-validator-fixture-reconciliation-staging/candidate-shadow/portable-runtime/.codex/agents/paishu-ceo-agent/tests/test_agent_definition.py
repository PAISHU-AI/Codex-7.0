from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
AGENTS_ROOT = AGENT_ROOT.parent
TOML_PATH = AGENTS_ROOT / "paishu-ceo-agent.toml"
CATALOG_PATH = AGENT_ROOT / "contracts/executable-task-catalog.json"
QUEUE_SCRIPT = AGENT_ROOT / "scripts/task_queue.py"
SOURCE_ATTRIBUTION = AGENT_ROOT / "contracts/source-attribution.md"
CAPABILITY_REGISTRY = AGENT_ROOT / "contracts/internal-capability-registry.json"


class AgentDefinitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = tomllib.loads(TOML_PATH.read_text(encoding="utf-8"))
        cls.catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        cls.tasks = {task["id"]: task for task in cls.catalog["tasks"]}

    def test_is_standalone_custom_agent_toml(self) -> None:
        self.assertTrue(TOML_PATH.is_file())
        self.assertEqual(self.config["name"], "paishu-ceo-agent")

    def test_has_all_required_custom_agent_fields(self) -> None:
        self.assertTrue(self.config["name"])
        self.assertTrue(self.config["description"])
        self.assertTrue(self.config["developer_instructions"])

    def test_description_identifies_agent(self) -> None:
        self.assertIn("Agent", self.config["description"])

    def test_description_enables_intent_routed_auto_spawn(self) -> None:
        description = self.config["description"]
        self.assertIn("Intent-routed", description)
        self.assertIn("automatically spawns", description)
        self.assertIn("CEO_SCOPE_V1", description)
        self.assertNotIn("Spawn only when the user explicitly", description)

    def test_developer_instructions_reject_skill_identity(self) -> None:
        self.assertIn("an Agent, not a\nSkill", self.config["developer_instructions"])

    def test_runtime_contract_is_required(self) -> None:
        self.assertIn("AGENT_RUNTIME.md", self.config["developer_instructions"])

    def test_sandbox_defaults_read_only(self) -> None:
        self.assertEqual(self.config["sandbox_mode"], "read-only")

    def test_approval_policy_is_on_request(self) -> None:
        self.assertEqual(self.config["approval_policy"], "on-request")

    def test_approval_reviewer_is_user(self) -> None:
        self.assertEqual(self.config["approvals_reviewer"], "user")

    def test_delegation_depth_is_bounded(self) -> None:
        self.assertEqual(self.config["agents"]["max_depth"], 2)
        self.assertLessEqual(self.config["agents"]["max_threads"], 4)

    def test_model_inherits_from_parent(self) -> None:
        self.assertNotIn("model", self.config)
        self.assertNotIn("model_reasoning_effort", self.config)

    def test_no_forced_mcp_or_skill_config(self) -> None:
        self.assertNotIn("mcp_servers", self.config)
        self.assertNotIn("skills", self.config)

    def test_resource_directory_is_not_a_skill(self) -> None:
        self.assertFalse((AGENT_ROOT / "SKILL.md").exists())
        self.assertEqual(list(AGENT_ROOT.rglob("SKILL.md")), [])

    def test_required_runtime_resources_exist(self) -> None:
        required = {
            "AGENT_RUNTIME.md",
            "contracts/control-plane-contract.md",
            "contracts/authority-hierarchy-contract.md",
            "contracts/authority-hierarchy-registry.json",
            "contracts/owner-environment-capsule.md",
            "contracts/g01-g15-audit.md",
            "contracts/skill-evolution-contract.md",
            "contracts/agent-self-evolution-contract.md",
            "contracts/governance-master-contract.md",
            "contracts/status-audit-remediate-queue.md",
            "contracts/executable-task-catalog.json",
            "scripts/validate_ceo_run.py",
            "scripts/task_queue.py",
            "scripts/export_visible_threads.py",
            "scripts/repetition_store.py",
            "scripts/routing_policy.py",
            "scripts/governance_master_policy.py",
            "scripts/evolution_engine.py",
            "scripts/build_owner_capsule.py",
            "scripts/validate_capability_matrix.py",
            "scripts/validate_audit_artifacts.py",
            "tests/test_task_queue.py",
            "tests/test_queue_e2e.py",
            "tests/test_governance_master_policy.py",
            "tests/test_authority_hierarchy.py",
            "evals/cases.json",
            "evals/governance-master-cases.json",
        }
        present = {str(path.relative_to(AGENT_ROOT)) for path in AGENT_ROOT.rglob("*") if path.is_file()}
        self.assertTrue(required.issubset(present))

    def test_no_background_daemon_configuration(self) -> None:
        serialized = TOML_PATH.read_text(encoding="utf-8").lower()
        self.assertNotIn("scheduler", self.config)
        self.assertIn("do not run indefinitely", serialized)

    def test_runtime_accepts_host_semantic_handoff(self) -> None:
        runtime = (AGENT_ROOT / "AGENT_RUNTIME.md").read_text(encoding="utf-8")
        self.assertIn("CEO_SCOPE_V1", runtime)
        self.assertIn("automatically", runtime)
        self.assertNotIn("only when the user explicitly asks", runtime.lower())

    def test_runtime_binds_one_way_authority_hierarchy(self) -> None:
        runtime = (AGENT_ROOT / "AGENT_RUNTIME.md").read_text(encoding="utf-8")
        registry = json.loads(
            (AGENT_ROOT / "contracts/authority-hierarchy-registry.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertIn("authority-hierarchy-contract.md", runtime)
        self.assertIn("CEO -> Owner -> Skill", runtime)
        self.assertEqual(registry["active_routes"], ["PAISHU Source Route"])
        self.assertEqual(
            registry["execution_hierarchy"]["direction"],
            ["paishu-ceo-agent", "domain-owner", "skill"],
        )

    def test_evolve_agent_is_a_primary_mode(self) -> None:
        instructions = self.config["developer_instructions"]
        self.assertIn("EVOLVE_AGENT", instructions)
        self.assertIn("must never approve, promote, or", instructions)

    def test_governance_master_is_a_post_gate_primary_mode(self) -> None:
        instructions = self.config["developer_instructions"]
        runtime = (AGENT_ROOT / "AGENT_RUNTIME.md").read_text(encoding="utf-8")
        for text in (instructions, runtime):
            self.assertIn("GOVERNANCE_MASTER", text)
            self.assertIn("GOVERNANCE_MASTER_SCOPE_V1", text)
        self.assertIn("mutation_authority=false", runtime)
        self.assertIn("direct_dispatch=false", runtime)

    def test_control_modes_are_one_ordered_queue(self) -> None:
        instructions = self.config["developer_instructions"]
        runtime = (AGENT_ROOT / "AGENT_RUNTIME.md").read_text(encoding="utf-8")
        for text in (instructions, runtime):
            normalized = " ".join(text.split())
            self.assertIn("STATUS -> AUDIT -> REMEDIATE -> VERIFY -> CLOSEOUT", normalized)
            self.assertIn("status-audit-remediate-queue.md", text)
            self.assertIn("executable-task-catalog.json", text)

    def test_target_mode_controls_queue_depth(self) -> None:
        runtime = (AGENT_ROOT / "AGENT_RUNTIME.md").read_text(encoding="utf-8")
        self.assertIn("maximum queue depth", runtime)
        self.assertIn("STATUS target:", runtime)
        self.assertIn("AUDIT target:", runtime)
        self.assertIn("REMEDIATE target:", runtime)

    def test_catalog_passes_canonical_queue_validator(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                str(QUEUE_SCRIPT),
                "validate-catalog",
                "--catalog",
                str(CATALOG_PATH.resolve()),
            ],
            cwd=AGENT_ROOT,
            text=True,
            capture_output=True,
            check=False,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertIs(payload["ok"], True)
        self.assertEqual(payload["task_count"], len(self.catalog["tasks"]))
        self.assertEqual(payload["domain_owner_count"], 15)
        self.assertRegex(payload["catalog_sha256"], re.compile(r"^[0-9a-f]{64}$"))

    def test_agent_metadata_tracks_the_current_catalog_and_capability_count(self) -> None:
        instructions = self.config["developer_instructions"]
        registry = json.loads(CAPABILITY_REGISTRY.read_text(encoding="utf-8"))
        attribution = SOURCE_ATTRIBUTION.read_text(encoding="utf-8")

        self.assertEqual(len(self.catalog["tasks"]), 104)
        self.assertIn("canonical 104-task catalog", instructions)
        self.assertNotIn("canonical 103-task catalog", instructions)
        self.assertEqual(len(registry["capabilities"]), 5)
        self.assertIn("Canonical Portable is the sole runtime source authority", attribution)
        self.assertIn("its five internal capability\nIDs", attribution)
        self.assertNotIn("its four internal", attribution)
        self.assertNotIn("runtime authority owners", attribution)

    def test_delegation_language_names_real_decision_gates(self) -> None:
        instructions = self.config["developer_instructions"]
        self.assertNotIn("do not delegate final authority", instructions)
        self.assertIn("platform-permission", instructions)
        self.assertIn("independent-validation gates retain", instructions)

    def test_catalog_has_complete_control_plane_capabilities(self) -> None:
        status_capabilities = {
            "STATUS-USER-PREFERENCES": ("audit-memory-system", "G07"),
            "STATUS-RESTORE-READINESS": ("restore-dry-run", "G14"),
            "STATUS-PACKAGE-FRESHNESS": ("audit-current-package-freshness", "G15"),
        }
        aggregate_dependencies = self.tasks[
            "STATUS-AUTHORITY-DRIFT-FRESHNESS"
        ]["depends_on"]
        for task_id, (handler, domain) in status_capabilities.items():
            task = self.tasks[task_id]
            self.assertEqual(task["stage"], "STATUS")
            self.assertEqual(task["kind"], "command")
            self.assertEqual(task["handler"], handler)
            self.assertIn(domain, task["domains"])
            self.assertIn(task_id, aggregate_dependencies)

        bindings = self.tasks["REMEDIATE-TARGET-BINDINGS"]
        self.assertIn("REMEDIATE-PLAN", bindings["depends_on"])

        post_audit = self.tasks["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
        self.assertEqual(post_audit["handler"], "validate-post-audit-artifacts")
        self.assertEqual(post_audit["kind"], "command")

        current_build = self.tasks["VERIFY-BUILD-CURRENT-PACKAGE"]
        self.assertEqual(current_build["action_class"], "A4")
        self.assertNotEqual(current_build["kind"], "command")
        self.assertEqual(
            current_build["depends_on"],
            ["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"],
        )
        self.assertEqual(
            self.tasks["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["depends_on"],
            ["VERIFY-REGISTRY-DISCOVERY"],
        )
        self.assertEqual(
            self.tasks["VERIFY-RUNTIME-PARITY"]["depends_on"],
            ["VERIFY-BUILD-CURRENT-PACKAGE"],
        )
        self.assertEqual(
            self.tasks["VERIFY-RESTORE"]["depends_on"],
            ["VERIFY-BUILD-CURRENT-PACKAGE"],
        )

        pending = list(current_build["depends_on"])
        visited = set()
        while pending:
            dependency = pending.pop()
            if dependency in visited:
                continue
            visited.add(dependency)
            pending.extend(self.tasks[dependency]["depends_on"])
        self.assertIn("VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS", visited)

        privacy = self.tasks["AUDIT-PRIVACY"]
        self.assertIn("G13", privacy["domains"])
        self.assertNotEqual(privacy.get("handler"), "audit-commercial-content")
        for task in self.tasks.values():
            if "G13" in task.get("domains", []):
                self.assertNotEqual(task.get("handler"), "audit-commercial-content")

    def test_each_target_has_iteration_closeout_chain(self) -> None:
        suffixes = (
            "FINGERPRINT",
            "REPETITION-RECORD",
            "REPETITION-QUERY",
            "ITERATION-ROUTE",
            "CANDIDATE-HANDOFF",
        )
        for target in ("STATUS", "AUDIT", "REMEDIATE"):
            previous = None
            for suffix in suffixes:
                task_id = f"{target}-CLOSEOUT-{suffix}"
                task = self.tasks[task_id]
                self.assertEqual(task["stage"], "CLOSEOUT")
                self.assertIn(target, task["applies_to"])
                if previous is not None:
                    self.assertIn(previous, task["depends_on"])
                if suffix == "CANDIDATE-HANDOFF":
                    self.assertIs(task["required"], False)
                previous = task_id
            self.assertIn(
                previous,
                self.tasks[f"{target}-CLOSEOUT"]["depends_on"],
            )


if __name__ == "__main__":
    unittest.main()
