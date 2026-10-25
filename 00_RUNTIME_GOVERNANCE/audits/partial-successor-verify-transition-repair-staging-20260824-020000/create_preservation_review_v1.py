#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import stat
from pathlib import Path
from typing import Any

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
MEMORY_AUDIT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Memory-Audit-20260824-041000"
MEMORY_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-memory-drift-governed-successor.json"
PREDECESSOR = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
OUTPUT = MEMORY_AUDIT / "preservation-review-v1"
ENGINE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
QUEUE_SHA = "946a743a071bfce97c916be9e16f6fda263a0fec51b6f5c5dacad739f61152fe"
PREDECESSOR_SHA = "475fe7579119c9df04f71f3b04069f67b88176012bf0f64d606e425bf0e50e84"
TARGET_DIGEST = "8c60069ade0e5a756a971379cc4494b059bfaa650fbd161ebef31df123931865"
PLAN_DIGEST = "92b8aa10bfef36f5d0e5d9e2edef9b2e58dbb9ef9b9fc91308e4e8db94a53d40"
PORTABLE_DIGEST = "sha256:4ffdb3aba512fdba768c95e21d9038acee016f4e675867b44b4abc2bc073a3bf"
LIVE_DIGEST = "sha256:a1d53d55c9374df37ee2fd4d17598d5ff1faae13ceb514b85ca61d0a727a9bcb"

LIVE_ONLY_SUMMARIES = {
    "extensions/ad_hoc/notes/20260824T001157+0800-progress-reporting-preference.md": (
        "At every stop, wait, permission gate, blocker, or completion, report an evidence-based stage-weighted progress percentage, completed stages, stop reason, remaining work, write and rollback status, and next action."
    ),
    "rollout_summaries/2026-08-21T05-08-37-MGov-global_runtime_memory_root_fix_fusion_and_release_2026_08_22.md": (
        "Canonical Portable remains the memory authority; disable automatic memory generation while retaining reads, invalidate stale prehashes after host-side drift, preserve raw rollout history, and rebuild Current only after fresh memory parity."
    ),
    "rollout_summaries/2026-08-21T14-31-12-bgCl-explain_agent_memory_hub_architecture_value.md": (
        "Use a four-layer reuse model: authoritative sources, structured knowledge assets, rebuildable retrieval projections, and governed Agent execution; vector hits are leads and critical claims must return to source_uri."
    ),
    "rollout_summaries/2026-08-21T19-59-18-BbgC-readonly_prompt_slimming_comparison_and_routing_safety_matri.md": (
        "Measure prompt cost from actual injection paths, prefer a thin Runtime with detail in canonical contracts, and freeze route golden cases because static marker validation alone cannot prove routing safety."
    ),
}

SECRET = re.compile(
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?i:(?:api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*[^\s<]{8,})"
)
RAW_MARKERS = re.compile(r'(?m)^\s*(?:session_meta|response_item|tool_payload|reasoning)\s*[:=]')
UUID = re.compile(r"\b[0-9a-f]{8}-[0-9a-f-]{27,}\b", re.IGNORECASE)


