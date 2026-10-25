from __future__ import annotations

import copy
import importlib.util
import json
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
PROJECT = Path(__file__).resolve().parents[5]
REGISTRY = AGENT_ROOT / "contracts/authority-hierarchy-registry.json"
AUTHORITY_HIERARCHY = AGENT_ROOT / "contracts/authority-hierarchy-contract.md"
SKILL_EVOLUTION = AGENT_ROOT / "contracts/skill-evolution-contract.md"
RUNTIME_ASSET_GOVERNANCE = AGENT_ROOT / "contracts/runtime-asset-governance-contract.md"
AGENT_RUNTIME = AGENT_ROOT / "AGENT_RUNTIME.md"
AGENT_SELF_EVOLUTION = AGENT_ROOT / "contracts/agent-self-evolution-contract.md"
ROLE_MESH = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md"
AUDIT_PATH = PROJECT / "scripts/audit_runtime_version_contract.py"
SPEC = importlib.util.spec_from_file_location("authority_runtime_audit", AUDIT_PATH)
assert SPEC and SPEC.loader
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class AuthorityHierarchyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        cls.authority_hierarchy = AUTHORITY_HIERARCHY.read_text(encoding="utf-8")
        cls.role_mesh = ROLE_MESH.read_text(encoding="utf-8")
        cls.skill_evolution = SKILL_EVOLUTION.read_text(encoding="utf-8")
        cls.runtime_asset_governance = RUNTIME_ASSET_GOVERNANCE.read_text(encoding="utf-8")
        cls.agent_runtime = AGENT_RUNTIME.read_text(encoding="utf-8")
        cls.agent_self_evolution = AGENT_SELF_EVOLUTION.read_text(encoding="utf-8")

    def errors(self, candidate: dict) -> list[str]:
        return AUDIT.validate_authority_hierarchy(candidate, self.role_mesh)

    def test_canonical_registry_passes(self) -> None:
        self.assertEqual(self.errors(self.registry), [])

    def test_companion_sources_share_one_invariant_authority_domain(self) -> None:
        source = self.registry["canonical_source"]
        self.assertEqual(source["authority_domain"], "canonical-portable")
        self.assertEqual(source["primary_root"], "portable-runtime")
        self.assertTrue(source["authority_identity_and_precedence_invariant"])
        self.assertTrue(source["governed_companion_sources_share_authority_domain"])
        self.assertTrue(source["migration_source_includes_governed_companions"])
        self.assertEqual(source["governed_contents_evolvable_only_via"], "A3")
        self.assertIn(
            "The authority\nidentity and precedence are invariant; governed contents are evolvable only\nthrough A3.",
            self.authority_hierarchy,
        )

    def test_ceo_cannot_become_source_or_global_router(self) -> None:
        candidate = copy.deepcopy(self.registry)
        ceo = candidate["execution_hierarchy"]["nodes"]["paishu-ceo-agent"]
        ceo["source_authority"] = True
        ceo["global_router"] = True
        self.assertIn("authority-hierarchy-ceo-boundary-invalid", self.errors(candidate))

    def test_ceo_miss_can_enter_a_registered_narrow_owner(self) -> None:
        self.assertEqual(
            self.registry["coordination_routing_edges"], [["host", "domain-owner"]]
        )
        condition = self.registry["entry_conditions"]["host-to-domain-owner"]
        self.assertEqual(condition["ceo_scope_outcome"], "NARROW_OWNER")
        self.assertEqual(condition["remaining_host_gates"], "resolved")
        self.assertTrue(condition["registered_domain_owner_required"])
        self.assertFalse(self.registry["host_boundary"]["domain_owner"])

    def test_ceo_entry_is_bounded_and_not_global(self) -> None:
        ceo = self.registry["execution_hierarchy"]["nodes"]["paishu-ceo-agent"]
        self.assertFalse(ceo["global_router"])
        condition = self.registry["entry_conditions"]["paishu-ceo-agent-to-domain-owner"]
        self.assertEqual(condition["ceo_scope_outcome"], "DELEGATE")
        self.assertTrue(condition["bounded_ceo_owned_scope_required"])
        candidate = copy.deepcopy(self.registry)
        candidate["entry_conditions"]["paishu-ceo-agent-to-domain-owner"][
            "ceo_scope_outcome"
        ] = "ANY"
        self.assertIn("authority-hierarchy-entry-conditions-invalid", self.errors(candidate))

    def test_direct_or_reverse_skill_privilege_is_rejected(self) -> None:
        direct = copy.deepcopy(self.registry)
        direct["execution_hierarchy"]["allowed_edges"].append(
            ["paishu-ceo-agent", "skill"]
        )
        self.assertIn("authority-hierarchy-allowed-edges-invalid", self.errors(direct))
        reverse = copy.deepcopy(self.registry)
        reverse["execution_hierarchy"]["forbidden_edges"].remove(
            ["skill", "domain-owner"]
        )
        self.assertIn("authority-hierarchy-forbidden-edges-invalid", self.errors(reverse))

    def test_host_cannot_bypass_owner_to_dispatch_a_skill(self) -> None:
        candidate = copy.deepcopy(self.registry)
        candidate["coordination_routing_edges"].append(["host", "skill"])
        self.assertIn("authority-hierarchy-coordination-routing-invalid", self.errors(candidate))
        boundary = copy.deepcopy(self.registry)
        boundary["host_boundary"]["direct_skill_dispatch"] = True
        self.assertIn("authority-hierarchy-host-boundary-invalid", self.errors(boundary))

    def test_cleaner_owns_cleanup_governance_without_mutation_authority(self) -> None:
        self.assertEqual(
            self.registry["cleanup_governance_owner"], "paishu-cleaner-agent"
        )
        boundary = self.registry["cleanup_governance_boundary"]
        self.assertEqual(boundary["scope"], "ordinary-cleanup-triage-and-continuation")
        self.assertFalse(boundary["mutation_authority"])
        self.assertFalse(boundary["priority_labels_grant_mutation_authority"])
        self.assertIn(
            "cleanup_governance_owner=paishu-cleaner-agent",
            self.authority_hierarchy,
        )

    def test_cleanup_owner_and_mutation_authority_fail_closed(self) -> None:
        for invalid_owner in ("paishu-ceo-agent", "skill"):
            candidate = copy.deepcopy(self.registry)
            candidate["cleanup_governance_owner"] = invalid_owner
            self.assertIn("authority-hierarchy-cleanup-owner-invalid", self.errors(candidate))
        candidate = copy.deepcopy(self.registry)
        candidate["cleanup_governance_boundary"]["mutation_authority"] = True
        self.assertIn("authority-hierarchy-cleanup-boundary-invalid", self.errors(candidate))

    def test_cross_owner_authority_is_rejected(self) -> None:
        candidate = copy.deepcopy(self.registry)
        candidate["execution_hierarchy"]["nodes"]["domain-owner"]["cross_owner_authority"] = True
        self.assertIn("authority-hierarchy-owner-boundary-invalid", self.errors(candidate))

    def test_third_route_and_live_override_are_rejected(self) -> None:
        route = copy.deepcopy(self.registry)
        route["active_routes"].append("Third Route")
        self.assertIn("authority-hierarchy-route-invalid", self.errors(route))
        live = copy.deepcopy(self.registry)
        live["derived_surfaces"]["live"]["can_override_source"] = True
        self.assertIn("authority-hierarchy-derived-surfaces-invalid", self.errors(live))

    def test_contracts_preserve_portable_only_a3_and_bounded_ceo_authority(self) -> None:
        self.assertIn("A3 Portable-only gates", self.skill_evolution)
        self.assertIn("No A3 plan can authorize\nLive or Current.", self.skill_evolution)
        self.assertIn("separate exact-target A4 approval", self.skill_evolution)
        self.assertIn("independent host/platform permission", self.skill_evolution)

        self.assertIn("governed input and operational state", self.runtime_asset_governance)
        self.assertIn("Live is only the execution baseline", self.runtime_asset_governance)
        self.assertIn("Canonical Portable\nremains the sole canonical source", self.runtime_asset_governance)

        self.assertIn("final bounded\nexecution-integration decision", self.agent_runtime)
        self.assertIn(
            "This is not source\nauthority, approval authority, or platform authority",
            self.agent_runtime,
        )

        self.assertIn("Apply and verify canonical Portable under the exact A3", self.agent_self_evolution)
        self.assertIn("later, separate foreground transaction with exact-target A4", self.agent_self_evolution)
        self.assertIn("independent host/platform permission", self.agent_self_evolution)

    def test_full_contract_text_rejects_superseded_authority_semantics(self) -> None:
        full_text = "\n".join(
            (
                self.authority_hierarchy,
                self.skill_evolution,
                self.runtime_asset_governance,
                self.agent_runtime,
                self.agent_self_evolution,
            )
        )
        normalized = " ".join(full_text.split())
        forbidden = (
            "Live mirror target, pre-hashes",
            "The same run may then promote Portable first, mirror the exact reviewed bytes to Live",
            "Current project and Live remain authoritative",
            "retains the final authority decision",
            "Apply canonical Portable first, mirror exact bytes to Live",
            "The execution direction is exactly",
            "Only `paishu-ceo-agent -> Domain Owner` and `Domain Owner -> Skill` are legal execution delegation edges",
        )
        for phrase in forbidden:
            self.assertNotIn(phrase, normalized)


if __name__ == "__main__":
    unittest.main()
