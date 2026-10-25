from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT_ROOT / "scripts/durable_memory_union.py"
SPEC = importlib.util.spec_from_file_location("durable_memory_union", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class DurableMemoryUnionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="paishu-memory-reconcile-test.")
        self.root = Path(self.temp.name)
        self.live = self.root / "live"
        self.portable = self.root / "portable"
        self.live.mkdir()
        self.portable.mkdir()
        self.allowlist = self.root / "allowlist.json"
        self.plan_path = self.root / "plan.json"
        self.authorization = self.root / "authorization.json"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write(self, root: Path, relative: str, text: str, mode: int = 0o644) -> Path:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        path.chmod(mode)
        return path

    def write_allowlist(self, paths: list[str], content_class: str = "durable-runtime-governance") -> None:
        self.allowlist.write_text(
            json.dumps(
                {
                    "schema_version": MODULE.ALLOWLIST_SCHEMA,
                    "entries": [
                        {
                            "relative_path": path,
                            "content_class": content_class,
                            "durable": True,
                            "non_secret": True,
                        }
                        for path in paths
                    ],
                }
            ),
            encoding="utf-8",
        )

    def build(self, strategy: str, output: Path | None = None) -> dict:
        plan = MODULE.build_plan(self.live, self.portable, self.allowlist, strategy)
        MODULE.write_plan(output or self.plan_path, plan)
        return plan

    def authorize(self, plan: dict, *, mode: int = 0o600, output: Path | None = None) -> None:
        targets = sorted(
            str((Path(plan["roots"][row["target_side"]]) / row["relative_path"]).resolve(strict=False))
            for row in plan["entries"]
            if row.get("operation") == "atomic-copy-no-delete"
        )
        path = output or self.authorization
        path.write_text(
            json.dumps(
                {
                    "schema_version": MODULE.AUTHORIZATION_SCHEMA,
                    "approved": True,
                    "action_class": plan["mutation_contract"]["action_class"],
                    "plan_id": plan["plan_id"],
                    "plan_sha256": plan["plan_sha256"],
                    "target_realpaths": targets,
                }
            ),
            encoding="utf-8",
        )
        path.chmod(mode)

    def test_live_only_becomes_read_only_intake_and_never_portable_bytes(self) -> None:
        self.write(self.live, "rollout_summaries/live-only.md", "review me\n", 0o600)
        self.write_allowlist(["rollout_summaries/live-only.md"])
        plan = self.build("review-live-only")
        entry = plan["entries"][0]
        self.assertEqual(plan["mutation_contract"]["action_class"], "A1")
        self.assertEqual(entry["operation"], "live-only-intake-noop")
        self.assertEqual(entry["provenance"], "live-runtime-observation")
        self.assertEqual(entry["classification"], "candidate-only-untrusted-source")
        self.assertTrue(entry["portable_promotion_required"])
        self.assertFalse(entry["mutation_authority"])
        self.assertEqual(MODULE.preview(self.plan_path)["state"], "ready")
        self.authorize(plan)
        result = MODULE.apply(self.plan_path, self.authorization)
        self.assertFalse(result["mutation_performed"])
        self.assertFalse((self.portable / "rollout_summaries/live-only.md").exists())

    def test_same_path_conflict_fails_closed_during_intake_review(self) -> None:
        self.write(self.live, "MEMORY.md", "live\n")
        self.write(self.portable, "MEMORY.md", "portable\n")
        self.write_allowlist(["MEMORY.md"])
        with self.assertRaisesRegex(MODULE.UnionError, "same-path conflict"):
            MODULE.build_plan(self.live, self.portable, self.allowlist, "review-live-only")

    def test_explicit_portable_to_live_mirror_is_a4_and_portable_wins(self) -> None:
        self.write(self.live, "MEMORY.md", "live conflict\n")
        self.write(self.portable, "MEMORY.md", "portable authority\n", 0o600)
        self.write_allowlist(["MEMORY.md"])
        plan = self.build("mirror-portable-to-live")
        self.assertEqual(plan["mutation_contract"]["action_class"], "A4")
        self.assertTrue(plan["mutation_contract"]["portable_is_source_authority"])
        self.assertFalse(plan["mutation_contract"]["live_to_portable_write_allowed"])
        self.authorize(plan)
        result = MODULE.apply(self.plan_path, self.authorization)
        self.assertTrue(result["mutation_performed"])
        self.assertEqual((self.live / "MEMORY.md").read_text(), "portable authority\n")
        self.assertEqual((self.portable / "MEMORY.md").read_text(), "portable authority\n")
        self.assertEqual(MODULE.apply(self.plan_path, self.authorization)["state"], "already_applied")

    def test_mirror_never_copies_live_only_into_portable(self) -> None:
        self.write(self.live, "live-only.md", "intake\n")
        self.write(self.portable, "portable-only.md", "canonical\n")
        self.write_allowlist(["live-only.md", "portable-only.md"])
        plan = self.build("mirror-portable-to-live")
        operations = {row["relative_path"]: row["operation"] for row in plan["entries"]}
        self.assertEqual(
            operations,
            {"live-only.md": "live-only-intake-noop", "portable-only.md": "atomic-copy-no-delete"},
        )
        self.authorize(plan)
        MODULE.apply(self.plan_path, self.authorization)
        self.assertFalse((self.portable / "live-only.md").exists())
        self.assertEqual((self.live / "portable-only.md").read_text(), "canonical\n")

    def test_retired_live_authority_strategies_are_rejected(self) -> None:
        self.write(self.live, "one.md", "one\n")
        self.write_allowlist(["one.md"])
        for strategy in ("union", "mirror-live-to-portable"):
            with self.subTest(strategy=strategy):
                with self.assertRaisesRegex(MODULE.UnionError, "invalid strategy"):
                    MODULE.build_plan(self.live, self.portable, self.allowlist, strategy)

    def test_allowlist_must_exactly_cover_every_difference(self) -> None:
        self.write(self.live, "one.md", "one\n")
        self.write(self.portable, "two.md", "two\n")
        self.write_allowlist(["one.md"])
        with self.assertRaisesRegex(MODULE.UnionError, "exactly cover"):
            MODULE.build_plan(self.live, self.portable, self.allowlist, "review-live-only")

    def test_portable_only_review_is_preserve_noop(self) -> None:
        self.write(self.portable, "portable-only.md", "safe\n")
        self.write_allowlist(["portable-only.md"])
        plan = self.build("review-live-only")
        self.assertEqual(plan["mutation_contract"]["action_class"], "A1")
        self.assertEqual(plan["entries"][0]["operation"], "preserve-target-noop")

    def test_authorization_must_match_a4_targets_and_mode(self) -> None:
        self.write(self.portable, "record.md", "safe\n")
        self.write_allowlist(["record.md"])
        plan = self.build("mirror-portable-to-live")
        self.authorize(plan, mode=0o644)
        with self.assertRaisesRegex(MODULE.UnionError, "mode 0600"):
            MODULE.apply(self.plan_path, self.authorization)
        self.authorize(plan)
        raw = json.loads(self.authorization.read_text())
        raw["target_realpaths"] = []
        self.authorization.write_text(json.dumps(raw), encoding="utf-8")
        self.authorization.chmod(0o600)
        with self.assertRaisesRegex(MODULE.UnionError, "target_realpaths mismatch"):
            MODULE.apply(self.plan_path, self.authorization)

    def test_root_prehash_drift_fails_before_a4_mutation(self) -> None:
        self.write(self.portable, "record.md", "safe\n")
        self.write_allowlist(["record.md"])
        plan = self.build("mirror-portable-to-live")
        self.authorize(plan)
        self.write(self.portable, "unplanned.md", "drift\n")
        with self.assertRaisesRegex(MODULE.UnionError, "root inventory drift"):
            MODULE.apply(self.plan_path, self.authorization)
        self.assertFalse((self.live / "record.md").exists())

    def test_privacy_denied_path_and_secret_content_fail_closed(self) -> None:
        self.write(self.live, "sessions/item.md", "safe\n")
        self.write_allowlist(["sessions/item.md"])
        with self.assertRaisesRegex(MODULE.UnionError, "privacy-denied"):
            MODULE.build_plan(self.live, self.portable, self.allowlist, "review-live-only")
        (self.live / "sessions/item.md").unlink()
        (self.live / "sessions").rmdir()
        secret_value = "ABCDEFGHIJKLMNOP" + "QRSTUV"
        self.write(self.live, "record.md", f"api_key='{secret_value}'\n")
        self.write_allowlist(["record.md"])
        with self.assertRaisesRegex(MODULE.UnionError, "possible secret"):
            MODULE.build_plan(self.live, self.portable, self.allowlist, "review-live-only")

    def test_symlink_anywhere_in_root_is_rejected(self) -> None:
        source = self.write(self.live, "record.md", "safe\n")
        os.symlink(source, self.portable / "link.md")
        self.write_allowlist(["record.md", "link.md"])
        with self.assertRaisesRegex(MODULE.UnionError, "symlink is forbidden"):
            MODULE.build_plan(self.live, self.portable, self.allowlist, "review-live-only")

    def test_a4_failure_rolls_back_prior_live_target(self) -> None:
        self.write(self.live, "a.md", "old-a\n")
        self.write(self.live, "b.md", "old-b\n")
        self.write(self.portable, "a.md", "new-a\n")
        self.write(self.portable, "b.md", "new-b\n")
        self.write_allowlist(["a.md", "b.md"])
        plan = self.build("mirror-portable-to-live")
        self.authorize(plan)
        original = MODULE._atomic_copy
        calls = 0

        def fail_second(source: Path, target: Path, mode: int) -> None:
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("injected failure")
            original(source, target, mode)

        with mock.patch.object(MODULE, "_atomic_copy", side_effect=fail_second):
            with self.assertRaisesRegex(MODULE.UnionError, "rollback completed"):
                MODULE.apply(self.plan_path, self.authorization)
        self.assertEqual((self.live / "a.md").read_text(), "old-a\n")
        self.assertEqual((self.live / "b.md").read_text(), "old-b\n")

    def test_plan_is_exclusive_mode_0600_and_tamper_evident(self) -> None:
        self.write(self.portable, "record.md", "safe\n")
        self.write_allowlist(["record.md"])
        plan = self.build("mirror-portable-to-live")
        self.assertEqual(self.plan_path.stat().st_mode & 0o777, 0o600)
        with self.assertRaisesRegex(MODULE.UnionError, "refusing to overwrite"):
            MODULE.write_plan(self.plan_path, plan)
        raw = json.loads(self.plan_path.read_text())
        raw["strategy"] = "review-live-only"
        self.plan_path.write_text(json.dumps(raw), encoding="utf-8")
        with self.assertRaisesRegex(MODULE.UnionError, "plan digest"):
            MODULE.preview(self.plan_path)

    def test_duplicate_json_keys_fail_closed(self) -> None:
        duplicate = self.root / "duplicate.json"
        duplicate.write_text('{"schema_version":"x","schema_version":"y"}', encoding="utf-8")
        with self.assertRaisesRegex(MODULE.UnionError, "duplicate JSON key"):
            MODULE.load_json(duplicate)


if __name__ == "__main__":
    unittest.main()
