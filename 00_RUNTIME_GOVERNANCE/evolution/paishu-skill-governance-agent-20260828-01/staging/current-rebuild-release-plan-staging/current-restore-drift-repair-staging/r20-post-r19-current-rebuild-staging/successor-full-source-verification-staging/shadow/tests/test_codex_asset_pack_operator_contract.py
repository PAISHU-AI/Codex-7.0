#!/usr/bin/env python3
"""Regression contract for CEO-owned runtime-asset governance."""

from __future__ import annotations

import json
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
AGENT = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent"
REGISTRY = AGENT / "contracts/internal-capability-registry.json"
RUNTIME_ASSET_CONTRACT = AGENT / "contracts/runtime-asset-governance-contract.md"
SINGLE_ENTRY_CONTRACT = AGENT / "contracts/single-entry-contract.md"


class CeoRuntimeAssetGovernanceContractTests(unittest.TestCase):
    def test_ceo_contract_declares_all_delivery_profiles_and_release_mechanisms(self) -> None:
        content = RUNTIME_ASSET_CONTRACT.read_text(encoding="utf-8")

        for required in (
            "`personal`",
            "`colleague`",
            "`daily`",
            "staging copy",
            "content-hash delta",
            "DELETE-MANIFEST",
            "proposal",
            "restore_on_new_mac.sh --dry-run",
            "audit_asset_pack_freshness.py",
            "final_release_check.sh --package PAISHU-Codex-Current",
            "matching SHA-256",
            "beside, not inside, the ZIP",
        ):
            self.assertIn(required, content)

    def test_ceo_contract_preserves_fusion_and_repair_classes(self) -> None:
        content = RUNTIME_ASSET_CONTRACT.read_text(encoding="utf-8")

        for required in (
            "`identical`",
            "`rename-or-alias-duplicate`",
            "`compatible-unique`",
            "`conflicting`",
            "`credential-dependent`",
            "`destructive-or-broad-trigger`",
            "`stale-evidence`",
            "checksum proves archive integrity only",
            "Repair the narrow owning layer",
        ):
            self.assertIn(required, content)

    def test_registry_binds_runtime_assets_to_ceo_internal_capability(self) -> None:
        registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        capability = next(
            item for item in registry["capabilities"]
            if item["id"] == "ceo-runtime-asset-governance"
        )

        self.assertEqual(registry["entry_policy"]["same_class_entrypoints"], ["paishu-ceo-agent"])
        self.assertEqual(registry["entry_policy"]["external_skill_dispatch"], "forbidden")
        self.assertIn("contracts/runtime-asset-governance-contract.md", capability["internal_contracts"])
        self.assertGreaterEqual(len(capability["task_ids"]), 10)
        self.assertEqual(capability["source_skills"][0]["disposition"], "retired-after-absorption")
        self.assertFalse(capability["source_skills"][0]["runtime_dependency"])

    def test_competing_asset_pack_skills_are_retired(self) -> None:
        single_entry = SINGLE_ENTRY_CONTRACT.read_text(encoding="utf-8")
        for name in ("codex-asset-pack-operator", "codex-asset-pack-manager"):
            self.assertFalse((PROJECT / "portable-runtime/.codex/skills" / name).exists(), name)
            self.assertIn(name, single_entry)


if __name__ == "__main__":
    unittest.main()
