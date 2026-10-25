from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT / "scripts/validate_app_delivery_contracts.py"
SPEC = importlib.util.spec_from_file_location("validate_app_delivery_contracts", SCRIPT)
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)
SHA = "sha256:" + "a" * 64


def viewport() -> dict:
    return {
        "width": 1280,
        "height": 800,
        "visible_content": True,
        "blank_page": False,
        "horizontal_overflow": False,
        "console_errors": [],
        "resource_errors": [],
        "screenshot_path": "evidence/desktop.png",
        "screenshot_sha256": SHA,
    }


def valid_evidence(profile_sha: str = SHA, source_sha: str = SHA) -> dict:
    surface = {
        "artifact_sha256": SHA,
        "source_sha256": source_sha,
        "desktop": viewport(),
        "mobile": {**viewport(), "width": 390, "height": 844, "screenshot_path": "evidence/mobile.png"},
    }
    return {
        "schema_version": "paishu/app-delivery-evidence-v1",
        "evidence_id": "delivery-1",
        "profile_id": "profile-1",
        "profile_sha256": profile_sha,
        "source_snapshot": {"revision": "r1", "sha256": source_sha, "captured_at": "2026-08-20T02:52:00+08:00"},
        "dev_render": copy.deepcopy(surface),
        "build_render": copy.deepcopy(surface),
        "baseline_divergence": {"baseline_evidence_sha256": SHA, "diverges": False, "reasons": []},
        "source_changed_after_build": False,
        "evidence_status": "passed",
        "mutation_authority": False,
    }


def sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True), encoding="utf-8")


def valid_protected(project_root: Path) -> dict:
    return {
        "schema_version": "paishu/protected-assets-manifest-v1",
        "manifest_id": "protected-1",
        "project_root": str(project_root),
        "source_sha256": SHA,
        "protected_assets": [{"path": "config", "policy": "preserve", "reason": "platform contract"}],
        "required_mounts": [],
        "required_config_markers": [],
        "allowed_edit_scope": {"include": ["src"], "exclude": ["config"]},
        "deletion_policy": "deny",
        "validation_command": {"argv": ["python3", "validate.py"], "action_class": "A1", "platform_permission_required": False},
        "mutation_authority": False,
    }


def valid_profile(project_root: Path, protected_sha: str, protected_name: str = "protected.json") -> dict:
    return {
        "schema_version": "paishu/project-execution-profile-v1",
        "profile_id": "profile-1",
        "project_root": str(project_root),
        "source_sha256": SHA,
        "participants": {
            "user_access_surface": ["preview"],
            "agent_execution_surface": ["workspace"],
            "user_visible_delivery_surface": ["preview"],
            "verification_owner": "CTO",
            "unavailable_user_actions": [],
            "platform_permission_required": False,
        },
        "lifecycle": {
            "entrypoint": "run.sh",
            "working_directory": str(project_root),
            "start_argv": ["sh", "run.sh"],
            "health_probe": {"kind": "http", "target": "project-health-endpoint", "timeout_seconds": 5},
            "idempotent": True,
            "non_blocking": True,
            "recovery_triggers": ["process-missing"],
            "secret_policy": "no-secrets-in-profile-or-entrypoint",
        },
        "environment_bindings": [
            {"name": "DATABASE_URL", "source": "host-injected", "required": True, "sensitivity": "secret-reference"}
        ],
        "protected_assets_manifest": {"path": protected_name, "sha256": protected_sha},
        "mutation_authority": False,
    }


