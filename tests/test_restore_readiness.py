#!/usr/bin/env python3
"""Regression tests for restore dry-run readiness and zero-write behavior."""

from __future__ import annotations

import json
import hashlib
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
RESTORE = PROJECT / "scripts/restore_on_new_mac.sh"
PRESERVATION_CONTRACT = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json"



def fixture_environment(project: Path, home: Path, incoming=None) -> dict[str, str]:
    """Bind only this test-owned restore fixture; retain production validators."""
    environment = dict(os.environ if incoming is None else incoming)
    for key in (
        "CODEX_HOME", "PAISHU_CURRENT_PROFILE_QUEUE", "PAISHU_R16_GUARD_ACTIVE",
        "PAISHU_CURRENT_PROFILE_PROJECT", "PAISHU_CURRENT_PROFILE_QUEUE_ID",
        "PAISHU_CURRENT_PROFILE_ENVELOPE", "PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256",
        "PAISHU_RIGHTS_SELECTION", "PAISHU_RIGHTS_SELECTION_SHA256",
        "PAISHU_RIGHTS_SELECTION_SCOPE",
    ):
        environment.pop(key, None)
    environment["HOME"] = str(home.resolve())
    manifest = project / "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"
    environment["PAISHU_PACKAGE_SOURCE_SHA256"] = hashlib.sha256(manifest.read_bytes()).hexdigest()
    return environment


def preserved_shim_bytes(relative_path: str) -> bytes:
    payload = json.loads(PRESERVATION_CONTRACT.read_text(encoding="utf-8"))
    for row in payload["preserved_live_only_files"]:
        if row["relative_path"] == relative_path:
            return (PROJECT / row["source_path"]).read_bytes()
    raise AssertionError(f"missing preserved shim: {relative_path}")


