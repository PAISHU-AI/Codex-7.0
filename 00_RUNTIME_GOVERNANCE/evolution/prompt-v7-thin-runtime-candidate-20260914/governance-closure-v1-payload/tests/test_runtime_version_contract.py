from __future__ import annotations

import copy
import importlib.util
import json
import os
import subprocess
import unittest
from pathlib import Path


PROJECT = Path(os.environ.get("PAISHU_PROJECT_ROOT", Path(__file__).resolve().parents[1])).resolve()
AUDIT_PATH = PROJECT / "scripts/audit_runtime_version_contract.py"
SPEC = importlib.util.spec_from_file_location("audit_runtime_version_contract", AUDIT_PATH)
assert SPEC and SPEC.loader
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)
AUTHORITY_PATH = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/authority-hierarchy-registry.json"
ROLE_MESH_PATH = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md"


class RuntimeVersionContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.authority = json.loads(AUTHORITY_PATH.read_text(encoding="utf-8"))
        cls.role_mesh = ROLE_MESH_PATH.read_text(encoding="utf-8")

    def assert_authority_error(self, payload: dict, error: str) -> None:
        errors = AUDIT.validate_authority_hierarchy(payload, self.role_mesh)
        self.assertIn(error, errors)

    def test_current_contract_audit_passes(self) -> None:
        result = subprocess.run(
            ["python3", "scripts/audit_runtime_version_contract.py"],
            cwd=PROJECT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertTrue(json.loads(result.stdout)["ok"])

    def test_only_contract_prompt_pair_is_active(self) -> None:
        contract = json.loads((PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text(encoding="utf-8"))
        names = {path.name for path in (PROJECT / "skill_system/codex-v5").glob("*.md")}
        self.assertEqual(names, set(contract["active_prompt_files"].values()))

    def test_v7_identity_preserves_v6_filename_compatibility_surface(self) -> None:
        contract = json.loads((PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text(encoding="utf-8"))
        self.assertEqual(contract["runtime_version"], "7.0.0")
        self.assertEqual(contract["compatibility_version"], "6.0")
        self.assertEqual(contract["display_version"], "7.0")
        self.assertEqual(
            contract["active_prompt_files"],
            {
                "runtime": "codex-prompt-v6.0-runtime.md",
                "full": "codex-prompt-v6.0-full.md",
            },
        )

    def test_portable_manifest_current_claim_matches_machine_contract(self) -> None:
        contract = json.loads((PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text(encoding="utf-8"))
        manifest = (PROJECT / "portable-runtime/MANIFEST.md").read_text(encoding="utf-8")
        self.assertIn(
            f"schema `3` currently declares Runtime `{contract['runtime_version']}` with compatibility surface `{contract['compatibility_version']}`",
            manifest,
        )

    def test_application_delivery_contract_is_version_bound(self) -> None:
        contract = json.loads((PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text(encoding="utf-8"))
        dependency = contract["runtime_dependency_versions"]["application_delivery"]
        self.assertEqual(dependency["path"], "docs/governance/app-delivery-runtime-contract.md")
        self.assertIn("project-execution-profile-v1", dependency["required_markers"])
        self.assertIn("no-literal-values", dependency["required_markers"])
        self.assertIn("actual profile bytes", dependency["required_markers"])
        self.assertIn("--current-source-sha256", dependency["required_markers"])
        self.assertIn("app-delivery-evidence-v1", contract["release_contracts"])
        self.assertIn("protected-assets-manifest-v1", contract["release_contracts"])

    def test_user_facing_action_model_has_one_legacy_mapping(self) -> None:
        contract = json.loads((PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text(encoding="utf-8"))
        self.assertEqual(
            contract["user_facing_action_model"],
            {
                "labels": ["A1", "A2"],
                "legacy_internal_phase_map": {"A1": "A3", "A2": "A4"},
                "explicit_user_authorization_required_for": ["A2"],
                "host_platform_permission_is_independent": True,
            },
        )

    def test_authority_hierarchy_registry_passes(self) -> None:
        self.assertEqual(
            AUDIT.validate_authority_hierarchy(self.authority, self.role_mesh),
            [],
        )

    def test_rejects_third_active_route(self) -> None:
        candidate = copy.deepcopy(self.authority)
        candidate["active_routes"].append("Third Route")
        self.assert_authority_error(candidate, "authority-hierarchy-route-invalid")

    def test_rejects_ceo_source_or_platform_authority(self) -> None:
        candidate = copy.deepcopy(self.authority)
        candidate["execution_hierarchy"]["nodes"]["paishu-ceo-agent"]["source_authority"] = True
        self.assert_authority_error(candidate, "authority-hierarchy-ceo-boundary-invalid")

    def test_rejects_direct_ceo_to_skill_bypass(self) -> None:
        candidate = copy.deepcopy(self.authority)
        candidate["execution_hierarchy"]["allowed_edges"].append(
            ["paishu-ceo-agent", "skill"]
        )
        self.assert_authority_error(candidate, "authority-hierarchy-allowed-edges-invalid")

    def test_rejects_reverse_privilege(self) -> None:
        candidate = copy.deepcopy(self.authority)
        candidate["execution_hierarchy"]["forbidden_edges"].remove(
            ["skill", "domain-owner"]
        )
        self.assert_authority_error(candidate, "authority-hierarchy-forbidden-edges-invalid")

    def test_rejects_cross_owner_interference(self) -> None:
        candidate = copy.deepcopy(self.authority)
        candidate["execution_hierarchy"]["nodes"]["domain-owner"]["cross_owner_authority"] = True
        self.assert_authority_error(candidate, "authority-hierarchy-owner-boundary-invalid")

    def test_rejects_live_override_or_a3_derivation(self) -> None:
        candidate = copy.deepcopy(self.authority)
        candidate["derived_surfaces"]["live"]["can_override_source"] = True
        candidate["derived_surfaces"]["live"]["action_class"] = "A3"
        self.assert_authority_error(candidate, "authority-hierarchy-derived-surfaces-invalid")

    def test_rejects_skill_self_escalation(self) -> None:
        candidate = copy.deepcopy(self.authority)
        candidate["execution_hierarchy"]["nodes"]["skill"]["may_escalate_privilege"] = True
        self.assert_authority_error(candidate, "authority-hierarchy-skill-boundary-invalid")

    def test_rejects_global_router_expansion(self) -> None:
        candidate = copy.deepcopy(self.authority)
        candidate["enforcement"]["global_router_expansion"] = "allow"
        self.assert_authority_error(candidate, "authority-hierarchy-enforcement-invalid")