class AppDeliveryContractTests(unittest.TestCase):
    def test_schema_documents_pass(self) -> None:
        self.assertEqual(VALIDATOR.validate_schema_documents(), [])

    def test_cli_is_read_only_and_passes(self) -> None:
        result = subprocess.run(
            ["python3", "-B", str(SCRIPT)],
            cwd=PROJECT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        self.assertFalse(payload["mutation_authority"])

    def test_source_change_invalidates_old_build_evidence(self) -> None:
        payload = valid_evidence()
        payload["source_changed_after_build"] = True
        self.assertIn(
            "evidence-source-changed-must-invalidate",
            VALIDATOR.validate_evidence(payload),
        )
        payload["evidence_status"] = "invalidated"
        self.assertNotIn(
            "evidence-source-changed-must-invalidate",
            VALIDATOR.validate_evidence(payload),
        )

    def test_passed_receipt_rejects_blank_or_erroring_viewport(self) -> None:
        payload = valid_evidence()
        payload["build_render"]["mobile"]["blank_page"] = True
        payload["build_render"]["mobile"]["console_errors"] = ["runtime error"]
        errors = VALIDATOR.validate_evidence(payload)
        self.assertIn("build-render-mobile-blank-page", errors)
        self.assertIn("build-render-mobile-console-errors", errors)

    def test_profile_requires_safe_recovery_contract(self) -> None:
        payload = valid_profile(Path("/project"), SHA)
        payload["lifecycle"]["idempotent"] = False
        self.assertIn("profile-lifecycle-not-idempotent", VALIDATOR.validate_profile(payload))

    def test_profile_rejects_literal_environment_value(self) -> None:
        payload = valid_profile(Path("/project"), SHA)
        payload["environment_bindings"][0]["value"] = "secret-value"
        errors = VALIDATOR.validate_profile(payload)
        self.assertTrue(any("literal-or-unknown-fields:value" in error for error in errors))

    def test_cli_validates_actual_profile_and_manifest_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            protected_path = root / "protected.json"
            profile_path = root / "profile.json"
            evidence_path = root / "evidence.json"
            write_json(protected_path, valid_protected(root))
            write_json(profile_path, valid_profile(root, sha256(protected_path)))
            write_json(evidence_path, valid_evidence(sha256(profile_path)))
            result = subprocess.run(
                [
                    "python3", "-B", str(SCRIPT),
                    "--profile", str(profile_path),
                    "--evidence", str(evidence_path),
                    "--protected-assets", str(protected_path),
                    "--current-source-sha256", SHA,
                ],
                cwd=PROJECT,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertTrue(json.loads(result.stdout)["ok"])

    def test_cross_binding_rejects_wrong_bytes_and_wrong_manifest_path(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            protected_path = root / "protected.json"
            other_path = root / "other-protected.json"
            profile_path = root / "profile.json"
            write_json(protected_path, valid_protected(root))
            write_json(other_path, valid_protected(root))
            profile = valid_profile(root, SHA, protected_name=other_path.name)
            write_json(profile_path, profile)
            evidence = valid_evidence(SHA)
            protected_payload = valid_protected(root)
            protected_payload["source_sha256"] = "sha256:" + "b" * 64
            errors = VALIDATOR.validate_cross_bindings(
                profile,
                evidence,
                protected_payload,
                profile_path,
                protected_path,
            )
            self.assertIn("cross-binding-evidence-profile-sha256-mismatch", errors)
            self.assertIn("cross-binding-protected-manifest-sha256-mismatch", errors)
            self.assertIn("cross-binding-protected-manifest-path-mismatch", errors)
            self.assertIn("cross-binding-source-sha256-mismatch", errors)

    def test_instance_validators_reject_unknown_top_level_fields(self) -> None:
        profile = valid_profile(Path("/project"), SHA)
        profile["execute"] = {"argv": ["unsafe"]}
        evidence = valid_evidence()
        evidence["remote_action"] = True
        protected = valid_protected(Path("/project"))
        protected["delete_now"] = True
        self.assertIn("profile-unknown-fields:execute", VALIDATOR.validate_profile(profile))
        self.assertIn("evidence-unknown-fields:remote_action", VALIDATOR.validate_evidence(evidence))
        self.assertIn("protected-unknown-fields:delete_now", VALIDATOR.validate_protected(protected))

    def test_external_current_source_fingerprint_checks_declared_change(self) -> None:
        payload = valid_evidence()
        current = "sha256:" + "b" * 64
        errors = VALIDATOR.validate_current_source_binding(payload, current)
        self.assertIn("current-source-change-flag-mismatch", errors)
        self.assertIn("current-source-change-requires-invalidated-status", errors)
        payload["source_changed_after_build"] = True
        payload["evidence_status"] = "invalidated"
        self.assertEqual(VALIDATOR.validate_current_source_binding(payload, current), [])

    def test_protected_manifest_never_grants_deletion(self) -> None:
        payload = {
            "schema_version": "paishu/protected-assets-manifest-v1",
            "manifest_id": "protected-1",
            "project_root": "/project",
            "source_sha256": SHA,
            "protected_assets": [{"path": "config", "policy": "preserve", "reason": "platform contract"}],
            "required_mounts": [],
            "required_config_markers": [],
            "allowed_edit_scope": {"include": ["src"], "exclude": ["config"]},
            "deletion_policy": "allow",
            "validation_command": {"argv": ["python3", "validate.py"], "action_class": "A1", "platform_permission_required": False},
            "mutation_authority": False,
        }
        self.assertIn("protected-deletion-policy-invalid", VALIDATOR.validate_protected(payload))


if __name__ == "__main__":
    unittest.main()
