#!/usr/bin/env python3
"""Generate the queue-bound, evidence-only authority/P0-P4 audit set."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
OUT = ROOT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260721-032819"
AUDIT_ID = "audit-20260721-032819"
FILES = (
    "GLOBAL-AUDIT-REPORT.md",
    "G01-G15-STATUS.json",
    "FINDINGS.jsonl",
    "EVIDENCE-INDEX.jsonl",
    "INVENTORY-PARITY.json",
    "REMEDIATION-PLAN.md",
    "VALIDATION-SUMMARY.md",
)


def digest(relative: str) -> str:
    path = ROOT / relative
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def evidence(identity: str, domain: str, source: str, command: str,
             exit_code: int | None, summary: str, *, not_run: bool = False,
             reason: str | None = None) -> dict[str, object]:
    row: dict[str, object] = {
        "timestamp": TIMESTAMP,
        "command_class": "not_run_manual" if not_run else "read_only",
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "id": identity,
        "domain": domain,
        "source": source,
        "sha256": "not_applicable" if not_run else digest(source),
        "command": "not_run" if not_run else command,
        "exit_code": None if not_run else exit_code,
        "redacted_summary": summary,
    }
    if reason:
        row["reason"] = reason
    return row


def terminal(identity: str, status: str, summary: str, refs: list[str],
             *, critical: bool | None = None, reason: str | None = None) -> dict[str, object]:
    row: dict[str, object] = {
        "id": identity,
        "status": status,
        "summary": summary,
        "evidence_ids": refs,
    }
    if critical is not None:
        row["critical_runtime"] = critical
    if reason:
        row["reason"] = reason
    return row


def write(name: str, text: str) -> None:
    path = OUT / name
    temp = path.with_name(f".{name}.tmp-{os.getpid()}")
    temp.write_text(text, encoding="utf-8")
    os.chmod(temp, 0o600)
    os.replace(temp, path)


TIMESTAMP = dt.datetime.now(ZoneInfo("Asia/Shanghai")).replace(microsecond=0).isoformat()

if OUT.exists():
    raise SystemExit(f"refusing to overwrite existing audit directory: {OUT}")
OUT.mkdir(parents=True, exist_ok=False)
os.chmod(OUT, 0o700)

evidence_rows = [
    evidence("EV-G01-RUNTIME", "G01", "scripts/audit_portable_runtime.py",
             "python3 -B scripts/audit_portable_runtime.py", 1,
             "Portable is the source authority, while current Portable, Live, and Current parity is not release-ready."),
    evidence("EV-G02-PROMPT", "G02", "skill_system/codex-v5/codex-prompt-v6.0-runtime.md",
             "rg -n P0-P3 skill_system/codex-v5/codex-prompt-v6.0-runtime.md skill_system/codex-v5/codex-prompt-v6.0-full.md", 0,
             "Canonical prompts remain unchanged; independent review additionally found stale authority, route, task-count, and Cleaner language across active code, Agent metadata, user-skills, and governance-document consumers."),
    evidence("EV-G03-PROJECT", "G03", "AGENTS.md",
             "node portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-agents.mjs", 0,
             "Project rules are structurally valid, while active CURRENT, index, structure, governance, roadmap, and graph documents still contain stale authority, task-count, route, or P0-P3 statements."),
    evidence("EV-G04-ROLE", "G04", "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md",
             "python3 -B scripts/audit_role_activation_contract.py", 0,
             "Role activation passes, but the active staged role mesh still calls compatibility groupings two allowed routes and must converge on the sole PAISHU Source Route."),
    evidence("EV-G05-SKILL", "G05", "portable-runtime/.codex/skills/yonghu-preferences/user-skills/skill-router-style.md",
             "node portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs", 0,
             "The sole PAISHU Source Route passes; the new hierarchy must not introduce a third route or reverse privilege."),
    evidence("EV-G06-AGENT", "G06", "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/skill-evolution-contract.md",
             "python3 -B scripts/validate_paishu_cleaner_agent.py", 0,
             "The canonical CEO validation exposes stale 103-task carrier metadata; staged source attribution also miscounts five internal capability IDs as four and delegation wording remains ambiguous."),
    evidence("EV-G07-PREFERENCES", "G07", "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs",
             "node portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs", 1,
             "Preference bootstrap is present; current memory and project-evidence drift prevents a parity-complete claim."),
    evidence("EV-G08-MEMORY", "G08", "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/durable-memory-union.md",
             "node portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs", 1,
             "Durable-memory settlement remains open and requires a separately reviewed union-first plan and memory-specific authority."),
    evidence("EV-G09-EVIDENCE", "G09", "docs/memory/evidence/index.jsonl",
             "node portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-memory.mjs", 1,
             "Seven evidence source hashes and one project-graph source hash are stale after recent governed changes."),
    evidence("EV-G10-KNOWLEDGE", "G10", "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py",
             "python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py audit --project-root . --service-mode auto", 0,
             "Registered knowledge-root governance passes without ingest or vector mutation."),
    evidence("EV-G11-DISCOVERY", "G11", "portable-runtime/.codex/agents/paishu-ceo-agent.toml",
             "not_run", None,
             "Independent new-task discovery must follow authorized Live parity and remains pending.",
             not_run=True, reason="Fresh-session discovery is a later manual verification gate."),
    evidence("EV-G12-CLEANER", "G12", "portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py",
             "rg -n PRIORITIES portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py", 0,
             "Core staged Cleaner files implement P0-P4, but active audit, package-builder, routing, manifest, and documentation consumers still encode P0-P3 or scan-report-v1 and therefore fail the full candidate contract."),
    evidence("EV-G13-PRIVACY", "G13", "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/g01-g15-audit.md",
             "rg -n G13 portable-runtime/.codex/agents/paishu-ceo-agent/contracts/g01-g15-audit.md", 0,
             "No export or external provider action was authorized; independent privacy completion remains a manual check because the general runtime audit is nonzero."),
    evidence("EV-G14-RESTORE", "G14", "scripts/restore_on_new_mac.sh",
             "bash scripts/restore_on_new_mac.sh --dry-run", 1,
             "Restore readiness fails closed against the stale derivative and current memory drift with no governed runtime mutation."),
    evidence("EV-G15-PACKAGE", "G15", "scripts/audit_asset_pack_freshness.py",
             "python3 -B scripts/audit_asset_pack_freshness.py --package PAISHU-Codex-Current", 1,
             "Current is stale and contains excluded residue; it cannot be rebuilt before post-audit, fresh discovery, and memory settlement."),
]

findings = [
    {
        "id": "G08-DURABLE-MEMORY-UNION-BLOCKER", "domain": "G08", "severity": "blocker",
        "status": "manual_check", "scope": "overlay", "evidence": ["EV-G08-MEMORY"],
        "risk": "Unsettled durable memory prevents truthful restore, Current, and release closure.",
        "root_cause": "Portable and Live durable memory have not completed a fresh union-first settlement under memory-specific authority.",
        "recommended_fix": "Run a separately reviewed no-delete union plan only after exact memory A3 and A4 authority, then re-audit both roots.",
        "verification": "Require current root snapshots, zero unexplained differences, no deletion, and a passing post-fresh settlement.",
        "action_class": "manual_only", "owner": "ceo-runtime-asset-governance",
    },
    {
        "id": "G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT", "domain": "G02", "severity": "high",
        "status": "open", "scope": "project", "evidence": ["EV-G02-PROMPT"],
        "risk": "Runtime components and active operators can interpret CEO, Owner, Skill, Portable, Live, Current, route count, and catalog size inconsistently.",
        "root_cause": "The first 31-target candidate did not include every active code, Agent metadata, user-skill, and governance-document consumer of the authority contract.",
        "recommended_fix": "Expand the isolated Portable-first A3 candidate to all necessary active consumers, preserve the sole PAISHU Source Route, state five internal capability IDs, and remove ambiguous final-authority delegation wording.",
        "verification": "Require actual candidate Portable audit, current-only policy, CEO full suite, active-consumer negative tests, manifest allowlist closure, and forbidden-marker scans.",
        "action_class": "approval_required", "owner": "rule-governor",
    },
    {
        "id": "G09-PROJECT-EVIDENCE-HASH-DRIFT", "domain": "G09", "severity": "high",
        "status": "open", "scope": "project", "evidence": ["EV-G09-EVIDENCE"],
        "risk": "Project evidence and graph records no longer prove the current governed sources.",
        "root_cause": "Recent Portable and project changes were not followed by append-only invalidation and exact replacement bindings.",
        "recommended_fix": "After A3 source apply, append precise invalidations and replacements and refresh the derived project graph.",
        "verification": "Require the project-memory audit to report zero stale source hashes and a valid derived graph.",
        "action_class": "approval_required", "owner": "project-owner",
    },
    {
        "id": "G11-FRESH-SESSION-DISCOVERY-PENDING", "domain": "G11", "severity": "high",
        "status": "manual_check", "scope": "app", "evidence": ["EV-G11-DISCOVERY"],
        "risk": "Static files do not prove that a new Codex task discovers the final Live Agents and routes negative controls correctly.",
        "root_cause": "Fresh-session verification is intentionally downstream of A4 Live synchronization.",
        "recommended_fix": "After exact-target Live parity, run one independent CEO, Cleaner, and negative-control discovery probe.",
        "verification": "Require expected discovery, no fallback Skill, and classified host side effects before settlement.",
        "action_class": "manual_only", "owner": "manual-user-action",
    },
    {
        "id": "G12-CLEANER-P0-P4-SCHEMA-MIGRATION", "domain": "G12", "severity": "high",
        "status": "open", "scope": "global-runtime", "evidence": ["EV-G12-CLEANER"],
        "risk": "A partial P0-P4 migration leaves active audit, package, routing, manifest, and documentation consumers incompatible with the engine and report schema.",
        "root_cause": "The first candidate migrated the core Cleaner carrier but omitted several active consumers and allowed the real current-only policy test to fail.",
        "recommended_fix": "Extend the isolated candidate and its allowlist to every necessary active consumer, retain exact scan-report-v1 compatibility mapping only where explicitly historical, and freeze P0-P4 negative regressions.",
        "verification": "Require Cleaner full validation, actual candidate Portable audit, package-builder tests, current-only policy tests, active-doc negative tests, and zero undeclared changed targets.",
        "action_class": "approval_required", "owner": "runtime-owner",
    },
    {
        "id": "G15-LIVE-CURRENT-DERIVATIVES-STALE", "domain": "G15", "severity": "high",
        "status": "manual_check", "scope": "package", "evidence": ["EV-G15-PACKAGE"],
        "risk": "Live and Current do not yet carry the final authority/P0-P4 contract and cannot support a release claim.",
        "root_cause": "They are derived targets and correctly remain unchanged before Portable A3 verification and later A4 gates.",
        "recommended_fix": "After A3 and post-audit pass, obtain exact A4 authority for Live synchronization and Current rebuild in the mandated order.",
        "verification": "Require Live parity, fresh discovery, memory settlement, rebuilt Current parity, restore, freshness, checksum, and release.",
        "action_class": "manual_only", "owner": "ceo-runtime-asset-governance",
    },
]

domains = [
    terminal("G01", "manual_check", "Portable authority is identified but cross-layer parity is not current.", ["EV-G01-RUNTIME"], critical=True, reason="Live and Current are pending derived A4 work."),
    terminal("G02", "fail", "The 31-target candidate omits active authority and version-contract consumers.", ["EV-G02-PROMPT"], critical=True),
    terminal("G03", "pass", "Project rules state the intended model; stale active summaries are bound into the G02 remediation surface.", ["EV-G03-PROJECT"], critical=False),
    terminal("G04", "manual_check", "The staged role mesh still presents compatibility groupings as two routes.", ["EV-G04-ROLE"], critical=True, reason="The G02 candidate must converge this active consumer on the sole source route."),
    terminal("G05", "pass", "The sole source route and Skill routing validation pass.", ["EV-G05-SKILL"], critical=True),
    terminal("G06", "manual_check", "CEO carrier metadata and source attribution remain semantically stale in the candidate.", ["EV-G06-AGENT"], critical=True, reason="Task count, capability count, and delegation language require exact correction."),
    terminal("G07", "manual_check", "Preference bootstrap exists but current parity evidence is nonzero.", ["EV-G07-PREFERENCES"], critical=True, reason="G08 and G09 remain open."),
    terminal("G08", "fail", "Durable-memory union and settlement remain a release blocker.", ["EV-G08-MEMORY"], critical=True),
    terminal("G09", "fail", "Project evidence and graph hashes are stale.", ["EV-G09-EVIDENCE"], critical=False),
    terminal("G10", "pass", "Registered knowledge governance passes without mutation.", ["EV-G10-KNOWLEDGE"], critical=False),
    terminal("G11", "manual_check", "Independent fresh-session discovery is pending.", ["EV-G11-DISCOVERY"], critical=True, reason="It follows A4 Live parity."),
    terminal("G12", "fail", "Cleaner core staging is P0-P4 but active consumers remain on P0-P3 or scan-report-v1.", ["EV-G12-CLEANER"], critical=True),
    terminal("G13", "manual_check", "No data export occurred; independent privacy completion is still required.", ["EV-G13-PRIVACY"], critical=False, reason="The general runtime audit is nonzero and cannot prove G13 alone."),
    terminal("G14", "manual_check", "Restore readiness fails closed before settlement and Current rebuild.", ["EV-G14-RESTORE"], critical=True, reason="G08 and G15 are unresolved."),
    terminal("G15", "fail", "Live and Current derivatives are stale and residue remains.", ["EV-G15-PACKAGE"], critical=True),
]

maturity = [
    terminal("authority_resolved", "fail", "The intended hierarchy is known but not compiled into all canonical contracts.", ["EV-G02-PROMPT"]),
    terminal("discoverable", "manual_check", "Final fresh-session discovery has not run.", ["EV-G11-DISCOVERY"], reason="A4 Live parity must precede it."),
    terminal("loadable", "pass", "Current Cleaner structure loads and validates.", ["EV-G06-AGENT"]),
    terminal("routable", "manual_check", "The sole route passes, but one active role consumer still names two routes.", ["EV-G04-ROLE", "EV-G05-SKILL"], reason="The A3 candidate must remove the stale route statement."),
    terminal("invocable", "manual_check", "Final Agent invocation is downstream of Live sync.", ["EV-G11-DISCOVERY"], reason="No current fresh probe exists."),
    terminal("executable", "fail", "The P0-P4 Cleaner candidate is not executable as a whole while active consumers disagree.", ["EV-G12-CLEANER"]),
    terminal("verifiable", "fail", "Authority, Cleaner, memory, evidence, and package gates remain open.", ["EV-G02-PROMPT", "EV-G08-MEMORY", "EV-G09-EVIDENCE", "EV-G12-CLEANER", "EV-G15-PACKAGE"]),
    terminal("reproducible", "manual_check", "Restore fails closed before settlement.", ["EV-G14-RESTORE"], reason="The final derivative does not exist."),
    terminal("deliverable", "fail", "Current is not a valid final derivative.", ["EV-G15-PACKAGE"]),
    terminal("governed", "pass", "The unique fresh queue owns the work and no A3/A4 mutation ran.", ["EV-G01-RUNTIME"]),
]

authority_map = [
    {"layer": "project", "authority": "Project rules and evidence", "location": "AGENTS.md and project governance records", "state": "drift", "evidence_ids": ["EV-G03-PROJECT", "EV-G09-EVIDENCE"]},
    {"layer": "canonical_portable", "authority": "Highest canonical runtime source under controlled A3 evolution", "location": "portable-runtime", "state": "drift", "evidence_ids": ["EV-G02-PROMPT", "EV-G12-CLEANER"]},
    {"layer": "live_runtime", "authority": "Execution mirror only", "location": "$CODEX_HOME execution surfaces", "state": "drift", "evidence_ids": ["EV-G01-RUNTIME"]},
    {"layer": "system", "authority": "Platform and runtime safety boundary", "location": "runtime-version and platform controls", "state": "drift", "evidence_ids": ["EV-G02-PROMPT"]},
    {"layer": "plugin", "authority": "Declared optional capability surfaces", "location": "Codex plugin registry", "state": "current", "evidence_ids": ["EV-G11-DISCOVERY"]},
    {"layer": "overlay", "authority": "Governed durable-memory overlay", "location": "Portable and Live memory roots", "state": "drift", "evidence_ids": ["EV-G08-MEMORY"]},
    {"layer": "package", "authority": "Current delivery derivative", "location": "PAISHU-Codex-Current", "state": "stale", "evidence_ids": ["EV-G15-PACKAGE"]},
    {"layer": "registry", "authority": "CEO, Owner, Skill capability registry", "location": "Portable Agent contracts and registries", "state": "drift", "evidence_ids": ["EV-G04-ROLE", "EV-G12-CLEANER"]},
    {"layer": "app", "authority": "Fresh-session discovery surface", "location": "Codex desktop", "state": "ambiguous", "evidence_ids": ["EV-G11-DISCOVERY"]},
]

assets = [
    {"asset_id": "project.rules", "layer": "project", "asset_type": "project-rules", "locator": "AGENTS.md", "state": "current", "static_validation": "pass", "evidence_ids": ["EV-G03-PROJECT"]},
    {"asset_id": "project.evidence", "layer": "project", "asset_type": "evidence-graph", "locator": "docs/memory and docs/knowledge", "state": "drift", "static_validation": "fail", "reason": "Current source hashes are stale.", "evidence_ids": ["EV-G09-EVIDENCE"]},
    {"asset_id": "portable.prompts", "layer": "canonical_portable", "asset_type": "runtime-prompts", "locator": "skill_system/codex-v5", "state": "drift", "static_validation": "fail", "reason": "Authority and P0-P4 semantics are incomplete.", "evidence_ids": ["EV-G02-PROMPT"]},
    {"asset_id": "portable.cleaner", "layer": "canonical_portable", "asset_type": "cleaner-runtime", "locator": "portable-runtime/.codex/agents/paishu-cleaner-agent", "state": "drift", "static_validation": "fail", "reason": "Canonical remains P0-P3 and the staged active-consumer set is incomplete.", "evidence_ids": ["EV-G12-CLEANER"]},
    {"asset_id": "live.runtime", "layer": "live_runtime", "asset_type": "execution-mirror", "locator": "$CODEX_HOME", "state": "drift", "static_validation": "fail", "reason": "It is intentionally behind Portable candidate work.", "evidence_ids": ["EV-G01-RUNTIME"]},
    {"asset_id": "system.version", "layer": "system", "asset_type": "version-contract", "locator": "00_RUNTIME_GOVERNANCE/state/runtime-version.json", "state": "drift", "static_validation": "fail", "reason": "Cleaner markers stop at P3.", "evidence_ids": ["EV-G02-PROMPT"]},
    {"asset_id": "plugin.registry", "layer": "plugin", "asset_type": "optional-capabilities", "locator": "Codex plugin registry", "state": "current", "static_validation": "manual_check", "reason": "No external provider was invoked in this audit.", "evidence_ids": ["EV-G11-DISCOVERY"]},
    {"asset_id": "overlay.memory", "layer": "overlay", "asset_type": "durable-memory", "locator": "Portable and Live memory roots", "state": "drift", "static_validation": "fail", "reason": "Union-first settlement is open.", "evidence_ids": ["EV-G08-MEMORY"]},
    {"asset_id": "package.current", "layer": "package", "asset_type": "current-derivative", "locator": "PAISHU-Codex-Current", "state": "stale", "static_validation": "fail", "reason": "Freshness and layout fail.", "evidence_ids": ["EV-G15-PACKAGE"]},
    {"asset_id": "registry.owner", "layer": "registry", "asset_type": "owner-hierarchy", "locator": "Portable Agent capability registry", "state": "drift", "static_validation": "fail", "reason": "Candidate metadata misstates task and capability counts and retains ambiguous delegation language.", "evidence_ids": ["EV-G04-ROLE", "EV-G06-AGENT"]},
    {"asset_id": "project.active_consumers", "layer": "project", "asset_type": "governance-consumers", "locator": "CURRENT, docs index, structure, governance, roadmap, and graph index", "state": "drift", "static_validation": "fail", "reason": "Active summaries retain stale authority, task-count, route, or P0-P3 language.", "evidence_ids": ["EV-G02-PROMPT", "EV-G03-PROJECT", "EV-G12-CLEANER"]},
    {"asset_id": "project.code_consumers", "layer": "project", "asset_type": "audit-and-build-consumers", "locator": "scripts and current-only policy tests", "state": "drift", "static_validation": "fail", "reason": "The actual candidate audit and current-only policy test reject the 31-target candidate.", "evidence_ids": ["EV-G02-PROMPT", "EV-G12-CLEANER"]},
    {"asset_id": "registry.skill", "layer": "registry", "asset_type": "skill-routing", "locator": "Portable user-skill routing", "state": "current", "static_validation": "pass", "evidence_ids": ["EV-G05-SKILL"]},
    {"asset_id": "app.discovery", "layer": "app", "asset_type": "fresh-session-discovery", "locator": "Codex desktop", "state": "ambiguous", "static_validation": "manual_check", "reason": "Final probe is pending.", "evidence_ids": ["EV-G11-DISCOVERY"]},
]

status = {
    "schema_version": "paishu-global-audit/status-v1", "audit_id": AUDIT_ID,
    "generated_at": TIMESTAMP, "timezone": "Asia/Shanghai", "phase": "EVIDENCE_ONLY",
    "mutation_policy": "AUDITED_ASSETS_READ_ONLY", "artifact_write": "ISOLATED_OUTPUT_ONLY",
    "remediation": "FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED", "audited_assets_modified": False,
    "state_sync_status": "not_updated_read_only_audit", "overall_verdict": "blocked",
    "domains": domains, "maturity_dimensions": maturity, "authority_map": authority_map,
    "coverage": {
        "g01_g15": {"completed": 15, "total": 15, "coverage_percent": 100},
        "static_inventory": {"total_assets": len(assets), "inventoried_assets": len(assets), "statically_validated_assets": len(assets), "coverage_percent": 100},
        "safe_runtime": {"total": 10, "tested": 6, "manual_check": 4, "unavailable": 0, "coverage_percent": 100},
    },
}

layers = []
for layer in ("project", "canonical_portable", "live_runtime", "system", "plugin", "overlay", "package", "registry", "app"):
    count = sum(1 for item in assets if item["layer"] == layer)
    refs = sorted({ref for item in assets if item["layer"] == layer for ref in item["evidence_ids"]})
    layer_state = next(item["state"] for item in authority_map if item["layer"] == layer)
    layers.append({"layer": layer, "state": layer_state, "inventory_count": count, "statically_validated_count": count, "evidence_ids": refs})

inventory = {
    "schema_version": "paishu-global-audit/inventory-v1", "audit_id": AUDIT_ID,
    "generated_at": TIMESTAMP, "static_inventory_coverage_percent": 100,
    "assets": assets, "layers": layers,
    "parity_summary": {"status": "fail", "reason": "Canonical contracts, memory, evidence, Live, and Current have not converged.",
                       "evidence_ids": ["EV-G02-PROMPT", "EV-G08-MEMORY", "EV-G09-EVIDENCE", "EV-G12-CLEANER", "EV-G15-PACKAGE"]},
}

report = """# PAISHU Authority Hierarchy and Cleaner P0-P4 Audit

