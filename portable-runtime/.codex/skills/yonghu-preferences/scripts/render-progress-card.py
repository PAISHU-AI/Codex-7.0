#!/usr/bin/env python3
"""Render one immutable, compact PAISHU task-progress visualization fragment."""

from __future__ import annotations

import argparse
import html
import json
import os
import re
from pathlib import Path


SCHEMA = "paishu/progress-card/v1"
NAME_RE = re.compile(r"[a-z][a-z0-9-]{0,63}\Z")
TOKEN_RE = re.compile(r"\{\{([a-z_]+)\}\}")
FIELDS = {
    "schema", "task_title", "percent", "completed_nodes", "nodes", "status",
    "tone", "evidence", "next_action", "accepted", "estimate",
}
TONES = {"accent", "good", "warn"}


def short_text(value: object, field: str, limit: int) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be text")
    value = value.strip()
    if not value or len(value) > limit or any(ord(ch) < 32 for ch in value):
        raise ValueError(f"{field} must contain 1-{limit} printable characters")
    return value


def validate_state(data: object) -> dict:
    if not isinstance(data, dict) or set(data) != FIELDS:
        raise ValueError("state fields do not match paishu/progress-card/v1")
    if data["schema"] != SCHEMA:
        raise ValueError("unsupported progress-card schema")
    percent = data["percent"]
    completed = data["completed_nodes"]
    nodes = data["nodes"]
    if type(percent) is not int or not 0 <= percent <= 100:
        raise ValueError("percent must be an integer from 0 to 100")
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= 8:
        raise ValueError("nodes must contain 1-8 labels")
    nodes = [short_text(value, f"nodes[{index}]", 16) for index, value in enumerate(nodes)]
    if type(completed) is not int or not 0 <= completed <= len(nodes):
        raise ValueError("completed_nodes is outside the node list")
    if type(data["accepted"]) is not bool or type(data["estimate"]) is not bool:
        raise ValueError("accepted and estimate must be booleans")
    if completed == 0 and percent != 0:
        raise ValueError("progress needs a completed node")
    if completed > 0 and percent == 0:
        raise ValueError("a completed node needs nonzero progress")
    if percent == 100 and (not data["accepted"] or completed != len(nodes)):
        raise ValueError("100% requires every node complete and accepted delivery")
    if data["accepted"] and percent != 100:
        raise ValueError("accepted delivery must be 100%")
    tone = data["tone"]
    if not isinstance(tone, str) or tone not in TONES:
        raise ValueError("tone must be accent, good, or warn")
    if data["accepted"] and tone != "good":
        raise ValueError("accepted delivery must use the good status tone")
    return {
        "task_title": short_text(data["task_title"], "task_title", 64),
        "percent": percent,
        "completed_nodes": completed,
        "nodes": nodes,
        "status": short_text(data["status"], "status", 24),
        "tone": tone,
        "evidence": short_text(data["evidence"], "evidence", 160),
        "next_action": short_text(data["next_action"], "next_action", 160),
        "accepted": data["accepted"],
        "estimate": data["estimate"],
    }


def render_card(state: dict, template: str, name: str) -> str:
    if not NAME_RE.fullmatch(name):
        raise ValueError("name must be a lowercase ASCII slug")
    if "<script" in template.lower() or "<!doctype" in template.lower():
        raise ValueError("template must be a script-free HTML fragment")
    expected_tokens = {
        "root_id", "aria_label", "task_title", "tone", "status", "percent",
        "estimate_label", "completed_count", "total_count", "phase",
        "nodes_html", "evidence", "next_label", "next_action",
    }
    if set(TOKEN_RE.findall(template)) != expected_tokens:
        raise ValueError("template placeholders have drifted")
    escape = lambda value: html.escape(str(value), quote=True)
    count = state["completed_nodes"]
    nodes = state["nodes"]
    node_html = []
    for index, label in enumerate(nodes):
        attrs = []
        if index < count:
            attrs.append('data-done="true"')
        elif index == count:
            attrs.append('data-active="true"')
        if state["accepted"] and index == len(nodes) - 1:
            attrs.append('data-last="true"')
        attrs_text = " " + " ".join(attrs) if attrs else ""
        node_html.append(
            f'<div class="pp-node"{attrs_text}><div class="pp-node-line"></div>'
            f'<div class="pp-node-label">{escape(label)}</div></div>'
        )
    values = {
        "root_id": "paishu-progress-" + name,
        "aria_label": escape(state["task_title"] + "任务进度"),
        "task_title": escape(state["task_title"]),
        "tone": state["tone"],
        "status": escape(state["status"]),
        "percent": str(state["percent"]),
        "estimate_label": "本次任务进度 · 已验收" if state["accepted"] else (
            "本次任务进度 · 估算" if state["estimate"] else "本次任务进度 · 精确"
        ),
        "completed_count": str(count),
        "total_count": str(len(nodes)),
        "phase": "全部节点完成" if state["accepted"] else escape("下一节点：" + nodes[count] if count < len(nodes) else "等待验收"),
        "nodes_html": "\n        ".join(node_html),
        "evidence": escape(state["evidence"]),
        "next_label": "结果" if state["accepted"] else "接下来",
        "next_action": escape(state["next_action"]),
    }
    rendered = TOKEN_RE.sub(lambda match: values[match.group(1)], template)
    if len(rendered.encode("utf-8")) >= 1_000_000:
        raise ValueError("progress card exceeds visualization size limit")
    return rendered


def create_card(state_file: Path, output_dir: Path, name: str) -> Path:
    if not state_file.is_file() or state_file.is_symlink():
        raise ValueError("state file must be a regular non-symlink file")
    if not output_dir.is_absolute() or not output_dir.is_dir() or output_dir.is_symlink():
        raise ValueError("output_dir must be an existing absolute non-symlink directory")
    state = validate_state(json.loads(state_file.read_text(encoding="utf-8")))
    template_path = Path(__file__).resolve().parents[1] / "references/task-progress-card-template.html"
    if not template_path.is_file() or template_path.is_symlink():
        raise ValueError("canonical progress-card template is missing")
    card = render_card(state, template_path.read_text(encoding="utf-8"), name)
    target = output_dir / f"{name}.html"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    fd = os.open(target, flags, 0o644)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(card)
            handle.flush()
            os.fsync(handle.fileno())
    except BaseException:
        target.unlink(missing_ok=True)
        raise
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-file", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--name", required=True)
    args = parser.parse_args()
    try:
        path = create_card(args.state_file, args.output_dir, args.name)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
