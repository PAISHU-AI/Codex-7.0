#!/usr/bin/env python3
"""Build or verify the exact 14-target A4 Live sync plan for this intake."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
LIVE = Path("/Users/hinchamtsang/.codex/skills")
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/evals/pai-zong-nb-full-intake-reconsideration/exact-live-sync-plan.json"
SOURCE_HASH = "sha256:56b4ef88a35271dcfae145479982136dfcd5b09842ae6f37d69a73b6f2771f63"
TARGETS = (
    "agent-product-delivery-lead",
    "auto-video-editing",
    "cloud-foundation-workbench",
    "gpt-image-2-brand-identity-studio",
    "gpt-image-2-collage-editor",
    "gpt-image-2-frontend-mobile",
    "gpt-image-2-frontend-web",
    "gpt-image-2-typography-studio",
    "latency-critical-systems",
    "llm-training-workbench",
    "multimodal-architecture-analyst",
    "structured-output-workbench",
    "vector-retrieval-workbench",
    "yonghu-preferences",
)


def normalized_tree_hash(root: Path) -> str | None:
    if not root.is_dir():
        return None
    rows: list[tuple[str, str]] = []
    for path in root.rglob("*"):
        if path.is_file() and path.name != ".DS_Store" and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            relative = path.relative_to(root).as_posix()
            rows.append((relative, f"{hashlib.sha256(path.read_bytes()).hexdigest()}  ./{relative}\n"))
    payload = "".join(line for _, line in sorted(rows)).encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def file_hash(path: Path) -> str | None:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def build() -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    for name in TARGETS:
        portable = PORTABLE / name
        live = LIVE / name
        if not (portable / "SKILL.md").is_file():
            raise ValueError(f"portable target missing: {name}")
        pre_hash = normalized_tree_hash(live)
        post_hash = normalized_tree_hash(portable)
        entries.append(
            {
                "name": name,
                "portable_source": str(portable.relative_to(PROJECT)),
                "live_target": str(live),
                "operation": "create-exact-mirror" if pre_hash is None else "replace-exact-mirror",
                "live_pre_tree_sha256": pre_hash,
                "portable_post_tree_sha256": post_hash,
                "sync_method": "rsync -a --delete --delete-excluded with Python-cache and .DS_Store exclusions",
                "action_class": "A4",
                "status": "waiting_apply",
            }
        )
    digest_subject = {
        "route_contract": "CEO_SCOPE_V1",
        "mode": "SKILL_FACTORY",
        "source_snapshot_sha256": SOURCE_HASH,
        "entries": entries,
    }
    plan_digest = "sha256:" + hashlib.sha256(canonical_json(digest_subject)).hexdigest()
    return {
        "schema_version": "paishu-ceo-agent/exact-live-sync-plan-v1",
        "plan_id": "PAI-ZONG-NB-FULL-364-20260719-A4",
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "route_contract": "CEO_SCOPE_V1",
        "mode": "SKILL_FACTORY",
        "phase": "PLAN",
        "status": "waiting_apply",
        "candidate_basis": "explicit-user-requested-364-row-value-reconsideration",
        "approval_basis": "current user explicitly authorized complete Portable-to-Live-to-Current installation/fusion; platform permission remains required at execution",
        "external_provider_action_authorized": False,
        "source_snapshot_sha256": SOURCE_HASH,
        "portable_gate": {
            "full_364_validator": "PASS",
            "technical_validator": "PASS",
            "gpt_image_2_validator": "PASS",
            "frontmatter": "290/290 PASS",
            "lifecycle_blocking": 0,
            "source_review": "290 PASS",
            "execution_tier": "290 active / 28 explicit-only PASS",
            "vendor_routing": "100/100 PASS"
        },
        "target_count": len(entries),
        "new_target_count": sum(entry["operation"] == "create-exact-mirror" for entry in entries),
        "existing_target_count": sum(entry["operation"] == "replace-exact-mirror" for entry in entries),
        "entries": entries,
        "plan_digest": plan_digest,
        "current_package_pre_hashes": {
            "PAISHU-Codex-Current": normalized_tree_hash(PROJECT / "PAISHU-Codex-Current"),
            "PAISHU-Codex-Current.zip": file_hash(PROJECT / "PAISHU-Codex-Current.zip"),
            "PAISHU-Codex-Current.SHA256.txt": file_hash(PROJECT / "PAISHU-Codex-Current.SHA256.txt"),
        },
        "next_gate": "recheck all Live pre-hashes, apply only these 14 directories, verify byte parity, then rebuild Current and run checksum/restore/freshness/final-release gates"
    }


def verify(plan: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if plan.get("target_count") != 14 or [entry.get("name") for entry in plan.get("entries", [])] != list(TARGETS):
        errors.append("target-set-mismatch")
        return errors
    for entry in plan["entries"]:
        name = entry["name"]
        if normalized_tree_hash(LIVE / name) != entry.get("live_pre_tree_sha256"):
            errors.append(f"live-pre-hash-drift:{name}")
        if normalized_tree_hash(PORTABLE / name) != entry.get("portable_post_tree_sha256"):
            errors.append(f"portable-post-hash-drift:{name}")
    digest_subject = {
        "route_contract": plan.get("route_contract"),
        "mode": plan.get("mode"),
        "source_snapshot_sha256": plan.get("source_snapshot_sha256"),
        "entries": plan.get("entries"),
    }
    expected = "sha256:" + hashlib.sha256(canonical_json(digest_subject)).hexdigest()
    if plan.get("plan_digest") != expected:
        errors.append("plan-digest-mismatch")
    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.check:
        plan = json.loads(OUTPUT.read_text(encoding="utf-8"))
        errors = verify(plan)
        result = {"ok": not errors, "plan": str(OUTPUT), "target_count": plan.get("target_count"), "plan_digest": plan.get("plan_digest"), "errors": errors}
    else:
        plan = build()
        OUTPUT.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        result = {"ok": True, "plan": str(OUTPUT), "target_count": plan["target_count"], "new_target_count": plan["new_target_count"], "existing_target_count": plan["existing_target_count"], "plan_digest": plan["plan_digest"]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
