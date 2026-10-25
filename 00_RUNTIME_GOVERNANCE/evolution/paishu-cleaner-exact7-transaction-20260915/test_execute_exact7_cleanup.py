#!/usr/bin/env python3
"""Focused regression tests for the exact-seven transaction P0 path."""

from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parent
EXECUTOR = ROOT / "execute_exact7_cleanup.py"
ENGINE = Path(
    "/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/"
    "paishu-cleaner-agent/scripts/cleanup_engine.py"
)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class ExactP0TransactionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.executor = load("exact7_executor_test", EXECUTOR)
        cls.engine = load("exact7_engine_test", ENGINE)

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    @staticmethod
    def closed(_path: str) -> dict[str, str]:
        return {"status": "closed", "method": "unit_test"}

    def report(self, paths: list[Path]):
        for path in paths:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"finder-metadata")
        report, _ = self.engine.scan_roots(
            [str(self.root)],
            open_checker=self.closed,
            run_id="exact7-p0-test",
            session_id="exact7-p0-session",
            batch_id="exact7-p0-batch",
        )
        self.assertEqual(len(report["p0_plan"]["fixed_targets"]), len(paths))
        return report

    def test_positive_deletes_only_exact_p0_files(self) -> None:
        first = self.root / ".DS_Store"
        second = self.root / "nested/.DS_Store"
        unrelated = self.root / "keep.txt"
        report = self.report([first, second])
        unrelated.write_bytes(b"keep")
        with mock.patch.object(self.engine, "_default_open_checker", self.closed):
            receipt = self.executor.apply_p0_with_retained_ancestors(
                self.engine, report
            )
        self.assertEqual(receipt["status"], "complete")
        self.assertFalse(first.exists())
        self.assertFalse(second.exists())
        self.assertEqual(unrelated.read_bytes(), b"keep")
        self.assertFalse(list(self.root.rglob(".paishu-cleaner-txn-*")))

    def test_second_target_failure_records_deleted_prefix(self) -> None:
        first = self.root / "a/.DS_Store"
        second = self.root / "b/.DS_Store"
        report = self.report([first, second])
        original = self.executor.os.rename
        calls = 0

        def fail_second(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise PermissionError("injected")
            return original(*args, **kwargs)

        with (
            mock.patch.object(self.engine, "_default_open_checker", self.closed),
            mock.patch.object(self.executor.os, "rename", side_effect=fail_second),
        ):
            receipt = self.executor.apply_p0_with_retained_ancestors(
                self.engine, report
            )
        self.assertEqual(receipt["status"], "partial")
        self.assertTrue(receipt["writes_performed"])
        self.assertEqual(len(receipt["deleted"]), 1)
        self.assertFalse(Path(receipt["deleted"][0]["path"]).exists())
        self.assertTrue(any(path.exists() for path in (first, second)))

    def test_post_unlink_observation_failure_still_records_committed_delete(self) -> None:
        target = self.root / ".DS_Store"
        report = self.report([target])
        original = self.executor.os.stat
        original_unlink = self.executor.os.unlink
        unlinked = False

        def mark_unlink(*args, **kwargs):
            nonlocal unlinked
            result = original_unlink(*args, **kwargs)
            unlinked = True
            return result

        def fail_postcheck(path, *args, **kwargs):
            if (
                unlinked
                and isinstance(path, str)
                and path.startswith(".paishu-cleaner-txn-")
            ):
                raise PermissionError("injected-post-unlink-observation")
            return original(path, *args, **kwargs)

        class OsProxy:
            stat = staticmethod(fail_postcheck)
            unlink = staticmethod(mark_unlink)

            def __getattr__(self, name):
                return getattr(os, name)

        with (
            mock.patch.object(self.engine, "_default_open_checker", self.closed),
            mock.patch.object(self.executor, "os", OsProxy()),
        ):
            receipt = self.executor.apply_p0_with_retained_ancestors(
                self.engine, report
            )
        self.assertEqual(receipt["status"], "partial")
        self.assertTrue(receipt["writes_performed"])
        self.assertEqual(len(receipt["deleted"]), 1)
        self.assertFalse(target.exists())

    def test_restore_failure_records_isolated_quarantine(self) -> None:
        target = self.root / ".DS_Store"
        report = self.report([target])
        original = self.executor.os.rename
        calls = 0

        def fail_restore(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise PermissionError("injected-restore-failure")
            return original(*args, **kwargs)

        with (
            mock.patch.object(self.engine, "_default_open_checker", self.closed),
            mock.patch.object(
                self.executor,
                "verify_retained_ancestor_bindings",
                side_effect=self.executor.TransactionError("injected-binding-failure"),
            ),
            mock.patch.object(self.executor.os, "rename", side_effect=fail_restore),
        ):
            receipt = self.executor.apply_p0_with_retained_ancestors(
                self.engine, report
            )
        self.assertEqual(receipt["status"], "blocked")
        self.assertTrue(receipt["writes_performed"])
        self.assertFalse(target.exists())
        self.assertEqual(len(list(self.root.glob(".paishu-cleaner-txn-*"))), 1)
        outcome = receipt["mutation_outcomes"][-1]
        self.assertEqual(outcome["transaction_state"], "isolated_preserved")
        self.assertEqual(outcome["restore_error_class"], "PermissionError")
        self.assertIsNotNone(outcome["quarantine_path"])

    def test_quarantined_content_drift_blocks_unlink(self) -> None:
        target = self.root / ".DS_Store"
        report = self.report([target])
        expected_size = target.stat().st_size
        original = self.executor.os.rename
        mutated = False

        def mutate_after_quarantine(*args, **kwargs):
            nonlocal mutated
            result = original(*args, **kwargs)
            destination = args[1]
            if (
                not mutated
                and isinstance(destination, str)
                and destination.startswith(".paishu-cleaner-txn-")
            ):
                descriptor = os.open(
                    destination,
                    os.O_WRONLY,
                    dir_fd=kwargs["dst_dir_fd"],
                )
                try:
                    os.write(descriptor, b"x" * expected_size)
                    os.fsync(descriptor)
                finally:
                    os.close(descriptor)
                mutated = True
            return result

        with (
            mock.patch.object(self.engine, "_default_open_checker", self.closed),
            mock.patch.object(
                self.executor.os, "rename", side_effect=mutate_after_quarantine
            ),
        ):
            receipt = self.executor.apply_p0_with_retained_ancestors(
                self.engine, report
            )
        self.assertTrue(mutated)
        self.assertEqual(receipt["status"], "blocked")
        self.assertEqual(receipt["deleted"], [])
        self.assertTrue(target.exists())

    def test_pycache_post_unlink_warning_preserves_committed_prefix(self) -> None:
        cache = self.root / "pkg/__pycache__"
        cache.mkdir(parents=True)
        bytecode = cache / "a.cpython-314.pyc"
        bytecode.write_bytes(b"bytecode")
        report, _ = self.engine.scan_roots(
            [str(self.root)],
            open_checker=self.closed,
            run_id="exact7-pycache-test",
            session_id="exact7-pycache-session",
            batch_id="exact7-pycache-batch",
        )
        plan = self.engine.freeze_approved_pycache_plan(
            report,
            approved_roots=[str(self.root)],
            file_paths=[str(bytecode)],
            directory_paths=[str(cache)],
            open_checker=self.closed,
        )
        original_stat = self.executor.os.stat
        original_unlink = self.executor.os.unlink
        unlinked = False
        postcheck_failed = False

        def mark_unlink(*args, **kwargs):
            nonlocal unlinked
            result = original_unlink(*args, **kwargs)
            unlinked = True
            return result

        def fail_file_postcheck(path, *args, **kwargs):
            nonlocal postcheck_failed
            if (
                unlinked
                and not postcheck_failed
                and isinstance(path, str)
                and path.startswith(".paishu-cleaner-txn-")
            ):
                postcheck_failed = True
                raise PermissionError("injected-pycache-postcheck")
            return original_stat(path, *args, **kwargs)

        class OsProxy:
            stat = staticmethod(fail_file_postcheck)
            unlink = staticmethod(mark_unlink)

            def __getattr__(self, name):
                return getattr(os, name)

        with (
            mock.patch.object(self.engine, "_default_open_checker", self.closed),
            mock.patch.object(self.executor, "os", OsProxy()),
        ):
            receipt = self.executor.apply_pycache_with_committed_journal(
                self.engine, report, plan
            )
        self.assertEqual(receipt["status"], "complete")
        self.assertEqual(receipt["completed_targets"], plan["target_order"])
        self.assertTrue(receipt["writes_performed"])
        self.assertFalse(bytecode.exists())
        self.assertFalse(cache.exists())
        self.assertEqual(len(receipt["postcheck_warnings"]), 1)

    def test_pycache_file_name_rebind_does_not_delete_replacement(self) -> None:
        cache = self.root / "pkg/__pycache__"
        cache.mkdir(parents=True)
        bytecode = cache / "a.cpython-314.pyc"
        bytecode.write_bytes(b"approved-bytecode")
        report, _ = self.engine.scan_roots(
            [str(self.root)], open_checker=self.closed
        )
        plan = self.engine.freeze_approved_pycache_plan(
            report,
            approved_roots=[str(self.root)],
            file_paths=[str(bytecode)],
            directory_paths=[str(cache)],
            open_checker=self.closed,
        )
        original_rename = os.rename
        attacked = False
        held_name = "approved-held.pyc"

        def rebind_file(src, dst, *args, **kwargs):
            nonlocal attacked
            if not attacked and src == bytecode.name:
                attacked = True
                parent_fd = kwargs["src_dir_fd"]
                original_rename(src, held_name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
                descriptor = os.open(src, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=parent_fd)
                try:
                    os.write(descriptor, b"unapproved-replacement")
                finally:
                    os.close(descriptor)
            return original_rename(src, dst, *args, **kwargs)

        class OsProxy:
            rename = staticmethod(rebind_file)

            def __getattr__(self, name):
                return getattr(os, name)

        with (
            mock.patch.object(self.engine, "_default_open_checker", self.closed),
            mock.patch.object(self.executor, "os", OsProxy()),
        ):
            receipt = self.executor.apply_pycache_with_committed_journal(
                self.engine, report, plan
            )
        self.assertTrue(attacked)
        self.assertEqual(receipt["status"], "blocked")
        self.assertTrue(bytecode.exists())
        self.assertTrue((cache / held_name).exists())
        self.assertEqual(receipt["deleted_files"], [])

    def test_pycache_directory_name_rebind_does_not_delete_replacement(self) -> None:
        cache = self.root / "pkg/__pycache__"
        cache.mkdir(parents=True)
        bytecode = cache / "a.cpython-314.pyc"
        bytecode.write_bytes(b"approved-bytecode")
        report, _ = self.engine.scan_roots(
            [str(self.root)], open_checker=self.closed
        )
        plan = self.engine.freeze_approved_pycache_plan(
            report,
            approved_roots=[str(self.root)],
            file_paths=[str(bytecode)],
            directory_paths=[str(cache)],
            open_checker=self.closed,
        )
        original_rename = os.rename
        attacked = False
        held_name = "__pycache__-approved-held"

        def rebind_directory(src, dst, *args, **kwargs):
            nonlocal attacked
            if not attacked and src == cache.name:
                attacked = True
                parent_fd = kwargs["src_dir_fd"]
                original_rename(src, held_name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
                os.mkdir(src, 0o700, dir_fd=parent_fd)
            return original_rename(src, dst, *args, **kwargs)

        class OsProxy:
            rename = staticmethod(rebind_directory)

            def __getattr__(self, name):
                return getattr(os, name)

        with (
            mock.patch.object(self.engine, "_default_open_checker", self.closed),
            mock.patch.object(self.executor, "os", OsProxy()),
        ):
            receipt = self.executor.apply_pycache_with_committed_journal(
                self.engine, report, plan
            )
        self.assertTrue(attacked)
        self.assertEqual(receipt["status"], "partial_failure")
        self.assertTrue(cache.exists())
        self.assertTrue((cache.parent / held_name).exists())
        self.assertEqual(len(receipt["deleted_files"]), 1)
        self.assertEqual(receipt["removed_directories"], [])

    def test_ancestor_rebind_blocks_unlink_and_restores_quarantine(self) -> None:
        target = self.root / "nested/.DS_Store"
        report = self.report([target])
        moved = self.root.parent / f"{self.root.name}-moved"
        replacement = self.root.parent / f"{self.root.name}-replacement"
        replacement.mkdir()
        self.addCleanup(lambda: self.root.is_symlink() and self.root.unlink())
        self.addCleanup(lambda: moved.exists() and not moved.is_symlink() and __import__("shutil").rmtree(moved))
        self.addCleanup(lambda: replacement.exists() and __import__("shutil").rmtree(replacement))
        original = self.executor.os.rename
        attacked = False

        def rebind_before_target_rename(*args, **kwargs):
            nonlocal attacked
            if not attacked and kwargs.get("src_dir_fd") is not None:
                attacked = True
                original(self.root, moved)
                self.root.symlink_to(replacement, target_is_directory=True)
            return original(*args, **kwargs)

        with (
            mock.patch.object(self.engine, "_default_open_checker", self.closed),
            mock.patch.object(
                self.executor.os, "rename", side_effect=rebind_before_target_rename
            ),
        ):
            receipt = self.executor.apply_p0_with_retained_ancestors(
                self.engine, report
            )
        self.assertEqual(receipt["status"], "blocked")
        self.assertFalse(list(replacement.rglob(".paishu-cleaner-txn-*")))
        self.assertTrue((moved / "nested/.DS_Store").exists())


if __name__ == "__main__":
    unittest.main()
