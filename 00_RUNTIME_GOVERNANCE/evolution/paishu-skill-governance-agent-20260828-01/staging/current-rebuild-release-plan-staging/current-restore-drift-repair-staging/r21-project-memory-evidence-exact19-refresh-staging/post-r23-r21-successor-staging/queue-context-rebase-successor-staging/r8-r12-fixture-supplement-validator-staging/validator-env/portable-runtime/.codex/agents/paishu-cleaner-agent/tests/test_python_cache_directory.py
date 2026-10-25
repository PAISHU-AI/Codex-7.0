from __future__ import annotations

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "python_cache_directory.py"
spec = importlib.util.spec_from_file_location("python_cache_candidate", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(module)


def closed(_path: str):
    return {"status": "closed"}


class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "job.py"
        self.source.write_text("print('ok')\n")
        self.cache = self.root / "__pycache__"
        self.cache.mkdir()
        self.pyc = self.cache / "job.cpython-314.pyc"
        self.pyc.write_bytes(b"bytecode")

    def plan(self):
        return module.inspect_cache(str(self.cache), supported_tags={"cpython-314"}, open_checker=closed)

    def approval(self, plan, receipt="receipt-1"):
        return {"approved": True, "item_id": plan["item_id"], "target": plan["target"],
                "plan_sha256": plan["plan_sha256"], "receipt_id": receipt}

    def test_supported_tag_and_source_is_p1_not_p0(self):
        plan = self.plan()
        self.assertEqual(plan["priority"], "P1")
        self.assertFalse(plan["batch_authority"])
        self.assertEqual(plan["source_bindings"][0]["source"], str(self.source))

    def test_unknown_pyc_blocks(self):
        self.pyc.rename(self.cache / "mystery.pyc")
        with self.assertRaisesRegex(module.PythonCacheSafetyError, "unknown_cache_entry"):
            self.plan()

    def test_unsupported_tag_blocks_without_explicit_proof(self):
        self.pyc.rename(self.cache / "job.cpython-999.pyc")
        with self.assertRaisesRegex(module.PythonCacheSafetyError, "unsupported_cache_tag"):
            self.plan()

    def test_explicit_regeneration_allows_supported_exception(self):
        moved = self.cache / "job.cpython-999.pyc"
        self.pyc.rename(moved)
        plan = module.inspect_cache(str(self.cache), supported_tags={"cpython-314"}, open_checker=closed,
                                    explicit_regeneration={moved.name: "approved-interpreter-proof"})
        self.assertEqual(plan["priority"], "P1")

    def test_symlink_blocks(self):
        (self.cache / "linked.cpython-314.pyc").symlink_to(self.pyc)
        with self.assertRaisesRegex(module.PythonCacheSafetyError, "symlink_in_tree"):
            self.plan()

    def test_hardlink_blocks(self):
        os.link(self.pyc, self.cache / "copy.cpython-314.pyc")
        with self.assertRaisesRegex(module.PythonCacheSafetyError, "hardlink_in_tree"):
            self.plan()

    def test_open_blocks(self):
        def checker(path: str):
            return {"status": "open" if path.endswith(".pyc") else "closed"}
        with self.assertRaisesRegex(module.PythonCacheSafetyError, "open_entry"):
            module.inspect_cache(str(self.cache), supported_tags={"cpython-314"}, open_checker=checker)

    def test_pre_rename_race_blocks(self):
        plan = self.plan()
        self.pyc.write_bytes(b"changed")
        with self.assertRaisesRegex(module.PythonCacheSafetyError, "pre_rename_tree_drift"):
            module.apply_exact(plan, self.approval(plan), mutation_authority=True,
                               replayed_receipt_ids=set(), open_checker=closed)

    def test_post_rename_drift_restores(self):
        plan = self.plan()
        def mutate(_original, quarantine):
            (quarantine / self.pyc.name).write_bytes(b"changed")
        receipt = module.apply_exact(plan, self.approval(plan), mutation_authority=True,
                                     replayed_receipt_ids=set(), open_checker=closed,
                                     after_rename_hook=mutate)
        self.assertEqual(receipt["status"], "blocked")
        self.assertIn("restored", receipt["reason"])
        self.assertTrue(self.cache.exists())

    def test_restore_conflict_preserves_quarantine(self):
        plan = self.plan()
        def mutate(original, quarantine):
            (quarantine / self.pyc.name).write_bytes(b"changed")
            original.mkdir()
        receipt = module.apply_exact(plan, self.approval(plan), mutation_authority=True,
                                     replayed_receipt_ids=set(), open_checker=closed,
                                     after_rename_hook=mutate)
        self.assertEqual(receipt["status"], "blocked")
        self.assertIn("restore_conflict", receipt["reason"])
        self.assertTrue(Path(receipt["quarantine_path"]).exists())

    def test_partial_failure_preserves_quarantine_and_receipt(self):
        second_source = self.root / "two.py"
        second_source.write_text("x=2\n")
        (self.cache / "two.cpython-314.pyc").write_bytes(b"two")
        plan = self.plan()
        calls = 0
        def fail_second(path: Path):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("fixture")
            path.unlink()
        receipt = module.apply_exact(plan, self.approval(plan), mutation_authority=True,
                                     replayed_receipt_ids=set(), open_checker=closed,
                                     unlink_hook=fail_second)
        self.assertEqual(receipt["status"], "blocked")
        self.assertIn("partial_failure", receipt["reason"])
        self.assertTrue(Path(receipt["quarantine_path"]).exists())

    def test_exact_per_item_approval_required(self):
        plan = self.plan()
        bad = self.approval(plan)
        bad["target"] = str(self.root / "other")
        with self.assertRaisesRegex(module.PythonCacheSafetyError, "exact_item_approval_mismatch"):
            module.apply_exact(plan, bad, mutation_authority=True,
                               replayed_receipt_ids=set(), open_checker=closed)

    def test_receipt_and_replay(self):
        plan = self.plan()
        replay = set()
        receipt = module.apply_exact(plan, self.approval(plan), mutation_authority=True,
                                     replayed_receipt_ids=replay, open_checker=closed)
        self.assertEqual(receipt["status"], "succeeded")
        self.assertIn("receipt-1", replay)
        self.cache.mkdir()
        self.pyc.write_bytes(b"bytecode")
        with self.assertRaisesRegex(module.PythonCacheSafetyError, "receipt_replay"):
            module.apply_exact(self.plan(), self.approval(self.plan()), mutation_authority=True,
                               replayed_receipt_ids=replay, open_checker=closed)


if __name__ == "__main__":
    unittest.main()
