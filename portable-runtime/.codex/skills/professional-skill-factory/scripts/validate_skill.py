#!/usr/bin/env python3
"""Read-only checks for the factory's conservative portable-skill profile.

Not an official validator, full Markdown parser, security scanner, or model eval.
Does not import/execute target scripts, access the network, or modify the skill.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
from pathlib import Path
import re
import sys
from typing import Any
import unicodedata
from urllib.parse import unquote, urlsplit

try:
    import yaml
except ImportError:
    print("Missing dependency: PyYAML 6.x. Install the bundled requirements.txt in an authorized environment.", file=sys.stderr)
    raise SystemExit(2)

# Local guardrails against accidentally packaging a repository or large dataset.
# These are NOT platform upload limits or requirements of the Agent Skills spec.
MAX_FILES = 1000
MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_TOTAL_BYTES = 50 * 1024 * 1024
MAX_FRONTMATTER_BYTES = 32 * 1024
NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
KNOWN_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
EXCLUDED_DIRS = {"__pycache__", "node_modules", "venv", "dist", "build"}
EXCLUDED_NAMES = {"credentials.json", "secrets.json", "id_rsa", "id_ed25519"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".zip", ".skill", ".pem", ".key", ".p12", ".pfx"}
TEXT_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".py"}
LINK_RE = re.compile(r"\[[^\]\n]+\]\(([^)\n]+)\)")


class UniqueKeyLoader(yaml.SafeLoader):
    """Safe YAML construction with duplicate mapping-key rejection."""


def _unique_mapping(loader: UniqueKeyLoader, node: Any, deep: bool = False) -> dict:
    loader.flatten_mapping(node)
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            repeated = key in result
        except TypeError as exc:
            raise yaml.constructor.ConstructorError(None, None, "Mapping key must be hashable", key_node.start_mark) from exc
        if repeated:
            raise yaml.constructor.ConstructorError(None, None, f"Duplicate key: {key!r}", key_node.start_mark)
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping)


def _excluded(path: Path, is_dir: bool) -> bool:
    name = path.name.lower()
    return (name.startswith(".") or name in EXCLUDED_NAMES
            or (is_dir and name in EXCLUDED_DIRS)
            or (not is_dir and path.suffix.lower() in EXCLUDED_SUFFIXES))


def collect_files(root: Path) -> tuple[list[Path], list[str], list[str]]:
    """List only regular included files; never follow symlinks."""
    files: list[Path] = []
    excluded: list[str] = []
    errors: list[str] = []
    seen: dict[str, str] = {}
    total = 0

    def register(path: Path) -> None:
        rel = path.relative_to(root).as_posix()
        key = unicodedata.normalize("NFC", rel).casefold()
        if key in seen and seen[key] != rel:
            errors.append(f"Case/Unicode-normalization path collision: {seen[key]} and {rel}")
        seen[key] = rel
        if "\\" in rel or ":" in rel or any(ord(c) < 32 for c in rel):
            errors.append(f"Non-portable path characters: {rel!r}")

    def on_error(exc: OSError) -> None:
        errors.append(f"Unable to read directory: {exc}")

    for current, dirs, names in os.walk(root, followlinks=False, onerror=on_error):
        current_path = Path(current)
        kept = []
        for name in sorted(dirs):
            path = current_path / name
            rel = path.relative_to(root).as_posix()
            if path.is_symlink():
                errors.append(f"Symbolic link not allowed in delivery: {rel}")
            elif _excluded(path, True):
                excluded.append(rel + "/")
            else:
                register(path)
                kept.append(name)
        dirs[:] = kept
        for name in sorted(names):
            path = current_path / name
            rel = path.relative_to(root).as_posix()
            if path.is_symlink():
                errors.append(f"Symbolic link not allowed in delivery: {rel}")
                continue
            if _excluded(path, False):
                excluded.append(rel)
                continue
            register(path)
            try:
                if not path.is_file():
                    errors.append(f"Non-regular file not allowed: {rel}")
                    continue
                size = path.stat().st_size
            except OSError as exc:
                errors.append(f"Unable to inspect {rel}: {exc}")
                continue
            total += size
            if size > MAX_FILE_BYTES:
                errors.append(f"File exceeds local {MAX_FILE_BYTES}-byte limit: {rel}")
            files.append(path)
            if len(files) > MAX_FILES or total > MAX_TOTAL_BYTES:
                errors.append("Local file-count or total-byte limit exceeded; narrow the source directory")
                return files, sorted(excluded), errors
    return sorted(files), sorted(excluded), errors


def _without_fences(text: str) -> str:
    output = []
    marker = None
    width = 0
    for line in text.splitlines():
        stripped = line.lstrip()
        fence = re.match(r"(`{3,}|~{3,})", stripped)
        if fence:
            run = fence.group(1)
            if marker is None:
                marker, width = run[0], len(run)
                continue
            if run[0] == marker and len(run) >= width and not stripped[len(run):].strip():
                marker = None
                continue
        if marker is None:
            output.append(line)
    return "\n".join(output)


def validate_skill(directory: str | Path) -> dict[str, Any]:
    supplied = Path(directory).expanduser()
    root = supplied.resolve()
    report: dict[str, Any] = {
        "validator": "professional-skill-factory/local-profile-v1",
        "root": str(root), "ok": False, "errors": [], "warnings": [],
        "files": [], "excluded": [],
        "scope": "Frontmatter, included files, SKILL.md inline Markdown links, JSON/YAML and Python syntax; no target-code execution",
        "not_checked": ["LLM behavior", "host import", "domain correctness", "complete secret/malware detection", "full Markdown/dynamic link resolution"],
    }
    errors = report["errors"]
    warnings = report["warnings"]
    if supplied.is_symlink() or not root.is_dir():
        errors.append("Skill root must be an existing real directory, not a symbolic link")
        return report
    files, excluded, file_errors = collect_files(root)
    report["files"] = [p.relative_to(root).as_posix() for p in files]
    report["excluded"] = excluded
    errors.extend(file_errors)
    if excluded:
        warnings.append("Local/cache/secret-named/archive paths are excluded; inspect the excluded list before distribution")
    skill = root / "SKILL.md"
    if skill not in files:
        errors.append("Missing regular SKILL.md at the skill root (case-sensitive)")
        return report
    if file_errors:
        return report  # Do not read unsafe or oversized included files.
    try:
        text = skill.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        errors.append(f"SKILL.md cannot be read as UTF-8: {exc}")
        return report
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        errors.append("SKILL.md must start with --- on the first line, without a BOM")
        return report
    try:
        closing = lines.index("---", 1)
    except ValueError:
        errors.append("Missing closing --- for YAML frontmatter")
        return report
    front = "\n".join(lines[1:closing])
    if len(front.encode("utf-8")) > MAX_FRONTMATTER_BYTES:
        errors.append("Frontmatter exceeds the local 32 KiB parsing limit")
        return report
    try:
        data = yaml.load(front, Loader=UniqueKeyLoader)
    except (yaml.YAMLError, ValueError, RecursionError) as exc:
        errors.append(f"Invalid or duplicate-key YAML frontmatter: {exc}")
        return report
    if not isinstance(data, dict):
        errors.append("Frontmatter must be a mapping")
        return report
    name = data.get("name")
    if not isinstance(name, str) or not 1 <= len(name) <= 64 or not NAME_RE.fullmatch(name):
        errors.append("name must be 1-64 ASCII lowercase letters/digits with single internal hyphens")
    elif name != root.name:
        errors.append("name must exactly match its parent directory name")
    description = data.get("description")
    if not isinstance(description, str) or not description.strip() or not 1 <= len(description) <= 1024:
        errors.append("description must be a non-empty string of at most 1024 characters")
    for field, limit in (("compatibility", 500), ("license", None), ("allowed-tools", None)):
        if field in data:
            value = data[field]
            if not isinstance(value, str) or not value.strip() or (limit and len(value) > limit):
                errors.append(f"{field} must be a non-empty string" + (f" of at most {limit} characters" if limit else ""))
    if "metadata" in data:
        metadata = data["metadata"]
        if not isinstance(metadata, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in metadata.items()):
            errors.append("metadata must map string keys to string values")
    for field in data:
        if field not in KNOWN_FIELDS:
            warnings.append(f"Unrecognized frontmatter field; verify host support: {field!r}")
    body = "\n".join(lines[closing + 1:])
    if not body.strip():
        errors.append("SKILL.md body is empty")
    if len(body.splitlines()) >= 500:
        warnings.append("SKILL.md body is at least 500 lines; consider progressive disclosure (not a format hard limit)")
    included = set(files)
    for raw in LINK_RE.findall(_without_fences(body)):
        target = raw.strip()
        if target.startswith("<") and ">" in target:
            target = target[1:target.index(">")]
        else:
            target = re.split(r'\s+[\"\']', target, maxsplit=1)[0]
        try:
            parts = urlsplit(target)
        except ValueError:
            errors.append(f"Unparseable Markdown link: {target}")
            continue
        if parts.scheme or parts.netloc or not parts.path:
            continue
        decoded = unquote(parts.path)
        if "\\" in decoded or "{{" in decoded:
            errors.append(f"Unresolved or non-portable local link: {target}")
            continue
        destination = (root / decoded).resolve()
        if not destination.is_relative_to(root):
            errors.append(f"Local link escapes skill root: {target}")
        elif not destination.exists():
            errors.append(f"Missing local link target: {target}")
        elif destination.is_file() and destination not in included:
            errors.append(f"Local link points to a file excluded from delivery: {target}")
    for path in files:
        if path == skill or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        rel = path.relative_to(root).as_posix()
        try:
            source = path.read_text(encoding="utf-8")
            if path.suffix.lower() == ".json":
                json.loads(source)
            elif path.suffix.lower() == ".py":
                ast.parse(source, filename=rel)
            elif path.suffix.lower() in {".yaml", ".yml"}:
                list(yaml.load_all(source, Loader=UniqueKeyLoader))
        except (OSError, UnicodeError, SyntaxError, ValueError, yaml.YAMLError, RecursionError) as exc:
            errors.append(f"Text/JSON/YAML/Python syntax error in {rel}: {exc}")
    report["ok"] = not errors
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_dir", type=Path, help="Root directory containing SKILL.md")
    args = parser.parse_args()
    result = validate_skill(args.skill_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
