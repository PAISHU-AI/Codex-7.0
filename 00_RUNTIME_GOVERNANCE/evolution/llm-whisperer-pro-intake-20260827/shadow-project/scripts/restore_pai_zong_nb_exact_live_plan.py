#!/usr/bin/env python3
"""Restore the pre-apply exact Live plan from its verified Current manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
PLAN = PROJECT / "00_RUNTIME_GOVERNANCE/evals/pai-zong-nb-full-intake-reconsideration/exact-live-sync-plan.json"
MANIFEST = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_LIVE_SYNC_MANIFEST.json"


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    current = json.loads(PLAN.read_text(encoding="utf-8"))
    entries = []
    for row in manifest["entries"]:
        entries.append(
            {
                "name": row["name"],
                "portable_source": row["portable_source"],
                "live_target": row["live_target"],
                "operation": row["operation"],
                "live_pre_tree_sha256": row["live_pre_tree_sha256"],
                "portable_post_tree_sha256": row["portable_post_tree_sha256"],
                "sync_method": row["sync_method"],
                "action_class": row["action_class"],
                "status": "waiting_apply",
            }
        )

    digest_subject = {
        "route_contract": manifest["route_contract"],
        "mode": manifest["mode"],
        "source_snapshot_sha256": manifest["source_snapshot_sha256"],
        "entries": entries,
    }
    digest = "sha256:" + hashlib.sha256(canonical_json(digest_subject)).hexdigest()
    if digest != manifest["plan_digest"]:
        raise SystemExit(f"manifest cannot reconstruct bound plan: {digest}")

    plan = {
        "schema_version": "paishu-ceo-agent/exact-live-sync-plan-v1",
        "plan_id": manifest["plan_id"],
        "created_at": current.get("created_at"),
        "route_contract": manifest["route_contract"],
        "mode": manifest["mode"],
        "phase": "PLAN",
        "status": "applied-and-verified-by-current-manifest",
        "candidate_basis": "explicit-user-requested-364-row-value-reconsideration",
        "approval_basis": manifest["approval_basis"],
        "external_provider_action_authorized": False,
        "source_snapshot_sha256": manifest["source_snapshot_sha256"],
        "portable_gate": current.get("portable_gate", {}),
        "target_count": len(entries),
        "new_target_count": sum(row["operation"] == "create-exact-mirror" for row in entries),
        "existing_target_count": sum(row["operation"] == "replace-exact-mirror" for row in entries),
        "entries": entries,
        "plan_digest": digest,
        "current_package_pre_hashes": manifest.get("current_package_pre_hashes"),
        "application_evidence": "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_LIVE_SYNC_MANIFEST.json",
        "next_gate": manifest.get("next_gate"),
    }
    PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "ok": True,
                "restored_plan_digest": digest,
                "target_count": len(entries),
                "new_target_count": plan["new_target_count"],
                "existing_target_count": plan["existing_target_count"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
