from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "exact_residue_delete.py"
SPEC = importlib.util.spec_from_file_location("exact_residue_delete", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ExactResidueDeleteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.cache = self.root / "cache"
        self.cache.mkdir()
        self.first = self.cache / "first.pyc"
        self.second = self.cache / "second.pyo"
        self.first.write_bytes(b"first-bytecode")
        self.second.write_bytes(b"second-bytecode")
        self.plan_path = self.root / "plan.json"
        self.authorization_path = self.root / "authorization.json"
        self.receipt_path = self.root / "receipt.json"

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def make_plan(self, targets: list[Path] | None = None) -> dict:
        return MODULE.create_plan(
            self.root,
            targets or [self.first, self.second],
            self.receipt_path,
            self.plan_path,
            created_at="2026-07-20T00:00:00+00:00",
        )

    def make_authorization(self, plan: dict, **changes: object) -> dict:
        plan_bytes = self.plan_path.read_bytes()
        authorization = {
            "schema_version": MODULE.AUTH_SCHEMA,
            "operation": MODULE.OPERATION,
            "decision": "approved",
            "action_class": "A3",
            "approver": "rule-governor",
            "rationale": "Exact, pre-hash-bound test deletion in a temporary root.",
            **MODULE.authorization_bindings(
                plan, hashlib.sha256(plan_bytes).hexdigest(),
            ),
            "expires_on_drift": True,
            "mutation_authority": True,
            "exact_unlink_only": True,
            "external_side_effect": False,
            "data_leaves_device": False,
            "issued_at": "2026-07-20T00:01:00+00:00",
        }
        authorization.update(changes)
        self.authorization_path.write_bytes(MODULE.canonical_json(authorization))
        self.authorization_path.chmod(0o600)
        return authorization

    def test_frozen_schemas_and_exact_field_sets(self) -> None:
        self.assertEqual(
            MODULE.PLAN_SCHEMA,
            "paishu-ceo-agent/exact-residue-delete-plan-v1",
        )
        self.assertEqual(
            MODULE.AUTH_SCHEMA,
            "paishu-ceo-agent/exact-residue-delete-authorization-v1",
        )
        self.assertEqual(
            MODULE.RECEIPT_SCHEMA,
            "paishu-ceo-agent/exact-residue-delete-receipt-v1",
        )
        self.assertEqual(MODULE.ALLOWED_SUFFIXES, {".pyc", ".pyo"})
        self.assertEqual(len(MODULE.PLAN_FIELDS), 9)
        self.assertEqual(len(MODULE.AUTH_FIELDS), 19)
        self.assertEqual(len(MODULE.RECEIPT_FIELDS), 14)

    def test_plan_and_preview_are_private_and_do_not_mutate(self) -> None:
        plan = self.make_plan()
        self.assertEqual(stat.S_IMODE(self.plan_path.stat().st_mode), 0o600)
        self.assertFalse(plan["mutation_authority"])
        preview = MODULE.preview(self.plan_path)
        self.assertEqual(preview["status"], "PREVIEW_ONLY")
        self.assertFalse(preview["mutation_performed"])
        self.assertEqual(preview["target_count"], 2)
        self.assertTrue(self.first.exists())
        self.assertTrue(self.second.exists())
        self.assertFalse(self.receipt_path.exists())

    def test_plan_rejects_wildcard_and_duplicate_paths(self) -> None:
        wildcard = self.cache / "wild*.pyc"
        wildcard.write_bytes(b"wildcard")
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "wildcards"):
            self.make_plan([wildcard])
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "duplicate"):
            self.make_plan([self.first, self.first])
        self.assertFalse(self.plan_path.exists())

    def test_plan_rejects_outside_root_symlink_directory_and_other_suffix(self) -> None:
        outside_root = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(lambda: os.rmdir(outside_root))
        outside = outside_root / "outside.pyc"
        outside.write_bytes(b"outside")
        self.addCleanup(lambda: outside.unlink(missing_ok=True))
        symlink = self.cache / "link.pyc"
        symlink.symlink_to(self.first)
        directory = self.cache / "directory.pyc"
        directory.mkdir()
        other = self.cache / "other.txt"
        other.write_bytes(b"other")
        cases = [
            (outside, "outside bound root"),
            (symlink, "non-symlink"),
            (directory, "regular non-symlink"),
            (other, "suffix"),
        ]
        for target, message in cases:
            with self.subTest(target=target):
                with self.assertRaisesRegex(MODULE.ResidueDeleteError, message):
                    self.make_plan([target])
                self.assertFalse(self.plan_path.exists())

    def test_plan_rejects_hard_link_and_existing_output(self) -> None:
        hard_link = self.cache / "hard-link.pyc"
        os.link(self.first, hard_link)
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "hard-linked"):
            self.make_plan([self.first])
        hard_link.unlink()
        plan = self.make_plan([self.first])
        self.assertEqual(len(plan["targets"]), 1)
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "already exists"):
            MODULE.create_plan(
                self.root, [self.second], self.root / "other-receipt.json",
                self.plan_path,
            )

    def test_apply_requires_mode_0600_authorization(self) -> None:
        plan = self.make_plan([self.first])
        self.make_authorization(plan)
        self.authorization_path.chmod(0o644)
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "mode-0600"):
            MODULE.apply(self.plan_path, self.authorization_path)
        self.assertTrue(self.first.exists())
        self.assertFalse(self.receipt_path.exists())

    def test_apply_rejects_authorization_binding_or_authority_drift(self) -> None:
        plan = self.make_plan([self.first])
        self.make_authorization(plan, target_realpaths=[str(self.second)])
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "binding mismatch"):
            MODULE.apply(self.plan_path, self.authorization_path)
        self.assertTrue(self.first.exists())
        self.authorization_path.unlink()
        self.make_authorization(plan, exact_unlink_only=False)
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "invariant mismatch"):
            MODULE.apply(self.plan_path, self.authorization_path)
        self.assertTrue(self.first.exists())

    def test_hash_drift_fails_full_preflight_without_partial_deletion(self) -> None:
        plan = self.make_plan()
        self.make_authorization(plan)
        self.second.write_bytes(b"drifted")
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "hash drift|identity drift"):
            MODULE.apply(self.plan_path, self.authorization_path)
        self.assertTrue(self.first.exists())
        self.assertTrue(self.second.exists())
        self.assertFalse(self.receipt_path.exists())

    def test_type_and_realpath_drift_fail_without_unlink(self) -> None:
        plan = self.make_plan([self.first])
        self.make_authorization(plan)
        self.first.unlink()
        self.first.mkdir()
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "regular non-symlink"):
            MODULE.apply(self.plan_path, self.authorization_path)
        self.assertTrue(self.first.is_dir())
        self.first.rmdir()
        self.first.symlink_to(self.second)
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "non-symlink"):
            MODULE.apply(self.plan_path, self.authorization_path)
        self.assertTrue(self.first.is_symlink())

    def test_apply_unlinks_only_exact_targets_and_is_idempotent(self) -> None:
        neighbor = self.cache / "neighbor.pyc"
        neighbor.write_bytes(b"neighbor")
        plan = self.make_plan()
        self.make_authorization(plan)
        result = MODULE.apply(self.plan_path, self.authorization_path)
        self.assertEqual(result["status"], "APPLIED")
        self.assertTrue(result["mutation_performed"])
        self.assertFalse(self.first.exists())
        self.assertFalse(self.second.exists())
        self.assertTrue(neighbor.exists())
        self.assertEqual(stat.S_IMODE(self.receipt_path.stat().st_mode), 0o600)

        second = MODULE.apply(self.plan_path, self.authorization_path)
        self.assertEqual(second["status"], "ALREADY_APPLIED")
        self.assertFalse(second["mutation_performed"])
        self.assertTrue(neighbor.exists())

    def test_complete_receipt_rejects_reappeared_target(self) -> None:
        plan = self.make_plan([self.first])
        self.make_authorization(plan)
        MODULE.apply(self.plan_path, self.authorization_path)
        self.first.write_bytes(b"replacement")
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "reappeared"):
            MODULE.apply(self.plan_path, self.authorization_path)
        self.assertEqual(self.first.read_bytes(), b"replacement")

    def test_applying_receipt_resumes_only_bound_remaining_targets(self) -> None:
        plan = self.make_plan()
        authorization = self.make_authorization(plan)
        plan_sha = hashlib.sha256(self.plan_path.read_bytes()).hexdigest()
        authorization_sha = hashlib.sha256(self.authorization_path.read_bytes()).hexdigest()
        first_binding = plan["targets"][0]
        Path(first_binding["target_realpath"]).unlink()
        receipt = MODULE._receipt_base(
            plan, plan_sha, authorization_sha,
            authorization["idempotency_key"], "2026-07-20T00:02:00+00:00",
        )
        receipt["completed_targets"].append({
            "target_realpath": first_binding["target_realpath"],
            "sha256": first_binding["sha256"],
            "device": first_binding["device"],
            "inode": first_binding["inode"],
            "deleted_at": "2026-07-20T00:03:00+00:00",
        })
        MODULE._write_private_new(self.receipt_path, receipt)
        result = MODULE.apply(self.plan_path, self.authorization_path)
        self.assertEqual(result["status"], "APPLIED")
        self.assertFalse(self.first.exists())
        self.assertFalse(self.second.exists())

    def test_private_json_duplicate_keys_and_plan_mode_fail_closed(self) -> None:
        self.plan_path.write_text('{"a":1,"a":2}', encoding="utf-8")
        self.plan_path.chmod(0o600)
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "duplicate JSON key"):
            MODULE.preview(self.plan_path)
        self.plan_path.unlink()
        self.make_plan([self.first])
        self.plan_path.chmod(0o644)
        with self.assertRaisesRegex(MODULE.ResidueDeleteError, "mode-0600"):
            MODULE.preview(self.plan_path)
        self.assertTrue(self.first.exists())

    def test_cli_preview_and_apply_emit_structured_status(self) -> None:
        plan = self.make_plan([self.first])
        self.make_authorization(plan)
        self.assertEqual(
            MODULE.main(["preview", "--plan", str(self.plan_path)]), 0,
        )
        self.assertTrue(self.first.exists())
        self.assertEqual(
            MODULE.main([
                "apply", "--plan", str(self.plan_path),
                "--authorization", str(self.authorization_path),
            ]),
            0,
        )
        self.assertFalse(self.first.exists())


if __name__ == "__main__":
    unittest.main()
