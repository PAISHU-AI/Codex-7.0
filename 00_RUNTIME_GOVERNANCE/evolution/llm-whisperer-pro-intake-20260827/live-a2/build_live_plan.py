#!/usr/bin/env python3
"""Freeze the exact two-target llm-whisperer-pro Live A2 plan."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import apply_live_plan as handler


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
LIVE = Path("/Users/hinchamtsang/.codex/skills")
CANDIDATES = ROOT / "candidates"
PREIMAGES = ROOT / "preimages"
PLAN = ROOT / "live-a2-plan.json"
INDEX = Path("yonghu-preferences/user-skills/installed-professional-skills-index.md")


def main() -> int:
    if (LIVE / "llm-whisperer-pro").exists() or (LIVE / "llm-whisperer-pro").is_symlink():
        raise SystemExit("Live skill target already exists")
    for owned in (CANDIDATES, PREIMAGES):
        if owned.exists():
            shutil.rmtree(owned)
    shutil.copytree(PORTABLE / "llm-whisperer-pro", CANDIDATES / "llm-whisperer-pro")
    (CANDIDATES / INDEX).parent.mkdir(parents=True)
    shutil.copy2(PORTABLE / INDEX, CANDIDATES / INDEX)
    (PREIMAGES / INDEX).parent.mkdir(parents=True)
    shutil.copy2(LIVE / INDEX, PREIMAGES / INDEX)

    tree_source = CANDIDATES / "llm-whisperer-pro"
    file_source = CANDIDATES / INDEX
    live_index = LIVE / INDEX
    preimage = PREIMAGES / INDEX
    targets = [
        {
            "kind": "skill-tree",
            "name": "llm-whisperer-pro",
            "target": "llm-whisperer-pro",
            "absolute_target": str(LIVE / "llm-whisperer-pro"),
            "source": str(tree_source.relative_to(ROOT)),
            "operation": "create-exact-tree",
            "precondition": "absent",
            "post_tree_sha256": handler.tree_hash(tree_source),
            "post_inventory": handler.tree_inventory(tree_source),
            "mutation_authority": False,
        },
        {
            "kind": "derived-file",
            "name": "installed-professional-skills-index.md",
            "target": INDEX.as_posix(),
            "absolute_target": str(LIVE / INDEX),
            "source": str(file_source.relative_to(ROOT)),
            "operation": "atomic-replace",
            "pre_sha256": handler.sha_file(live_index),
            "pre_mode": handler.mode(live_index),
            "preimage": str(preimage.relative_to(ROOT)),
            "post_sha256": handler.sha_file(file_source),
            "post_mode": handler.mode(file_source),
            "bytes": file_source.stat().st_size,
            "mutation_authority": False,
        },
    ]
    plan = {
        "schema": "paishu-live-skill-install-plan/v1",
        "plan_id": "llm-whisperer-pro-live-a2-20260827",
        "portable_plan_sha256": "46942f5e3875912759ec3bad061298ed4ba15218d0dd0f3d776de301faf34386",
        "live_root": str(LIVE),
        "logical_target_count": 2,
        "targets": targets,
        "target_set_sha256": handler.sha_bytes(handler.canonical(targets)),
        "handler": {"path": "apply_live_plan.py", "sha256": handler.sha_file(ROOT / "apply_live_plan.py")},
        "exclusions": ["all other ~/.codex/skills targets", "Portable mutation", "Current rebuild", "provider/network", "cleanup/deletion", "attachment mutation"],
        "mutation_authority": False,
        "apply_performed": False,
    }
    plan["plan_sha256"] = handler.sha_bytes(handler.canonical(plan))
    PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"plan": str(PLAN), "plan_sha256": plan["plan_sha256"], "target_set_sha256": plan["target_set_sha256"], "target_count": 2}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
