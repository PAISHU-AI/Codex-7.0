#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
import shutil
import tomllib
from datetime import datetime
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
HOME = Path.home()
OUT = PROJECT / "00_RUNTIME_GOVERNANCE"

LIVE_SKILLS = HOME / ".codex/skills"
LIVE_MEMORIES = HOME / ".codex/memories"
LIVE_CUSTOM_AGENTS = HOME / ".codex/agents"
LIVE_AGENT_SKILLS = HOME / ".agents/skills"

PORTABLE = PROJECT / "portable-runtime"
PORTABLE_SKILLS = PORTABLE / ".codex/skills"
PORTABLE_MEMORIES = PORTABLE / ".codex/memories"
PORTABLE_CUSTOM_AGENTS = PORTABLE / ".codex/agents"
PORTABLE_AGENT_SKILLS = PORTABLE / ".agents/skills"

INDEX_CANDIDATES = [
    PORTABLE_SKILLS / "yonghu-preferences/user-skills/installed-professional-skills-index.md",
    LIVE_SKILLS / "yonghu-preferences/user-skills/installed-professional-skills-index.md",
]
INDEX = next((path for path in INDEX_CANDIDATES if path.exists()), INDEX_CANDIDATES[0])
ROUTER = PORTABLE_SKILLS / "yonghu-preferences/user-skills/skill-router-style.md"
SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9\u4e00-\u9fff-]+$")
ACTIVE_SOURCE_ROUTE = "PAISHU Source Route"
COMPATIBILITY_GROUPS = ("Engineering", "Content / Creative")
RUNTIME_CONTRACT = OUT / "state/runtime-version.json"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def is_under_excluded_dir(path: Path, root: Path, exclude_dirs: set[str] | None = None) -> bool:
    if not exclude_dirs:
        return False
    try:
        rel = path.relative_to(root)
    except ValueError:
        rel = path
    return any(part in exclude_dirs for part in rel.parts)


def count_files(root: Path, pattern: str = "*", exclude_dirs: set[str] | None = None) -> int:
    if not root.exists():
        return 0
    return sum(
        1
        for path in root.rglob(pattern)
        if path.is_file() and not is_under_excluded_dir(path, root, exclude_dirs)
    )