class RestoreReadinessTests(unittest.TestCase):
    def _run(self, home: Path) -> subprocess.CompletedProcess[str]:
        environment = fixture_environment(PROJECT, home)
        return subprocess.run(
            ["bash", str(RESTORE), "--dry-run"],
            cwd=PROJECT,
            env=environment,
            check=False,
            capture_output=True,
            text=True,
        )

    def test_clean_home_is_ready_and_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            result = self._run(home)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("restore_dry_run_ready=1", result.stdout)
            self.assertIn("restore_dry_run_complete=1", result.stdout)
            self.assertEqual(list(home.iterdir()), [])

    def test_target_only_asset_is_dynamically_preserved_without_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            sentinel = home / ".codex/memories/target-only.md"
            sentinel.parent.mkdir(parents=True)
            sentinel.write_text("preserve\n", encoding="utf-8")
            before = sentinel.read_bytes()
            result = self._run(home)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("memory_restore_policy=observe-only", result.stdout)
            self.assertIn("restore_dry_run_ready=1", result.stdout)
            self.assertIn("restore_dry_run_complete=1", result.stdout)
            self.assertEqual(sentinel.read_bytes(), before)
            self.assertFalse((home / ".codex/skills").exists())

    def test_ds_store_is_ignored_at_any_governed_tree_depth(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            mappings = (
                (PROJECT / "portable-runtime/.codex/skills", home / ".codex/skills"),
                (PROJECT / "portable-runtime/.codex/agents", home / ".codex/agents"),
                (PROJECT / "portable-runtime/.agents/skills", home / ".agents/skills"),
            )
            metadata = [home / ".codex/skills/.DS_Store"]
            for source_root, target_root in mappings:
                source_file = next(
                    path
                    for path in sorted(source_root.rglob("*"))
                    if path.is_file()
                    and path.name != ".DS_Store"
                    and "__pycache__" not in path.parts
                    and ".system" not in path.parts
                )
                metadata.append(
                    target_root / source_file.parent.relative_to(source_root) / ".DS_Store"
                )
            for path in metadata:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"finder metadata")
            before = {path: path.read_bytes() for path in metadata}

            result = self._run(home)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("restore_dry_run_ready=1", result.stdout)
            self.assertNotIn("union_preflight_failed=", result.stdout)
            self.assertEqual(before, {path: path.read_bytes() for path in metadata})

    def test_ds_store_does_not_hide_real_target_only_or_conflicting_assets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            target_only = home / ".codex/skills/real-target-only.txt"
            target_only.parent.mkdir(parents=True)
            target_only.write_text("must block\n", encoding="utf-8")
            source = next(
                path
                for path in sorted((PROJECT / "portable-runtime/.codex/skills").rglob("*"))
                if path.is_file()
                and path.name != ".DS_Store"
                and ".system" not in path.parts
                and "__pycache__" not in path.parts
            )
            conflicting = home / ".codex/skills" / source.relative_to(
                PROJECT / "portable-runtime/.codex/skills"
            )
            conflicting.parent.mkdir(parents=True, exist_ok=True)
            conflicting.write_text("must also block\n", encoding="utf-8")
            metadata = conflicting.parent / ".DS_Store"
            metadata.write_bytes(b"finder metadata")

            result = self._run(home)

            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("restore_dry_run_ready=0", result.stdout)
            self.assertIn("target_only=1 conflicting=1", result.stdout)

    def test_ds_store_symlink_is_not_treated_as_ignorable_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            metadata = home / ".codex/skills/.DS_Store"
            metadata.parent.mkdir(parents=True)
            metadata.symlink_to(Path("/tmp"))

            result = self._run(home)

            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("restore_dry_run_ready=0", result.stdout)
            self.assertIn("conflicting=1", result.stdout)

    def test_ds_store_near_name_remains_a_real_runtime_asset(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            near_name = home / ".codex/skills/.DS_Store.keep"
            near_name.parent.mkdir(parents=True)
            near_name.write_text("must block\n", encoding="utf-8")

            result = self._run(home)

            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("restore_dry_run_ready=0", result.stdout)
            self.assertIn("target_only=1", result.stdout)

    def test_preserved_live_only_agent_file_is_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            shim = home / ".codex/agents/paishu-ceo-agent/task_queue.py"
            shim.parent.mkdir(parents=True)
            shim.write_bytes(preserved_shim_bytes("paishu-ceo-agent/task_queue.py"))
            before = shim.read_bytes()
            result = self._run(home)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn(
                "union_preflight_accepted_target_only=portable-runtime/.codex/agents count=1",
                result.stdout,
            )
            self.assertIn("restore_dry_run_ready=1", result.stdout)
            self.assertEqual(shim.read_bytes(), before)

    def test_preserved_live_only_agent_hash_mismatch_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            shim = home / ".codex/agents/paishu-ceo-agent/task_queue.py"
            shim.parent.mkdir(parents=True)
            shim.write_text("live only shim drift\n", encoding="utf-8")
            result = self._run(home)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("restore_dry_run_ready=0", result.stdout)
            self.assertIn("target_only=1", result.stdout)

    def test_preserved_live_only_agent_symlink_still_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            shim = home / ".codex/agents/paishu-ceo-agent/task_queue.py"
            shim.parent.mkdir(parents=True)
            shim.symlink_to(Path("/tmp"))
            result = self._run(home)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("restore_dry_run_ready=0", result.stdout)
            self.assertIn("target_only=1", result.stdout)

    def test_same_path_content_conflict_is_dynamically_preserved(self) -> None:
        source = next(
            path
            for path in sorted((PROJECT / "portable-runtime/.codex/memories").rglob("*"))
            if path.is_file() and ".git" not in path.parts
        )
        relative = source.relative_to(PROJECT / "portable-runtime/.codex/memories")
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            target = home / ".codex/memories" / relative
            target.parent.mkdir(parents=True)
            target.write_text("conflicting-content\n", encoding="utf-8")
            result = self._run(home)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("memory_restore_policy=observe-only", result.stdout)
            self.assertIn("restore_dry_run_ready=1", result.stdout)
            self.assertEqual(target.read_text(encoding="utf-8"), "conflicting-content\n")

    def test_runtime_prompt_conflict_blocks_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            prompt = home / ".codex/AGENTS.md"
            prompt.parent.mkdir(parents=True)
            prompt.write_text("stale prompt\n", encoding="utf-8")
            result = self._run(home)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("union_preflight_failed=active-runtime-prompt", result.stdout)
            self.assertIn("restore_dry_run_ready=0", result.stdout)
            self.assertEqual(prompt.read_text(encoding="utf-8"), "stale prompt\n")



def create_minimal_restore_fixture(destination: Path, source_project: Path, *, scripts_root: Path | None = None, contract_source: Path | None = None) -> None:
    """Copy only named contracts/scripts; never clone a workspace or Host memory."""
    import shutil
    scripts_root = scripts_root or source_project / "scripts"
    copies = {
        "scripts/restore_on_new_mac.sh": scripts_root / "restore_on_new_mac.sh",
        "scripts/verify_restored_runtime.sh": scripts_root / "verify_restored_runtime.sh",
        "scripts/current_package_contract.py": contract_source or scripts_root / "current_package_contract.py",
    }
    for rel in (
        "00_RUNTIME_GOVERNANCE/state/runtime-version.json",
        "00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json",
        "00_RUNTIME_GOVERNANCE/manifests/current-canonical-empty-directories.json",
        "00_RUNTIME_GOVERNANCE/manifests/current-package-transform-manifest.json",
        "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json",
        "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json",
    ):
        copies[rel] = source_project / rel
    runtime = json.loads((source_project / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text())
    for name in runtime["active_prompt_files"].values():
        rel = "skill_system/codex/" + name
        copies[rel] = source_project / rel
    preservation = json.loads((source_project / "00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json").read_text())
    for row in preservation["preserved_live_only_files"]:
        rel = row["source_path"]
        if Path(rel).is_absolute() or ".." in Path(rel).parts:
            raise ValueError("unsafe_fixture_source")
        copies[rel] = source_project / rel
    for rel, source in copies.items():
        target = destination / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    (destination / ".ai_project.md").write_text("fixture project\n")
    for rel in ("portable-runtime/.codex/skills", "portable-runtime/.codex/agents", "portable-runtime/.agents/skills", "portable-runtime/.codex/memories"):
        (destination / rel).mkdir(parents=True, exist_ok=True)
    for rel in ("portable-runtime/.codex/skills/fixture/SKILL.md", "portable-runtime/.codex/agents/fixture.toml", "portable-runtime/.agents/skills/fixture/SKILL.md"):
        path = destination / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture-code-content\n")
    empty = json.loads((source_project / "00_RUNTIME_GOVERNANCE/manifests/current-canonical-empty-directories.json").read_text())
    for row in empty["entries"]:
        if Path(row["path"]).is_absolute() or ".." in Path(row["path"]).parts:
            raise ValueError("unsafe_fixture_empty_path")
        (destination / "portable-runtime/.codex/skills" / row["path"]).mkdir(parents=True, exist_ok=True)
    (destination / "portable-runtime/.codex/agents/paishu-ceo-agent").mkdir()
    (destination / "portable-runtime/.codex/memories/MEMORY.md").write_text("private-source-fixture\n")


class RestoreObserveOnlyApplyTests(unittest.TestCase):
    def _run_apply(self, project, home, **extra):
        environment = fixture_environment(project, home)
        environment["PAISHU_R16_GUARD_ACTIVE"] = "1"
        environment.update(extra)
        return subprocess.run(["bash", str(project / "scripts/restore_on_new_mac.sh"), "--apply"], cwd=project, env=environment, capture_output=True, text=True)

    def _fixture(self, directory):
        import shutil
        root = Path(directory).resolve()
        project = root / "project"
        create_minimal_restore_fixture(project, PROJECT)
        home = root / "home"
        home.mkdir()
        return project, home

    def _assert_code_matches(self, project, home):
        for source, target in (("portable-runtime/.codex/skills", ".codex/skills"), ("portable-runtime/.codex/agents", ".codex/agents"), ("portable-runtime/.agents/skills", ".agents/skills")):
            for path in (project / source).rglob("*"):
                if path.is_file():
                    self.assertEqual(path.read_bytes(), (home / target / path.relative_to(project / source)).read_bytes())
        runtime = json.loads((project / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text())["active_prompt_files"]["runtime"]
        self.assertEqual((project / "skill_system/codex" / runtime).read_bytes(), (home / ".codex/AGENTS.md").read_bytes())

    def test_apply_existing_memory_and_note_are_byte_and_metadata_unchanged(self):
        import hashlib
        with tempfile.TemporaryDirectory() as d:
            project, home = self._fixture(d)
            memory = home / ".codex/memories"
            memory.mkdir(parents=True)
            sentinel = memory / "sentinel.md"
            sentinel.write_bytes(b"private existing fixture")
            note = memory / "CURRENT_PACKAGE_RUNTIME.md"
            note.write_bytes(b"existing host note must not be overwritten")
            before = {p.name: (p.stat().st_ino, p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in memory.iterdir()}
            result = self._run_apply(project, home)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("memory_restored=false", result.stdout)
            self.assertIn("host_memory_unchanged=true", result.stdout)
            self.assertEqual(before, {p.name: (p.stat().st_ino, p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in memory.iterdir()})
            self._assert_code_matches(project, home)

    def test_apply_absent_host_memory_is_not_created(self):
        with tempfile.TemporaryDirectory() as d:
            project, home = self._fixture(d)
            result = self._run_apply(project, home, PAISHU_MEMORY_PRESERVATION_MANIFEST="/unused/not-permission.json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("restore_scope=code-skills-agents-runtime-prompt", result.stdout)
            self.assertFalse((home / ".codex/memories").exists())
            self._assert_code_matches(project, home)

    def test_apply_does_not_copy_source_ds_store_or_replace_target_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            project, home = self._fixture(d)
            source_root = project / "portable-runtime/.codex/skills"
            target_root = home / ".codex/skills"
            source_only = source_root / ".DS_Store"
            source_only.write_bytes(b"source-only finder metadata")
            source_nested = source_root / "fixture/.DS_Store"
            source_nested.write_bytes(b"source finder metadata")
            target_nested = target_root / "fixture/.DS_Store"
            target_nested.parent.mkdir(parents=True)
            target_nested.write_bytes(b"target finder metadata")

            result = self._run_apply(project, home)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertFalse((target_root / ".DS_Store").exists())
            self.assertEqual(target_nested.read_bytes(), b"target finder metadata")

    def test_package_context_note_remains_package_only(self):
        import hashlib
        import importlib.util
        with tempfile.TemporaryDirectory() as d:
            project, home = self._fixture(d)
            spec = importlib.util.spec_from_file_location("fixture_contract", project / "scripts/current_package_contract.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            runtime = json.loads((project / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json").read_text())
            (project / "portable-runtime/.codex/memories/MEMORY.md").unlink()
            note = project / "portable-runtime/.codex/memories/CURRENT_PACKAGE_RUNTIME.md"
            note.write_text(module.render_condensed_runtime_memory(runtime))
            (project / "Current.system-prompt-runtime.md").write_text("package marker fixture")
            before = note.read_bytes()
            source_manifest = (
                project
                / "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"
            )
            result = self._run_apply(
                project,
                home,
                PAISHU_PACKAGE_SOURCE_SHA256=hashlib.sha256(
                    source_manifest.read_bytes()
                ).hexdigest(),
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("source_context=package", result.stdout)
            self.assertFalse((home / ".codex/memories").exists())
            self.assertEqual(note.read_bytes(), before)

    def test_memory_symlink_blocks_before_code_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            project, home = self._fixture(d)
            outside = home / "outside"
            outside.mkdir()
            (home / ".codex").mkdir()
            (home / ".codex/memories").symlink_to(outside)
            result = self._run_apply(project, home)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("host_memory_symlink=1", result.stdout + result.stderr)
            self.assertFalse((home / ".codex/skills").exists())
            self.assertEqual(list(outside.iterdir()), [])

    def test_memory_changed_during_copy_is_detected_without_actor_claim(self):
        import shutil
        with tempfile.TemporaryDirectory() as d:
            project, home = self._fixture(d)
            memory = home / ".codex/memories"
            memory.mkdir(parents=True)
            sentinel = memory / "sentinel.md"
            sentinel.write_text("before")
            commands = Path(d).resolve() / "commands"
            commands.mkdir()
            wrapper = commands / "rsync"
            wrapper.write_text('#!/bin/sh\n"' + shutil.which("rsync") + '" "$@" || exit $?\nprintf changed > "$HOME/.codex/memories/sentinel.md"\n')
            wrapper.chmod(0o755)
            result = self._run_apply(project, home, PATH=str(commands) + os.pathsep + os.environ["PATH"])
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("host_memory_changed_during_restore=1", result.stdout + result.stderr)
            self.assertNotIn("restore_complete=1", result.stdout)

    def test_exact_verifier_guard_checks_present_and_absent_memory(self):
        with tempfile.TemporaryDirectory() as d:
            project, home = self._fixture(d)
            text = (project / "scripts/verify_restored_runtime.sh").read_text()
            start = text.index("verify_portable_authority_restore_guard() {")
            end = text.index("\nverify_portable_authority_restore_guard\n", start)
            harness = text[start:end] + "\nverify_portable_authority_restore_guard\n"
            result = subprocess.run(["bash", "-eu", "-c", harness], cwd=project, env=fixture_environment(project, home), capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("portable_authority_observe_only_memory_guard_ok=1", result.stdout)

    def test_full_verifier_does_not_use_bash3_empty_array_expansion(self):
        text = (PROJECT / "scripts/verify_restored_runtime.sh").read_text(
            encoding="utf-8"
        )
        self.assertNotIn('CEO_SCOPE_ARGS=()', text)
        self.assertNotIn('${CEO_SCOPE_ARGS[@]}', text)
        self.assertIn(
            'python3 -B scripts/validate_paishu_ceo_agent.py --package-runtime > "$CEO_JSON"',
            text,
        )
        self.assertIn(
            'python3 -B scripts/validate_paishu_ceo_agent.py > "$CEO_JSON"',
            text,
        )




class RestoreFixtureEnvironmentTests(unittest.TestCase):
    def test_fixture_binds_current_source_and_isolates_production_context(self):
        incoming = {"CODEX_HOME": "/wrong", "PAISHU_CURRENT_PROFILE_PROJECT": "/wrong",
                    "PAISHU_CURRENT_PROFILE_QUEUE": "/wrong", "PAISHU_R16_GUARD_ACTIVE": "1",
                    "PAISHU_RIGHTS_SELECTION": "/wrong", "PAISHU_RIGHTS_SELECTION_SHA256": "f"*64,
                    "PAISHU_PACKAGE_SOURCE_SHA256": "f"*64, "KEEP_SENTINEL": "preserved"}
        before = dict(incoming)
        with tempfile.TemporaryDirectory() as d:
            env = fixture_environment(PROJECT, Path(d), incoming)
        self.assertEqual(incoming, before)
        self.assertEqual(env["KEEP_SENTINEL"], "preserved")
        self.assertNotIn("CODEX_HOME", env)
        self.assertNotIn("PAISHU_CURRENT_PROFILE_PROJECT", env)
        self.assertNotIn("PAISHU_CURRENT_PROFILE_QUEUE", env)
        self.assertNotIn("PAISHU_R16_GUARD_ACTIVE", env)
        self.assertNotIn("PAISHU_RIGHTS_SELECTION", env)
        manifest = PROJECT / "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"
        self.assertEqual(env["PAISHU_PACKAGE_SOURCE_SHA256"], hashlib.sha256(manifest.read_bytes()).hexdigest())

    def test_fixture_requires_real_source_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                fixture_environment(Path(d), Path(d), {})

if __name__ == "__main__":
    unittest.main()
