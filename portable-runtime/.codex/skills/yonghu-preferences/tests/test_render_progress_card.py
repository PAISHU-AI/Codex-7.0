"""Focused contract tests for the synchronous progress-card renderer."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/render-progress-card.py"
SPEC = importlib.util.spec_from_file_location("render_progress_card", SCRIPT)
assert SPEC and SPEC.loader
renderer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(renderer)


def state(**changes):
    value = {
        "schema": "paishu/progress-card/v1",
        "task_title": "夜游珠江 · 文章写作",
        "percent": 35,
        "completed_nodes": 2,
        "nodes": ["检索资料", "核验来源", "撰写文章", "校验", "交付"],
        "status": "来源已核验",
        "tone": "accent",
        "evidence": "广州文旅局原文已读",
        "next_action": "开始写约 1000 字",
        "accepted": False,
        "estimate": True,
    }
    value.update(changes)
    return value


class ProgressCardTests(unittest.TestCase):
    def test_opening_card_starts_at_zero_without_fake_node_completion(self):
        approved = renderer.validate_state(state(
            percent=0, completed_nodes=0, status="任务已开启",
            evidence="已确定任务范围与节点", next_action="开始检索资料",
        ))
        template = (SCRIPT.parents[1] / "references/task-progress-card-template.html").read_text()
        card = renderer.render_card(approved, template, "opening-card")
        self.assertIn('aria-valuenow="0"', card)
        self.assertIn("0 / 5 节点已完成", card)
        self.assertIn('data-active="true"', card)
        self.assertEqual(card.count('<div class="pp-node" data-done="true"'), 0)

    def test_render_node_card_uses_approved_appearance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "status.json"
            source.write_text(json.dumps(state(), ensure_ascii=False), encoding="utf-8")
            target = renderer.create_card(source, root, "article-node-2")
            text = target.read_text(encoding="utf-8")
            self.assertTrue(text.startswith('<div id="paishu-progress-article-node-2"'))
            self.assertIn("#CC7D5E", text)
            self.assertIn('aria-valuenow="35"', text)
            self.assertIn('style="width:35%"', text)
            self.assertIn("2 / 5 节点已完成", text)
            self.assertIn("本次任务进度 · 估算", text)
            self.assertNotIn("<script", text)
            self.assertNotIn("setInterval", text)
            self.assertNotIn("setTimeout", text)
            self.assertNotIn("{{", text)
            with self.assertRaises(FileExistsError):
                renderer.create_card(source, root, "article-node-2")

    def test_escape_untrusted_status_text(self):
        approved = renderer.validate_state(state(
            task_title="<img src=x onerror=alert(1)>",
            evidence="source <script>alert(1)</script>",
        ))
        template = (SCRIPT.parents[1] / "references/task-progress-card-template.html").read_text()
        text = renderer.render_card(approved, template, "safe-card")
        self.assertIn("&lt;img src=x onerror=alert(1)&gt;", text)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", text)
        self.assertNotIn("<script>", text)

    def test_reject_false_completion_and_invalid_inputs(self):
        for bad in (
            state(percent=100),
            state(percent=100, accepted=True),
            state(percent=90, accepted=True, completed_nodes=5),
            state(percent=True),
            state(nodes=[]),
            state(tone="unexpected"),
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    renderer.validate_state(bad)

    def test_accepted_delivery_has_100_percent_and_all_nodes(self):
        approved = renderer.validate_state(state(
            percent=100, completed_nodes=5, accepted=True,
            tone="good", status="已交付", next_action="本次任务结束",
        ))
        template = (SCRIPT.parents[1] / "references/task-progress-card-template.html").read_text()
        text = renderer.render_card(approved, template, "final-card")
        self.assertIn("5 / 5 节点已完成", text)
        self.assertIn("本次任务进度 · 已验收", text)
        self.assertIn('data-last="true"', text)


if __name__ == "__main__":
    unittest.main()
