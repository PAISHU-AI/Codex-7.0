from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "apply_portable_plan.py"
SPEC = importlib.util.spec_from_file_location("three_design_apply", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class PortablePlanHandlerTests(unittest.TestCase):
    def test_parent_symlink_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            real = root / "real"
            real.mkdir()
            (root / "link").symlink_to(real, target_is_directory=True)
            with self.assertRaises(MODULE.PlanError):
                MODULE.require_realpath_under(root / "link" / "target", root, leaf_may_be_absent=True)

    def test_source_binding_escape_is_rejected(self) -> None:
        row = {
            "kind": "skill-tree",
            "name": "logo-designer",
            "source": "../../outside",
            "target": "portable-runtime/.codex/skills/logo-designer",
        }
        with self.assertRaises(MODULE.PlanError):
            MODULE.expected_source(row)

    def test_partial_failure_reports_committed_target_and_no_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source_tree = root / "source-tree"
            source_tree.mkdir()
            (source_tree / "SKILL.md").write_text("x", encoding="utf-8")
            source_file = root / "post.json"
            source_file.write_text("new", encoding="utf-8")
            tree_target = root / "published-tree"
            file_target = root / "derived.json"
            file_target.write_text("old", encoding="utf-8")
            tree_row = {
                "kind": "skill-tree",
                "target": "tree",
                "acceptance_tree_sha256": MODULE.tree_hash(source_tree),
                "reviewed_tree_digest": MODULE.reviewed_tree_digest(source_tree),
            }
            file_row = {
                "kind": "derived-file",
                "target": "file",
                "pre_sha256": MODULE.sha_file(file_target),
                "pre_mode": MODULE.mode(file_target),
                "post_sha256": MODULE.sha_file(source_file),
                "post_mode": MODULE.mode(source_file),
            }
            targets = {"tree": tree_target, "file": file_target}
            sources = {"tree": source_tree, "file": source_file}
            def checked(value: str, **_: object) -> Path:
                return targets[value]
            def expected(row: dict) -> Path:
                return sources[row["target"]]
            def no_replace(source: Path, destination: Path) -> None:
                source.rename(destination)
            with mock.patch.object(MODULE, "checked_target", side_effect=checked), \
                 mock.patch.object(MODULE, "expected_source", side_effect=expected), \
                 mock.patch.object(MODULE, "check", return_value=None), \
                 mock.patch.object(MODULE, "publish_tree_no_replace", side_effect=no_replace), \
                 mock.patch.object(MODULE.os, "replace", side_effect=OSError("injected")):
                result = MODULE.apply({"targets":[tree_row, file_row]})
            self.assertEqual(result["status"], "partial_failure")
            self.assertEqual(result["committed_targets"], ["tree"])
            self.assertFalse(result["rollback_copy_created"])
            self.assertFalse(result["rollback_performed"])
            self.assertTrue(tree_target.is_dir())
            self.assertEqual(file_target.read_text(encoding="utf-8"), "old")


if __name__ == "__main__":
    unittest.main()
