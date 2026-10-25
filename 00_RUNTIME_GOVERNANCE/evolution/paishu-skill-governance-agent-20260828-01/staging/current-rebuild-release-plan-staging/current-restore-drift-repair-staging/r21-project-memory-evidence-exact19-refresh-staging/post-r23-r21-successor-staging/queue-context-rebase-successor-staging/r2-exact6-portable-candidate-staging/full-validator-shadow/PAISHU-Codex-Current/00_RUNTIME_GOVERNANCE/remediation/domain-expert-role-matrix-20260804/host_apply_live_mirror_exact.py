#!/usr/bin/env python3
"""Exact Live mirror helper for executive Owner Skill closure.

This helper is intentionally narrow. It only mirrors the five new explicit-scope
Skills, the installed Skill index, and the CEO Agent executive contract files
from Canonical Portable to the Live execution mirror.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[3]
PLAN_PATH = Path(__file__).with_name("LIVE_MIRROR_PLAN.json")
RECEIPT_PATH = Path(__file__).with_name("LIVE_MIRROR_RECEIPT.json")

LIVE_SKILLS = Path("/Users/hinchamtsang/.codex/skills")
LIVE_AGENTS = Path("/Users/hinchamtsang/.codex/agents")

SKILL_DIRS = (
    "paishu-executive-operating-cadence-scorecard",
    "paishu-vendor-procurement-due-diligence-workbench",
    "paishu-enterprise-risk-register-control-evidence",
    "paishu-deal-room-negotiation-packet",
    "paishu-quality-management-system-workbench",
)

FILE_ACTIONS = (
    (
        "replace_file",
        "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
        "/Users/hinchamtsang/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
    ),
    (
        "replace_file",
        "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/authority-hierarchy-contract.md",
        "/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/contracts/authority-hierarchy-contract.md",
    ),
    (
        "create_file",
        "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-owner-collaboration-rules.json",
        "/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/contracts/executive-owner-collaboration-rules.json",
    ),
    (
        "create_file",
        "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-skill-capability-map.json",
        "/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/contracts/executive-skill-capability-map.json",
    ),
)

JUNK_NAMES = {".DS_Store", "__pycache__", ".pytest_cache"}
JUNK_SUFFIXES = {".pyc", ".pyo"}


def canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def is_junk(path: Path) -> bool:
    return path.name in JUNK_NAMES or path.suffix in JUNK_SUFFIXES


def tree_hash(root: Path) -> str | None:
    if not root.exists():
        return None
    if not root.is_dir() or root.is_symlink():
        raise SystemExit(f"unsafe_dir_target={root}")
    rows: list[tuple[str, str]] = []
    for path in root.rglob("*"):
        if path.is_symlink():
            raise SystemExit(f"symlink_not_allowed={path}")
        if is_junk(path):
            continue
        if path.is_file():
            relative = path.relative_to(root).as_posix()
            rows.append((relative, f"{sha256_file(path)}  ./{relative}\n"))
    payload = "".join(line for _, line in sorted(rows)).encode("utf-8")
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def file_hash(path: Path) -> str | None:
    if not path.exists():
        return None
    if not path.is_file() or path.is_symlink():
        raise SystemExit(f"unsafe_file_target={path}")
    return sha256_file(path)


def ensure_safe_target(target: Path) -> None:
    resolved = target.expanduser()
    allowed_roots = (LIVE_SKILLS, LIVE_AGENTS)
    if not any(
        resolved == root or root in resolved.parents for root in allowed_roots
    ):
        raise SystemExit(f"target_outside_live_runtime={target}")


def build_actions() -> list[dict[str, Any]]:
    actions: list[dict[str, Any]] = []
    for name in SKILL_DIRS:
        actions.append(
            {
                "kind": "create_dir",
                "source": f"portable-runtime/.codex/skills/{name}",
                "target": f"/Users/hinchamtsang/.codex/skills/{name}",
            }
        )
    for kind, source, target in FILE_ACTIONS:
        actions.append({"kind": kind, "source": source, "target": target})
    return actions


def observe_action(action: dict[str, Any]) -> dict[str, Any]:
    source = PROJECT / action["source"]
    target = Path(action["target"])
    ensure_safe_target(target)
    if action["kind"] == "create_dir":
        source_hash = tree_hash(source)
        target_hash = tree_hash(target)
        if source_hash is None:
            raise SystemExit(f"missing_source_dir={source}")
        if target_hash not in {None, source_hash}:
            raise SystemExit(f"unexpected_existing_target_dir={target}:{target_hash}")
    else:
        if not source.is_file() or source.is_symlink():
            raise SystemExit(f"missing_or_unsafe_source_file={source}")
        source_hash = sha256_file(source)
        target_hash = file_hash(target)
        if action["kind"] == "create_file" and target_hash not in {None, source_hash}:
            raise SystemExit(f"unexpected_existing_target_file={target}:{target_hash}")
    state = "already_applied" if target_hash == source_hash else "waiting_apply"
    return {
        **action,
        "source_sha256": source_hash,
        "target_pre_sha256": target_hash,
        "state": state,
    }


def compute_digest(entries: list[dict[str, Any]]) -> str:
    subject = {
        "schema_version": "paishu/executive-owner-skill-live-mirror-plan-v1",
        "entries": entries,
    }
    return "sha256:" + hashlib.sha256(canonical_json(subject)).hexdigest()


def write_plan(path: Path) -> dict[str, Any]:
    entries = [observe_action(action) for action in build_actions()]
    plan = {
        "schema_version": "paishu/executive-owner-skill-live-mirror-plan-v1",
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "authority": "portable-runtime",
        "mutation_authority": "A2_plan_bound",
        "delete_authority": False,
        "provider_action": False,
        "entry_count": len(entries),
        "entries": entries,
        "plan_digest": compute_digest(entries),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return plan


def load_plan(path: Path, supplied_digest: str) -> dict[str, Any]:
    plan = json.loads(path.read_text(encoding="utf-8"))
    entries = plan.get("entries")
    if not isinstance(entries, list):
        raise SystemExit("invalid_plan_entries")
    expected = compute_digest(entries)
    if expected != plan.get("plan_digest") or expected != supplied_digest:
        raise SystemExit(f"plan_digest_mismatch expected={expected}")
    if plan.get("delete_authority") is not False or plan.get("provider_action") is not False:
        raise SystemExit("invalid_plan_authority_flags")
    return plan


def validate_before_apply(entry: dict[str, Any]) -> None:
    observed = observe_action(
        {"kind": entry["kind"], "source": entry["source"], "target": entry["target"]}
    )
    if observed["source_sha256"] != entry["source_sha256"]:
        raise SystemExit(f"source_hash_drift={entry['source']}")
    allowed_target_hashes = {entry["target_pre_sha256"], entry["source_sha256"]}
    if observed["target_pre_sha256"] not in allowed_target_hashes:
        raise SystemExit(
            f"target_hash_drift={entry['target']} observed={observed['target_pre_sha256']}"
        )


def copy_dir(source: Path, target: Path) -> None:
    if target.exists():
        if tree_hash(target) == tree_hash(source):
            return
        raise SystemExit(f"refuse_existing_nonidentical_dir={target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, target, ignore=shutil.ignore_patterns(*JUNK_NAMES, "*.pyc", "*.pyo"))


def apply_plan(plan: dict[str, Any]) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    for entry in plan["entries"]:
        validate_before_apply(entry)
    for entry in plan["entries"]:
        source = PROJECT / entry["source"]
        target = Path(entry["target"])
        if entry["kind"] == "create_dir":
            copy_dir(source, target)
            post_hash = tree_hash(target)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            post_hash = file_hash(target)
        if post_hash != entry["source_sha256"]:
            raise SystemExit(f"post_hash_mismatch={target}")
        results.append(
            {
                "target": entry["target"],
                "kind": entry["kind"],
                "status": "verified",
                "post_sha256": post_hash,
            }
        )
    receipt = {
        "schema_version": "paishu/executive-owner-skill-live-mirror-receipt-v1",
        "applied_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "plan_digest": plan["plan_digest"],
        "status": "verified",
        "entry_count": len(results),
        "delete_authority": False,
        "provider_action": False,
        "results": results,
    }
    RECEIPT_PATH.write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return receipt


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write-plan", action="store_true")
    mode.add_argument("--apply", action="store_true")
    parser.add_argument("--plan", default=str(PLAN_PATH))
    parser.add_argument("--plan-digest")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    plan_path = Path(args.plan)
    if args.write_plan:
        plan = write_plan(plan_path)
        print(json.dumps({"ok": True, "plan": str(plan_path), "plan_digest": plan["plan_digest"], "entry_count": plan["entry_count"]}, ensure_ascii=False, indent=2))
        return 0
    if not args.plan_digest:
        raise SystemExit("--plan-digest is required with --apply")
    plan = load_plan(plan_path, args.plan_digest)
    receipt = apply_plan(plan)
    print(json.dumps({"ok": True, "receipt": str(RECEIPT_PATH), "plan_digest": receipt["plan_digest"], "entry_count": receipt["entry_count"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
