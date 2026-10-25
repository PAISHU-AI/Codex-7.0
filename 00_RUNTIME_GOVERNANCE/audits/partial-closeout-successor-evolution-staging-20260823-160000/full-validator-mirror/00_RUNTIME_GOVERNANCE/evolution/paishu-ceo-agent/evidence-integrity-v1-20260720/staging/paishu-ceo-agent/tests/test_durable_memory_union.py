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
        self.temp = tempfile.TemporaryDirectory(prefix="paishu-memory-union-test.")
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

    def build(self, strategy: str = "union", output: Path | None = None) -> dict:
        plan = MODULE.build_plan(self.live, self.portable, self.allowlist, strategy)
        MODULE.write_plan(output or self.plan_path, plan)
        return plan

    def authorize(
        self,
        plan: dict,
        *,
        mode: int = 0o600,
        approved: bool = True,
        output: Path | None = None,
    ) -> dict:
        targets = sorted(
            str((Path(plan["roots"][row["target_side"]]) / row["relative_path"]).resolve(strict=False))
            for row in plan["entries"]
            if row.get("operation") == "atomic-copy-no-delete"
        )
        value = {
            "schema_version": MODULE.AUTHORIZATION_SCHEMA,
            "approved": approved,
            "action_class": plan["mutation_contract"]["action_class"],
            "plan_id": plan["plan_id"],
            "plan_sha256": plan["plan_sha256"],
            "target_realpaths": targets,
        }
        path = output or self.authorization
        path.write_text(json.dumps(value), encoding="utf-8")
        path.chmod(mode)
        return value

    def test_union_preview_apply_and_same_plan_idempotent_rerun(self) -> None:
        self.write(self.live, "rollout_summaries/live-only.md", "redacted live\n", 0o600)
        self.write(self.portable, "rollout_summaries/portable-only.md", "redacted portable\n")
        self.write_allowlist([
            "rollout_summaries/live-only.md",
            "rollout_summaries/portable-only.md",
        ])
        plan = self.build()
        self.authorize(plan)

        before = MODULE.preview(self.plan_path)
        self.assertEqual(before["state"], "ready")
        first = MODULE.apply(self.plan_path, self.authorization)
        self.assertEqual(first["state"], "applied")
        self.assertTrue(first["mutation_performed"])
        self.assertEqual((self.portable / "rollout_summaries/live-only.md").read_text(), "redacted live\n")
        self.assertEqual((self.live / "rollout_summaries/portable-only.md").read_text(), "redacted portable\n")
        self.assertEqual((self.portable / "rollout_summaries/live-only.md").stat().st_mode & 0o777, 0o600)

        second = MODULE.apply(self.plan_path, self.authorization)
        self.assertEqual(second["state"], "already_applied")
        self.assertFalse(second["mutation_performed"])
        self.assertEqual(MODULE.preview(self.plan_path)["state"], "already_applied")

    def test_allowlist_must_exactly_cover_every_difference(self) -> None:
        self.write(self.live, "one.md", "one\n")
        self.write(self.portable, "two.md", "two\n")
        self.write_allowlist(["one.md"])
        with self.assertRaisesRegex(MODULE.UnionError, "exactly cover"):
            MODULE.build_plan(self.live, self.portable, self.allowlist, "union")

    def test_union_rejects_same_path_conflict(self) -> None:
        self.write(self.live, "MEMORY.md", "live\n")
        self.write(self.portable, "MEMORY.md", "portable\n")
        self.write_allowlist(["MEMORY.md"])
        with self.assertRaisesRegex(MODULE.UnionError, "cannot choose"):
            MODULE.build_plan(self.live, self.portable, self.allowlist, "union")

    def test_directional_mirror_resolves_same_path_conflict_without_delete(self) -> None:
        self.write(self.live, "MEMORY.md", "live authority\n")
        self.write(self.portable, "MEMORY.md", "portable stale\n")
        self.write_allowlist(["MEMORY.md"])
        plan = self.build("mirror-live-to-portable")
        self.assertEqual(plan["mutation_contract"]["action_class"], "A3")
        self.authorize(plan)
        MODULE.apply(self.plan_path, self.authorization)
        self.assertEqual((self.portable / "MEMORY.md").read_text(), "live authority\n")
        self.assertEqual((self.live / "MEMORY.md").read_text(), "live authority\n")

    def test_directional_mirror_preserves_target_only_as_plan_bound_noop(self) -> None:
        self.write(self.portable, "portable-only.md", "safe\n")
        self.write_allowlist(["portable-only.md"])
        plan = self.build("mirror-live-to-portable")
        self.assertEqual(plan["mutation_contract"]["action_class"], "A1")
        self.assertEqual(plan["entries"][0]["operation"], "preserve-target-noop")
        authorization = self.authorize(plan)
        self.assertEqual(authorization["target_realpaths"], [])
        result = MODULE.apply(self.plan_path, self.authorization)
        self.assertEqual(result["state"], "already_applied")
        self.assertEqual(result["write_count"], 0)
        self.assertEqual(result["preserved_noop_count"], 1)
        self.assertEqual((self.portable / "portable-only.md").read_text(), "safe\n")
        self.assertFalse((self.live / "portable-only.md").exists())

    def test_two_stage_directional_overlay_reaches_lossless_union_then_byte_parity(self) -> None:
        self.write(self.live, "live-only.md", "live-only\n")
        self.write(self.live, "conflict.md", "live reviewed authority\n")
        self.write(self.portable, "portable-only.md", "portable-only\n", 0o600)
        self.write(self.portable, "conflict.md", "portable older aggregate\n")
        self.write_allowlist(["live-only.md", "portable-only.md", "conflict.md"])

        plan_a3_path = self.root / "plan-a3.json"
        authorization_a3_path = self.root / "authorization-a3.json"
        plan_a3 = self.build("mirror-live-to-portable", plan_a3_path)
        self.assertEqual(plan_a3["mutation_contract"]["action_class"], "A3")
        operations = {row["relative_path"]: row["operation"] for row in plan_a3["entries"]}
        self.assertEqual(
            operations,
            {
                "conflict.md": "atomic-copy-no-delete",
                "live-only.md": "atomic-copy-no-delete",
                "portable-only.md": "preserve-target-noop",
            },
        )
        authorization_a3 = self.authorize(plan_a3, output=authorization_a3_path)
        self.assertEqual(len(authorization_a3["target_realpaths"]), 2)
        self.assertNotIn(str((self.portable / "portable-only.md").resolve()), authorization_a3["target_realpaths"])
        first_a3 = MODULE.apply(plan_a3_path, authorization_a3_path)
        self.assertEqual(first_a3["state"], "applied")
        self.assertEqual(first_a3["write_count"], 2)
        self.assertEqual(first_a3["preserved_noop_count"], 1)
        self.assertEqual(MODULE.apply(plan_a3_path, authorization_a3_path)["state"], "already_applied")
        self.assertEqual((self.portable / "live-only.md").read_text(), "live-only\n")
        self.assertEqual((self.portable / "portable-only.md").read_text(), "portable-only\n")
        self.assertEqual((self.portable / "conflict.md").read_text(), "live reviewed authority\n")

        self.write_allowlist(["portable-only.md"])
        plan_a4_path = self.root / "plan-a4.json"
        authorization_a4_path = self.root / "authorization-a4.json"
        plan_a4 = self.build("mirror-portable-to-live", plan_a4_path)
        self.assertEqual(plan_a4["mutation_contract"]["action_class"], "A4")
        authorization_a4 = self.authorize(plan_a4, output=authorization_a4_path)
        self.assertEqual(
            authorization_a4["target_realpaths"],
            [str((self.live / "portable-only.md").resolve(strict=False))],
        )
        first_a4 = MODULE.apply(plan_a4_path, authorization_a4_path)
        self.assertEqual(first_a4["state"], "applied")
        self.assertEqual(MODULE.apply(plan_a4_path, authorization_a4_path)["state"], "already_applied")
        self.assertEqual(MODULE.inventory(self.live), MODULE.inventory(self.portable))

    def test_action_class_is_derived_from_actual_target_sides(self) -> None:
        self.write(self.live, "live-only.md", "live\n")
        self.write_allowlist(["live-only.md"])
        portable_only_plan = MODULE.build_plan(
            self.live, self.portable, self.allowlist, "union"
        )
        self.assertEqual(portable_only_plan["mutation_contract"]["action_class"], "A3")

        self.live.joinpath("live-only.md").unlink()
        self.write(self.portable, "portable-only.md", "portable\n")
        self.write_allowlist(["portable-only.md"])
        live_write_plan = MODULE.build_plan(
            self.live, self.portable, self.allowlist, "union"
        )
        self.assertEqual(live_write_plan["mutation_contract"]["action_class"], "A4")

        self.write(self.live, "another-live-only.md", "live-two\n")
        self.write_allowlist(["portable-only.md", "another-live-only.md"])
        both_sides_plan = MODULE.build_plan(
            self.live, self.portable, self.allowlist, "union"
        )
        self.assertEqual(both_sides_plan["mutation_contract"]["action_class"], "A4")

    def test_authorization_action_class_must_exactly_match_plan(self) -> None:
        self.write(self.live, "record.md", "safe\n")
        self.write_allowlist(["record.md"])
        plan = self.build("mirror-live-to-portable")
        self.assertEqual(plan["mutation_contract"]["action_class"], "A3")
        self.authorize(plan)
        raw = json.loads(self.authorization.read_text())
        raw["action_class"] = "A4"
        self.authorization.write_text(json.dumps(raw), encoding="utf-8")
        self.authorization.chmod(0o600)
        with self.assertRaisesRegex(MODULE.UnionError, "planned A3"):
            MODULE.apply(self.plan_path, self.authorization)
        self.assertFalse((self.portable / "record.md").exists())

    def test_privacy_denied_path_and_secret_content_are_rejected(self) -> None:
        self.write(self.live, "sessions/item.md", "safe\n")
        self.write_allowlist(["sessions/item.md"])
        with self.assertRaisesRegex(MODULE.UnionError, "privacy-denied"):
            MODULE.build_plan(self.live, self.portable, self.allowlist, "union")

        (self.live / "sessions/item.md").unlink()
        (self.live / "sessions").rmdir()
        secret_fixture = "api_" + "key = '" + "ABCDEFGHIJKLMNOP" + "QRSTUV'\n"
        self.write(self.live, "record.md", secret_fixture)
        self.write_allowlist(["record.md"])
        with self.assertRaisesRegex(MODULE.UnionError, "possible secret"):
            MODULE.build_plan(self.live, self.portable, self.allowlist, "union")

    def test_authorization_requires_exact_plan_targets_and_mode_0600(self) -> None:
        self.write(self.live, "record.md", "safe\n")
        self.write_allowlist(["record.md"])
        plan = self.build()
        self.authorize(plan, mode=0o644)
        with self.assertRaisesRegex(MODULE.UnionError, "mode 0600"):
            MODULE.apply(self.plan_path, self.authorization)
        self.assertFalse((self.portable / "record.md").exists())

        self.authorize(plan)
        raw = json.loads(self.authorization.read_text())
        raw["target_realpaths"] = []
        self.authorization.write_text(json.dumps(raw), encoding="utf-8")
        self.authorization.chmod(0o600)
        with self.assertRaisesRegex(MODULE.UnionError, "target_realpaths mismatch"):
            MODULE.apply(self.plan_path, self.authorization)

    def test_full_root_prehash_drift_fails_before_mutation(self) -> None:
        self.write(self.live, "record.md", "safe\n")
        self.write_allowlist(["record.md"])
        plan = self.build()
        self.authorize(plan)
        self.write(self.live, "unplanned.md", "drift\n")
        with self.assertRaisesRegex(MODULE.UnionError, "root inventory drift"):
            MODULE.apply(self.plan_path, self.authorization)
        self.assertFalse((self.portable / "record.md").exists())

    def test_symlink_anywhere_in_root_is_rejected(self) -> None:
        source = self.write(self.live, "record.md", "safe\n")
        os.symlink(source, self.portable / "link.md")
        self.write_allowlist(["record.md", "link.md"])
        with self.assertRaisesRegex(MODULE.UnionError, "symlink is forbidden"):
            MODULE.build_plan(self.live, self.portable, self.allowlist, "union")

    def test_apply_failure_rolls_back_every_prior_target(self) -> None:
        self.write(self.live, "a.md", "new-a\n")
        self.write(self.live, "b.md", "new-b\n")
        self.write(self.portable, "a.md", "old-a\n")
        self.write(self.portable, "b.md", "old-b\n")
        self.write_allowlist(["a.md", "b.md"])
        plan = self.build("mirror-live-to-portable")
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
        self.assertEqual((self.portable / "a.md").read_text(), "old-a\n")
        self.assertEqual((self.portable / "b.md").read_text(), "old-b\n")
        self.assertEqual(MODULE.preview(self.plan_path)["state"], "ready")

    def test_plan_file_is_exclusive_and_mode_0600(self) -> None:
        self.write(self.live, "record.md", "safe\n")
        self.write_allowlist(["record.md"])
        plan = self.build()
        self.assertEqual(self.plan_path.stat().st_mode & 0o777, 0o600)
        with self.assertRaisesRegex(MODULE.UnionError, "refusing to overwrite"):
            MODULE.write_plan(self.plan_path, plan)

    def test_duplicate_json_keys_fail_closed(self) -> None:
        duplicate = self.root / "duplicate.json"
        duplicate.write_text('{"schema_version":"x","schema_version":"y"}', encoding="utf-8")
        with self.assertRaisesRegex(MODULE.UnionError, "duplicate JSON key"):
            MODULE.load_json(duplicate)

    def test_plan_digest_tampering_and_in_root_control_files_are_rejected(self) -> None:
        self.write(self.live, "record.md", "safe\n")
        self.write_allowlist(["record.md"])
        plan = MODULE.build_plan(self.live, self.portable, self.allowlist, "union")
        in_root_plan = self.portable / "plan.json"
        with self.assertRaisesRegex(MODULE.UnionError, "outside both memory roots"):
            MODULE.write_plan(in_root_plan, plan)

        MODULE.write_plan(self.plan_path, plan)
        raw = json.loads(self.plan_path.read_text())
        raw["strategy"] = "mirror-live-to-portable"
        self.plan_path.write_text(json.dumps(raw), encoding="utf-8")
        with self.assertRaisesRegex(MODULE.UnionError, "plan digest"):
            MODULE.preview(self.plan_path)


if __name__ == "__main__":
    unittest.main()
