#!/usr/bin/env python3
"""Read-only exact Portable/Live memory audit and union-first remediation plan."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
TRANSACTION = HERE.parent
WORKSPACE = TRANSACTION.parents[3]
LIVE = Path.home() / ".codex/memories"
PORTABLE = WORKSPACE / "portable-runtime/.codex/memories"
UNION_SCRIPT = WORKSPACE / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py"


def load_union_module():
    spec = importlib.util.spec_from_file_location("durable_memory_union", UNION_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load durable memory union module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def digest_payload(value: Any) -> str:
    encoded = (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def file_sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def is_subsequence(smaller: list[str], larger: list[str]) -> bool:
    position = 0
    for value in larger:
        if position < len(smaller) and smaller[position] == value:
            position += 1
    return position == len(smaller)


def line_metrics(live_path: Path, portable_path: Path) -> dict[str, Any]:
    try:
        live_lines = live_path.read_text(encoding="utf-8").splitlines(keepends=True)
        portable_lines = portable_path.read_text(encoding="utf-8").splitlines(keepends=True)
    except UnicodeDecodeError:
        return {
            "utf8": False,
            "lossless_direction": None,
            "owner_review_required": True,
        }
    live_hashes = [hashlib.sha256(line.encode()).hexdigest() for line in live_lines]
    portable_hashes = [hashlib.sha256(line.encode()).hexdigest() for line in portable_lines]
    live_counter = Counter(live_hashes)
    portable_counter = Counter(portable_hashes)
    portable_in_live = is_subsequence(portable_hashes, live_hashes)
    live_in_portable = is_subsequence(live_hashes, portable_hashes)
    if portable_in_live and not live_in_portable:
        direction = "live-to-portable"
    elif live_in_portable and not portable_in_live:
        direction = "portable-to-live"
    else:
        direction = None
    return {
        "utf8": True,
        "live_line_count": len(live_lines),
        "portable_line_count": len(portable_lines),
        "live_unique_line_instances": sum((live_counter - portable_counter).values()),
        "portable_unique_line_instances": sum((portable_counter - live_counter).values()),
        "portable_line_sequence_preserved_by_live": portable_in_live,
        "live_line_sequence_preserved_by_portable": live_in_portable,
        "lossless_direction": direction,
        "owner_review_required": True,
    }


def content_class(relative: str) -> str:
    return "redacted-rollout-summary" if relative.startswith("rollout_summaries/") else "durable-runtime-governance"


def meta_or_absent(value: dict[str, Any] | None) -> dict[str, Any]:
    return {"kind": "absent"} if value is None else {"kind": "file", **value}


def main() -> int:
    union = load_union_module()
    live = union.inventory(LIVE.resolve(strict=True))
    portable = union.inventory(PORTABLE.resolve(strict=True))
    differences = sorted(
        relative for relative in set(live) | set(portable) if live.get(relative) != portable.get(relative)
    )
    items: list[dict[str, Any]] = []
    counts = {"live-only": 0, "portable-only": 0, "same-path-conflict": 0}
    privacy_failures: list[str] = []

    for index, relative in enumerate(differences, start=1):
        live_meta = live.get(relative)
        portable_meta = portable.get(relative)
        if live_meta is None:
            classification = "portable-only"
        elif portable_meta is None:
            classification = "live-only"
        else:
            classification = "same-path-conflict"
        counts[classification] += 1
        item: dict[str, Any] = {
            "item_id": f"MEM-{index:03d}",
            "relative_path": relative,
            "classification": classification,
            "content_class": content_class(relative),
            "before": {
                "live": meta_or_absent(live_meta),
                "portable": meta_or_absent(portable_meta),
            },
        }
        for side, root, meta in (("live", LIVE, live_meta), ("portable", PORTABLE, portable_meta)):
            if meta is None:
                continue
            try:
                union._privacy_check(root / relative, relative, item["content_class"])
                item.setdefault("privacy", {})[side] = "pass"
            except Exception as exc:
                item.setdefault("privacy", {})[side] = exc.__class__.__name__
                privacy_failures.append(item["item_id"] + ":" + side)

        if classification == "live-only":
            item["collision_loss_check"] = {"collision": False, "loss_if_planned_direction_used": False}
            item["source_target_direction"] = "live-to-portable-then-parity-noop"
            item["proposed_after"] = {"portable_sha256": live_meta["sha256"], "live_sha256": live_meta["sha256"]}
            item["stage_1"] = {"action_class": "A3", "source": "live", "target": "portable", "target_precondition": {"kind": "absent"}}
            item["stage_2"] = {"action_class": "A1", "operation": "parity-noop"}
        elif classification == "portable-only":
            item["collision_loss_check"] = {"collision": False, "loss_if_planned_direction_used": False}
            item["source_target_direction"] = "portable-preserve-then-portable-to-live"
            item["proposed_after"] = {"portable_sha256": portable_meta["sha256"], "live_sha256": portable_meta["sha256"]}
            item["stage_1"] = {"action_class": "A1", "operation": "preserve-portable-noop"}
            item["stage_2"] = {"action_class": "A4", "source": "portable", "target": "live", "target_precondition": {"kind": "absent"}}
        else:
            metrics = line_metrics(LIVE / relative, PORTABLE / relative)
            direction = metrics["lossless_direction"]
            item["collision_loss_check"] = {"collision": True, **metrics}
            if direction == "live-to-portable":
                selected_hash = live_meta["sha256"]
                item["source_target_direction"] = "proposed-live-to-portable-after-owner-review"
                item["proposed_after"] = {"portable_sha256": selected_hash, "live_sha256": selected_hash}
                item["stage_1"] = {"action_class": "A3", "source": "live", "target": "portable", "target_precondition": {"kind": "file", "sha256": portable_meta["sha256"], "mode": portable_meta["mode"]}}
                item["stage_2"] = {"action_class": "A1", "operation": "parity-noop"}
            elif direction == "portable-to-live":
                selected_hash = portable_meta["sha256"]
                item["source_target_direction"] = "proposed-portable-to-live-after-owner-review"
                item["proposed_after"] = {"portable_sha256": selected_hash, "live_sha256": selected_hash}
                item["stage_1"] = {"action_class": "A1", "operation": "preserve-portable-noop"}
                item["stage_2"] = {"action_class": "A4", "source": "portable", "target": "live", "target_precondition": {"kind": "file", "sha256": live_meta["sha256"], "mode": live_meta["mode"]}}
            else:
                item["source_target_direction"] = "transaction-local-manual-union-candidate-required"
                item["proposed_after"] = {"portable_sha256": None, "live_sha256": None}
                item["stage_1"] = {"action_class": "A3", "operation": "blocked-pending-reviewed-union-hash"}
                item["stage_2"] = {"action_class": "A4", "operation": "blocked-pending-stage-1"}
        items.append(item)

    audit_body = {
        "schema": "paishu-ceo-agent/memory-diff-audit-v1",
        "transaction_id": "0e740c82-e14e-428d-8a7b-a3ba88c470f9",
        "run_id": "646f5583-8794-41c2-a368-f43129fc1962",
        "operation": "read-only",
        "roots": {"live": str(LIVE.resolve()), "portable": str(PORTABLE.resolve())},
        "inventory": {
            "live_file_count": len(live),
            "portable_file_count": len(portable),
            "live_sha256": union.inventory_digest(live),
            "portable_sha256": union.inventory_digest(portable),
        },
        "difference_count": len(differences),
        "classification_counts": counts,
        "privacy_failure_item_sides": privacy_failures,
        "items": items,
        "memory_mutation_performed": False,
    }
    audit = {**audit_body, "audit_digest": digest_payload(audit_body)}

    unresolved = [item["item_id"] for item in items if item["proposed_after"]["portable_sha256"] is None]
    conflict_reviews = [item["item_id"] for item in items if item["classification"] == "same-path-conflict"]
    plan_body = {
        "schema": "paishu-ceo-agent/memory-union-remediation-plan-v1",
        "transaction_id": "0e740c82-e14e-428d-8a7b-a3ba88c470f9",
        "plan_lineage_id": "b5e0bdd0-7792-40ef-8b6d-9203c7cd7877",
        "source_audit_digest": audit["audit_digest"],
        "strategy": "union-first-portable-first-two-stage",
        "status": "manual_check" if unresolved or conflict_reviews or privacy_failures else "ready-for-separate-approval",
        "mutation_authority": False,
        "current_pre_inventory_sha256": audit["inventory"],
        "item_count": len(items),
        "items": items,
        "conflict_owner_review_required": conflict_reviews,
        "unresolved_union_hashes": unresolved,
        "approval_boundaries": {
            "stage_1_portable": "new-fresh-plan-bound-A3-required",
            "stage_2_live": "new-fresh-plan-bound-A4-and-platform-permission-required-after-stage-1-validation",
            "current_package": "out-of-scope-no-authority",
        },
        "validation_gates": [
            "fresh-inventory-must-match-all-before-hashes-and-difference-allowlist",
            "all-sources-and-reviewed-union-candidates-must-pass-utf8-size-suffix-secret-and-symlink-gates",
            "every-same-path-conflict-requires-owner-reviewed-selected-hash",
            "stage-1-writes-only-exact-portable-targets-with-A3-and-rollback-on-failure",
            "stage-1-post-inventory-must-match-plan-before-stage-2-is-created",
            "stage-2-writes-only-exact-live-targets-with-A4-and-platform-permission",
            "final-live-portable-file-count-hash-mode-and-inventory-parity-required",
            "zero-delete-zero-current-rebuild-zero-unrelated-memory-write",
        ],
        "compensation_scope": {
            "delete_allowed": False,
            "stage_1": "restore-only-written-portable-targets-from-plan-bound-in-memory-preimages-on-same-transaction-failure",
            "stage_2": "restore-only-written-live-targets-from-plan-bound-in-memory-preimages-on-same-transaction-failure",
            "cross-stage_rollback_authority": False,
            "unrelated_paths": "excluded",
        },
        "proposed_final_inventory_sha256": None if unresolved else "determinable-after-owner-conflict-selection",
        "memory_mutation_performed": False,
    }
    plan = {**plan_body, "plan_digest": digest_payload(plan_body)}

    audit_path = HERE / "memory-diff-audit.json"
    plan_path = HERE / "memory-union-plan.json"
    if audit_path.exists() or plan_path.exists():
        raise RuntimeError("refusing to overwrite memory audit artifacts")
    audit_path.write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    plan_path.write_text(json.dumps(plan, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (HERE / "memory-union-plan.SHA256.txt").write_text(file_sha(plan_path) + "  memory-union-plan.json\n", encoding="utf-8")
    print(json.dumps({
        "difference_count": len(differences),
        "audit_sha256": file_sha(audit_path),
        "plan_sha256": file_sha(plan_path),
        "plan_digest": plan["plan_digest"],
        "status": plan["status"],
        "unresolved": unresolved,
    }, sort_keys=True))
    return 0 if len(differences) == 20 and not privacy_failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
