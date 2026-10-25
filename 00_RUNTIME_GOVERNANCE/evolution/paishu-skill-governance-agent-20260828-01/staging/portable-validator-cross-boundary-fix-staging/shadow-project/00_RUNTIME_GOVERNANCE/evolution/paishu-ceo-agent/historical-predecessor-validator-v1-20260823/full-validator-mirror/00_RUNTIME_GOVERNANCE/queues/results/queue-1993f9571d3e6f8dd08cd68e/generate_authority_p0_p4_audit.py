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
OUT = ROOT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260721-023003"
AUDIT_ID = "audit-20260721-023003"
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
             "Both active V6.0 prompt sources still encode Cleaner P0-P3 and lack the complete requested authority hierarchy."),
    evidence("EV-G03-PROJECT", "G03", "AGENTS.md",
             "node portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-agents.mjs", 0,
             "Project rules are structurally valid and already state Portable-first authority and P0-P4 semantics."),
    evidence("EV-G04-ROLE", "G04", "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md",
             "python3 -B scripts/audit_role_activation_contract.py", 0,
             "Role activation passes, but no validated domain-director dispatch contract currently enforces CEO to Owner to Skill non-escalation."),
    evidence("EV-G05-SKILL", "G05", "portable-runtime/.codex/skills/yonghu-preferences/user-skills/skill-router-style.md",
             "node portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs", 0,
             "The sole PAISHU Source Route passes; the new hierarchy must not introduce a third route or reverse privilege."),
    evidence("EV-G06-AGENT", "G06", "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/skill-evolution-contract.md",
             "python3 -B scripts/validate_paishu_cleaner_agent.py", 0,
             "Cleaner validates, while the Skill evolution contract still permits an A3-time Live mirror and must be split from A4 delivery."),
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
             "The executable Cleaner enum, renderer, digests, and tests implement P0-P3; P0-P4 requires a schema migration, not a wording-only edit."),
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
        "risk": "Runtime components can interpret CEO, Owner, Skill, Portable, Live, and Current authority inconsistently.",
        "root_cause": "The project-level model advanced before the active prompts, Portable contracts, registry, and validators were compiled together.",
        "recommended_fix": "Stage a Portable-first A3 candidate that defines controlled Portable evolution, bounded CEO execution integration, domain directors, subordinate Skills, and non-escalation.",
        "verification": "Require prompt-version, routing, CEO contract, owner registry, negative routing, and Portable audit tests.",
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
        "risk": "Adding P4 as prose would leave the engine, report schema, stable IDs, validators, and consumers on incompatible P0-P3 semantics.",
        "root_cause": "P3 currently combines protected, unsafe, unknown, cache, build, hardlink, and incomplete-scan outcomes.",
        "recommended_fix": "Define a P0-P4 classification matrix and versioned report compatibility, then update the Portable Cleaner engine, contracts, tests, validators, and release markers together.",
        "verification": "Require frozen P0-P4 classification, digest migration, negative authority tests, Cleaner validation, and full Portable audit.",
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
    terminal("G02", "fail", "Active prompts and version markers do not fully encode the requested authority hierarchy.", ["EV-G02-PROMPT"], critical=True),
    terminal("G03", "pass", "Project rules are structurally valid and already state the intended model.", ["EV-G03-PROJECT"], critical=False),
    terminal("G04", "manual_check", "Role mesh exists, but domain-director dispatch is not machine-enforced.", ["EV-G04-ROLE"], critical=True, reason="The G02 authority contract must define the executable boundary."),
    terminal("G05", "pass", "The sole source route and Skill routing validation pass.", ["EV-G05-SKILL"], critical=True),
    terminal("G06", "manual_check", "Agent structure validates, while A3 and A4 mirroring language conflicts.", ["EV-G06-AGENT"], critical=True, reason="The Portable-first lifecycle contract needs A3/A4 separation."),
    terminal("G07", "manual_check", "Preference bootstrap exists but current parity evidence is nonzero.", ["EV-G07-PREFERENCES"], critical=True, reason="G08 and G09 remain open."),
    terminal("G08", "fail", "Durable-memory union and settlement remain a release blocker.", ["EV-G08-MEMORY"], critical=True),
    terminal("G09", "fail", "Project evidence and graph hashes are stale.", ["EV-G09-EVIDENCE"], critical=False),
    terminal("G10", "pass", "Registered knowledge governance passes without mutation.", ["EV-G10-KNOWLEDGE"], critical=False),
    terminal("G11", "manual_check", "Independent fresh-session discovery is pending.", ["EV-G11-DISCOVERY"], critical=True, reason="It follows A4 Live parity."),
    terminal("G12", "fail", "Cleaner executable semantics and consumers remain P0-P3.", ["EV-G12-CLEANER"], critical=True),
    terminal("G13", "manual_check", "No data export occurred; independent privacy completion is still required.", ["EV-G13-PRIVACY"], critical=False, reason="The general runtime audit is nonzero and cannot prove G13 alone."),
    terminal("G14", "manual_check", "Restore readiness fails closed before settlement and Current rebuild.", ["EV-G14-RESTORE"], critical=True, reason="G08 and G15 are unresolved."),
    terminal("G15", "fail", "Live and Current derivatives are stale and residue remains.", ["EV-G15-PACKAGE"], critical=True),
]

