#!/usr/bin/env python3
"""Compile the reviewed 55-item allowlist and final mutation-free A2 proposal."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[3]
SUPPORT = Path(__file__).resolve().parent
MEMORY_CANDIDATES = SUPPORT / "reviewed-memory-candidates"
SKILL_CANDIDATE = SUPPORT / "reviewed-skill-candidate/print-image-reconstruction"
PORTABLE_MEMORY = PROJECT / "portable-runtime/.codex/memories"
LIVE_MEMORY = Path("/Users/hinchamtsang/.codex/memories")
PORTABLE_SKILLS = PROJECT / "portable-runtime/.codex/skills"
GENERATED_AT = "2026-08-22T15:39:46+08:00"


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def file_sha(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def without_prefix(value: str | None) -> str | None:
    if value is None:
        return None
    return value.removeprefix("sha256:")


def memory_candidate_map() -> dict[str, Path]:
    names = [
        "2026-08-21T05-08-37-MGov-global_runtime_memory_root_fix_fusion_and_release_2026_08_22.md",
        "2026-08-21T14-31-12-bgCl-explain_agent_memory_hub_architecture_value.md",
        "2026-08-21T19-59-18-BbgC-readonly_prompt_slimming_comparison_and_routing_safety_matri.md",
    ]
    mapping = {
        "MEMORY.md": MEMORY_CANDIDATES / "MEMORY.candidate.md",
        "memory_summary.md": MEMORY_CANDIDATES / "memory_summary.candidate.md",
        "raw_memories.md": MEMORY_CANDIDATES / "raw_memories.candidate.md",
    }
    mapping.update({f"rollout_summaries/{name}": MEMORY_CANDIDATES / "rollout_summaries" / name for name in names})
    return mapping


def build_allowlist() -> tuple[Path, dict]:
    review_path = SUPPORT / "FULL-CLOSURE-MEMORY-DRIFT-REVIEW.json"
    review = load(review_path)
    candidates = memory_candidate_map()
    rows = []
    portable_actions = []
    live_actions = []
    counts: dict[str, int] = {}

    for row in review["rows"]:
        relative = row["relative_path"]
        portable_path = PORTABLE_MEMORY / relative
        live_path = LIVE_MEMORY / relative
        kind = row["kind"]
        if kind == "portable-only":
            candidate_sha = without_prefix(row["portable"]["sha256"])
            disposition = "portable-existing-to-live-a2-candidate"
            portable_action = None
            live_source = portable_path
        elif kind == "live-only":
            candidate_path = candidates[relative]
            candidate_sha = file_sha(candidate_path)
            disposition = "reviewed-live-intake-to-portable-a1-then-live-a2"
            portable_action = {
                "source_path": str(candidate_path.resolve()),
                "source_sha256": candidate_sha,
                "target_path": str(portable_path),
                "target_pre_sha256": "missing",
                "target_post_sha256": candidate_sha,
                "content_class": row["content_class"],
            }
            live_source = portable_path
        elif kind == "same-path-difference":
            candidate_path = candidates[relative]
            candidate_sha = file_sha(candidate_path)
            disposition = "union-first-portable-aggregate-a1-then-live-a2"
            portable_action = {
                "source_path": str(candidate_path.resolve()),
                "source_sha256": candidate_sha,
                "target_path": str(portable_path),
                "target_pre_sha256": without_prefix(row["portable"]["sha256"]),
                "target_post_sha256": candidate_sha,
                "content_class": row["content_class"],
            }
            live_source = portable_path
        else:
            raise ValueError(f"unsupported difference kind {kind}")

        if portable_action:
            portable_actions.append(portable_action)
        live_action = {
            "source_path_after_portable_phase": str(live_source),
            "source_post_sha256": candidate_sha,
            "target_path": str(live_path),
            "target_pre_sha256": "missing" if row["live"] is None else without_prefix(row["live"]["sha256"]),
            "target_post_sha256": candidate_sha,
            "content_class": row["content_class"],
        }
        live_actions.append(live_action)
        counts[disposition] = counts.get(disposition, 0) + 1
        rows.append(
            {
                "relative_path": relative,
                "original_kind": kind,
                "content_class": row["content_class"],
                "privacy_scan": row["privacy_scan"],
                "unique_memory_evidence": row["unique_memory_evidence"],
                "reference_evidence": row["reference_evidence"],
                "final_disposition": disposition,
                "portable_action": portable_action,
                "live_action": live_action,
                "mutation_authority": False,
            }
        )

    if len(rows) != 55 or len(portable_actions) != 6 or len(live_actions) != 55:
        raise ValueError("reviewed memory action counts are not 55/6/55")
    allowlist = {
        "schema_version": "paishu-memory/full-closure-reviewed-allowlist-v1",
        "generated_at": GENERATED_AT,
        "mutation_authority": False,
        "source_review_path": str(review_path.resolve()),
        "source_review_sha256": file_sha(review_path),
        "difference_count": len(rows),
        "manual_check_count": 0,
        "privacy_rejected_count": 0,
        "final_disposition_counts": counts,
        "portable_a1_targets": portable_actions,
        "live_a2_targets": live_actions,
        "rows": rows,
        "portable_target_set_digest": sha_bytes(canonical(portable_actions)),
        "live_target_set_digest": sha_bytes(canonical(live_actions)),
        "raw_sessions_read": False,
        "raw_rollout_history_modified": False,
        "raw_live_bytes_copied_backward": False,
        "postconditions": [
            "six reviewed candidates are promoted Portable-first under exact A1 binding",
            "all 55 exact Portable-owned targets are mirrored to Live under exact A2 and platform permission",
            "Portable and Live complete non-.git Memory inventories are identical",
            "fresh-session discovery completes before the post-fresh Memory settlement",
        ],
    }
    output = SUPPORT / "MEMORY-UNION-FINAL-ALLOWLIST.json"
    output.write_text(json.dumps(allowlist, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output, allowlist


def skill_actions() -> list[dict]:
    plan = load(SUPPORT / "PRINT-IMAGE-RECONSTRUCTION-PORTABLE-PROMOTION-PLAN.json")
    actions = []
    for row in plan["exact_targets"]:
        actions.append(
            {
                "source_path": str((SKILL_CANDIDATE / row["relative_path"]).resolve()),
                "source_sha256": row["post_sha256"],
                "target_path": str((PORTABLE_SKILLS / "print-image-reconstruction" / row["relative_path"]).resolve()),
                "target_pre_sha256": row["pre_sha256"],
                "target_post_sha256": row["post_sha256"],
            }
        )
    return actions


def build_final_proposal(allowlist_path: Path, allowlist: dict) -> Path:
    prior = load(SUPPORT / "FULL-CLOSURE-A2-PROPOSAL.json")
    skill_plan_path = SUPPORT / "PRINT-IMAGE-RECONSTRUCTION-PORTABLE-PROMOTION-PLAN.json"
    skill_audit_path = SUPPORT / "SKILL-AUDIT-PRINT-IMAGE-RECONSTRUCTION.json"
    memory_a1 = allowlist["portable_a1_targets"]
    skill_a1 = skill_actions()
    runtime_live = prior["runtime_sync_slice"]["exact_targets"]
    memory_live = allowlist["live_a2_targets"]
    manifests = prior["manifest_refresh_slice"]["exact_targets"]
    current = prior["current_rebuild_slice"]["exact_targets"]
    target_set = {
        "portable_memory_a1": memory_a1,
        "portable_skill_a1": skill_a1,
        "manifest_a2": manifests,
        "live_runtime_a2": runtime_live,
        "live_memory_a2": memory_live,
        "current_a2": current,
    }
    target_set_digest = sha_bytes(canonical(target_set))
    control_plane = {
        "predecessor_queue_path": prior["predecessor_lineage"]["queue_path"],
        "predecessor_queue_revision": prior["predecessor_lineage"]["revision"],
        "predecessor_queue_sha256": prior["predecessor_lineage"]["queue_sha256"],
        "successor_run_id": "run-20260822-160500-progressive-routing-full-closure-successor",
        "successor_queue_path": str((PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260822-160500-progressive-routing-full-closure-successor.json").resolve()),
        "successor_queue_precondition": "missing",
        "fresh_audit_directory": str((PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260822-160500").resolve()),
        "fresh_audit_directory_precondition": "missing",
        "post_audit_directory": str((PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260822-160500-post").resolve()),
        "post_audit_directory_precondition": "missing",
    }
    proposal = {
        "schema_version": "paishu-progressive-routing/full-closure-final-a2-proposal-v1",
        "proposal_id": "full-closure-final-a2-proposal-20260822-160500",
        "generated_at": GENERATED_AT,
        "status": "waiting_exact_phased_A2",
        "mutation_authority": False,
        "runtime_mutation_performed": False,
        "handoff": {
            "route_contract": "CEO_SCOPE_V1",
            "mode": "REMEDIATE",
            "match_reason": "cross_layer_runtime_governance_requires_ceo",
            "scope": "GLOBAL_CONTROL_PLANE",
        },
        "readiness": {
            "manual_review_complete": True,
            "memory_manual_check_count": 0,
            "skill_manual_check_count": 0,
            "sufficient_to_request_executable_a2": True,
            "immediately_mutation_authorized": False,
            "fresh_audit_and_prehash_rebind_required": True,
            "platform_permission_still_separate": True,
        },
        "authority_binding": prior["authority_and_runtime_binding"],
        "predecessor_lineage": prior["predecessor_lineage"],
        "control_plane_successor": control_plane,
        "reviewed_candidates": {
            "memory_allowlist_path": str(allowlist_path.resolve()),
            "memory_allowlist_sha256": file_sha(allowlist_path),
            "memory_candidate_manifest_path": str((MEMORY_CANDIDATES / "MEMORY-CANDIDATE-MANIFEST.json").resolve()),
            "memory_candidate_manifest_sha256": file_sha(MEMORY_CANDIDATES / "MEMORY-CANDIDATE-MANIFEST.json"),
            "skill_audit_path": str(skill_audit_path.resolve()),
            "skill_audit_sha256": file_sha(skill_audit_path),
            "skill_promotion_plan_path": str(skill_plan_path.resolve()),
            "skill_promotion_plan_sha256": file_sha(skill_plan_path),
            "skill_distribution_boundary": "personal Portable candidate only; public/colleague redistribution blocked pending independent rights review",
        },
        "exact_target_counts": {
            "portable_memory_a1": len(memory_a1),
            "portable_skill_a1": len(skill_a1),
            "manifest_a2": len(manifests),
            "live_runtime_a2": len(runtime_live),
            "live_memory_a2": len(memory_live),
            "current_a2": len(current),
            "total": sum(len(value) for value in target_set.values()),
        },
        "exact_target_set": target_set,
        "target_set_digest_algorithm": "sha256(canonical-json-utf8-no-lf over exact_target_set)",
        "target_set_digest": target_set_digest,
        "phases": [
            {
                "order": 0,
                "name": "fresh-successor-status-audit-freeze",
                "authority": "A1 Queue/evidence only",
                "platform_permission": "workspace-only",
                "targets": control_plane,
                "postconditions": ["same Queue ID", "fresh strict seven-artifact G01-G15 Audit", "current catalog/registry/engine hashes", "all exact source and prehashes revalidated"],
            },
            {
                "order": 1,
                "name": "portable-first-reviewed-promotion",
                "authority": "exact A1 / legacy-internal-A3",
                "platform_permission": "workspace Portable write boundary",
                "target_groups": ["portable_memory_a1", "portable_skill_a1"],
                "postconditions": ["six reviewed Memory candidates promoted", "eight reviewed Skill files promoted", "Portable-only validators pass", "no Live or Current write"],
            },
            {
                "order": 2,
                "name": "manifest-refresh",
                "authority": "exact A2",
                "platform_permission": "workspace governed-manifest write boundary",
                "target_groups": ["manifest_a2"],
                "postconditions": ["14 exact manifest outputs", "installed-by-route remains absent", "if post-Live freshness requires a second refresh, stop and freeze a new exact 14-target prehash instead of reusing this authority"],
            },
            {
                "order": 3,
                "name": "live-execution-mirror",
                "authority": "exact A2 / legacy-internal-A4",
                "platform_permission": "separate HOME .codex write permission",
                "target_groups": ["live_runtime_a2", "live_memory_a2"],
                "postconditions": ["10 Runtime targets exact Portable parity", "55 Memory targets exact Portable parity", "Skill Live tree remains byte-identical without rewrite", "complete Runtime/Memory audit has zero controlled diffs"],
            },
            {
                "order": 4,
                "name": "post-audit-fresh-session-memory-settlement",
                "authority": "A1 isolated evidence",
                "platform_permission": "fresh-session user action may be required",
                "postconditions": ["strict post-audit seven artifacts pass", "Registry discovered as Shadow-only", "post-fresh Memory settlement passes", "runtime-version.json unchanged"],
            },
            {
                "order": 5,
                "name": "current-rebuild",
                "authority": "exact A2 / legacy-internal-A4",
                "platform_permission": "separate Current replacement permission",
                "target_groups": ["current_a2"],
                "postconditions": ["exact six sole-Current artifacts replaced", "no second version or archive remains", "rebuilt Current is the only release subject"],
            },
            {
                "order": 6,
                "name": "release-gates-closeout",
                "authority": "A1 verification/evidence",
                "platform_permission": "no restore apply; validators only",
                "postconditions": ["runtime parity", "restore dry-run ready", "package freshness", "checksum", "full release", "Queue closeout with no residual blocker/manual_check"],
            },
        ],
        "runtime_version": prior["authority_and_runtime_binding"],
        "stop_conditions": [
            "Queue/catalog/capability-registry/engine/audit-lineage/source/prehash/target-set/plan digest drift",
            "any unresolved privacy, unique-memory, reference, provenance, license, route or overlap evidence",
            "any raw Live byte is proposed for Portable without the reviewed candidate hash",
            "installed-by-route appears",
            "runtime-version.json changes while the progressive Registry remains Shadow-only",
            "Skill is proposed for public/colleague redistribution without independent rights review",
            "manifest freshness after Live sync requires a second refresh but no fresh exact 14-target prehash/A2 exists",
            "any provider, deletion, installation, publication, permission change or restore apply is requested",
        ],
        "forbidden": [
            "no mutation under this proposal artifact",
            "no Queue claim or lease until fresh successor and authorization validation",
            "no raw sessions, hidden prompts, reasoning or tool payload reads",
            "no Live or Current write without separate platform permission",
            "no delete, install, provider, publish, permission change or restore apply",
        ],
        "recommended_unique_authorization_sentence": "TO_BE_FILLED_AFTER_DIGESTS",
        "plan_digest_algorithm": "sha256(canonical-json-utf8-no-lf with plan_digest=null and recommended_unique_authorization_sentence placeholder normalized)",
        "plan_digest": None,
    }
    plan_view = dict(proposal)
    plan_view["plan_digest"] = None
    plan_view["recommended_unique_authorization_sentence"] = "<DIGEST-BOUND-AUTHORIZATION-SENTENCE>"
    plan_digest = sha_bytes(canonical(plan_view))
    proposal["plan_digest"] = plan_digest
    proposal["recommended_unique_authorization_sentence"] = (
        "我批准按 FULL-CLOSURE-FINAL-A2-PROPOSAL 的分阶段边界继续同一 Queue lineage：绑定 predecessor Queue "
        + prior["predecessor_lineage"]["queue_id"]
        + " rev172 SHA-256 "
        + prior["predecessor_lineage"]["queue_sha256"]
        + "、完整 target-set digest "
        + target_set_digest
        + "、plan digest "
        + plan_digest
        + "；先创建提案指定的唯一 fresh successor 并完成 fresh STATUS/G01-G15 AUDIT 与全部 prehash 复验，再依次执行 14 个 Portable-first Memory/Skill A1 targets、14 个 manifest A2 targets、65 个 Live A2 targets 和 6 个 Current A2 targets；每个 A2 阶段仍需适用平台权限，任一 Queue/catalog/registry/engine/source/target/prehash/digest/freshness 漂移即授权失效；不得删除、安装、调用 provider、发布、改权限、执行 restore apply 或把 print-image-reconstruction 纳入 public/colleague redistribution。"
    )
    output = SUPPORT / "FULL-CLOSURE-FINAL-A2-PROPOSAL.json"
    output.write_text(json.dumps(proposal, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def main() -> None:
    allowlist_path, allowlist = build_allowlist()
    proposal_path = build_final_proposal(allowlist_path, allowlist)
    print(
        json.dumps(
            {
                "ok": True,
                "allowlist": str(allowlist_path),
                "allowlist_sha256": file_sha(allowlist_path),
                "proposal": str(proposal_path),
                "proposal_sha256": file_sha(proposal_path),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