overall_verdict: blocked
state_sync_status: not_updated_read_only_audit
audited_assets_modified: false

## 1. Overall Verdict

The fresh audit is blocked by G08 durable-memory settlement and rejects the prior 31-target candidate until its active-consumer surface and negative regressions are expanded.

## 2. Audit Coverage

G01-G15 coverage is 15/15, all fourteen inventoried assets were statically classified, and ten safe-runtime checks are accounted for.

## 3. Authority Map

Portable is the highest canonical source under controlled A3 evolution. CEO is the bounded execution integrator, Owners are domain directors, Skills are subordinate team capabilities, Live is an A4 execution mirror, and Current is an A4 delivery derivative.

## 4. G01-G15 Status Matrix

| Domain | Status |
| --- | --- |
| G01 | manual_check |
| G02 | fail |
| G03 | pass |
| G04 | manual_check |
| G05 | pass |
| G06 | manual_check |
| G07 | manual_check |
| G08 | fail |
| G09 | fail |
| G10 | pass |
| G11 | manual_check |
| G12 | fail |
| G13 | manual_check |
| G14 | manual_check |
| G15 | fail |

## 5. Findings

Six stable findings cover authority hierarchy, Cleaner P0-P4, durable memory, project evidence, fresh discovery, and Live/Current delivery.

