#!/usr/bin/env python3
"""Build a shadow Portable candidate and its exact derived governance artifacts."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[3]
INTAKE = Path(__file__).resolve().parent
SHADOW = INTAKE / "shadow-project"
ASSEMBLED = INTAKE / "assembled"
SOURCE_SKILLS = PROJECT / "portable-runtime/.codex/skills"
CANDIDATE = INTAKE / "candidate"
INDEX_REL = Path("yonghu-preferences/user-skills/installed-professional-skills-index.md")


def update_index(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    if "`llm-whisperer-pro`" in text:
        if text.count("| `llm-whisperer-pro` | `llm-whisperer-pro` |") != 1:
            raise RuntimeError("llm-whisperer-pro index multiplicity drift")
        return
    marker = "| `prompt-register-forge` | `prompt-register-forge` |"
    if text.count(marker) != 1:
        raise RuntimeError("prompt-register-forge index anchor is not unique")
    text = text.replace(marker, "| `llm-whisperer-pro` | `llm-whisperer-pro` |\n" + marker)
    text = text.replace("| Version | 2.26 |", "| Version | 2.28 |", 1)
    text = text.replace("| Last Updated | 2026-08-24 |", "| Last Updated | 2026-08-27 |", 1)
    log_anchor = "## Change Log\n\n"
    text = text.replace(
        log_anchor,
        log_anchor
        + "- 2.28 (2026-08-27): Added explicit-only `llm-whisperer-pro` to the passive Content / Creative compatibility lookup; the active route remains unchanged.\n",
        1,
    )
    path.write_text(text, encoding="utf-8")


def run(script: str) -> None:
    subprocess.run(["python3", "-B", str(SHADOW / "scripts" / script)], cwd=SHADOW, check=True)


def main() -> int:
    for owned in (SHADOW, ASSEMBLED):
        if owned.exists():
            shutil.rmtree(owned)

    shadow_skills = SHADOW / "portable-runtime/.codex/skills"
    shadow_skills.mkdir(parents=True)
    for skill in sorted(SOURCE_SKILLS.iterdir()):
        if not skill.is_dir() or not (skill / "SKILL.md").is_file():
            continue
        if skill.name == "llm-whisperer-pro":
            continue
        if skill.name == "yonghu-preferences":
            shutil.copytree(skill, shadow_skills / skill.name)
        else:
            (shadow_skills / skill.name).symlink_to(skill, target_is_directory=True)
    shutil.copytree(
        CANDIDATE,
        shadow_skills / "llm-whisperer-pro",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store"),
    )
    update_index(shadow_skills / INDEX_REL)

    shutil.copytree(PROJECT / "scripts", SHADOW / "scripts")
    shutil.copytree(PROJECT / "skill_system/codex-v5", SHADOW / "skill_system/codex-v5")
    for source_only in ("paishu-design", "paishu-social-card-skill", "paishu-ppt-skill"):
        source = PROJECT / "skill_system/paishu-rebranded-skills" / source_only
        shutil.copytree(source, SHADOW / "skill_system/paishu-rebranded-skills" / source_only)
    (SHADOW / "00_RUNTIME_GOVERNANCE/state").mkdir(parents=True)
    shutil.copy2(
        PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json",
        SHADOW / "00_RUNTIME_GOVERNANCE/state/runtime-version.json",
    )

    run("generate_runtime_governance_manifests.py")
    run("generate_skill_execution_tiers.py")
    run("generate_skill_source_review.py")

    targets = {
        "portable-runtime/.codex/skills/llm-whisperer-pro": shadow_skills / "llm-whisperer-pro",
        "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md": shadow_skills / INDEX_REL,
        "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json": SHADOW / "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
        "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json": SHADOW / "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
        "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md": SHADOW / "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
        "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json": SHADOW / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json",
        "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json": SHADOW / "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json",
        "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md": SHADOW / "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md",
    }
    for relative, source in targets.items():
        destination = ASSEMBLED / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            shutil.copytree(source, destination)
        else:
            shutil.copy2(source, destination)

    print(f"ASSEMBLED_OK targets={len(targets)} root={ASSEMBLED}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