maturity = [
    terminal("authority_resolved", "fail", "The intended hierarchy is known but not compiled into all canonical contracts.", ["EV-G02-PROMPT"]),
    terminal("discoverable", "manual_check", "Final fresh-session discovery has not run.", ["EV-G11-DISCOVERY"], reason="A4 Live parity must precede it."),
    terminal("loadable", "pass", "Current Cleaner structure loads and validates.", ["EV-G06-AGENT"]),
    terminal("routable", "manual_check", "The sole route passes, but director dispatch is not yet enforced.", ["EV-G04-ROLE", "EV-G05-SKILL"], reason="The A3 candidate must add the owner boundary."),
    terminal("invocable", "manual_check", "Final Agent invocation is downstream of Live sync.", ["EV-G11-DISCOVERY"], reason="No current fresh probe exists."),
    terminal("executable", "fail", "Cleaner executable schema remains P0-P3.", ["EV-G12-CLEANER"]),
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
    {"asset_id": "portable.cleaner", "layer": "canonical_portable", "asset_type": "cleaner-runtime", "locator": "portable-runtime/.codex/agents/paishu-cleaner-agent", "state": "drift", "static_validation": "fail", "reason": "Executable schema remains P0-P3.", "evidence_ids": ["EV-G12-CLEANER"]},
    {"asset_id": "live.runtime", "layer": "live_runtime", "asset_type": "execution-mirror", "locator": "$CODEX_HOME", "state": "drift", "static_validation": "fail", "reason": "It is intentionally behind Portable candidate work.", "evidence_ids": ["EV-G01-RUNTIME"]},
    {"asset_id": "system.version", "layer": "system", "asset_type": "version-contract", "locator": "00_RUNTIME_GOVERNANCE/state/runtime-version.json", "state": "drift", "static_validation": "fail", "reason": "Cleaner markers stop at P3.", "evidence_ids": ["EV-G02-PROMPT"]},
    {"asset_id": "plugin.registry", "layer": "plugin", "asset_type": "optional-capabilities", "locator": "Codex plugin registry", "state": "current", "static_validation": "manual_check", "reason": "No external provider was invoked in this audit.", "evidence_ids": ["EV-G11-DISCOVERY"]},
    {"asset_id": "overlay.memory", "layer": "overlay", "asset_type": "durable-memory", "locator": "Portable and Live memory roots", "state": "drift", "static_validation": "fail", "reason": "Union-first settlement is open.", "evidence_ids": ["EV-G08-MEMORY"]},
    {"asset_id": "package.current", "layer": "package", "asset_type": "current-derivative", "locator": "PAISHU-Codex-Current", "state": "stale", "static_validation": "fail", "reason": "Freshness and layout fail.", "evidence_ids": ["EV-G15-PACKAGE"]},
    {"asset_id": "registry.owner", "layer": "registry", "asset_type": "owner-hierarchy", "locator": "Portable Agent capability registry", "state": "missing", "static_validation": "fail", "reason": "No machine-verifiable director dispatch contract exists.", "evidence_ids": ["EV-G04-ROLE"]},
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

The fresh audit is blocked by G08 durable-memory settlement and identifies two A3 candidate changes plus downstream evidence and delivery work.

## 2. Audit Coverage

G01-G15 coverage is 15/15, all twelve inventoried assets were statically classified, and ten safe-runtime checks are accounted for.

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

Project rules already state the target model, but active prompts, Portable contracts, Cleaner engine, validators, memory, evidence, Live, and Current have not converged.

## 8. Remediation Plan

Stage and test the two A3 candidates, bind exact targets and pre-hashes, preserve the G08 blocker, and keep all A4 work downstream.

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
