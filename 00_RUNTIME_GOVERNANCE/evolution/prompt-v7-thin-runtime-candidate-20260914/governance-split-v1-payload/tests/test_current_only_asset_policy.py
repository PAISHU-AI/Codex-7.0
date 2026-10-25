#!/usr/bin/env python3
"""Regression checks for the no-rollback asset lifecycle policy."""

from __future__ import annotations

import json
import hashlib
import os
import runpy
import subprocess
import sys
import unittest
from pathlib import Path


PAYLOAD_ROOT = Path(__file__).resolve().parents[1]
PROJECT = Path(os.environ.get("PAISHU_PROJECT_ROOT", PAYLOAD_ROOT)).resolve()
RUNTIME_CONTRACT = json.loads(
    (PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text(
        encoding="utf-8"
    )
)
RUNTIME_VERSION = RUNTIME_CONTRACT["runtime_version"]
COMPATIBILITY_VERSION = RUNTIME_CONTRACT["compatibility_version"]
COLLEAGUE_BUILD_SCRIPT = PROJECT / "scripts/build_colleague_pack.sh"
PERSONAL_BUILD_SCRIPT = PROJECT / "scripts/build_personal_asset_pack.sh"
RESTORE_SCRIPT = PROJECT / "scripts/restore_on_new_mac.sh"
CURRENT_PACKAGE = PROJECT / "PAISHU-Codex-Current"
ASSET_PACKAGE_ZIP = PROJECT / "输出/资产包工作区"
PORTABLE_AUDIT_SCRIPT = PAYLOAD_ROOT / "scripts/audit_portable_runtime.py"
RUNTIME_MANIFEST = PAYLOAD_ROOT / "portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json"
PORTABLE_ROUTING_CORE = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md"
PROMPT_ROOT = PROJECT / "skill_system/codex-v5"
CEO_AGENT_ROOT = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent"
CEO_ROUTING_POLICY = CEO_AGENT_ROOT / "scripts/routing_policy.py"
CEO_AGENT_RUNTIME = CEO_AGENT_ROOT / "AGENT_RUNTIME.md"
CEO_CONTROL_PLANE_CONTRACT = CEO_AGENT_ROOT / "contracts/control-plane-contract.md"
RUNTIME_PROMPT = PROMPT_ROOT / RUNTIME_CONTRACT["active_prompt_files"]["runtime"]
FULL_PROMPT = PROMPT_ROOT / RUNTIME_CONTRACT["active_prompt_files"]["full"]
PROJECT_RULES = PROJECT / "AGENTS.md"
RETIRED_PATHS = (
    PROJECT / "archive",
    PROJECT / "skill_system/backups",
    PROJECT / "portable-runtime/.codex/skill-archives",
    PROJECT / "skill_staging",
    PROJECT / "00_RUNTIME_GOVERNANCE/backups",
)


class CurrentOnlyAssetPolicyTests(unittest.TestCase):
    def test_profile_builders_are_explicit(self) -> None:
        self.assertIn("--profile colleague", COLLEAGUE_BUILD_SCRIPT.read_text(encoding="utf-8"))
        self.assertIn("--profile personal", PERSONAL_BUILD_SCRIPT.read_text(encoding="utf-8"))

    def test_retired_asset_roots_and_old_package_are_absent(self) -> None:
        self.assertEqual([str(path.relative_to(PROJECT)) for path in RETIRED_PATHS if path.exists()], [])
        package_artifacts = sorted(path.name for path in PROJECT.glob("PAISHU-Codex-*"))
        if CURRENT_PACKAGE.is_dir():
            self.assertEqual(
                package_artifacts,
                [
                    "PAISHU-Codex-Current",
                    "PAISHU-Codex-Current.SHA256.txt",
                    "PAISHU-Codex-Current.install.sh",
                    "PAISHU-Codex-Current.install.sh.SHA256.txt",
                    "PAISHU-Codex-Current.system-prompt-runtime.txt",
                    "PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt",
                    "PAISHU-Codex-Current.zip",
                ],
            )
        else:
            self.assertEqual(package_artifacts, [])

    def test_deliverable_packages_are_under_three_permanent_workspace_surfaces(self) -> None:
        permanent_surfaces = {"Current", "Mac", "Win"}
        actual = {path.name for path in ASSET_PACKAGE_ZIP.iterdir() if path.is_dir()}
        self.assertTrue(permanent_surfaces <= actual)
        self.assertFalse((ASSET_PACKAGE_ZIP / "colleague").exists())
        self.assertFalse((ASSET_PACKAGE_ZIP / "colleague-whitelabel").exists())

    def test_each_asset_package_zip_surface_keeps_one_latest_package(self) -> None:
        expected = {
            "Current": [
                "PAISHU-Codex-Current.SHA256.txt",
                "PAISHU-Codex-Current.install.sh",
                "PAISHU-Codex-Current.install.sh.SHA256.txt",
                "PAISHU-Codex-Current.system-prompt-runtime.txt",
                "PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt",
                "PAISHU-Codex-Current.zip",
            ],
            "Mac": [
                "Codex-HONE-Colleague-Mac.install.sh",
                "Codex-HONE-Colleague-Mac.install.sh.SHA256.txt",
                "Codex-HONE-Colleague-Mac.system-prompt-runtime.txt",
                "Codex-HONE-Colleague-Mac.system-prompt-runtime.txt.SHA256.txt",
                "Codex-HONE-Colleague-Mac.zip",
                "Codex-HONE-Colleague-Mac.zip.SHA256.txt",
            ],
            "Win": [
                "Codex-HONE-Colleague-Windows.install.ps1",
                "Codex-HONE-Colleague-Windows.install.ps1.SHA256.txt",
                "Codex-HONE-Colleague-Windows.system-prompt-runtime.txt",
                "Codex-HONE-Colleague-Windows.system-prompt-runtime.txt.SHA256.txt",
                "Codex-HONE-Colleague-Windows.zip",
                "Codex-HONE-Colleague-Windows.zip.SHA256.txt",
            ],
        }
        for surface, files in expected.items():
            actual = sorted(
                path.name
                for path in (ASSET_PACKAGE_ZIP / surface).iterdir()
                if path.name != ".DS_Store"
            )
            self.assertEqual(actual, files)
            self.assertEqual(sum(name.endswith(".zip") for name in actual), 1)

    def test_only_the_maintained_markdown_manual_is_retained(self) -> None:
        docs = PROJECT / "docs"
        maintained = f"V{COMPATIBILITY_VERSION}_BILINGUAL_USER_MANUAL.md"
        self.assertEqual(
            sorted(path.name for path in docs.glob("V*_BILINGUAL_USER_MANUAL.md")),
            [maintained],
        )
        self.assertTrue((docs / maintained).is_file())
        self.assertFalse(
            (docs / f"V{COMPATIBILITY_VERSION}_BILINGUAL_USER_MANUAL.html").exists()
        )
        self.assertFalse(
            (docs / f"V{COMPATIBILITY_VERSION}_BILINGUAL_USER_MANUAL.pdf").exists()
        )

    def test_post_delivery_cleanup_surface_is_report_only(self) -> None:
        closeout = (PROJECT / "scripts/post_delivery_closeout.sh").read_text(encoding="utf-8")
        reporter = (PROJECT / "scripts/clean_after_delivery.py").read_text(encoding="utf-8")
        self.assertNotIn("--apply-clean)", closeout)
        self.assertNotIn('CLEAN_CMD+=("--apply")', closeout)
        self.assertNotIn('add_argument("--apply"', reporter)
        self.assertNotIn("shutil.rmtree", reporter)
        self.assertNotIn("target.unlink", reporter)
        self.assertIn("cleanup_owner=paishu-cleaner-agent", reporter)
        self.assertIn("--validate-package-excluded-ds-store", reporter)
        self.assertNotIn(".unlink(", (PROJECT / "scripts/package_excluded_ds_store_gate.py").read_text(encoding="utf-8"))

    def test_restore_does_not_create_a_rollback_backup(self) -> None:
        script = RESTORE_SCRIPT.read_text(encoding="utf-8")
        self.assertNotIn("PAISHU_RESTORE_BACKUP_ROOT", script)
        self.assertNotIn("backup_root", script)

    def test_restore_verifier_uses_boolean_prompt_flags_only(self) -> None:
        script = (PROJECT / "scripts/verify_restored_runtime.sh").read_text(encoding="utf-8")
        self.assertIn('prompt_constants.get(name) is not True', script)
        self.assertNotIn('all(prompt_constants.values())', script)

    def test_portable_audit_uses_manifest_evidence_not_long_prompt_markers(self) -> None:
        namespace = runpy.run_path(str(PORTABLE_AUDIT_SCRIPT))
        evidence = namespace["prompt_evidence_contract"]
        self.assertTrue(callable(evidence))
        role = namespace["audit_role_activation_contract"](PAYLOAD_ROOT)
        result = evidence(
            namespace["RUNTIME_PROMPT"].read_text(encoding="utf-8"),
            namespace["FULL_PROMPT"].read_text(encoding="utf-8"),
            role,
            PAYLOAD_ROOT,
        )
        self.assertTrue(result["manifest_source_hash_contract"])
        self.assertTrue(result["role_activation_source_contract"])
        completed = subprocess.run(
            [sys.executable, "-B", str(PORTABLE_AUDIT_SCRIPT), "--source-only", "--candidate-root", str(PAYLOAD_ROOT)],
            cwd=PROJECT,
            env={**os.environ, "PAISHU_PROJECT_ROOT": str(PROJECT)},
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        audit = json.loads(completed.stdout)
        self.assertTrue(audit["source_ok"])
        self.assertTrue(audit["prompt_constants"]["manifest_source_hash_contract"])

    def test_personal_builder_keeps_delivery_readme_outside_the_archive(self) -> None:
        script = (PROJECT / "scripts/build_asset_pack.py").read_text(encoding="utf-8")
        self.assertIn('remove_path(payload / "README.md")', script)

    def test_profile_audit_encodes_the_colleague_memory_boundary(self) -> None:
        audit = (PROJECT / "scripts/audit_asset_pack_profile.py").read_text(encoding="utf-8")
        self.assertIn("retired_runtime_rule_memory_absent", audit)
        self.assertIn("no_colleague_memory_files", audit)
        self.assertIn("unexpected-colleague-memory", audit)
        self.assertIn("personal-or-project-memory", audit)

    def test_cleaner_policy_is_manifest_registered_and_hash_bound(self) -> None:
        manifest = json.loads(RUNTIME_MANIFEST.read_text(encoding="utf-8"))
        relative = manifest["gate_policy_entrypoints"]["CLEANER_SCOPE_V1"][0]
        source = PROJECT / relative
        self.assertTrue(source.is_file())
        self.assertEqual(
            manifest["source_evidence_sha256"][relative],
            hashlib.sha256(source.read_bytes()).hexdigest(),
        )

    def test_active_prompts_delegate_cleaner_contract_to_manifest_policy(self) -> None:
        runtime = RUNTIME_PROMPT.read_text(encoding="utf-8")
        full = FULL_PROMPT.read_text(encoding="utf-8")
        manifest = json.loads(RUNTIME_MANIFEST.read_text(encoding="utf-8"))
        self.assertIn("CLEANER_SCOPE_V1", runtime)
        self.assertIn("CLEANER_SCOPE_V1", full)
        self.assertIn("CLEANER_SCOPE_V1", manifest["gate_policy_entrypoints"])

    def test_ceo_host_handoff_schema_is_frozen_across_active_contracts(self) -> None:
        namespace = runpy.run_path(str(PORTABLE_AUDIT_SCRIPT))
        has_policy_contract = namespace["has_exact_ceo_routing_policy_handoff"]
        manifest = json.loads(RUNTIME_MANIFEST.read_text(encoding="utf-8"))
        relative = manifest["gate_policy_entrypoints"]["CEO_SCOPE_V1"][0]
        self.assertEqual(relative, str(CEO_ROUTING_POLICY.relative_to(PROJECT)))
        self.assertTrue(
            has_policy_contract(CEO_ROUTING_POLICY.read_text(encoding="utf-8"))
        )
        self.assertEqual(
            manifest["source_evidence_sha256"][relative],
            hashlib.sha256(CEO_ROUTING_POLICY.read_bytes()).hexdigest(),
        )
        control_contract = CEO_CONTROL_PLANE_CONTRACT.read_text(encoding="utf-8")
        for marker in (
            '"route_contract": "CEO_SCOPE_V1"',
            '"mode": "<selected mode>"',
            '"match_reason": "<policy reason>"',
            '"scope": "<bounded scope>"',
            "handoff.match_reason",
            "handoff=null",
        ):
            self.assertIn(marker, control_contract)



if __name__ == "__main__":
    unittest.main()
