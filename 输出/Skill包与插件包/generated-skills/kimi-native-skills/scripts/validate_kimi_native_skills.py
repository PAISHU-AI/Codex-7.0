#!/usr/bin/env python3
"""Validate the PAISHU Kimi-native skills package."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


NAME_RE = re.compile(r"^[a-z0-9-]{1,64}$")
REFERENCE_RE = re.compile(r"\]\((references/[^)]+)\)")
FORBIDDEN_CLAIMS = (
    "kimi owns final",
    "kimi writes final",
    "write final html",
    "write final pptx",
    "write final pdf",
    "read local files directly",
    "send secrets",
    "send credentials",
    "send raw private corpus",
)


def fail(message: str) -> None:
    raise SystemExit(json.dumps({"ok": False, "error": message}, indent=2))


def extract_frontmatter(text: str, path: Path) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        fail(f"{path}: missing YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        fail(f"{path}: unterminated YAML frontmatter")
    raw = text[4:end]
    body = text[end + 5 :]
    fields: dict[str, str] = {}
    current_key: str | None = None
    for line in raw.splitlines():
        if not line.strip():
            continue
        if line.startswith("  ") and current_key:
            continue
        if ":" not in line:
            fail(f"{path}: invalid frontmatter line {line!r}")
        key, value = line.split(":", 1)
        current_key = key.strip()
        fields[current_key] = value.strip()
    return fields, body


def validate_skill(skill_dir: Path) -> dict[str, str]:
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        fail(f"{skill_dir}: missing SKILL.md")
    text = skill_file.read_text(encoding="utf-8")
    fields, body = extract_frontmatter(text, skill_file)
    name = fields.get("name") or skill_dir.name
    if name != skill_dir.name:
        fail(f"{skill_file}: frontmatter name must match directory name")
    if not NAME_RE.fullmatch(name):
        fail(f"{skill_file}: invalid skill name {name!r}")
    description = fields.get("description", "")
    if not description or len(description) > 1024:
        fail(f"{skill_file}: description must be 1-1024 characters")
    if not fields.get("license"):
        fail(f"{skill_file}: missing license")
    if not fields.get("compatibility"):
        fail(f"{skill_file}: missing compatibility")
    if text.count("\n") > 500:
        fail(f"{skill_file}: SKILL.md exceeds 500 lines")
    lowered = text.casefold()
    for claim in FORBIDDEN_CLAIMS:
        if claim in lowered:
            fail(f"{skill_file}: forbidden claim {claim!r}")
    if "codex" not in lowered:
        fail(f"{skill_file}: missing Codex ownership boundary")
    for rel in REFERENCE_RE.findall(body):
        ref_path = skill_dir / rel
        if not ref_path.is_file():
            fail(f"{skill_file}: missing referenced file {rel}")
    return {"name": name, "description": description}


def main(argv: list[str]) -> int:
    root = Path(argv[1]).expanduser().resolve() if len(argv) > 1 else Path.cwd()
    if not root.is_dir():
        fail(f"{root}: not a directory")
    expected = {
        "paishu-kimi-carrier-draft",
        "paishu-kimi-prompt-envelope",
        "paishu-kimi-motion-visual",
    }
    found = {
        path.name
        for path in root.iterdir()
        if path.is_dir() and (path / "SKILL.md").is_file()
    }
    missing = sorted(expected - found)
    extra = sorted(found - expected)
    if missing or extra:
        fail(f"unexpected skill set; missing={missing}, extra={extra}")
    skills = [validate_skill(root / name) for name in sorted(expected)]
    manifest = root / "MANIFEST.json"
    if not manifest.is_file():
        fail("missing MANIFEST.json")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("load_with") != "kimi --skills-dir <this-directory>":
        fail("MANIFEST.json has wrong load_with")
    evals = root / "evals" / "kimi-native-skill-cases.json"
    if not evals.is_file():
        fail("missing eval cases")
    print(json.dumps({"ok": True, "root": str(root), "skills": skills}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