def canonical(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def exclusive_file(path: Path, payload: bytes, mode: int = 0o600) -> None:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    try:
        os.fchmod(descriptor, mode)
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def metadata(text: str) -> dict[str, str]:
    fields = {}
    for key in ("created_at", "updated_at", "last_verified_at", "authority_scope", "freshness_status", "supersedes", "superseded_by"):
        matches = re.findall(
            rf"(?:^|\s){key}=([^\s>]+)|^{key}:\s*(.+)$",
            text,
            flags=re.MULTILINE,
        )
        values = [a or b for a, b in matches if (a or b)]
        if values:
            fields[key] = values[-1].strip()
    return fields


def sanitized_candidate(relative: str, source: Path, summary: str) -> tuple[bytes, dict[str, Any]]:
    raw = source.read_bytes()
    text = raw.decode("utf-8")
    secret_matches = len(SECRET.findall(text))
    raw_markers = len(RAW_MARKERS.findall(text))
    require(secret_matches == 0, f"secret-pattern match in {relative}")
    require(raw_markers == 0, f"raw transcript marker in {relative}")
    meta = metadata(text)
    safe = {
        "schema_version": "paishu-ceo-agent/portable-owned-memory-compile-candidate-v1",
        "source_relative_path": relative,
        "source_sha256": sha_file(source),
        "source_mode": f"{stat.S_IMODE(source.stat().st_mode):04o}",
        "source_size": source.stat().st_size,
        "secret_pattern_count": 0,
        "raw_transcript_marker_count": 0,
        "metadata": meta,
        "reusable_unique_fact_summary": summary,
        "body_copied": False,
        "thread_id_retained": False,
        "rollout_path_retained": False,
        "absolute_user_path_retained": False,
        "mutation_authority": False,
    }
    title = Path(relative).stem.replace("_", " ").replace("-", " ")
    markdown = (
        f"# Portable-owned compile candidate: {title}\n\n"
        f"- Source path hash: `{sha_bytes(relative.encode('utf-8'))}`\n"
        f"- Source SHA-256: `{safe['source_sha256']}`\n"
        f"- Secret scan: 0 matches\n"
        f"- Raw transcript markers: 0\n"
        f"- Mutation authority: false\n\n"
        "## Reusable unique fact\n\n"
        f"{summary}\n"
    ).encode("utf-8")
    require(SECRET.search(markdown.decode("utf-8")) is None, "candidate redaction failed")
    safe["candidate_sha256"] = sha_bytes(markdown)
    return markdown, safe


def main() -> int:
    require(sha_file(MEMORY_QUEUE) == QUEUE_SHA, "Memory Audit Queue drift")
    require(sha_file(PREDECESSOR) == PREDECESSOR_SHA, "predecessor drift")
    require(not OUTPUT.exists() and not OUTPUT.is_symlink(), "review output is not absent")
    inventory = json.loads((MEMORY_AUDIT / "MEMORY-INVENTORY.json").read_text(encoding="utf-8"))
    classified = json.loads((MEMORY_AUDIT / "AUTHORITY-CLASSIFICATION.json").read_text(encoding="utf-8"))
    prior = json.loads((MEMORY_AUDIT / "RESOLUTION-PROPOSAL.json").read_text(encoding="utf-8"))
    require(prior["target_set_digest"] == TARGET_DIGEST and prior["plan_digest"] == PLAN_DIGEST, "prior plan drift")
    require(inventory["difference_count"] == 64 and classified["record_count"] == 64, "difference set drift")
    engine = load_module("preservation_memory_queue", ENGINE)
    predecessor = json.loads(PREDECESSOR.read_text(encoding="utf-8"))
    snapshot = engine.current_fresh_memory_snapshot(predecessor)
    require(snapshot["portable_digest"] == PORTABLE_DIGEST and snapshot["live_digest"] == LIVE_DIGEST and snapshot["difference_count"] == 64, "memory root drift")

    records = classified["records"]
    portable_only = [r for r in records if r["classification"] == "portable_only"]
    live_only = [r for r in records if r["classification"] == "live_only"]
    conflicts = [r for r in records if r["classification"] == "same_path_byte_conflict"]
    require((len(portable_only), len(live_only), len(conflicts)) == (56, 4, 4), "category count drift")
    require({r["relative_path"] for r in live_only} == set(LIVE_ONLY_SUMMARIES), "Live-only scope drift")

    candidate_payloads: dict[str, bytes] = {}
    live_reviews = []
    for row in live_only:
        relative = row["relative_path"]
        source = Path(row["live"]["path"])
        require(sha_file(source) == row["live"]["sha256"], "Live-only source drift")
        payload, safe = sanitized_candidate(relative, source, LIVE_ONLY_SUMMARIES[relative])
        candidate_name = re.sub(r"[^A-Za-z0-9._-]+", "-", relative).strip("-") + ".candidate.md"
        candidate_payloads[candidate_name] = payload
        future_target = PORTABLE / relative
        require(not future_target.exists() and not future_target.is_symlink(), "Live-only Portable target is no longer absent")
        safe.update({
            "future_portable_target": str(future_target),
            "future_target_precondition": "absent",
            "future_action_class": "A3",
            "requires_explicit_apply_authority": True,
            "candidate_relative_path": f"candidates/{candidate_name}",
        })
        live_reviews.append(safe)

    portable_plan = []
    for row in portable_only:
        source = Path(row["portable"]["path"])
        target = Path(row["live"]["path"])
        require(sha_file(source) == row["portable"]["sha256"], "Portable-only source drift")
        require(not target.exists() and not target.is_symlink(), "Portable-only Live target is no longer absent")
        portable_plan.append({
            "relative_path": row["relative_path"],
            "source": str(source),
            "source_sha256": row["portable"]["sha256"],
            "source_mode": row["portable"]["mode"],
            "target": str(target),
            "target_precondition": "absent",
            "operation": "atomic_copy_no_delete_no_overwrite",
            "future_action_class": "A4",
            "requires_explicit_apply_authority": True,
        })

    conflict_reviews = []
    addendum_targets = {
        "MEMORY.md": PORTABLE / "extensions/union_addenda/20260824-memory-registry-live-variant-addendum.md",
        "memory_summary.md": PORTABLE / "extensions/union_addenda/20260824-memory-summary-live-variant-addendum.md",
        "raw_memories.md": PORTABLE / "extensions/raw_variant_preservation/20260824-live-raw-memories.md",
    }
    for row in conflicts:
        relative = row["relative_path"]
        portable_path = Path(row["portable"]["path"])
        live_path = Path(row["live"]["path"])
        require(sha_file(portable_path) == row["portable"]["sha256"] and sha_file(live_path) == row["live"]["sha256"], "conflict source drift")
        if relative.startswith("rollout_summaries/"):
            def without_locator(path: Path) -> list[str]:
                return [line for line in path.read_text(encoding="utf-8").splitlines() if not line.startswith("rollout_path:")]
            fact_equal = without_locator(portable_path) == without_locator(live_path)
            require(fact_equal, "rollout conflict contains factual drift")
            resolution = "portable_authoritative_keep; live_source_immutable; locator_only_difference; no_addendum_required"
            future_target = None
            body_inspection = "bounded_redacted_rollout_metadata_and_factual_equality"
            unique_fact = False
        else:
            resolution = "preserve_both_sources_no_overwrite; future_sibling_or_addendum_requires_explicit_A3"
            future_target = str(addendum_targets[relative])
            require(not addendum_targets[relative].exists() and not addendum_targets[relative].is_symlink(), "future addendum target drift")
            body_inspection = "none_raw_immutable" if relative == "raw_memories.md" else "hash_size_linecount_and_metadata_only"
            unique_fact = True
        conflict_reviews.append({
            "relative_path": relative,
            "portable_path": str(portable_path),
            "portable_sha256": row["portable"]["sha256"],
            "portable_mode": row["portable"]["mode"],
            "live_path": str(live_path),
            "live_sha256": row["live"]["sha256"],
            "live_mode": row["live"]["mode"],
            "authority": "canonical_portable",
            "freshness": "metadata_does_not_override_portable_authority",
            "supersession": "unproven" if unique_fact else "locator_only_nonfactual_difference",
            "unique_fact_requires_preservation": unique_fact,
            "body_inspection": body_inspection,
            "resolution": resolution,
            "future_addendum_target": future_target,
            "future_target_precondition": "absent" if future_target else None,
            "requires_explicit_apply_authority": bool(future_target),
            "mutation_authority": False,
        })

    candidate_hashes = {name: sha_bytes(payload) for name, payload in candidate_payloads.items()}
    a3_targets = [
        {
            "target": row["future_portable_target"],
            "precondition": "absent",
            "candidate_sha256": row["candidate_sha256"],
            "candidate_relative_path": row["candidate_relative_path"],
        }
        for row in live_reviews
    ]
    a3_targets.extend({
        "target": row["future_addendum_target"],
        "precondition": "absent",
        "candidate_sha256": None,
        "candidate_relative_path": None,
    } for row in conflict_reviews if row["future_addendum_target"])
    target_rows = {"A3": a3_targets, "A4": portable_plan}
    target_digest = sha_bytes(canonical(target_rows))
    apply_model = {
        "phase_order": ["A3_portable_candidates_after_manual_review", "A4_portable_to_live_after_fresh_parity_plan"],
        "A3_target_count": len(a3_targets),
        "A4_target_count": len(portable_plan),
        "no_overwrite": True,
        "no_delete": True,
        "rollback": "restore only touched exact targets; no source rewrite",
    }
    apply_digest = sha_bytes(canonical(apply_model))
    closure_model = {
        "fresh_session_discovery": True,
        "post_fresh_memory_settlement_required": True,
        "current_blocked_until_memory_parity": True,
        "restore_apply": False,
    }
    closure_digest = sha_bytes(canonical(closure_model))
    plan_model = {
        "memory_audit_queue_sha256": QUEUE_SHA,
        "prior_target_digest": TARGET_DIGEST,
        "prior_plan_digest": PLAN_DIGEST,
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "candidate_hashes": candidate_hashes,
    }
    plan_digest = sha_bytes(canonical(plan_model))
    unresolved = [
        {
            "relative_path": row["relative_path"],
            "reason": "unique same-path content requires explicit metadata/body-safe review before an addendum candidate can be compiled",
            "future_target": row["future_addendum_target"],
        }
        for row in conflict_reviews if row["unique_fact_requires_preservation"]
    ]
    review = {
        "schema_version": "paishu-ceo-agent/preservation-first-memory-review-v1",
        "status": "waiting_consolidated_memory_apply_authorization",
        "portable_only_count": len(portable_plan),
        "live_only_count": len(live_reviews),
        "same_path_conflict_count": len(conflict_reviews),
        "resolved_locator_only_conflict_count": 1,
        "unresolved_manual_check_count": len(unresolved),
        "portable_plan": portable_plan,
        "live_only_reviews": live_reviews,
        "conflict_reviews": conflict_reviews,
        "raw_rollouts_immutable": True,
        "mutation_authority": False,
    }
    facts = {
        "schema_version": "paishu-ceo-agent/live-only-reusable-facts-v1",
        "record_count": len(live_reviews),
        "records": live_reviews,
        "candidate_hashes": candidate_hashes,
        "secret_matches": 0,
        "raw_transcript_markers": 0,
        "mutation_authority": False,
    }
    conflicts_doc = {
        "schema_version": "paishu-ceo-agent/same-path-preservation-v1",
        "record_count": len(conflict_reviews),
        "records": conflict_reviews,
        "source_overwrite": False,
        "raw_rollouts_immutable": True,
        "mutation_authority": False,
    }
    proposal = {
        "schema_version": "paishu-ceo-agent/final-memory-resolution-proposal-v1",
        "status": "waiting_consolidated_memory_apply_authorization",
        "target_rows": target_rows,
        "target_digest": target_digest,
        "apply_model": apply_model,
        "apply_digest": apply_digest,
        "closure_model": closure_model,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "unresolved_manual_checks": unresolved,
        "candidate_hashes": candidate_hashes,
        "mutation_authority": False,
        "durable_memory_write": False,
        "live_sync": False,
        "current_rebuild": False,
        "delete": False,
        "move": False,
    }
    authorization = {
        "schema_version": "paishu-ceo-agent/consolidated-memory-apply-authorization-v1",
        "decision": "pending_explicit_apply_authority",
        "approved": False,
        "single_use": True,
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "A3_target_count": len(a3_targets),
        "A4_target_count": len(portable_plan),
        "unresolved_manual_check_count": len(unresolved),
        "target_realpaths": sorted([row["target"] for row in a3_targets] + [row["target"] for row in portable_plan]),
        "mutation_authority": False,
        "platform_permission": False,
    }

    os.mkdir(OUTPUT, 0o700)
    candidates = OUTPUT / "candidates"
    os.mkdir(candidates, 0o700)
    for name, payload in candidate_payloads.items():
        exclusive_file(candidates / name, payload)
    documents = {
        "PRESERVATION-REVIEW.json": review,
        "LIVE-ONLY-REUSABLE-FACTS.json": facts,
        "SAME-PATH-PRESERVATION.json": conflicts_doc,
        "FINAL-MEMORY-RESOLUTION-PROPOSAL.json": proposal,
        "MEMORY-APPLY-AUTHORIZATION.json": authorization,
    }
    for name, value in documents.items():
        exclusive_file(OUTPUT / name, canonical(value))
    require(engine.current_fresh_memory_snapshot(predecessor)["difference_count"] == 64, "memory changed during review")
    print(json.dumps({
        "ok": True,
        "output": str(OUTPUT),
        "candidate_hashes": candidate_hashes,
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "A3_target_count": len(a3_targets),
        "A4_target_count": len(portable_plan),
        "unresolved_manual_check_count": len(unresolved),
        "authorization_status": authorization["decision"],
        "audit_subtask_percent": 100,
        "overall_closure_percent": 90,
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
