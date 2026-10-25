#!/usr/bin/env python3
"""Regression checks for the content-addressed daily migration supplement."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
BUILDER = PROJECT / "scripts/build_daily_asset_pack.py"
AUDITOR = PROJECT / "scripts/audit_asset_pack_profile.py"
PLANNER = PROJECT / "scripts/plan_daily_merge.py"


class DailyAssetPackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.output = self.root / "deliveries"
        self.state = self.root / "state/daily-state.json"
        self.target_date = "20260710"

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def _write(self, relative: str, content: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def _seed_runtime(self) -> None:
        self._write("docs/note.md", "project-v1\n")
        self._write("knowledge-retrieval/note.md", "knowledge-v1\n")
        self._write("skill_system/codex-v5/runtime.md", "prompt-v1\n")
        self._write("scripts/restore.sh", "#!/bin/sh\necho restore-v1\n")
        self._write("tests/test_profile.py", "assert 'v1'\n")
        self._write("portable-runtime/MANIFEST.md", "manifest-v1\n")
        self._write(
            "portable-runtime/.codex/skills/example/SKILL.md",
            "---\nname: example\ndescription: Test.\n---\n",
        )
        self._write(
            "portable-runtime/.codex/skills/yonghu-preferences/user-skills/communication-style.md",
            "preference-v1\n",
        )
        self._write("portable-runtime/.codex/overlays/personal/settings.md", "overlay-v1\n")
        self._write("portable-runtime/.codex/memories/MEMORY.md", "durable memory\n")
        self._write(
            "portable-runtime/.codex/agents/example-ceo.toml",
            "name = 'example-ceo'\ndescription = 'Test custom agent.'\n"
            "developer_instructions = 'Run the test contract.'\n",
        )
        self._write(
            "portable-runtime/.agents/skills/example/SKILL.md",
            "---\nname: example-agent\ndescription: Test.\n---\n",
        )
        self._write(
            "portable-runtime/.codex/skills/.system/managed/SKILL.md",
            "platform managed\n",
        )
        self._write("输出/资产包工作区/recursive.txt", "must never recurse\n")

    def _run_builder(self, date: str | None = None, *, bootstrap: bool = False) -> subprocess.CompletedProcess[str]:
        command = [
            "python3",
            str(BUILDER),
            "--project-root",
            str(self.root),
            "--output-root",
            str(self.output),
            "--state-file",
            str(self.state),
            "--date",
            date or self.target_date,
        ]
        if bootstrap:
            command.append("--bootstrap-state")
        return subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
        )

    def _bootstrap(self) -> None:
        result = self._run_builder(bootstrap=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("daily_state_bootstrapped=1", result.stdout)

    def _delivery_from(self, result: subprocess.CompletedProcess[str]) -> Path:
        line = next(line for line in result.stdout.splitlines() if line.startswith("delivery_dir="))
        return Path(line.split("=", 1)[1])

    def _payload(self, delivery: Path) -> Path:
        return next(path for path in delivery.iterdir() if path.is_dir())

    def test_daily_build_requires_an_explicit_accepted_baseline(self) -> None:
        self._seed_runtime()

        result = self._run_builder()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing_daily_state", result.stderr)
        self.assertFalse(self.output.exists())

    def test_bootstrap_creates_state_without_emitting_a_delivery(self) -> None:
        self._seed_runtime()

        result = self._run_builder(bootstrap=True)

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(self.state.is_file())
        self.assertIn("daily_state_bootstrapped=1", result.stdout)
        self.assertFalse(self.output.exists())

    def test_daily_inventory_allows_only_the_exact_env_example_template(self) -> None:
        self._seed_runtime()
        self._write(
            "services/example/.env.example",
            "API_TOKEN=replace-with-generated-token\n",
        )

        result = self._run_builder(bootstrap=True)

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        state = json.loads(self.state.read_text(encoding="utf-8"))
        self.assertIn("services/example/.env.example", state["files"])

    def test_daily_inventory_rejects_other_env_variants(self) -> None:
        self._seed_runtime()
        self._write("services/example/.env.local", "API_TOKEN=secret\n")

        result = self._run_builder(bootstrap=True)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("blocked_sensitive_path=services/example/.env.local", result.stderr)
        self.assertFalse(self.state.exists())

    def test_daily_pack_is_the_complete_governed_change_set(self) -> None:
        self._seed_runtime()
        self._bootstrap()
        accepted_state = self.root / "accepted-state.json"
        accepted_state.write_bytes(self.state.read_bytes())
        updates = {
            "portable-runtime/.codex/skills/example/SKILL.md": "skill-v2\n",
            "portable-runtime/.codex/skills/yonghu-preferences/user-skills/communication-style.md": "preference-v2\n",
            "portable-runtime/.codex/overlays/personal/settings.md": "overlay-v2\n",
            "portable-runtime/.codex/memories/MEMORY.md": "memory-v2\n",
            "portable-runtime/.codex/agents/example-ceo.toml": (
                "name = 'example-ceo'\ndescription = 'Updated custom agent.'\n"
                "developer_instructions = 'Run the updated test contract.'\n"
            ),
            "portable-runtime/.agents/skills/example/SKILL.md": "agent-skill-v2\n",
            "skill_system/codex-v5/runtime.md": "prompt-v2\n",
            "knowledge-retrieval/note.md": "knowledge-v2\n",
            "scripts/restore.sh": "#!/bin/sh\necho restore-v2\n",
            "tests/test_profile.py": "assert 'v2'\n",
        }
        for relative, content in updates.items():
            self._write(relative, content)

        result = self._run_builder()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        delivery = self._delivery_from(result)
        payload = self._payload(delivery)
        profile = json.loads((payload / "PACKAGE_PROFILE.json").read_text(encoding="utf-8"))
        manifest = json.loads((payload / "MANIFEST.json").read_text(encoding="utf-8"))
        paths = {entry["path"] for entry in manifest["entries"]}
        categories = {entry["category"] for entry in manifest["entries"]}
        self.assertEqual(profile["profile"], "daily")
        self.assertEqual(profile["package_type"], "daily-minimal-migration")
        self.assertEqual(profile["package_kind"], "complete-governed-asset-change-set")
        self.assertEqual(profile["coverage_policy"], "complete-governed-change-set-since-accepted-state")
        self.assertTrue(profile["deletions_are_proposals"])
        self.assertEqual(
            set(profile["declared_scopes"]),
            {
                "project",
                "portable-codex-skills",
                "portable-codex-memories",
                "portable-custom-agents",
                "portable-agent-skills",
            },
        )
        self.assertEqual(
            set(profile["declared_categories"]),
            {
                "skills",
                "rules-and-prompts",
                "memories",
                "user-preferences-persona-overlay",
                "custom-agents",
                "agent-skills",
                "project-governance-knowledge",
                "migration-validation",
            },
        )
        self.assertEqual(categories, set(profile["declared_categories"]))
        self.assertEqual(paths, set(updates))
        self.assertNotIn("portable-runtime/.codex/skills/.system/managed/SKILL.md", paths)
        self.assertNotIn("输出/资产包工作区/recursive.txt", paths)
        self.assertTrue((delivery / "README.md").is_file())
        self.assertTrue((delivery / f"{payload.name}.zip").is_file())
        self.assertTrue((delivery / f"{payload.name}.SHA256.txt").is_file())
        self.assertTrue((payload / "BASE-STATE.json").is_file())
        self.assertTrue(profile["window_started_at"])
        self.assertTrue(profile["window_ended_at"])
        self.assertTrue(profile["merge_plan_id"])

        audit = subprocess.run(
            [
                "python3",
                str(AUDITOR),
                "--profile",
                "daily",
                "--delivery-dir",
                str(delivery),
                "--state-file",
                str(accepted_state),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)

        self_audit = subprocess.run(
            [
                "python3",
                str(AUDITOR),
                "--profile",
                "daily",
                "--delivery-dir",
                str(delivery),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(self_audit.returncode, 0, self_audit.stdout + self_audit.stderr)

    def test_daily_merge_plan_is_read_only_and_idempotently_classifies_target_state(self) -> None:
        self._seed_runtime()
        self._bootstrap()
        self._write("docs/note.md", "project-v2\n")

        result = self._run_builder("20260711")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        delivery = self._delivery_from(result)
        receiver = self.root / "receiver"
        (receiver / "docs").mkdir(parents=True)
        (receiver / "docs/note.md").write_text("project-v1\n", encoding="utf-8")

        def plan() -> dict[str, object]:
            completed = subprocess.run(
                [
                    "python3",
                    str(PLANNER),
                    "--delivery-dir",
                    str(delivery),
                    "--target-root",
                    str(receiver),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
            return json.loads(completed.stdout)

        first = plan()
        self.assertEqual(first["mode"], "dry-run")
        self.assertEqual(first["entries"][0]["classification"], "safe_update")
        self.assertEqual((receiver / "docs/note.md").read_text(encoding="utf-8"), "project-v1\n")

        (receiver / "docs/note.md").write_text("project-v2\n", encoding="utf-8")
        second = plan()
        self.assertEqual(second["plan_id"], first["plan_id"])
        self.assertEqual(second["entries"][0]["classification"], "already_applied")

    def test_later_pack_detects_hash_change_with_preserved_mtime_and_proposes_deletion(self) -> None:
        self._seed_runtime()
        self._bootstrap()

        changed = self.root / "docs/note.md"
        changed.write_text("project-v2\n", encoding="utf-8")
        (self.root / "portable-runtime/.agents/skills/example/SKILL.md").unlink()

        second = self._run_builder("20260711")

        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        payload = self._payload(self._delivery_from(second))
        manifest = json.loads((payload / "MANIFEST.json").read_text(encoding="utf-8"))
        deletes = json.loads((payload / "DELETE-MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual({entry["path"] for entry in manifest["entries"]}, {"docs/note.md"})
        self.assertEqual(
            {entry["path"] for entry in deletes["entries"]},
            {"portable-runtime/.agents/skills/example/SKILL.md"},
        )
        self.assertEqual(deletes["mode"], "proposal-only")

    def test_no_change_does_not_emit_an_empty_delivery(self) -> None:
        self._seed_runtime()
        self._bootstrap()
        state_before = self.state.read_bytes()

        second = self._run_builder("20260711")

        self.assertNotEqual(second.returncode, 0)
        self.assertIn("no_daily_changes=1", second.stderr)
        self.assertEqual(self.state.read_bytes(), state_before)

    def test_daily_build_rejects_a_corrupt_accepted_state_inventory(self) -> None:
        self._seed_runtime()
        self._bootstrap()
        state = json.loads(self.state.read_text(encoding="utf-8"))
        state["snapshot_fingerprint"] = "f" * 64
        self.state.write_text(json.dumps(state), encoding="utf-8")
        self._write("docs/note.md", "project-v2\n")

        result = self._run_builder()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("daily_state_fingerprint_mismatch", result.stderr)

    def test_daily_audit_rejects_a_mismatched_receiver_base_state(self) -> None:
        self._seed_runtime()
        self._bootstrap()
        changed = self.root / "docs/note.md"
        changed.write_text("project-v2\n", encoding="utf-8")
        second = self._run_builder("20260711")
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        delivery = self._delivery_from(second)
        wrong_state = self.root / "wrong-state.json"
        wrong_state.write_text(
            json.dumps({"schema_version": 1, "snapshot_fingerprint": "f" * 64, "files": {}}),
            encoding="utf-8",
        )

        audit = subprocess.run(
            [
                "python3",
                str(AUDITOR),
                "--profile",
                "daily",
                "--delivery-dir",
                str(delivery),
                "--state-file",
                str(wrong_state),
            ],
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(audit.returncode, 1)
        self.assertIn("daily-base-state-mismatch", audit.stdout)


if __name__ == "__main__":
    unittest.main()