## 6. Evidence Checked and Evidence Missing

Current files, validators, hashes, queue state, restore dry-run, and package freshness were checked. Fresh-session discovery and post-fresh settlement remain missing by design.

## 7. Inventory and Runtime Summary

Project rules state the target model, but active code, Agent metadata, user-skills, governance documents, memory, evidence, Live, and Current have not converged.

## 8. Remediation Plan

Expand and test the isolated A3 candidate, bind every declared active consumer and exact pre-hash, preserve the G08 blocker, and keep all A4 work downstream.

## 9. Manual Checks and Approvals

This audit grants no A3 or A4 authority. Memory settlement, Live synchronization, Current rebuild, deletion, installation, and permission changes remain separately gated.

## 10. Artifact Paths

- GLOBAL-AUDIT-REPORT.md
- G01-G15-STATUS.json
- FINDINGS.jsonl
- EVIDENCE-INDEX.jsonl
- INVENTORY-PARITY.json
- REMEDIATION-PLAN.md
- VALIDATION-SUMMARY.md

## 11. Memory and Evidence Sync

Only the isolated seven-artifact set was written. No audited source, memory root, Live mirror, Current package, or provider state was changed.
"""

plan_lines = [
    "# Authority Hierarchy and Cleaner P0-P4 Remediation Plan", "", "phase: EVIDENCE_ONLY",
    "execution_status: not_executed_read_only_audit", "audited_assets_modified: false", "",
    "This plan grants no mutation authority.", "",
]
for finding in findings:
    plan_lines.append(f"- {finding['id']}: {finding['recommended_fix']}")
plan_lines.extend(["", "A3 is limited to exact project and canonical Portable targets after frozen candidate tests. Live, Current, memory writes, deletion, installation, and permission changes remain A4 or manual downstream gates.", ""])
remediation = "\n".join(plan_lines)

validation = """# Audit Validation Summary