def skill_dirs(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(p for p in root.iterdir() if p.is_dir() and (p / "SKILL.md").exists())


def skill_files(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(path for path in root.rglob("SKILL.md") if path.is_file())


def custom_agent_files(root: Path) -> list[Path]:
    if not root.is_dir():
        return []
    return sorted(path for path in root.glob("*.toml") if path.is_file())


def tree_digest(root: Path) -> tuple[int, str | None]:
    if not root.is_dir():
        return 0, None
    files = sorted(
        path for path in root.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts and not path.name.endswith((".pyc", ".pyo"))
    )
    digest = hashlib.sha256()
    for path in files:
        relative = path.relative_to(root).as_posix().encode("utf-8")
        content = path.read_bytes()
        digest.update(len(relative).to_bytes(8, "big"))
        digest.update(relative)
        digest.update(len(content).to_bytes(8, "big"))
        digest.update(content)
    return len(files), "sha256:" + digest.hexdigest()


def custom_agent_manifest(root: Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for path in custom_agent_files(root):
        resource_root = root / path.stem
        resource_count, resource_sha256 = tree_digest(resource_root)
        try:
            payload = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
            rows.append(
                {
                    "name": path.stem,
                    "file": path.name,
                    "path": str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path),
                    "valid_toml": False,
                    "error": str(exc),
                }
            )
            continue
        rows.append(
            {
                "name": payload.get("name", path.stem),
                "file": path.name,
                "path": str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path),
                "description": payload.get("description", ""),
                "nickname_candidates": payload.get("nickname_candidates", []),
                "resource_directory": (
                    str(resource_root.relative_to(PROJECT))
                    if resource_root.is_relative_to(PROJECT)
                    else str(resource_root)
                ),
                "resource_file_count": resource_count,
                "resource_sha256": resource_sha256,
                "valid_toml": True,
            }
        )
    return rows


def frontmatter(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8-sig", errors="ignore")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end < 0:
        return {}
    data: dict[str, str] = {}
    lines = text[4:end].splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        # Only top-level scalars describe the Skill; nested metadata cannot
        # overwrite its name or description.
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):[ \t]*(.*)$", line)
        if match is None:
            continue
        key, value = match.groups()
        value = value.strip()
        block = re.fullmatch(r"([>|])([-+]?)(?:[ \t]+#.*)?", value)
        if block:
            body: list[str] = []
            while index < len(lines) and (not lines[index].strip() or lines[index].startswith(" ")):
                body.append(lines[index])
                index += 1
            nonblank = [item for item in body if item.strip()]
            if not nonblank:
                raise ValueError(f"Empty frontmatter block scalar: {path}: {key}")
            indent = min(len(item) - len(item.lstrip(" ")) for item in nonblank)
            normalized = [item[indent:] if item.strip() else "" for item in body]
            while normalized and not normalized[-1]:
                normalized.pop()
            if block.group(1) == "|":
                value = "\n".join(normalized)
            else:
                value = normalized[0]
                for previous, current in zip(normalized, normalized[1:]):
                    separator = "\n" if not previous or not current or previous.startswith(" ") or current.startswith(" ") else " "
                    value += separator + current
            if block.group(2) != "-":
                value += "\n"
        elif len(value) >= 2 and value[0] == value[-1] == "'":
            value = value[1:-1].replace("''", "'")
        elif len(value) >= 2 and value[0] == value[-1] == '"':
            value = json.loads(value)
        elif value:
            # YAML plain scalars also fold indented continuation lines.
            # Empty mapping headers (metadata:) never consume their children.
            continuation: list[str] = []
            while index < len(lines) and lines[index].startswith(" "):
                item = lines[index].strip()
                index += 1
                if item and not item.startswith("#"):
                    continuation.append(item)
            if continuation:
                value = " ".join([value, *continuation])
        if value:
            data[key] = value
    return data


def compatibility_group_map() -> dict[str, str]:
    text = read_text(INDEX)
    current = ""
    groups: dict[str, str] = {}
    for line in text.splitlines():
        heading = re.match(r"^## (.+)$", line)
        if heading:
            title = heading.group(1)
            current = title.removeprefix("Legacy Compatibility Group: ") if title.startswith("Legacy Compatibility Group: ") else ""
            continue
        if not current:
            continue
        for name in re.findall(r"`([^`]+)`", line):
            if SKILL_NAME_PATTERN.match(name):
                groups[name] = current
    return groups


def installed_skill_manifest(root: Path, compatibility_groups: dict[str, str]) -> list[dict[str, str]]:
    rows = []
    for skill_dir in skill_dirs(root):
        fm = frontmatter(skill_dir / "SKILL.md")
        name = fm.get("name", skill_dir.name)
        rows.append(
            {
                "name": name,
                "folder": skill_dir.name,
                "compatibility_group": compatibility_groups.get(name, compatibility_groups.get(skill_dir.name, "Unassigned")),
                "path": str(skill_dir.relative_to(PROJECT)) if str(skill_dir).startswith(str(PROJECT)) else str(skill_dir),
                "description": fm.get("description", ""),
            }
        )
    return rows


def prompt_manifest() -> list[dict[str, str | int]]:
    active_runtime = json.loads(RUNTIME_CONTRACT.read_text(encoding="utf-8"))["active_prompt_files"]["runtime"]
    rows = []
    for path in sorted((PROJECT / "skill_system/codex").glob("codex-prompt-v*.md")):
        status = "current" if path.name == active_runtime else "reference"
        rows.append(
            {
                "file": str(path.relative_to(PROJECT)),
                "bytes": path.stat().st_size,
                "lines": len(read_text(path).splitlines()),
                "status": status,
            }
        )
    return rows


def source_manifest() -> dict[str, list[dict[str, str | int]]]:
    canonical = []
    for skill in skill_dirs(PORTABLE_SKILLS):
        fm = frontmatter(skill / "SKILL.md")
        canonical.append(
            {
                "name": fm.get("name", skill.name),
                "path": str(skill.relative_to(PROJECT)),
                "active_route": ACTIVE_SOURCE_ROUTE,
            }
        )

    staging = []
    for path in sorted((PROJECT / "skill_staging").glob("*")):
        if path.is_dir():
            staging.append({"name": path.name, "path": str(path.relative_to(PROJECT))})

    return {
        "portable_canonical_skills": canonical,
        "staging_sources": staging,
    }


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def md_table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    out.extend("| " + " | ".join(cell.replace("\n", " ") for cell in row) + " |" for row in rows)
    return "\n".join(out)


def main() -> None:
    runtime_contract = json.loads(RUNTIME_CONTRACT.read_text(encoding="utf-8"))
    compatibility_groups = compatibility_group_map()
    live_skills = installed_skill_manifest(LIVE_SKILLS, compatibility_groups)
    portable_skills = installed_skill_manifest(PORTABLE_SKILLS, compatibility_groups)
    live_custom_agents = custom_agent_manifest(LIVE_CUSTOM_AGENTS)
    portable_custom_agents = custom_agent_manifest(PORTABLE_CUSTOM_AGENTS)
    prompts = prompt_manifest()
    sources = source_manifest()

    generated_at = datetime.now().isoformat(timespec="seconds")
    runtime = {
        "generated_at": generated_at,
        "runtime_version": runtime_contract["runtime_version"],
        "compatibility_version": runtime_contract["compatibility_version"],
        "display_version": runtime_contract["display_version"],
        "active_prompt_files": runtime_contract["active_prompt_files"],
        "paths": {
            "project": str(PROJECT),
            "live_codex_skills": str(LIVE_SKILLS),
            "live_codex_memories": str(LIVE_MEMORIES),
            "live_custom_agents": str(LIVE_CUSTOM_AGENTS),
            "live_agent_skills": str(LIVE_AGENT_SKILLS),
            "portable_runtime": str(PORTABLE),
            "portable_custom_agents": str(PORTABLE_CUSTOM_AGENTS),
        },
        "counts": {
            "live_codex_skills": len(live_skills),
            "portable_codex_skills": len(portable_skills),
            "live_custom_agents": len(live_custom_agents),
            "portable_custom_agents": len(portable_custom_agents),
            "live_agent_skills": len(skill_dirs(LIVE_AGENT_SKILLS)),
            "portable_agent_skills": len(skill_dirs(PORTABLE_AGENT_SKILLS)),
            "live_memory_files": count_files(LIVE_MEMORIES, exclude_dirs={".git"}),
            "portable_memory_files": count_files(PORTABLE_MEMORIES, exclude_dirs={".git"}),
            "portable_canonical_skill_files": len(sources["portable_canonical_skills"]),
            "portable_canonical_top_level_skill_dirs": len(skill_dirs(PORTABLE_SKILLS)),
        },
        "active_route": ACTIVE_SOURCE_ROUTE,
        "active_route_count": 1,
        "custom_agent_authority": "portable-runtime/.codex/agents",
        "custom_agent_live_mirror": "$HOME/.codex/agents",
        "compatibility_groups": list(COMPATIBILITY_GROUPS),
        "compatibility_group_counts": {
            "live": {
                group: sum(1 for skill in live_skills if skill["compatibility_group"] == group)
                for group in [*COMPATIBILITY_GROUPS, "Unassigned"]
            },
            "portable": {
                group: sum(1 for skill in portable_skills if skill["compatibility_group"] == group)
                for group in [*COMPATIBILITY_GROUPS, "Unassigned"]
            },
        },
        "prompts": prompts,
    }

    write(OUT / "manifests/runtime-governance-manifest.json", json.dumps(runtime, ensure_ascii=False, indent=2))
    write(OUT / "manifests/installed-skills-live.json", json.dumps(live_skills, ensure_ascii=False, indent=2))
    write(OUT / "manifests/installed-skills-portable.json", json.dumps(portable_skills, ensure_ascii=False, indent=2))
    write(OUT / "manifests/custom-agents-live.json", json.dumps(live_custom_agents, ensure_ascii=False, indent=2))
    write(OUT / "manifests/custom-agents-portable.json", json.dumps(portable_custom_agents, ensure_ascii=False, indent=2))
    write(OUT / "manifests/skill-sources.json", json.dumps(sources, ensure_ascii=False, indent=2))

    prompt_rows = [[p["file"], str(p["lines"]), str(p["bytes"]), str(p["status"])] for p in prompts]
    write(
        OUT / "manifests/prompts-manifest.md",
        "# Prompts Manifest\n\n"
        "Read When: Before editing runtime prompts or deciding which prompt file is current.\n"
        "Owner: Rule Governor.\n"
        "Update Trigger: Prompt files are added, removed, renamed, or superseded.\n"
        "Validation: Re-run `python3 scripts/generate_runtime_governance_manifests.py`.\n\n"
        + md_table(["File", "Lines", "Bytes", "Status"], prompt_rows)
        + "\n",
    )

    rule_rows = [
        ["Project rules", "AGENTS.md", "Current workspace hard rules and active-route boundary."],
        ["Project memory", ".ai_project.md", "Workspace index and read paths."],
        ["Skill router", str(ROUTER), "User-skill routing decision layer."],
        ["Installed skill index", str(INDEX), "One active route plus lookup-only compatibility groups."],
        ["Operating state", "docs/CURRENT_OPERATING_STATE.md", "Current authority, cleanup policy, and release boundary."],
        ["Post-delivery", "docs/operations/post-delivery-automation.md", "Delivery memory and cleanup loop."],
    ]
    write(
        OUT / "manifests/rules-manifest.md",
        "# Rules Manifest\n\n"
        "Read When: Before changing runtime rules, routing, project memory, or delivery closeout.\n"
        "Owner: Rule Governor + Project assistant.\n"
        "Update Trigger: Any rule source changes.\n"
        "Validation: Check every listed path exists and exactly one active route is declared.\n\n"
        + md_table(["Layer", "Path", "Purpose"], rule_rows)
        + "\n",
    )

    memory_rows = [
        ["Live long memory", str(LIVE_MEMORIES), str(count_files(LIVE_MEMORIES, exclude_dirs={".git"})), "Actual current memory content files; excludes .git metadata."],
        ["Portable memory", str(PORTABLE_MEMORIES), str(count_files(PORTABLE_MEMORIES, exclude_dirs={".git"})), "Migration mirror content files; excludes .git metadata."],
        ["Staged delivery notes", "memory_staging/post-delivery", str(count_files(PROJECT / "memory_staging/post-delivery")), "Project-local closeout records."],
    ]
    write(
        OUT / "manifests/memories-manifest.md",
        "# Memories Manifest\n\n"
        "Read When: Before memory refresh, migration, closeout, or global runtime audit.\n"
        "Owner: Project assistant.\n"
        "Update Trigger: Memory mirror is refreshed, live memory changes materially, or closeout policy changes.\n"
        "Validation: Compare live and portable counts, then run `python3 scripts/audit_portable_runtime.py`.\n\n"
        + md_table(["Memory Layer", "Path", "File Count", "Purpose"], memory_rows)
        + "\n",
    )

    group_rows = [[s["name"], s["folder"], s["compatibility_group"], s["path"]] for s in live_skills]
    write(
        OUT / "manifests/installed-skills-manifest.md",
        "# Installed Skills Manifest\n\n"
        "Read When: Before installing, deleting, merging, or auditing installed skills.\n"
        "Owner: Rule Governor.\n"
        "Update Trigger: Installed skills or compatibility index changes.\n"
        "Validation: `quick_validate.py` passes; only `PAISHU Source Route` is active.\n\n"
        + md_table(["Name", "Folder", "Compatibility Group", "Live Path"], group_rows)
        + "\n",
    )

    src_rows = []
    for item in sources["portable_canonical_skills"]:
        src_rows.append([item["name"], item["active_route"], item["path"]])
    for item in sources["staging_sources"]:
        src_rows.append([item["name"], "Staging", item["path"]])
    write(
        OUT / "manifests/skill-sources-manifest.md",
        "# Skill Sources Manifest\n\n"
        "Read When: Before reorganizing skill packages, installing from sources, or preparing a colleague/migration pack.\n"
        "Owner: Rule Governor.\n"
        "Update Trigger: Canonical portable runtime, staging repos, or installed runtime mirrors change.\n"
        "Validation: Canonical portable files exist and installed runtime remains flat for Codex compatibility.\n\n"
        + md_table(["Name", "Active Route", "Source Path"], src_rows)
        + "\n",
    )

    legacy_index_root = OUT / "skills/installed-by-route"
    if legacy_index_root.exists():
        shutil.rmtree(legacy_index_root)

    for group in COMPATIBILITY_GROUPS:
        group_skills = [s for s in live_skills if s["compatibility_group"] == group]
        body = (
            f"# {group} Compatibility Group\n\n"
            "This is a lookup-only compatibility group, not a route. Do not move live runtime skill folders here unless Codex confirms nested skill discovery.\n\n"
            + md_table(["Name", "Live Folder", "Live Path"], [[s["name"], s["folder"], s["path"]] for s in group_skills])
            + "\n"
        )
        safe_group = group.replace(" / ", " ").replace("/", " ")
        write(OUT / f"skills/installed-by-compatibility-group/{safe_group}/README.md", body)

    write(
        OUT / "README.md",
        "# Runtime Governance Index\n\n"
        "Read When: Before global runtime remediation, migration packaging, skill restructuring, memory refresh, or prompt governance.\n"
        "Owner: Rule Governor + Project assistant.\n"
        "Update Trigger: Any prompt, rule, memory, skill source, installed skill, or runtime mirror changes.\n"
        "Validation: Re-run `python3 scripts/generate_runtime_governance_manifests.py` and `python3 scripts/audit_portable_runtime.py`.\n\n"
        "## Principle\n\n"
        "This folder is the governance ledger. It does not replace live Codex runtime paths.\n\n"
        "Live installed skills must remain flat under `$HOME/.codex/skills/<skill-name>/SKILL.md` until nested skill discovery is proven safe.\n\n"
        "## Key Files\n\n"
        "- `manifests/runtime-governance-manifest.json`\n"
        "- `manifests/custom-agents-portable.json`\n"
        "- `manifests/custom-agents-live.json`\n"
        "- `manifests/prompts-manifest.md`\n"
        "- `manifests/rules-manifest.md`\n"
        "- `manifests/memories-manifest.md`\n"
        "- `manifests/skill-sources-manifest.md`\n"
        "- `manifests/installed-skills-manifest.md`\n"
        "- `skills/installed-by-compatibility-group/Engineering/README.md`\n"
        "- `skills/installed-by-compatibility-group/Content Creative/README.md`\n",
    )

    print(json.dumps(runtime["counts"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    import argparse

    argparse.ArgumentParser(description="Generate governed runtime manifests.").parse_args()
    main()
