#!/usr/bin/env python3
"""Freeze exact preimages, postimages, handler, target-set, and plan digests."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
from pathlib import Path

import apply_portable_plan as handler


PROJECT = Path(__file__).resolve().parents[3]
ROOT = Path(__file__).resolve().parent
ASSEMBLED = ROOT / "assembled"
PREIMAGES = ROOT / "preimages"
PLAN = ROOT / "portable-promotion-plan.json"


def main() -> int:
    if (PROJECT / "portable-runtime/.codex/skills/llm-whisperer-pro").exists():
        raise SystemExit("canonical target already exists")
    if PREIMAGES.exists():
        shutil.rmtree(PREIMAGES)
    PREIMAGES.mkdir()

    paths = [
        "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
        "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
        "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
        "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
        "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json",
        "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json",
        "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md",
    ]
    targets = []
    tree_source = ASSEMBLED / "portable-runtime/.codex/skills/llm-whisperer-pro"
    targets.append({
        "kind": "skill-tree",
        "name": "llm-whisperer-pro",
        "target": "portable-runtime/.codex/skills/llm-whisperer-pro",
        "source": str(tree_source.relative_to(ROOT)),
        "operation": "create-exact-tree",
        "precondition": "absent",
        "post_tree_sha256": handler.tree_hash(tree_source),
        "post_inventory": handler.tree_inventory(tree_source),
        "mutation_authority": False,
    })
    for relative in paths:
        source = ASSEMBLED / relative
        target = PROJECT / relative
        preimage = PREIMAGES / relative
        preimage.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, preimage)
        targets.append({
            "kind": "derived-file",
            "name": Path(relative).name,
            "target": relative,
            "source": str(source.relative_to(ROOT)),
            "operation": "atomic-replace",
            "pre_sha256": handler.sha_file(target),
            "pre_mode": handler.mode(target),
            "preimage": str(preimage.relative_to(ROOT)),
            "post_sha256": handler.sha_file(source),
            "post_mode": handler.mode(source),
            "bytes": source.stat().st_size,
            "mutation_authority": False,
        })
    plan = {
        "schema": "paishu-portable-skill-install-plan/v1",
        "plan_id": "llm-whisperer-pro-portable-install-20260827",
        "source_attachment_sha256": "5d86a180c79aa985a68606b362ed55deb01c3c0587aa8dac4ba7f47cc7adfa5b",
        "decision": "Adapt",
        "active_route": "PAISHU Source Route",
        "logical_target_count": 8,
        "targets": targets,
        "target_set_sha256": handler.sha_bytes(handler.canonical(targets)),
        "handler": {"path": "apply_portable_plan.py", "sha256": handler.sha_file(ROOT / "apply_portable_plan.py")},
        "exclusions": ["Live ~/.codex/skills", "PAISHU-Codex-Current", "provider/network", "cleanup/deletion", "attachment mutation"],
        "mutation_authority": False,
        "apply_performed": False,
    }
    plan["plan_sha256"] = handler.sha_bytes(handler.canonical(plan))
    PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"plan": str(PLAN), "plan_sha256": plan["plan_sha256"], "target_set_sha256": plan["target_set_sha256"], "target_count": 8}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
