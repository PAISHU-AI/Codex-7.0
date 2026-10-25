#!/usr/bin/env python3
"""Regression checks for install gates, secret transport, and package dependencies."""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
LOCAL_INSTALLER = PROJECT / "services/paishu-vector-knowledge-service/scripts/install_local_service.sh"
MAC_INSTALLER = PROJECT / "services/paishu-vector-knowledge-service/migration-kit/INSTALL-macOS.sh"
WINDOWS_INSTALLER = PROJECT / "services/paishu-vector-knowledge-service/migration-kit/INSTALL-Windows.ps1"
WINDOWS_BACKUP = PROJECT / "services/paishu-vector-knowledge-service/migration-kit/BACKUP-Windows.ps1"
EXEC_TOKEN = PROJECT / "portable-runtime/.codex/skills/newapi/scripts/exec-token.js"
NEWAPI_PACKAGE = PROJECT / "portable-runtime/.codex/skills/newapi/package.json"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    scripts_path = str(path.parent)
    inserted = scripts_path not in sys.path
    if inserted:
        sys.path.insert(0, scripts_path)
    try:
        spec.loader.exec_module(module)
    finally:
        if inserted:
            sys.path.remove(scripts_path)
    return module


class SecureInstallAndDependencyScopeTests(unittest.TestCase):
    def test_local_installer_defaults_to_a_zero_write_plan(self) -> None:
        with tempfile.TemporaryDirectory() as home:
            result = subprocess.run(
                ["bash", str(LOCAL_INSTALLER)],
                check=False,
                capture_output=True,
                text=True,
                env={**os.environ, "HOME": home},
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("mode=dry-run", result.stdout)
            self.assertIn("writes_performed=false", result.stdout)
            self.assertEqual(list(Path(home).iterdir()), [])

    def test_macos_kit_installer_defaults_to_a_zero_write_plan(self) -> None:
        if subprocess.run(["uname", "-s"], capture_output=True, text=True).stdout.strip() != "Darwin":
            self.skipTest("macOS installer smoke requires Darwin")
        with tempfile.TemporaryDirectory() as home:
            result = subprocess.run(
                ["bash", str(MAC_INSTALLER)],
                check=False,
                capture_output=True,
                text=True,
                env={**os.environ, "HOME": home},
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Mode: dry-run", result.stdout)
            self.assertIn("writes_performed=false", result.stdout)
            self.assertEqual(list(Path(home).iterdir()), [])

    def test_installers_require_explicit_apply_and_separate_ingest(self) -> None:
        local = LOCAL_INSTALLER.read_text(encoding="utf-8")
        mac = MAC_INSTALLER.read_text(encoding="utf-8")
        windows = WINDOWS_INSTALLER.read_text(encoding="utf-8")
        self.assertIn('MODE="dry-run"', local)
        self.assertIn("--bootstrap-ingest", local)
        self.assertNotIn("PAISHU_KB_BOOTSTRAP_INGEST:-true", local)
        self.assertIn('MODE="dry-run"', mac)
        self.assertIn("--apply", mac)
        self.assertIn("[switch]$Apply", windows)
        self.assertIn("writes_performed=false", windows)

    def test_database_password_is_not_inserted_into_process_arguments(self) -> None:
        local = LOCAL_INSTALLER.read_text(encoding="utf-8")
        windows = WINDOWS_INSTALLER.read_text(encoding="utf-8")
        backup = WINDOWS_BACKUP.read_text(encoding="utf-8")
        self.assertNotIn("PASSWORD '${db_password}'", local)
        self.assertIn("\\getenv role_password PAISHU_DB_PASSWORD", local)
        self.assertNotIn('docker exec -e "PGPASSWORD=', windows)
        self.assertNotIn('docker exec -e "PGPASSWORD=', backup)

    def test_exec_token_uses_no_shell_and_no_secret_argv_substitution(self) -> None:
        source = EXEC_TOKEN.read_text(encoding="utf-8")
        self.assertIn("spawnSync", source)
        self.assertIn("shell: false", source)
        self.assertIn("childEnv[envName] = fullKey", source)
        self.assertIn("const childEnv = {}", source)
        self.assertIn("passThroughEnvNames", source)
        self.assertNotIn("{ ...process.env }", source)
        self.assertNotIn("execSync", source)
        self.assertNotIn("commandTemplate", source)
        self.assertNotIn("__NEWAPI_TOKEN_", source)

    def test_exec_token_rejects_critical_environment_names_before_fetch(self) -> None:
        node = shutil.which("node")
        if node is None:
            self.skipTest("node is unavailable")
        result = subprocess.run(
            [node, str(EXEC_TOKEN), "42", "--env", "PATH", "--", "/usr/bin/true"],
            check=False,
            capture_output=True,
            text=True,
            env={
                **os.environ,
                "NEWAPI_BASE_URL": "http://127.0.0.1:1",
                "NEWAPI_ACCESS_TOKEN": "test-management-token",
                "NEWAPI_USER_ID": "1",
            },
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Usage: exec-token.js", result.stderr)

    def test_newapi_skill_declares_its_commonjs_runtime_boundary(self) -> None:
        self.assertEqual(
            NEWAPI_PACKAGE.read_text(encoding="utf-8"),
            '{\n  "private": true,\n  "type": "commonjs"\n}\n',
        )

    def test_all_complete_owner_scopes_include_service_source(self) -> None:
        contract = load_module(
            "current_package_contract_test",
            PROJECT / "scripts/current_package_contract.py",
        )
        daily = load_module(
            "build_daily_asset_pack_test",
            PROJECT / "scripts/build_daily_asset_pack.py",
        )
        personal_source = (PROJECT / "scripts/build_asset_pack.py").read_text(encoding="utf-8")
        self.assertIn("services", contract.INCLUDED_PATHS)
        self.assertIn("services", daily.GOVERNED_PROJECT_ITEMS)
        self.assertIn('"services/paishu-vector-knowledge-service"', personal_source)

    def test_colleague_profile_bundles_shareable_vector_install_kit(self) -> None:
        source = (PROJECT / "scripts/build_asset_pack.py").read_text(encoding="utf-8")
        self.assertNotIn('remove_path(runtime / ".codex/skills/paishu-vector-knowledge-service")', source)
        self.assertIn("build_vector_knowledge_install_kit", source)
        self.assertIn("build_colleague_full_framework_kit", source)
        self.assertIn('"tools/personalize/create_personal_codex_capabilities.py"', source)
        self.assertIn('"local-vector-knowledge-service"', source)
        self.assertIn('"personal-full-capability-framework"', source)
        self.assertIn('"visual-layout-rule-pack"', source)
        self.assertIn("rules/visual-layout-rules.md", source)
        self.assertIn("docs/design/content-file-output-rules.md", source)
        audit = (PROJECT / "scripts/audit_asset_pack_profile.py").read_text(encoding="utf-8")
        self.assertIn("source_bound_capability_boundary", audit)
        self.assertIn("colleague_full_framework_boundary", audit)
        self.assertIn("tools/vector-knowledge-service-kit", audit)
        self.assertIn("tools/colleague-full-framework", audit)
        self.assertIn("rules/content-file-output-rules.md", audit)
        self.assertIn("paihang-vector-knowledge-service/SKILL.md", audit)


if __name__ == "__main__":
    unittest.main()
