#!/usr/bin/env python3
"""Create one immutable V7 title UI, optionally followed by a progress card."""

from __future__ import annotations

import argparse
import html
import importlib.util
import json
import os
import re
from pathlib import Path


SCHEMA = "paishu/v7-message/v1"
NAME_RE = re.compile(r"[a-z][a-z0-9-]{0,63}\Z")
TOKEN_RE = re.compile(r"\{\{([a-z_]+)\}\}")
ROOT = Path(__file__).resolve().parents[1]


def registered_roles() -> set[str]:
    path = ROOT / "user-skills/role-mesh-style.md"
    if not path.is_file() or path.is_symlink():
        raise ValueError("V7 Role Mesh source is missing")
    source = path.read_text(encoding="utf-8")
    marker = "| Role | Canonical full display | Dialogue title display | Role file |"
    if source.count(marker) != 1:
        raise ValueError("V7 Role Mesh table is unavailable")
    section = source.split(marker, 1)[1].split("\n## ", 1)[0]
    names: set[str] = set()
    for line in section.splitlines():
        if not line.startswith("|") or "---" in line:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 4:
            names.add(cells[2])
    if "刘亦菲" not in names or len(names) < 10:
        raise ValueError("V7 Role Mesh display set is incomplete")
    return names


def progress_module():
    path = ROOT / "scripts/render-progress-card.py"
    if not path.is_file() or path.is_symlink():
        raise ValueError("progress renderer is missing")
    spec = importlib.util.spec_from_file_location("paishu_progress_card", path)
    if spec is None or spec.loader is None:
        raise ValueError("progress renderer cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_state(data: object) -> dict:
    if not isinstance(data, dict) or set(data) != {"schema", "roles", "progress"}:
        raise ValueError("state fields do not match paishu/v7-message/v1")
    if data["schema"] != SCHEMA:
        raise ValueError("unsupported V7 message schema")
    roles = data["roles"]
    if not isinstance(roles, list) or not 1 <= len(roles) <= 6:
        raise ValueError("roles must contain 1-6 actual dialogue displays")
    allowed = registered_roles()
    if any(not isinstance(role, str) or role not in allowed for role in roles):
        raise ValueError("role is not a registered V7 dialogue display")
    if roles[0] != "刘亦菲" or len(set(roles)) != len(roles):
        raise ValueError("visible assistant must be first and roles must be unique")
    progress = data["progress"]
    if progress is not None:
        progress = progress_module().validate_state(progress)
    return {"roles": roles, "progress": progress}


def render_message(state: dict, name: str) -> str:
    if not NAME_RE.fullmatch(name):
        raise ValueError("name must be a lowercase ASCII slug")
    template_path = ROOT / "references/v7-title-bar-template.html"
    if not template_path.is_file() or template_path.is_symlink():
        raise ValueError("V7 title template is missing")
    template = template_path.read_text(encoding="utf-8")
    if "<script" in template.lower() or set(TOKEN_RE.findall(template)) != {"root_id", "aria_label", "roles_html"}:
        raise ValueError("V7 title template has drifted")
    roles = state["roles"]
    parts = []
    for index, role in enumerate(roles):
        if index:
            parts.append('<span class="pv7-sep" aria-hidden="true">×</span>')
        primary = ' data-primary="true"' if index == 0 else ""
        parts.append(f'<span class="pv7-role"{primary}>{html.escape(role, quote=True)}</span>')
    values = {
        "root_id": "paishu-v7-" + name,
        "aria_label": html.escape("V7.0 角色标题：" + "、".join(roles), quote=True),
        "roles_html": "".join(parts),
    }
    title = TOKEN_RE.sub(lambda match: values[match.group(1)], template)
    if state["progress"] is None:
        return title
    progress = progress_module()
    progress_template = (ROOT / "references/task-progress-card-template.html").read_text(encoding="utf-8")
    card = progress.render_card(state["progress"], progress_template, name)
    combined = title + '<div style="height:8px" aria-hidden="true"></div>\n' + card
    if len(combined.encode("utf-8")) >= 1_000_000:
        raise ValueError("V7 message visualization exceeds size limit")
    return combined


def create_message(state_file: Path, output_dir: Path, name: str) -> Path:
    if not state_file.is_file() or state_file.is_symlink():
        raise ValueError("state file must be a regular non-symlink file")
    if not output_dir.is_absolute() or not output_dir.is_dir() or output_dir.is_symlink():
        raise ValueError("output_dir must be an existing absolute non-symlink directory")
    state = validate_state(json.loads(state_file.read_text(encoding="utf-8")))
    rendered = render_message(state, name)
    target = output_dir / f"{name}.html"
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(rendered)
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
        result = create_message(args.state_file, args.output_dir, args.name)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
