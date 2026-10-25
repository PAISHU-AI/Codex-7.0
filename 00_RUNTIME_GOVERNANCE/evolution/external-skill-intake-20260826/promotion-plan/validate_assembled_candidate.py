#!/usr/bin/env python3
"""No-project-write validation of the assembled 335-Skill candidate."""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    args = parser.parse_args()
    project = args.project_root.resolve(strict=True)
    plan_path = (project / args.plan).resolve(strict=True) if not args.plan.is_absolute() else args.plan.resolve(strict=True)
    plan_root = plan_path.parent
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    errors: list[str] = []

    current_installed = json.loads((project / "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json").read_text(encoding="utf-8"))
    staged_installed = json.loads((plan_root / "derived/00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json").read_text(encoding="utf-8"))
    current_by = {row["name"]: row for row in current_installed}
    staged_by = {row["name"]: row for row in staged_installed}
    require(set(staged_by) - set(current_by) == {"paishu-srt-whiteboard-animation"}, "installed-added-scope", errors)
    require([name for name in current_by if name in staged_by and current_by[name] != staged_by[name]] == ["skill-distillation-pro"], "installed-common-diff", errors)
    require("print-image-reconstruction" not in staged_by, "print-image-catchup-not-excluded", errors)

    current_sources = json.loads((project / "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json").read_text(encoding="utf-8"))["portable_canonical_skills"]
    staged_sources = json.loads((plan_root / "derived/00_RUNTIME_GOVERNANCE/manifests/skill-sources.json").read_text(encoding="utf-8"))["portable_canonical_skills"]
    current_source_by = {row["name"]: row for row in current_sources}
    staged_source_by = {row["name"]: row for row in staged_sources}
    require(set(staged_source_by) - set(current_source_by) == {"paishu-srt-whiteboard-animation"}, "sources-added-scope", errors)
    require(all(current_source_by[name] == staged_source_by[name] for name in current_source_by), "sources-common-diff", errors)
    require("print-image-reconstruction" not in staged_source_by, "print-image-source-catchup-not-excluded", errors)

    current_review = json.loads((project / "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json").read_text(encoding="utf-8"))
    staged_review = json.loads((plan_root / "derived/00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json").read_text(encoding="utf-8"))
    current_review_by = {row["name"]: row for row in current_review["records"]}
    staged_review_by = {row["name"]: row for row in staged_review["records"]}
    require(set(staged_review_by) - set(current_review_by) == {"paishu-srt-whiteboard-animation"}, "review-added-scope", errors)
    require(all(current_review_by[name] == staged_review_by[name] for name in current_review_by), "review-common-diff", errors)

    current_tiers = json.loads((project / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json").read_text(encoding="utf-8"))["tiers"]
    staged_tiers_path = plan_root / "derived/00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json"
    staged_tiers = json.loads(staged_tiers_path.read_text(encoding="utf-8"))["tiers"]
    require(set(staged_tiers["intent-routed"]) - set(current_tiers["intent-routed"]) == {"paishu-srt-whiteboard-animation"}, "tier-added-scope", errors)
    require(staged_tiers["explicit-only"] == current_tiers["explicit-only"] and staged_tiers["source-only"] == current_tiers["source-only"], "tier-unrelated-diff", errors)
    require(not (plan_root / "derived/00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json").exists(), "runtime-manifest-must-be-excluded", errors)

    with tempfile.TemporaryDirectory(prefix="paishu-assembled-335-") as temp_name:
        temp = Path(temp_name)
        assembled_project = temp / "project"
        skills = assembled_project / "portable-runtime/.codex/skills"
        shutil.copytree(project / "portable-runtime/.codex/skills", skills, symlinks=False)
        shutil.rmtree(skills / "37-skill-distillation-pro")
        shutil.copytree(plan_root / "candidates/portable-runtime/.codex/skills/37-skill-distillation-pro", skills / "37-skill-distillation-pro", symlinks=False)
        shutil.copytree(plan_root / "candidates/portable-runtime/.codex/skills/paishu-srt-whiteboard-animation", skills / "paishu-srt-whiteboard-animation", symlinks=False)
        staged_index = plan_root / "derived/portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md"
        shutil.copy2(staged_index, skills / "yonghu-preferences/user-skills/installed-professional-skills-index.md")
        manifests = assembled_project / "00_RUNTIME_GOVERNANCE/manifests"
        manifests.mkdir(parents=True)
        shutil.copy2(plan_root / "derived/00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json", manifests / "skill-source-review.json")

        generator = load_module("official_source_review", project / "scripts/generate_skill_source_review.py")
        generator.PROJECT = assembled_project
        generator.OUT = manifests
        generator.PORTABLE_SKILLS = skills
        generator.INDEX = skills / "yonghu-preferences/user-skills/installed-professional-skills-index.md"
        records = generator.build_records()
        official_check = generator.check_manifest(records)
        require(official_check.get("ok") is True and official_check.get("record_count") == 335, "official-source-review-check", errors)

        sys.path.insert(0, str(project / "scripts"))
        audit = load_module("portable_audit_parser", project / "scripts/audit_portable_runtime.py")
        skill_dirs = sorted(path for path in skills.iterdir() if path.is_dir() and (path / "SKILL.md").is_file())
        names = []
        for skill in skill_dirs:
            valid, message = audit.validate_skill(skill)
            require(valid, f"frontmatter:{skill.name}:{message}", errors)
            names.append(audit.load_frontmatter(skill / "SKILL.md").get("name"))
        require(len(skill_dirs) == 335 and len(names) == len(set(names)), "assembled-skill-count-or-duplicate", errors)
        rows = audit.compatibility_index_rows(staged_index.read_text(encoding="utf-8"))
        routed = [name for _, _, name in rows]
        require(set(routed) == set(names) and len(routed) == len(set(routed)), "assembled-routing", errors)

        tier_audit = load_module("official_tier_audit", project / "scripts/audit_skill_execution_tiers.py")
        tier_audit.SKILLS = skills
        tier_audit.CATALOG = staged_tiers_path
        disk = tier_audit.names_on_disk()
        explicit, policy_errors = tier_audit.explicit_policy_skills()
        active = set(staged_tiers["foundation"]) | set(staged_tiers["intent-routed"]) | set(staged_tiers["explicit-only"])
        require(not policy_errors and active == disk and set(staged_tiers["explicit-only"]) == explicit, "official-tier-audit", errors)

        result = {"schema": "paishu-assembled-candidate-check/v1", "ok": not errors, "skill_count": len(skill_dirs), "official_source_review": official_check, "active_route_count": 1, "errors": errors, "persistent_write": False}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
