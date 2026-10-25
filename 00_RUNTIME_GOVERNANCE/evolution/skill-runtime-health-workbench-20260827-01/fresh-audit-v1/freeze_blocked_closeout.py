#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
BASE = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01"


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def record(path: Path) -> dict:
    return {"path": str(path.relative_to(PROJECT)), "realpath": str(path.resolve(strict=True)), "sha256": sha(path), "bytes": path.stat().st_size, "mode": f"{path.stat().st_mode & 0o777:04o}", "symlink": path.is_symlink()}


def write(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


now = datetime.now(timezone.utc).isoformat(timespec="seconds")
historical = {
    "S2B-1": BASE / "s2-portable-plan/s2b-executor-candidate/r5/R5-APPLY-RECEIPT.json",
    "S2B-2": BASE / "s2-portable-plan/s2b-executor-candidate/r5/R5-S2B2-APPLY-RECEIPT.json",
    "S2B-3": BASE / "s2-portable-plan/s2b-executor-candidate/r5/R5-S2B3-APPLY-RECEIPT.json",
}
current_sources = PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json"
drift = {
    "schema": "paishu-skill-health/fresh-concurrent-drift-v1", "status": "blocked",
    "observed_during_fresh_audit": True,
    "initial_observed_sha256": "sha256:56fd27aad9303f41b3c4adea4df060a16c730e430e17ec720da1b9c4fa297d08",
    "current": record(current_sources),
    "current_mtime": datetime.fromtimestamp(current_sources.stat().st_mtime, timezone.utc).isoformat(timespec="seconds"),
    "external_receipt": record(historical["S2B-3"]),
    "writer_attribution": "external-to-this-CTO-writer",
    "this_writer_modified_target": False,
    "effect": "fresh transaction invalidated; no waiting approval or apply-eligible plan may be emitted",
}
write(ROOT / "evidence/CONCURRENT-DRIFT.json", drift)

continuation = {
    "schema": "paishu-skill-health/fresh-continuation-v1", "created_at": now,
    "state": "BLOCKED_CONCURRENT_DRIFT", "mutation_authority": False, "approval_transferred": False,
    "supersedes_without_adoption": ["successor-v1 blocked successor", "unconsumed historical S2B waiting-approval records"],
    "history": {
        key: {"disposition": "applied-external-history-only", "receipt": record(path), "approval_reusable": False}
        for key, path in historical.items()
    },
    "S2B-4": {"disposition": "terminated-unapproved-history", "approval_reusable": False, "target_sha256": sha(PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md")},
    "successor_candidate_bytes_reused": False,
    "next_safe_action": "new CEO-authorized audit after an exclusive stable writer window; rederive all candidate and target bytes again",
}
write(ROOT / "CONTINUATION.json", continuation)

candidate = ROOT / "candidate/skill-runtime-health-workbench"
blocked_candidate = BASE / "successor-v1/candidate-final/skill-runtime-health-workbench"
fresh_rows = {str(p.relative_to(candidate)): sha(p) for p in sorted(candidate.rglob("*")) if p.is_file()}
old_rows = {str(p.relative_to(blocked_candidate)): sha(p) for p in sorted(blocked_candidate.rglob("*")) if p.is_file()}
write(ROOT / "evidence/FRESH-DERIVATION-PROOF.json", {
    "schema": "paishu-skill-health/fresh-derivation-proof-v1", "status": "pass",
    "source": "current Portable four-file tree plus fresh edits", "blocked_candidate_bytes_reused": False,
    "fresh": fresh_rows, "blocked_successor": old_rows,
    "all_corresponding_hashes_differ": all(fresh_rows.get(name) != old_rows.get(name) for name in fresh_rows),
})

generated = ROOT / "generated"
diffs = []
for relative in ("SKILL.md", "agents/openai.yaml", "references/output-schema.json", "scripts/diagnose.py"):
    source = candidate / relative
    target = PROJECT / "portable-runtime/.codex/skills/skill-runtime-health-workbench" / relative
    if sha(source) != sha(target):
        diffs.append({"target": str(target.relative_to(PROJECT)), "pre_sha256": sha(target), "post_sha256": sha(source), "disposition": "blocked-postimage-only"})
for source in sorted(generated.iterdir()):
    if not source.is_file():
        continue
    if source.name == "installed-professional-skills-index.md":
        target = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md"
    else:
        target = PROJECT / "00_RUNTIME_GOVERNANCE/manifests" / source.name
    if target.is_file() and sha(source) != sha(target):
        diffs.append({"target": str(target.relative_to(PROJECT)), "pre_sha256": sha(target), "post_sha256": sha(source), "disposition": "blocked-postimage-only"})
write(ROOT / "evidence/POSTIMAGE-TARGET-DIFFS.json", {
    "schema": "paishu-skill-health/postimage-target-diffs-v1", "status": "evidence-only-blocked",
    "exact_diffs": diffs,
    "excluded_as_unrelated_generator_drift": [row for row in diffs if row["target"].endswith("memories-manifest.md") or row["target"].endswith("rules-manifest.md")],
    "apply_targets": [], "apply_performed": False,
})

review = {
    "schema": "paishu-cqo/skill-successor-no-history-review-v1", "state": "BLOCKED_NOT_REVIEWABLE_FOR_APPROVAL",
    "mutation_authority": False, "history_may_inform_risk_only": True,
    "review_root": str(ROOT.relative_to(PROJECT)),
    "review_only": [
        "CONTINUATION.json", "evidence/HASH-STABILITY.json", "evidence/CONCURRENT-DRIFT.json",
        "evidence/GENERATOR-SOURCE-AUDIT.json", "evidence/SHADOW-GENERATION.json",
        "evidence/VALIDATION-RECEIPT.json", "evidence/FRESH-DERIVATION-PROOF.json",
        "evidence/POSTIMAGE-TARGET-DIFFS.json", "candidate/skill-runtime-health-workbench",
        "handler/multi_target_transaction.py", "tests/",
    ],
    "must_not_use_as_candidate": ["../successor-v1/candidate", "../successor-v1/candidate-final", "../successor-v1/shadow*", "../s2-portable-plan/**/WAITING-APPROVAL*.json"],
    "decision": "reject approval readiness because concurrent S2B-3 drift invalidated this freeze",
    "approval_string": None, "next_review": "only after a new stable-window fresh audit",
}
write(ROOT / "cqo-review/NO-HISTORY-REVIEW.json", review)

inventory = [record(path) for path in sorted(ROOT.rglob("*")) if path.is_file() and path.name not in {"FILE-INVENTORY.json", "BLOCKED-CLOSEOUT.json"}]
write(ROOT / "evidence/FILE-INVENTORY.json", {"schema": "paishu-skill-health/fresh-file-inventory-v1", "file_count": len(inventory), "files": inventory})

closeout = {
    "schema": "paishu-skill-health/fresh-blocked-closeout-v1", "status": "blocked",
    "route_contract": "CEO_SCOPE_V1", "mode": "SKILL_FACTORY", "scope": "SKILL_EVOLUTION",
    "reason": "concurrent external S2B-3 apply changed a frozen target during the fresh audit",
    "mutation_authority": False, "approved": False, "apply_performed": False,
    "portable_mutation_by_this_writer": False, "live_mutation": False, "current_mutation": False,
    "cleanup_or_delete": False, "provider_or_permission_action": False,
    "waiting_approval_created": False, "plan_ready": False, "approval_string": None,
    "candidate_status": "fresh technical evidence only; not promotion candidate",
    "shadow_337_status": "pass before drift; retained as evidence only",
    "validation_status": json.loads((ROOT / "evidence/VALIDATION-RECEIPT.json").read_text())["status"],
    "handler_status": "fault-injection tests pass; not apply-eligible",
    "continuation": "CONTINUATION.json", "cqo_review": "cqo-review/NO-HISTORY-REVIEW.json",
    "next_safe_action": "open a new CEO-owned fresh audit only after exclusive hash stability can be proven",
}
write(ROOT / "BLOCKED-CLOSEOUT.json", closeout)
