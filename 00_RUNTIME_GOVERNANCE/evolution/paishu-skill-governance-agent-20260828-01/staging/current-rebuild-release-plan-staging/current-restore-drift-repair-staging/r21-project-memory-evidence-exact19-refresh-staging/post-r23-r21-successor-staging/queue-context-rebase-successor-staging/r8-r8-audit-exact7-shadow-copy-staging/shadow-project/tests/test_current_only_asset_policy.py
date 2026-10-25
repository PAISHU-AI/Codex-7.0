#!/usr/bin/env python3
"""Regression checks for the no-rollback asset lifecycle policy."""

from __future__ import annotations

import json
import runpy
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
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
PORTABLE_AUDIT_SCRIPT = PROJECT / "scripts/audit_portable_runtime.py"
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

    def test_personal_builder_keeps_delivery_readme_outside_the_archive(self) -> None:
        script = (PROJECT / "scripts/build_asset_pack.py").read_text(encoding="utf-8")
        self.assertIn('remove_path(payload / "README.md")', script)

    def test_profile_audit_encodes_the_colleague_memory_boundary(self) -> None:
        audit = (PROJECT / "scripts/audit_asset_pack_profile.py").read_text(encoding="utf-8")
        self.assertIn("retired_runtime_rule_memory_absent", audit)
        self.assertIn("no_colleague_memory_files", audit)
        self.assertIn("unexpected-colleague-memory", audit)
        self.assertIn("personal-or-project-memory", audit)

    def test_portable_cleaner_priority_contract_uses_canonical_status_marker(self) -> None:
        namespace = runpy.run_path(str(PORTABLE_AUDIT_SCRIPT))
        has_contract = namespace["has_portable_cleaner_priority_contract"]
        shared_markers = "\n".join(
            (
                "paishu-cleaner/scan-report-v2",
                "P0 is the highest-priority, evidence-complete fixed-OS-junk class",
                "P1 is grouped consolidation or move preview only",
                "P2 requires per-item owner",
                "P3 is deferred, unknown, or incomplete-evidence",
                "P4 is protected, prohibited",
                "P0-P4 are cleanup priority classes only",
            )
        )

        canonical_contract = f"{shared_markers}\nengine remains zero-mutation"
        retired_contract = "\n".join(
            (
                "P0 requires one overall",
                "P1 uses grouped review",
                "P2 uses item-level review",
                "P3 is report-only",
                "returns status=blocked with zero mutation",
            )
        )

        self.assertTrue(has_contract(canonical_contract))
        self.assertFalse(has_contract(retired_contract))
        self.assertTrue(has_contract(PORTABLE_ROUTING_CORE.read_text(encoding="utf-8")))

    def test_active_prompts_and_package_handoff_reject_p0_p3(self) -> None:
        runtime = RUNTIME_PROMPT.read_text(encoding="utf-8")
        full = FULL_PROMPT.read_text(encoding="utf-8")
        builder = (PROJECT / "scripts/build_asset_pack.py").read_text(encoding="utf-8")
        for text in (runtime, full, builder):
            self.assertIn("P0-P4", text)
            self.assertNotIn("P0-P3", text)
        self.assertIn("paishu-cleaner/scan-report-v2", runtime)
        self.assertIn("paishu-cleaner/scan-report-v2", full)

    def test_ceo_host_handoff_schema_is_frozen_across_active_contracts(self) -> None:
        namespace = runpy.run_path(str(PORTABLE_AUDIT_SCRIPT))
        has_doc_contract = namespace["has_exact_ceo_handoff_doc_contract"]
        has_policy_contract = namespace["has_exact_ceo_routing_policy_handoff"]

        for path in (
            PORTABLE_ROUTING_CORE,
            RUNTIME_PROMPT,
            FULL_PROMPT,
            PROJECT_RULES,
            CEO_AGENT_RUNTIME,
        ):
            self.assertTrue(has_doc_contract(path.read_text(encoding="utf-8")), path)

        self.assertTrue(
            has_policy_contract(CEO_ROUTING_POLICY.read_text(encoding="utf-8"))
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

        retired_doc = " ".join(
            (
                "route_contract=CEO_SCOPE_V1",
                "mode=<selected mode>",
                "reason=<policy reason>",
                "scope=<bounded scope>",
            )
        )
        self.assertFalse(has_doc_contract(retired_doc))


if __name__ == "__main__":
    unittest.main()
