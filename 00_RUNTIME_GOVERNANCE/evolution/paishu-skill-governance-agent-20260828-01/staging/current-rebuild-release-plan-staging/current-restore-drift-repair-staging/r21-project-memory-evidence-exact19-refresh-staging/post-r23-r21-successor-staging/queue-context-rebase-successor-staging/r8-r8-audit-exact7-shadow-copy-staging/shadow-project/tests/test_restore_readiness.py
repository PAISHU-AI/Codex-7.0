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
        environment["HOME"] = str(home)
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
            self.assertIn("union_preflight_accepted_target_only=portable-runtime/.codex/memories count=1", result.stdout)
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
            self.assertIn("union_preflight_accepted_conflicts=portable-runtime/.codex/memories count=1", result.stdout)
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


if __name__ == "__main__":
    unittest.main()
