from __future__ import annotations

import copy
import importlib.util
import json
import unittest
from pathlib import Path


TX_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = TX_ROOT.parents[2]
CANDIDATE_ROOT = TX_ROOT / "paishu-content-production-engine"
PORTABLE_SKILLS_ROOT = PROJECT_ROOT / "portable-runtime" / ".codex" / "skills"
PREVIEW_PATH = TX_ROOT / "plans" / "A3-integration-readiness-preview-v1.json"
STAGE_ROOT = TX_ROOT / "integration-readiness" / "staged-targets-v2"
SPEC = importlib.util.spec_from_file_location(
    "validate_integration_readiness",
    TX_ROOT / "integration-readiness" / "validate_integration_readiness.py",
)
assert SPEC and SPEC.loader
READINESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(READINESS)


class IntegrationReadinessTests(unittest.TestCase):
    def test_semantic_contract_exactly_matches_twelve_registry_owners(self):
        contract = READINESS.validate_semantic_contract(CANDIDATE_ROOT)
        self.assertEqual(12, len(contract["verticals"]))
        self.assertFalse(contract["activation_contract"]["runtime_skill_dispatch"])
        self.assertTrue(contract["activation_contract"]["vertical_remains_single_final_owner"])

    def test_current_portable_state_fails_closed_on_thirteen_missing_hooks(self):
        result = READINESS.audit_current(CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)
        self.assertEqual("A2I01_VERTICAL_ENGINE_CALL_PATH_UNPROVEN", result["finding_id"])
        self.assertEqual(13, result["missing_hook_count"])
        self.assertFalse(result["current_closed_loop_ready"])
        self.assertFalse(result["registry_declaration_counted_as_invocation_evidence"])

    def test_non_executable_preview_proves_exact_rendered_contract(self):
        preview = json.loads(PREVIEW_PATH.read_text(encoding="utf-8"))
        result = READINESS.validate_preview(preview, CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)
        self.assertTrue(result["rendered_preview_contract_complete"])
        self.assertFalse(result["current_closed_loop_ready"])
        self.assertFalse(result["approval_bound"])
        self.assertFalse(result["execution_allowed"])

    def test_preview_rejects_missing_vertical_target(self):
        preview = READINESS.preview_document(CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)
        preview["integration_targets"].pop(0)
        with self.assertRaisesRegex(READINESS.ReadinessError, "payload drifted"):
            READINESS.validate_preview(preview, CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)

    def test_preview_rejects_pre_hash_drift(self):
        preview = READINESS.preview_document(CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)
        preview["integration_targets"][0]["observed_pre_sha256"] = "sha256:" + "0" * 64
        with self.assertRaisesRegex(READINESS.ReadinessError, "payload drifted"):
            READINESS.validate_preview(preview, CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)

    def test_preview_rejects_manufactured_approval(self):
        preview = READINESS.preview_document(CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)
        preview["approval_bound"] = True
        with self.assertRaisesRegex(READINESS.ReadinessError, "must not bind approval"):
            READINESS.validate_preview(preview, CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)

    def test_preview_rejects_blocker_or_boundary_tampering(self):
        preview = READINESS.preview_document(CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)
        preview["blocking_findings"].pop(0)
        with self.assertRaisesRegex(READINESS.ReadinessError, "payload drifted"):
            READINESS.validate_preview(preview, CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)

    def test_vertical_identifiers_reject_path_escape(self):
        for vertical_id, owner in (("../escape", "safe-owner"), ("safe.vertical", "../escape")):
            with self.subTest(vertical_id=vertical_id, owner=owner):
                with self.assertRaisesRegex(READINESS.ReadinessError, "unsafe"):
                    READINESS.validate_vertical_pair(vertical_id, owner)

    def test_owner_hook_cannot_omit_result_return_boundary(self):
        contract = READINESS.validate_semantic_contract(CANDIDATE_ROOT)
        vertical = contract["verticals"][0]
        hook = READINESS.owner_hook(vertical).replace("engine_user_visible_final_allowed", "engine-final-flag")
        marker = READINESS.OWNER_MARKER_PREFIX + vertical["vertical_id"]
        self.assertFalse(
            READINESS.hook_is_complete(
                hook,
                marker=marker,
                vertical_id=vertical["vertical_id"],
                owner=vertical["owner_skill"],
            )
        )

    def test_router_hook_enumerates_every_vertical_and_owner(self):
        contract = READINESS.validate_semantic_contract(CANDIDATE_ROOT)
        hook = READINESS.router_hook(contract["verticals"])
        for vertical in contract["verticals"]:
            self.assertIn(vertical["vertical_id"], hook)
            self.assertIn(vertical["owner_skill"], hook)
        self.assertIn(READINESS.ROUTER_MARKER, hook)

    def test_staged_overlay_is_exact_and_keeps_runtime_unchanged(self):
        result = READINESS.audit_stage(CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT, STAGE_ROOT)
        self.assertEqual(13, result["target_count"])
        self.assertEqual(12, result["vertical_hook_count"])
        self.assertEqual(1, result["router_hook_count"])
        self.assertTrue(result["staged_integration_ready"])
        self.assertFalse(result["current_runtime_closed_loop"])
        self.assertFalse(result["portable_modified"])

    def test_runtime_verification_fails_until_exact_hooks_are_promoted(self):
        with self.assertRaisesRegex(READINESS.ReadinessError, "hooks are incomplete"):
            READINESS.verify_runtime(CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)


if __name__ == "__main__":
    unittest.main()
