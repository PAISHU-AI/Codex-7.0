#!/usr/bin/env python3
"""Build the hash-bound WAITING_APPROVAL packet; never grant authority."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
TRANSACTION = HERE.parent
WORKSPACE = TRANSACTION.parents[3]
CANDIDATE_AGENTS = TRANSACTION / "candidate/staging-tree/portable-runtime/.codex/agents"
PORTABLE_AGENTS = WORKSPACE / "portable-runtime/.codex/agents"


def sha_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def target(relative: str) -> dict[str, str]:
    canonical = PORTABLE_AGENTS / relative
    candidate = CANDIDATE_AGENTS / relative
    return {
        "relative_path": relative,
        "canonical_realpath": str(canonical.resolve(strict=True)),
        "candidate_realpath": str(candidate.resolve(strict=True)),
        "pre_sha256": sha_file(canonical),
        "candidate_sha256": sha_file(candidate),
    }


def main() -> int:
    shadow = load(TRANSACTION / "shadow-report.json")
    memory_plan = load(TRANSACTION / "memory-audit/memory-union-plan.json")
    zero = load(TRANSACTION / "evidence/zero-canonical-mutation-report.json")
    targets = [
        target("paishu-ceo-agent.toml"),
        target("paishu-ceo-agent/AGENT_RUNTIME.md"),
        target("paishu-ceo-agent/contracts/single-entry-contract.md"),
        target("paishu-ceo-agent/contracts/skill-evolution-contract.md"),
        target("paishu-ceo-agent/scripts/repetition_store.py"),
    ]
    body = {
        "schema": "paishu-ceo-agent/evolution-waiting-approval-v1",
        "transaction_id": "0e740c82-e14e-428d-8a7b-a3ba88c470f9",
        "run_id": "646f5583-8794-41c2-a368-f43129fc1962",
        "plan_lineage_id": "b5e0bdd0-7792-40ef-8b6d-9203c7cd7877",
        "state": "WAITING_APPROVAL",
        "status": "waiting_approval",
        "mutation_authority": False,
        "approval_actor": "separate-rule-governor-later-transaction",
        "self_approval": False,
        "ceo_evolution_candidate": {
            "candidate_id": "user-sponsored-direct-skill-policy-v1",
            "candidate_staging_root": str((TRANSACTION / "candidate/staging-tree").resolve()),
            "candidate_staging_tree_sha256": shadow["candidate"]["staging_tree_sha256"],
            "changed_file_count": len(targets),
            "exact_portable_targets": targets,
            "shadow_status": shadow["status"],
            "score_gain_points": shadow["score_gain_points"],
            "deterministic_unit_test_count": shadow["unit_test_count"],
            "candidate_edit_approval_boundary": "future-plan-bound-A3-for-exact-Portable-targets-only",
            "live_sync_boundary": "separate-later-A4-after-Portable-validation",
            "current_rebuild_boundary": "separate-later-A4-after-fresh-session-and-package-gates",
        },
        "user_sponsored_direct_skill_semantics": {
            "qualification_path": "user-sponsored-direct",
            "named_skill": "paishu-content-os",
            "exact_scope": "skill:paishu-content-os",
            "future_portable_target": "portable-runtime/.codex/skills/paishu-content-os",
            "request_digest": "sha256:358f9d43fb2e061ead5e2dca347785967e93c328e70c69bbc3b7e1ba20508fc6",
            "repetition_evidence_used": False,
            "staging_and_evaluation_eligibility_only": True,
            "full_safety_evaluation_portable_first_release_gates_required": True,
            "implicit_promotion_authority": False,
            "runtime_skill_dispatch": False,
        },
        "automatic_skill_evolution_semantics": {
            "minimum_qualifying_occurrences": 3,
            "minimum_independent_run_ids": 2,
            "thresholds_unchanged": True,
            "automatic_candidates_function_unchanged": shadow["automatic_3_2_function_unchanged"],
            "fabricated_evidence": False,
            "direct_path_contributes_occurrences": False,
        },
        "memory_union_plan": {
            "independent_mutation_boundary": True,
            "included_in_ceo_candidate_approval": False,
            "memory_diff_count": memory_plan["item_count"],
            "status": memory_plan["status"],
            "plan_digest": memory_plan["plan_digest"],
            "same_path_conflict_review_items": memory_plan["conflict_owner_review_required"],
            "unresolved_union_hash_items": memory_plan["unresolved_union_hashes"],
            "stage_1_boundary": memory_plan["approval_boundaries"]["stage_1_portable"],
            "stage_2_boundary": memory_plan["approval_boundaries"]["stage_2_live"],
            "memory_mutation_authority": False,
        },
        "artifact_bindings": {
            "frozen_eval": {"path": str((TRANSACTION / "frozen-eval/evaluation-manifest.json").resolve()), "sha256": sha_file(TRANSACTION / "frozen-eval/evaluation-manifest.json")},
            "candidate_staging_tree": {"path": str((TRANSACTION / "candidate/staging-tree").resolve()), "sha256": shadow["candidate"]["staging_tree_sha256"], "digest_kind": "deterministic-tree-v1"},
            "shadow_report": {"path": str((TRANSACTION / "shadow-report.json").resolve()), "sha256": sha_file(TRANSACTION / "shadow-report.json")},
            "memory_diff_audit": {"path": str((TRANSACTION / "memory-audit/memory-diff-audit.json").resolve()), "sha256": sha_file(TRANSACTION / "memory-audit/memory-diff-audit.json")},
            "memory_union_plan": {"path": str((TRANSACTION / "memory-audit/memory-union-plan.json").resolve()), "sha256": sha_file(TRANSACTION / "memory-audit/memory-union-plan.json")},
            "deterministic_tests": {"path": str((TRANSACTION / "evidence/deterministic-test-report.json").resolve()), "sha256": sha_file(TRANSACTION / "evidence/deterministic-test-report.json")},
            "zero_mutation_report": {"path": str((TRANSACTION / "evidence/zero-canonical-mutation-report.json").resolve()), "sha256": sha_file(TRANSACTION / "evidence/zero-canonical-mutation-report.json")},
            "lineage_contamination_audit": {"path": str((TRANSACTION / "evidence/lineage-contamination-audit.json").resolve()), "sha256": sha_file(TRANSACTION / "evidence/lineage-contamination-audit.json")},
        },
        "zero_mutation": {
            "status": zero["status"],
            "portable": not zero["portable_mutation"],
            "live": not zero["live_mutation"],
            "current": not zero["current_mutation"],
            "memory_roots": not zero["memory_mutation"],
            "runtime_authority": not zero["runtime_authority_mutation"],
        },
        "forbidden_without_later_exact_approval": [
            "promote-candidate-to-Portable",
            "synchronize-Live",
            "install-Skill",
            "rebuild-Current",
            "mutate-memory-root",
            "change-runtime-authority",
            "self-approve-or-finally-validate",
        ],
        "next_safe_action": "separate Rule Governor reviews this exact packet and either rejects it or opens a new plan-bound approval transaction",
    }
    body["packet_digest"] = sha_bytes(
        (json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n").encode()
    )
    output = HERE / "WAITING_APPROVAL.json"
    if output.exists():
        raise RuntimeError("refusing to overwrite WAITING_APPROVAL packet")
    output.write_text(json.dumps(body, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (HERE / "WAITING_APPROVAL.SHA256.txt").write_text(sha_file(output) + "  WAITING_APPROVAL.json\n", encoding="utf-8")
    print(json.dumps({"state": body["state"], "packet_digest": body["packet_digest"], "sha256": sha_file(output)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
