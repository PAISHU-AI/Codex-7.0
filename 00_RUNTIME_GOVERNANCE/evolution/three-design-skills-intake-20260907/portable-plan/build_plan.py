#!/usr/bin/env python3
"""Build the non-applying exact eight-target Portable plan."""

from __future__ import annotations

import json
import os
from pathlib import Path

import apply_portable_plan as handler


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
PLAN = ROOT / "portable-promotion-plan.json"


def main() -> int:
    if PLAN.is_symlink() or (PLAN.exists() and (not PLAN.is_file() or handler.mode(PLAN) != "0o600")):
        raise SystemExit("existing plan path is unsafe")
    targets: list[dict[str, object]] = []
    for name in ("logo-designer", "vi-system-designer", "graphic-design-rules"):
        source = ROOT.parent / "candidates" / name
        target = PROJECT / "portable-runtime/.codex/skills" / name
        if target.exists() or target.is_symlink():
            raise SystemExit(f"target is not absent: {name}")
        targets.append({
            "kind": "skill-tree",
            "name": name,
            "target": f"portable-runtime/.codex/skills/{name}",
            "source": f"../candidates/{name}",
            "operation": "create-exact-tree",
            "precondition": "absent",
            "reviewed_tree_digest": handler.reviewed_tree_digest(source),
            "reviewed_tree_digest_algorithm": "sha256 canonical JSON rows of path,sha256,bytes",
            "acceptance_tree_sha256": handler.tree_hash(source),
            "acceptance_tree_sha256_algorithm": "sha256 of sorted sha256sum-style path inventory",
            "post_inventory": handler.tree_inventory(source),
            "mutation_authority": False,
        })
    for relative in (
        "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
        "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
        "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json",
        "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
        "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
    ):
        source = ROOT / "postimages" / relative
        target = PROJECT / relative
        targets.append({
            "kind": "derived-file",
            "name": target.name,
            "target": relative,
            "source": f"postimages/{relative}",
            "operation": "atomic-replace",
            "pre_sha256": handler.sha_file(target),
            "pre_mode": handler.mode(target),
            "post_sha256": handler.sha_file(source),
            "post_mode": handler.mode(source),
            "bytes": source.stat().st_size,
            "mutation_authority": False,
        })
    plan: dict[str, object] = {
        "schema": "paishu-portable-three-skill-install-plan/v1",
        "plan_id": "three-design-skills-portable-install-20260908",
        "decision": "Adapt",
        "active_route": "PAISHU Source Route",
        "logical_target_count": 8,
        "targets": targets,
        "target_set_sha256": handler.sha_bytes(handler.canonical(targets)),
        "handler": {"path": "apply_portable_plan.py", "sha256": handler.sha_file(ROOT / "apply_portable_plan.py")},
        "authorization_schema": handler.AUTH_SCHEMA,
        "rights_scope": "personal-only",
        "atomicity": "per-target publication only; the eight-target transaction is not globally atomic",
        "rollback_copy_created": False,
        "failure_policy": "no rollback archive; preflight all targets, stage all postimages, publish exact current-only targets, fail hard on partial publication",
        "postgates": [
            "official quick_validate for all three Portable trees",
            "strict frontmatter and explicit-only tier audit",
            "sole PAISHU Source Route and compatibility-index validation",
            "source and personal-only rights review",
            "lifecycle scan",
            "canonical Portable audit",
        ],
        "exclusions": ["Live runtime", "Current package", "provider/network", "cleanup/deletion", "source attachments", "project memory"],
        "mutation_authority": False,
        "apply_performed": False,
    }
    plan["plan_sha256"] = handler.sha_bytes(handler.canonical(plan))
    temp = ROOT / ".portable-promotion-plan.next.json"
    if temp.exists() or temp.is_symlink():
        raise SystemExit("plan temp path already exists")
    descriptor = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, json.dumps(plan, ensure_ascii=False, indent=2).encode("utf-8") + b"\n")
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    os.replace(temp, PLAN)
    print(json.dumps({"plan":str(PLAN),"plan_sha256":plan["plan_sha256"],"target_set_sha256":plan["target_set_sha256"],"target_count":8}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