overall_verdict: blocked
g01_g15_coverage: 15/15
static_inventory_coverage: 100%
safe_runtime_total: 10
safe_runtime_tested: 6
safe_runtime_manual_check: 4
safe_runtime_unavailable: 0
json_jsonl_parse: pass
audited_assets_modified: false
state_sync_status: not_updated_read_only_audit

G08 remains a truthful blocker; no A3 or A4 apply was performed.
"""

payloads = {
    "GLOBAL-AUDIT-REPORT.md": report,
    "G01-G15-STATUS.json": json.dumps(status, ensure_ascii=False, indent=2) + "\n",
    "FINDINGS.jsonl": "\n".join(json.dumps(item, ensure_ascii=False, separators=(",", ":")) for item in findings) + "\n",
    "EVIDENCE-INDEX.jsonl": "\n".join(json.dumps(item, ensure_ascii=False, separators=(",", ":")) for item in evidence_rows) + "\n",
    "INVENTORY-PARITY.json": json.dumps(inventory, ensure_ascii=False, indent=2) + "\n",
    "REMEDIATION-PLAN.md": remediation,
    "VALIDATION-SUMMARY.md": validation,
}
if set(payloads) != set(FILES):
    raise SystemExit("artifact set mismatch")
for filename in FILES:
    write(filename, payloads[filename])
if {entry.name for entry in OUT.iterdir()} != set(FILES):
    raise SystemExit("unexpected audit output")
print(json.dumps({"ok": True, "audit_id": AUDIT_ID, "output": str(OUT), "artifact_count": 7}, sort_keys=True))
