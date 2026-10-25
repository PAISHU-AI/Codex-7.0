#!/usr/bin/env python3
"""Regression tests for restore dry-run readiness and zero-write behavior."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
RESTORE = PROJECT / "scripts/restore_on_new_mac.sh"
PRESERVATION_CONTRACT = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json"


def preserved_shim_bytes(relative_path: str) -> bytes:
    payload = json.loads(PRESERVATION_CONTRACT.read_text(encoding="utf-8"))
    for row in payload["preserved_live_only_files"]:
        if row["relative_path"] == relative_path:
            return (PROJECT / row["source_path"]).read_bytes()
    raise AssertionError(f"missing preserved shim: {relative_path}")


class RestoreReadinessTests(unittest.TestCase):
    def _run(self, home: Path) -> subprocess.CompletedProcess[str]:
        environment = os.environ.copy()
        environment["HOME"] = str(home.resolve())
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
        rel = "skill_system/codex-v5/" + name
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
        environment = os.environ.copy()
        environment.update(HOME=str(home.resolve()), PAISHU_R16_GUARD_ACTIVE="1")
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
        self.assertEqual((project / "skill_system/codex-v5" / runtime).read_bytes(), (home / ".codex/AGENTS.md").read_bytes())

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

    def test_package_context_note_remains_package_only(self):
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
            result = self._run_apply(project, home)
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
            result = subprocess.run(["bash", "-eu", "-c", harness], cwd=project, env={**os.environ, "HOME": str(home)}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("portable_authority_observe_only_memory_guard_ok=1", result.stdout)


if __name__ == "__main__":
    unittest.main()
