#!/usr/bin/env python3
"""Freeze the official-validator-compatible Portable successor plan."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import apply_successor_plan as handler


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
INTAKE = ROOT.parent
ASSEMBLED = INTAKE / "assembled"
CANDIDATES = ROOT / "candidates"
PREIMAGES = ROOT / "preimages"
PLAN = ROOT / "successor-plan.json"
TREE_TARGET = "portable-runtime/.codex/skills/llm-whisperer-pro"
FILES = [
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md",
]


def main() -> int:
    for owned in (CANDIDATES, PREIMAGES):
        if owned.exists():
            shutil.rmtree(owned)
    current_tree = PROJECT / TREE_TARGET
    candidate_tree = ASSEMBLED / TREE_TARGET
    preimage_tree = PREIMAGES / TREE_TARGET
    frozen_tree = CANDIDATES / TREE_TARGET
    shutil.copytree(current_tree, preimage_tree)
    shutil.copytree(candidate_tree, frozen_tree)

    targets = [{
        "kind": "skill-tree",
        "name": "llm-whisperer-pro",
        "target": TREE_TARGET,
        "source": str(frozen_tree.relative_to(ROOT)),
        "operation": "replace-exact-tree",
        "pre_tree_sha256": handler.tree_hash(current_tree),
        "pre_inventory": handler.tree_inventory(current_tree),
        "preimage": str(preimage_tree.relative_to(ROOT)),
        "post_tree_sha256": handler.tree_hash(frozen_tree),
        "post_inventory": handler.tree_inventory(frozen_tree),
        "mutation_authority": False,
    }]
    for relative in FILES:
        current = PROJECT / relative
        candidate = ASSEMBLED / relative
        preimage = PREIMAGES / relative
        frozen = CANDIDATES / relative
        preimage.parent.mkdir(parents=True, exist_ok=True)
        frozen.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(current, preimage)
        shutil.copy2(candidate, frozen)
        targets.append({
            "kind": "derived-file",
            "name": Path(relative).name,
            "target": relative,
            "source": str(frozen.relative_to(ROOT)),
            "operation": "atomic-replace",
            "pre_sha256": handler.sha_file(current),
            "pre_mode": handler.mode(current),
            "preimage": str(preimage.relative_to(ROOT)),
            "post_sha256": handler.sha_file(frozen),
            "post_mode": handler.mode(frozen),
            "bytes": frozen.stat().st_size,
            "mutation_authority": False,
        })
    plan = {
        "schema": "paishu-portable-skill-successor-plan/v1",
        "plan_id": "llm-whisperer-pro-official-validator-successor-20260827",
        "supersedes_plan_sha256": "46942f5e3875912759ec3bad061298ed4ba15218d0dd0f3d776de301faf34386",
        "reason": "move version and origin under metadata for official quick_validate compatibility",
        "logical_target_count": 8,
        "targets": targets,
        "target_set_sha256": handler.sha_bytes(handler.canonical(targets)),
        "handler": {"path": "apply_successor_plan.py", "sha256": handler.sha_file(ROOT / "apply_successor_plan.py")},
        "exclusions": ["Live ~/.codex/skills", "Current", "provider/network", "attachment mutation", "unrelated cleanup"],
        "mutation_authority": False,
        "apply_performed": False,
    }
    plan["plan_sha256"] = handler.sha_bytes(handler.canonical(plan))
    PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"plan": str(PLAN), "plan_sha256": plan["plan_sha256"], "target_set_sha256": plan["target_set_sha256"], "target_count": 8, "pre_tree": targets[0]["pre_tree_sha256"], "post_tree": targets[0]["post_tree_sha256"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
