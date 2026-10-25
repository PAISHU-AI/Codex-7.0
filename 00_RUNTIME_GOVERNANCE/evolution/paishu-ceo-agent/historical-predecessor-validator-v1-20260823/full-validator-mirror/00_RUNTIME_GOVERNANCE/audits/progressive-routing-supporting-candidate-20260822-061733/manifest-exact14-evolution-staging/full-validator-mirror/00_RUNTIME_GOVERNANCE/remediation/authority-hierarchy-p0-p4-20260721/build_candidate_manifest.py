#!/usr/bin/env python3
"""Build and validate the isolated A3 candidate manifest without applying it."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
BUNDLE = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721"
STAGING = BUNDLE / "candidate/staging-tree"
OUTPUT = BUNDLE / "CANDIDATE-MANIFEST.json"
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-032819-authority-hierarchy-p0-p4-successor.json"

EXACT = {
    "README.md",
    "START_HERE.md",
    "AGENTS.md",
    ".ai_project.md",
    "00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md",
    "00_RUNTIME_GOVERNANCE/evals/vendor-agent-routing/candidate-responses.json",
    "00_RUNTIME_GOVERNANCE/state/runtime-version.json",
    "docs/CURRENT_OPERATING_STATE.md",
    "docs/architecture/README.md",
    "docs/decisions/portable-runtime-canonical-authority.md",
    "docs/V6.0_BILINGUAL_USER_MANUAL.md",
    "docs/INDEX.md",
    "docs/project-structure.md",
    "docs/governance/paishu-ceo-agent.md",
    "docs/governance/paishu-cleaner-agent.md",
    "docs/governance/governance-master-routing.md",
    "docs/roadmap.md",
    "docs/knowledge/graph-index.md",
    "docs/knowledge/content-production-knowledge-gate.md",
    "docs/operations/post-delivery-automation.md",
    "docs/migration/portable-runtime-migration.md",
    "docs/release/commercial-pack-marker-policy.json",
    "portable-runtime/MANIFEST.md",
    "portable-runtime/.codex/agents/paishu-ceo-agent.toml",
    "portable-runtime/.codex/agents/paishu-ceo-agent/AGENT_RUNTIME.md",
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/single-entry-contract.md",
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/agent-self-evolution-contract.md",
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/internal-capability-registry.json",
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/runtime-asset-governance-contract.md",
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/skill-evolution-contract.md",
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/source-attribution.md",
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/authority-hierarchy-contract.md",
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/authority-hierarchy-registry.json",
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/durable-memory-union.md",
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/status-audit-remediate-queue.md",
    "portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_agent_definition.py",
    "portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_authority_hierarchy.py",
    "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py",
    "portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_durable_memory_union.py",
    "portable-runtime/.codex/agents/paishu-cleaner-agent.toml",
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md",
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md",
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/skill-router-style.md",
    "scripts/audit_portable_runtime.py",
    "scripts/audit_asset_pack_restore_contract.py",
    "scripts/audit_runtime_version_contract.py",
    "scripts/build_asset_pack.py",
    "scripts/clean_after_delivery.py",
    "scripts/final_release_check.sh",
    "scripts/post_delivery_closeout.sh",
    "scripts/post_delivery_memory_update.py",
    "scripts/verify_restored_runtime.sh",
    "scripts/validate_paishu_ceo_agent.py",
    "scripts/validate_paishu_cleaner_agent.py",
    "skill_system/codex-v5/codex-prompt-v6.0-runtime.md",
    "skill_system/codex-v5/codex-prompt-v6.0-full.md",
    "tests/test_current_only_asset_policy.py",
    "tests/test_active_consumer_docs_contract.py",
    "tests/test_asset_pack_restore_contract.py",
    "tests/test_post_delivery_closeout_contract.py",
    "tests/test_runtime_version_contract.py",
    "tests/test_single_route_model.py",
}
PREFIXES = (
    "portable-runtime/.codex/agents/paishu-cleaner-agent/",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def allowed(relative: str) -> bool:
    return relative in EXACT or any(relative.startswith(prefix) for prefix in PREFIXES)


if not STAGING.is_dir() or STAGING.is_symlink():
    raise SystemExit("staging tree is unavailable or unsafe")
if not QUEUE_PATH.is_file() or QUEUE_PATH.is_symlink():
    raise SystemExit("fresh successor queue is unavailable or unsafe")
queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
lineage = queue.get("audit_lineage") or {}
if (
    queue.get("target_mode") != "REMEDIATE"
    or queue.get("current_stage") != "REMEDIATE"
    or lineage.get("audit_id") != "audit-20260721-032819"
    or not queue.get("finding_snapshot_sha256")
):
    raise SystemExit("fresh successor queue is not at the required audit boundary")

rows = []
for candidate in sorted(STAGING.rglob("*")):
    if candidate.is_dir():
        continue
    if candidate.is_symlink() or not candidate.is_file():
        raise SystemExit(f"unsafe candidate entry: {candidate}")
    relative = candidate.relative_to(STAGING).as_posix()
    target = ROOT / relative
    before = sha(target) if target.is_file() and not target.is_symlink() else "missing"
    after = sha(candidate)
    if not allowed(relative):
        if before != after:
            raise SystemExit(f"undeclared candidate target: {relative}")
        continue
    if before == after:
        continue
    finding_id = (
        "G12-CLEANER-P0-P4-SCHEMA-MIGRATION"
        if relative.startswith("portable-runtime/.codex/agents/paishu-cleaner-agent/")
        or relative == "portable-runtime/.codex/agents/paishu-cleaner-agent.toml"
        or relative in {
            "docs/migration/portable-runtime-migration.md",
            "docs/operations/post-delivery-automation.md",
            "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/status-audit-remediate-queue.md",
            "scripts/audit_portable_runtime.py",
            "scripts/audit_asset_pack_restore_contract.py",
            "scripts/build_asset_pack.py",
            "scripts/clean_after_delivery.py",
            "scripts/final_release_check.sh",
            "scripts/post_delivery_closeout.sh",
            "scripts/post_delivery_memory_update.py",
            "scripts/verify_restored_runtime.sh",
            "scripts/validate_paishu_ceo_agent.py",
            "tests/test_asset_pack_restore_contract.py",
            "tests/test_post_delivery_closeout_contract.py",
            "scripts/validate_paishu_cleaner_agent.py",
            "tests/test_current_only_asset_policy.py",
        }
        else "G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT"
    )
    rows.append({
        "finding_id": finding_id,
        "relative_target": relative,
        "target_realpath": str(target.resolve(strict=False)),
        "pre_sha256": before,
        "candidate_sha256": after,
        "action_class": "A3",
    })

if not rows:
    raise SystemExit("candidate has no changes")

value = {
    "schema_version": "paishu-ceo-agent/a3-candidate-manifest-v1",
    "queue_id": queue["queue_id"],
    "run_id": queue["run_id"],
    "audit_id": lineage["audit_id"],
    "artifact_set_sha256": lineage["artifact_set_sha256"],
    "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
    "candidate_root": str(STAGING),
    "target_count": len(rows),
    "targets": rows,
    "mutation_authority": False,
    "portable_apply_performed": False,
    "live_sync_performed": False,
    "current_rebuild_performed": False,
    "sensitive_data_included": False,
    "raw_session_content_included": False,
}
temporary = OUTPUT.with_name(f".{OUTPUT.name}.tmp-{os.getpid()}")
temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
os.chmod(temporary, 0o600)
os.replace(temporary, OUTPUT)
print(json.dumps({"ok": True, "target_count": len(rows), "output": str(OUTPUT)}, sort_keys=True))
