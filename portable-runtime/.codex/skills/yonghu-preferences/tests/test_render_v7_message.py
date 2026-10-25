"""Focused checks for the screenshot-matched V7 title UI."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/render-v7-message.py"
SPEC = importlib.util.spec_from_file_location("render_v7_message", SCRIPT)
assert SPEC and SPEC.loader
renderer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(renderer)


def state(progress=None, roles=None):
    return {
        "schema": "paishu/v7-message/v1",
        "roles": roles or ["刘亦菲", "编排专家彼得", "设计专家唐"],
        "progress": progress,
    }


def start_progress():
    return {
        "schema": "paishu/progress-card/v1",
        "task_title": "标题栏 UI 验证",
        "percent": 0,
        "completed_nodes": 0,
        "nodes": ["核对样式", "实现", "验证"],
        "status": "已开启",
        "tone": "accent",
        "evidence": "任务范围已确定",
        "next_action": "核对样式",
        "accepted": False,
        "estimate": True,
    }


class V7MessageTests(unittest.TestCase):
    def test_title_only_matches_compact_reference_structure(self):
        approved = renderer.validate_state(state())
        content = renderer.render_message(approved, "title-only")
        self.assertIn('class="pv7-bar"', content)
        self.assertIn('class="pv7-avatar"', content)
        self.assertIn('class="pv7-version">v7.0', content)
        self.assertIn("#CC7D5E", content)
        self.assertIn("light-dark(", content)
        self.assertIn("刘亦菲", content)
        self.assertIn("编排专家彼得", content)
        self.assertIn("设计专家唐", content)
        self.assertEqual(content.count('class="pv7-sep"'), 2)
        self.assertNotIn('class="pp-root"', content)
        self.assertNotIn("<script", content)
        self.assertNotIn("{{", content)

    def test_title_and_progress_share_one_snapshot(self):
        approved = renderer.validate_state(state(progress=start_progress()))
        content = renderer.render_message(approved, "combined")
        self.assertEqual(content.count('class="pv7-root"'), 1)
        self.assertEqual(content.count('class="pp-root"'), 1)
        self.assertIn('aria-valuenow="0"', content)
        self.assertIn("0 / 3 节点已完成", content)
        self.assertLess(content.index('class="pv7-bar"'), content.index('class="pp-root"'))

    def test_unregistered_or_duplicate_roles_fail_closed(self):
        for roles in (["设计专家唐"], ["刘亦菲", "刘亦菲"], ["刘亦菲", "<script>alert(1)</script>"]):
            with self.subTest(roles=roles), self.assertRaises(ValueError):
                renderer.validate_state(state(roles=roles))

    def test_create_only_and_state_validation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "state.json"
            source.write_text(json.dumps(state(), ensure_ascii=False), encoding="utf-8")
            target = renderer.create_message(source, root, "verified-title")
            self.assertTrue(target.is_file())
            with self.assertRaises(FileExistsError):
                renderer.create_message(source, root, "verified-title")
            source.write_text(json.dumps(state(progress={"schema": "wrong"}), ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(ValueError):
                renderer.create_message(source, root, "invalid-progress")


if __name__ == "__main__":
    unittest.main()
