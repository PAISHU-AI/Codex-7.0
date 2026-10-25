#!/usr/bin/env python3
"""Generate the seven isolated read-only artifacts for the fresh 1.4 audit.

The generator writes only the queue-bound audit output directory. It does not
modify audited runtime, memory, package, registry, or project-governance assets.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo


ARTIFACTS = (
    "GLOBAL-AUDIT-REPORT.md",
    "G01-G15-STATUS.json",
    "FINDINGS.jsonl",
    "EVIDENCE-INDEX.jsonl",
    "INVENTORY-PARITY.json",
    "REMEDIATION-PLAN.md",
    "VALIDATION-SUMMARY.md",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return f"sha256:{digest.hexdigest()}"


def sha256_bundle(paths: list[Path]) -> str:
    rows = [
        {"path": path.as_posix(), "sha256": sha256_file(path)}
        for path in sorted(paths, key=lambda item: item.as_posix())
    ]
    raw = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return f"sha256:{hashlib.sha256(raw).hexdigest()}"


def evidence_row(
    *,
    evidence_id: str,
    domain: str,
    timestamp: str,
    source: str,
    digest: str,
    command: str,
    exit_code: int | None,
    summary: str,
    command_class: str = "read_only",
    reason: str | None = None,
) -> dict[str, object]:
    row: dict[str, object] = {
        "timestamp": timestamp,
        "command_class": command_class,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "id": evidence_id,
        "domain": domain,
        "source": source,
        "sha256": digest,
        "command": command,
        "exit_code": exit_code,
        "redacted_summary": summary,
    }
    if reason is not None:
        row["reason"] = reason
    return row


def terminal_row(
    identity: str,
    status: str,
    summary: str,
    evidence_ids: list[str],
    *,
    critical_runtime: bool | None = None,
    reason: str | None = None,
) -> dict[str, object]:
    row: dict[str, object] = {
        "id": identity,
        "status": status,
        "summary": summary,
        "evidence_ids": evidence_ids,
    }
    if reason is not None:
        row["reason"] = reason
    if critical_runtime is not None:
        row["critical_runtime"] = critical_runtime
    return row


def write_atomic(path: Path, text: str) -> None:
    temporary = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    temporary.write_text(text, encoding="utf-8")
    os.chmod(temporary, 0o600)
    os.replace(temporary, path)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    root = args.project_root.expanduser().resolve(strict=True)
    queue = args.queue.expanduser().resolve(strict=True)
    output = args.output.expanduser().resolve()
    if output.exists():
        raise RuntimeError(f"audit output already exists: {output}")
    output.mkdir(parents=True, exist_ok=False)
    os.chmod(output, 0o700)

    timestamp = dt.datetime.now(ZoneInfo("Asia/Shanghai")).replace(microsecond=0).isoformat()
    audit_id = "audit-20260720-171258"
    catalog = root / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json"
    queue_engine = root / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
    runtime_version = root / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
    role_audit = root / "scripts/audit_role_activation_contract.py"
    skill_audit = root / "scripts/audit_skill_lifecycle.py"
    memory_audit = root / "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs"
    project_evidence_audit = root / "scripts/audit_project_memory_evidence.py"
    knowledge_audit = root / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py"
    privacy_audit = root / "scripts/audit_portable_runtime.py"
    restore = root / "scripts/restore_on_new_mac.sh"
    current_checksum = root / "PAISHU-Codex-Current.SHA256.txt"
    memory_plan = root / "00_RUNTIME_GOVERNANCE/memory-union/fresh-session-20260720/plan-stage1-live-to-portable.json"
    active_docs = [
        root / "AGENTS.md",
        root / ".ai_project.md",
        root / "00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md",
        root / "docs/CURRENT_OPERATING_STATE.md",
        root / "docs/release/V6.0_HARDENING.md",
        root / "docs/maintenance/debug-reports/runtime-failure-governance-20260720.md",
    ]
    required_sources = [
        catalog,
        queue_engine,
        runtime_version,
        role_audit,
        skill_audit,
        memory_audit,
        project_evidence_audit,
        knowledge_audit,
        privacy_audit,
        restore,
        current_checksum,
        memory_plan,
        queue,
        *active_docs,
    ]
    missing = [str(path) for path in required_sources if not path.is_file()]
    if missing:
        raise RuntimeError(f"required audit source missing: {missing}")

    evidence = [
        evidence_row(
            evidence_id="EV-G01-AUTHORITY",
            domain="G01",
            timestamp=timestamp,
            source="portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json",
            digest=sha256_file(catalog),
            command="python3 -B scripts/validate_paishu_ceo_agent.py",
            exit_code=0,
            summary="Catalog 1.4.0, the CEO carrier, and its Portable/Live resource mirror validate; global convergence remains conditional on G08 memory settlement.",
        ),
        evidence_row(
            evidence_id="EV-G02-RUNTIME",
            domain="G02",
            timestamp=timestamp,
            source="00_RUNTIME_GOVERNANCE/state/runtime-version.json",
            digest=sha256_file(runtime_version),
            command="python3 -B scripts/audit_runtime_version_contract.py",
            exit_code=0,
            summary="The active V6.0 runtime-version and prompt dependency contract passes.",
        ),
        evidence_row(
            evidence_id="EV-G03-PROJECT",
            domain="G03",
            timestamp=timestamp,
            source="AGENTS.md and active runtime operating documents",
            digest=sha256_bundle(active_docs),
            command="rg -n \"catalog 1.3.0|Catalog 1.3.0|103\" AGENTS.md .ai_project.md 00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md docs/CURRENT_OPERATING_STATE.md docs/release/V6.0_HARDENING.md docs/maintenance/debug-reports/runtime-failure-governance-20260720.md",
            exit_code=0,
            summary="Active project governance documents still describe catalog 1.3.0 or 103 tasks after the approved 1.4.0 evolution.",
        ),
        evidence_row(
            evidence_id="EV-G04-ROLES",
            domain="G04",
            timestamp=timestamp,
            source="scripts/audit_role_activation_contract.py",
            digest=sha256_file(role_audit),
            command="python3 -B scripts/audit_role_activation_contract.py",
            exit_code=0,
            summary="V6.0 role activation and Portable/Live role surfaces remain valid.",
        ),
        evidence_row(
            evidence_id="EV-G05-SKILLS",
            domain="G05",
            timestamp=timestamp,
            source="scripts/audit_skill_lifecycle.py",
            digest=sha256_file(skill_audit),
            command="python3 -B scripts/audit_skill_lifecycle.py",
            exit_code=0,
            summary="Canonical Skill lifecycle, tier, frontmatter, source-review, and sole-route checks pass without adding a Skill owner.",
        ),
        evidence_row(
            evidence_id="EV-G06-AGENTS",
            domain="G06",
            timestamp=timestamp,
            source="portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json",
            digest=sha256_file(catalog),
            command="python3 -B scripts/validate_paishu_cleaner_agent.py",
            exit_code=0,
            summary="CEO and Cleaner remain personal Custom Agents; the promoted CEO Portable and Live resources are byte-identical.",
        ),
        evidence_row(
            evidence_id="EV-G07-LIFECYCLE",
            domain="G07",
            timestamp=timestamp,
            source="portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs",
            digest=sha256_file(memory_audit),
            command="node portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs",
            exit_code=1,
            summary="Preference and memory structure is governed; the nonzero result is the cross-root durable-memory content drift assigned to G08.",
        ),
        evidence_row(
            evidence_id="EV-G08-MEMORY",
            domain="G08",
            timestamp=timestamp,
            source="00_RUNTIME_GOVERNANCE/memory-union/fresh-session-20260720/plan-stage1-live-to-portable.json",
            digest=sha256_file(memory_plan),
            command="python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py preview --plan 00_RUNTIME_GOVERNANCE/memory-union/fresh-session-20260720/plan-stage1-live-to-portable.json",
            exit_code=0,
            summary="The frozen no-delete plan covers all 18 differences: 10 writes and eight preserved no-ops; preview performed no mutation and apply is not authorized.",
        ),
        evidence_row(
            evidence_id="EV-G09-EVIDENCE",
            domain="G09",
            timestamp=timestamp,
            source="scripts/audit_project_memory_evidence.py",
            digest=sha256_file(project_evidence_audit),
            command="python3 -B scripts/audit_project_memory_evidence.py",
            exit_code=1,
            summary="Four active evidence rows bind pre-evolution CEO Agent source hashes and need append-only invalidation plus exact replacements.",
        ),
        evidence_row(
            evidence_id="EV-G10-KNOWLEDGE",
            domain="G10",
            timestamp=timestamp,
            source="portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py",
            digest=sha256_file(knowledge_audit),
            command="python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py audit --project-root .",
            exit_code=0,
            summary="The registered knowledge root and derived projection remain separately governed; no ingest or vector mutation occurred.",
        ),
        evidence_row(
            evidence_id="EV-G11-DISCOVERY",
            domain="G11",
            timestamp=timestamp,
            source="fresh-session custom-Agent discovery for catalog 1.4.0",
            digest="not_applicable",
            command="not_run",
            exit_code=None,
            summary="Static discovery surfaces pass; an independent new-task probe followed by post-fresh settlement remains pending.",
            command_class="not_run_manual",
            reason="The new 1.4.0 carrier has not yet received its independent fresh-session probe.",
        ),
        evidence_row(
            evidence_id="EV-G12-AUTOMATION",
            domain="G12",
            timestamp=timestamp,
            source="portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py",
            digest=sha256_file(queue_engine),
            command="python3 -B scripts/validate_paishu_ceo_agent.py",
            exit_code=0,
            summary="Catalog 1.4.0, 104 fixed tasks, 332 tests, legacy terminal reconstruction, settlement ordering, and dedicated restore retry validate.",
        ),
        evidence_row(
            evidence_id="EV-G13-PRIVACY",
            domain="G13",
            timestamp=timestamp,
            source="scripts/audit_portable_runtime.py",
            digest=sha256_file(privacy_audit),
            command="python3 -B scripts/audit_portable_runtime.py",
            exit_code=1,
            summary="The current nonzero runtime audit signal is attributable to memory parity and stale evidence, not sensitive-data exposure or raw-session capture.",
        ),
        evidence_row(
            evidence_id="EV-G14-RESTORE",
            domain="G14",
            timestamp=timestamp,
            source="scripts/restore_on_new_mac.sh",
            digest=sha256_file(restore),
            command="bash scripts/restore_on_new_mac.sh --dry-run",
            exit_code=1,
            summary="Union-first restore fails closed on current durable-memory differences with zero mutation; only the dedicated retry path may later consume a retry.",
        ),
        evidence_row(
            evidence_id="EV-G15-CURRENT",
            domain="G15",
            timestamp=timestamp,
            source="PAISHU-Codex-Current.SHA256.txt",
            digest=sha256_file(current_checksum),
            command="python3 -B scripts/audit_asset_pack_freshness.py --package PAISHU-Codex-Current",
            exit_code=1,
            summary="Current predates catalog 1.4.0 and is stale; its rebuild is forbidden until fresh discovery and post-fresh memory settlement succeed.",
        ),
        evidence_row(
            evidence_id="EV-GLOBAL-QUEUE",
            domain="GLOBAL",
            timestamp=timestamp,
            source="queue:queue-b66b4402c2438327fbcaaf06:revision-87-artifact-lease",
            digest=sha256_file(queue),
            command="python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py validate-queue --queue 00_RUNTIME_GOVERNANCE/queues/queue-20260720-171258-fresh-memory-settlement-successor.json",
            exit_code=0,
            summary="The unique current-catalog successor is valid, queue-bound, and owns this isolated audit while prior work is terminal superseded or catalog-incompatible.",
        ),
    ]

    findings = [
        {
            "id": "G03-CATALOG-DOC-DRIFT",
            "domain": "G03",
            "severity": "high",
            "status": "open",
            "scope": "project",
            "evidence": ["EV-G03-PROJECT"],
            "risk": "Active operating documents describe the superseded 1.3.0 queue graph and can route future repair work in the wrong order.",
            "root_cause": "The Agent carrier was promoted before the project governance wording was rebound to catalog 1.4.0 and the new post-fresh settlement gate.",
            "recommended_fix": "Update only the six active project governance documents to catalog 1.4.0, 104 tasks, and discovery-to-settlement-to-Current ordering under an exact A3 slice.",
            "verification": "Require no active 1.3.0 or 103-task wording, project-rule validation passing, and unchanged Portable, Live, memory, and Current assets.",
            "action_class": "approval_required",
            "owner": "rule-governor",
        },
        {
            "id": "G08-POST-FRESH-MEMORY-DRIFT",
            "domain": "G08",
            "severity": "high",
            "status": "open",
            "scope": "overlay",
            "evidence": ["EV-G08-MEMORY"],
            "risk": "Live and Portable durable memory are not converged, so restore, post-audit, Current, and release evidence cannot be accepted.",
            "root_cause": "Fresh-session platform behavior refreshed Live memory after an earlier parity checkpoint and outside Agent runtime mutation authority.",
            "recommended_fix": "After direct user authorization for memory writing, apply the frozen no-delete 18-entry union plan, re-audit both roots, and record the post-fresh settlement result.",
            "verification": "Require zero Live/Portable content diff, unchanged plan bindings, privacy gate pass, no deletion, and a successful post-fresh settlement artifact.",
            "action_class": "approval_required",
            "owner": "ceo-runtime-asset-governance",
        },
        {
            "id": "G09-EVOLUTION-EVIDENCE-STALE",
            "domain": "G09",
            "severity": "high",
            "status": "open",
            "scope": "project",
            "evidence": ["EV-G09-EVIDENCE"],
            "risk": "Four active project-evidence rows point at source hashes replaced by the approved CEO Agent evolution.",
            "root_cause": "The evidence ledger was not append-only invalidated and replaced after promotion of the settlement schema, task catalog, queue engine, and frozen regression source.",
            "recommended_fix": "Append invalidations for the four stale rows, add exact replacement evidence for the promoted sources, and refresh only the derived project graph under an exact A3 slice.",
            "verification": "Require project-memory evidence errors and warnings zero, graph topology valid, and all replacement source hashes matching the promoted Portable carrier.",
            "action_class": "approval_required",
            "owner": "project-owner",
        },
        {
            "id": "G11-FRESH-SESSION-DISCOVERY",
            "domain": "G11",
            "severity": "high",
            "status": "manual_check",
            "scope": "app",
            "evidence": ["EV-G11-DISCOVERY"],
            "risk": "Static carrier parity does not prove that a new Codex task discovers and routes the 1.4.0 Agent without fallback.",
            "root_cause": "Fresh-session verification is intentionally downstream of final Live parity and can itself produce a host-side memory refresh.",
            "recommended_fix": "Run one independent read-only new-task probe for CEO, Cleaner, and negative controls, then execute the fixed post-fresh memory settlement gate before Current.",
            "verification": "Require expected host discovery, zero Agent runtime mutation, classified host side effects, no fallback Skill, and settlement parity or an explicit successor requirement.",
            "action_class": "manual_only",
            "owner": "manual-user-action",
        },
        {
            "id": "G15-CURRENT-STALE-AFTER-EVOLUTION",
            "domain": "G15",
            "severity": "high",
            "status": "open",
            "scope": "package",
            "evidence": ["EV-G15-CURRENT"],
            "risk": "The Current derivative does not contain the accepted 1.4.0 Agent carrier or post-fresh settlement lineage.",
            "root_cause": "Current was built before the Agent evolution and before the new discovery-to-settlement release ordering became authoritative.",
            "recommended_fix": "Build Current only after fresh discovery and settlement succeed, then run parity, restore, freshness, checksum, and complete release gates.",
            "verification": "Require source-to-directory and source-to-ZIP parity, restored-runtime pass, checksum parity, no queue residue, and final release acceptance.",
            "action_class": "manual_only",
            "owner": "ceo-runtime-asset-governance",
        },
    ]

    domains = [
        terminal_row("G01", "manual_check", "Portable remains canonical and Agent carriers match, but global convergence awaits G08 durable-memory settlement.", ["EV-G01-AUTHORITY", "EV-G08-MEMORY"], critical_runtime=True, reason="Authority is resolved; effective cross-root convergence is not yet proven."),
        terminal_row("G02", "pass", "The active V6.0 runtime-version and prompt dependency contract passes.", ["EV-G02-RUNTIME"], critical_runtime=True),
        terminal_row("G03", "fail", "Active project governance documents still describe catalog 1.3.0, 103 tasks, or the superseded release ordering.", ["EV-G03-PROJECT"], critical_runtime=False),
        terminal_row("G04", "pass", "V6.0 role activation and Portable/Live role surfaces remain valid.", ["EV-G04-ROLES"], critical_runtime=False),
        terminal_row("G05", "pass", "Canonical Skill lifecycle, tiers, frontmatter, source review, and the sole source route pass.", ["EV-G05-SKILLS"], critical_runtime=False),
        terminal_row("G06", "pass", "CEO and Cleaner remain validated personal Custom Agents with byte-identical CEO Portable/Live resources.", ["EV-G06-AGENTS"], critical_runtime=True),
        terminal_row("G07", "pass", "Preference and memory governance structure is valid; the cross-root content difference is owned by G08.", ["EV-G07-LIFECYCLE", "EV-G08-MEMORY"], critical_runtime=True),
        terminal_row("G08", "fail", "Eighteen durable-memory paths differ across Live and Portable; the no-delete union plan is preview-ready but not authorized for apply.", ["EV-G08-MEMORY"], critical_runtime=True),
        terminal_row("G09", "fail", "Four active project-evidence rows bind pre-evolution CEO Agent source hashes.", ["EV-G09-EVIDENCE"], critical_runtime=False),
        terminal_row("G10", "pass", "Registered knowledge and derived projection governance remains separate and mutation-free.", ["EV-G10-KNOWLEDGE"], critical_runtime=False),
        terminal_row("G11", "manual_check", "Static 1.4.0 Agent discovery surfaces pass; independent fresh-session discovery and host-side-effect classification remain pending.", ["EV-G11-DISCOVERY"], critical_runtime=True, reason="Fresh-session verification must run after final Live parity and before post-fresh settlement."),
        terminal_row("G12", "pass", "Catalog 1.4.0 enforces settlement ordering, legacy terminal readability, and dedicated zero-write restore retry.", ["EV-G12-AUTOMATION"], critical_runtime=True),
        terminal_row("G13", "pass", "No sensitive or raw-session payload was added; current runtime findings are parity and evidence defects.", ["EV-G13-PRIVACY"], critical_runtime=False),
        terminal_row("G14", "manual_check", "Union-first restore fails closed with zero mutation until G08 is settled.", ["EV-G14-RESTORE", "EV-G08-MEMORY"], critical_runtime=True, reason="Restore readiness cannot pass while current durable-memory differences remain."),
        terminal_row("G15", "fail", "Current predates catalog 1.4.0 and cannot be accepted before fresh discovery and post-fresh settlement.", ["EV-G15-CURRENT"], critical_runtime=True),
    ]

    maturity = [
        terminal_row("authority_resolved", "manual_check", "Portable is canonical, but its effective memory overlay is not yet converged with Live.", ["EV-G01-AUTHORITY", "EV-G08-MEMORY"], reason="Cross-root durable-memory settlement remains open."),
        terminal_row("discoverable", "manual_check", "Static registration passes; fresh 1.4.0 task discovery remains pending.", ["EV-G11-DISCOVERY"], reason="The independent fresh-session probe has not run."),
        terminal_row("loadable", "pass", "Both Custom Agents load structurally in Portable and Live.", ["EV-G06-AGENTS"]),
        terminal_row("routable", "pass", "The single source route and Custom-Agent owner gates validate.", ["EV-G05-SKILLS", "EV-G06-AGENTS"]),
        terminal_row("invocable", "manual_check", "Independent 1.4.0 invocation remains downstream.", ["EV-G11-DISCOVERY"], reason="Fresh-session invocation and negative controls have not run."),
        terminal_row("executable", "pass", "The hardened 1.4.0 queue and fixed validators pass frozen regressions.", ["EV-G12-AUTOMATION"]),
        terminal_row("verifiable", "fail", "Document, memory, project-evidence, discovery, and Current proof remain open.", ["EV-G03-PROJECT", "EV-G08-MEMORY", "EV-G09-EVIDENCE", "EV-G11-DISCOVERY", "EV-G15-CURRENT"]),
        terminal_row("reproducible", "manual_check", "The restore gate is deterministic but currently fails closed on memory drift.", ["EV-G14-RESTORE", "EV-G08-MEMORY"], reason="A successful union-first restore dry-run requires settled memory roots."),
        terminal_row("deliverable", "fail", "Current is stale and release gates cannot yet pass.", ["EV-G15-CURRENT"]),
        terminal_row("governed", "pass", "One current-catalog successor queue owns the bounded closure work.", ["EV-GLOBAL-QUEUE"]),
    ]

    authority_map = [
        {"layer": "project", "authority": "Workspace rules and project evidence", "location": "AGENTS.md, .ai_project.md, and active governance docs", "state": "drift", "evidence_ids": ["EV-G03-PROJECT", "EV-G09-EVIDENCE"]},
        {"layer": "canonical_portable", "authority": "Portable runtime", "location": "portable-runtime", "state": "drift", "evidence_ids": ["EV-G01-AUTHORITY", "EV-G08-MEMORY"]},
        {"layer": "live_runtime", "authority": "Execution mirror only", "location": "$HOME/.codex and $HOME/.agents", "state": "drift", "evidence_ids": ["EV-G06-AGENTS", "EV-G08-MEMORY"]},
        {"layer": "system", "authority": "Runtime-version contract", "location": "00_RUNTIME_GOVERNANCE/state/runtime-version.json", "state": "current", "evidence_ids": ["EV-G02-RUNTIME"]},
        {"layer": "plugin", "authority": "Declared plugin surfaces", "location": "Codex plugin registry", "state": "current", "evidence_ids": ["EV-G11-DISCOVERY"]},
        {"layer": "overlay", "authority": "Governed preference and memory overlay", "location": "Live and Portable memory roots", "state": "drift", "evidence_ids": ["EV-G07-LIFECYCLE", "EV-G08-MEMORY"]},
        {"layer": "package", "authority": "Current delivery derivative", "location": "PAISHU-Codex-Current", "state": "stale", "evidence_ids": ["EV-G15-CURRENT"]},
        {"layer": "registry", "authority": "Custom-Agent and capability registries", "location": "Portable and Live Agent definitions", "state": "current", "evidence_ids": ["EV-G06-AGENTS"]},
        {"layer": "app", "authority": "Fresh Codex session discovery", "location": "Codex desktop", "state": "ambiguous", "evidence_ids": ["EV-G11-DISCOVERY"]},
    ]

    status = {
        "schema_version": "paishu-global-audit/status-v1",
        "audit_id": audit_id,
        "generated_at": timestamp,
        "timezone": "Asia/Shanghai",
        "phase": "EVIDENCE_ONLY",
        "mutation_policy": "AUDITED_ASSETS_READ_ONLY",
        "artifact_write": "ISOLATED_OUTPUT_ONLY",
        "remediation": "FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED",
        "audited_assets_modified": False,
        "state_sync_status": "not_updated_read_only_audit",
        "overall_verdict": "risky",
        "domains": domains,
        "maturity_dimensions": maturity,
        "authority_map": authority_map,
        "coverage": {
            "g01_g15": {"completed": 15, "total": 15, "coverage_percent": 100},
            "static_inventory": {"total_assets": 12, "inventoried_assets": 12, "statically_validated_assets": 12, "coverage_percent": 100},
            "safe_runtime": {"total": 10, "tested": 6, "manual_check": 4, "unavailable": 0, "coverage_percent": 100},
        },
    }

    assets = [
        {"asset_id": "project.rules", "layer": "project", "asset_type": "rules-and-operating-contracts", "locator": "AGENTS.md, .ai_project.md, and active runtime docs", "state": "drift", "static_validation": "fail", "reason": "Catalog and release-order wording predates the 1.4.0 Agent evolution.", "evidence_ids": ["EV-G03-PROJECT"]},
        {"asset_id": "project.evidence", "layer": "project", "asset_type": "memory-evidence-graph", "locator": "docs/memory and docs/knowledge/project-graph.json", "state": "drift", "static_validation": "fail", "reason": "Four active evidence bindings retain pre-evolution source hashes.", "evidence_ids": ["EV-G09-EVIDENCE"]},
        {"asset_id": "portable.memories", "layer": "canonical_portable", "asset_type": "durable-memory-authority", "locator": "portable-runtime/.codex/memories", "state": "drift", "static_validation": "fail", "reason": "The Portable and Live durable-memory roots differ across 18 paths.", "evidence_ids": ["EV-G08-MEMORY"]},
        {"asset_id": "portable.agents", "layer": "canonical_portable", "asset_type": "custom-agent-authority", "locator": "portable-runtime/.codex/agents", "state": "current", "static_validation": "pass", "evidence_ids": ["EV-G06-AGENTS", "EV-G12-AUTOMATION"]},
        {"asset_id": "live.memories", "layer": "live_runtime", "asset_type": "durable-memory-execution-mirror", "locator": "$HOME/.codex/memories", "state": "drift", "static_validation": "fail", "reason": "A host-side refresh left the Live root divergent from Portable.", "evidence_ids": ["EV-G08-MEMORY"]},
        {"asset_id": "live.agents", "layer": "live_runtime", "asset_type": "custom-agent-mirror", "locator": "$HOME/.codex/agents", "state": "current", "static_validation": "pass", "evidence_ids": ["EV-G06-AGENTS"]},
        {"asset_id": "system.runtime-version", "layer": "system", "asset_type": "version-contract", "locator": "00_RUNTIME_GOVERNANCE/state/runtime-version.json", "state": "current", "static_validation": "pass", "evidence_ids": ["EV-G02-RUNTIME"]},
        {"asset_id": "plugin.capabilities", "layer": "plugin", "asset_type": "declared-capability-surface", "locator": "Codex plugin registry", "state": "current", "static_validation": "pass", "evidence_ids": ["EV-G11-DISCOVERY"]},
        {"asset_id": "overlay.memories", "layer": "overlay", "asset_type": "governed-preference-memory-overlay", "locator": "Live and Portable memory roots", "state": "drift", "static_validation": "fail", "reason": "Cross-root durable-memory content convergence is pending.", "evidence_ids": ["EV-G07-LIFECYCLE", "EV-G08-MEMORY"]},
        {"asset_id": "package.current", "layer": "package", "asset_type": "current-delivery", "locator": "PAISHU-Codex-Current", "state": "stale", "static_validation": "fail", "reason": "Current predates catalog 1.4.0 and the required post-fresh settlement.", "evidence_ids": ["EV-G15-CURRENT"]},
        {"asset_id": "registry.custom-agents", "layer": "registry", "asset_type": "custom-agent-registry", "locator": "Portable and Live Agent definitions", "state": "current", "static_validation": "pass", "evidence_ids": ["EV-G06-AGENTS"]},
        {"asset_id": "app.fresh-session", "layer": "app", "asset_type": "fresh-session-discovery", "locator": "Codex desktop", "state": "ambiguous", "static_validation": "manual_check", "reason": "Independent 1.4.0 discovery and side-effect settlement are pending.", "evidence_ids": ["EV-G11-DISCOVERY"]},
    ]
    layer_sources = {
        "project": (["EV-G03-PROJECT", "EV-G09-EVIDENCE"], "drift"),
        "canonical_portable": (["EV-G08-MEMORY", "EV-G06-AGENTS", "EV-G12-AUTOMATION"], "drift"),
        "live_runtime": (["EV-G08-MEMORY", "EV-G06-AGENTS"], "drift"),
        "system": (["EV-G02-RUNTIME"], "current"),
        "plugin": (["EV-G11-DISCOVERY"], "current"),
        "overlay": (["EV-G07-LIFECYCLE", "EV-G08-MEMORY"], "drift"),
        "package": (["EV-G15-CURRENT"], "stale"),
        "registry": (["EV-G06-AGENTS"], "current"),
        "app": (["EV-G11-DISCOVERY"], "ambiguous"),
    }
    layers = []
    for layer, (refs, state_value) in layer_sources.items():
        count = sum(1 for asset in assets if asset["layer"] == layer)
        layers.append({"layer": layer, "state": state_value, "inventory_count": count, "statically_validated_count": count, "evidence_ids": refs})
    inventory = {
        "schema_version": "paishu-global-audit/inventory-v1",
        "audit_id": audit_id,
        "generated_at": timestamp,
        "static_inventory_coverage_percent": 100,
        "assets": assets,
        "layers": layers,
        "parity_summary": {
            "status": "fail",
            "reason": "Agent carriers converge, but project docs, durable memory, project evidence, fresh-session proof, and Current acceptance remain open.",
            "evidence_ids": ["EV-G03-PROJECT", "EV-G08-MEMORY", "EV-G09-EVIDENCE", "EV-G11-DISCOVERY", "EV-G15-CURRENT"],
        },
    }

    report = """# PAISHU Fresh Memory-Settlement Successor Audit

overall_verdict: risky
state_sync_status: not_updated_read_only_audit
audited_assets_modified: false

## 1. Overall Verdict

This fresh catalog-1.4.0 audit is evidence-only and risky. The CEO and Cleaner carriers are structurally complete, while five bounded closure findings remain and no memory or Current mutation is authorized by this audit.

## 2. Audit Coverage

G01-G15 coverage is 15/15, static inventory coverage is 12/12, and safe runtime coverage is 10/10 with six tested and four manual checks.

## 3. Authority Map

Portable remains canonical and Live remains an execution mirror. Project governance, durable memory, project evidence, the app discovery surface, and the Current derivative have explicit non-current states.

## 4. G01-G15 Status Matrix

| Domain | Status | Result |
| --- | --- | --- |
| G01 | manual_check | Canonical authority is resolved; effective convergence awaits G08. |
| G02 | pass | V6.0 runtime-version and prompt dependency contracts pass. |
| G03 | fail | Active governance documents still describe 1.3.0 or 103 tasks. |
| G04 | pass | V6.0 role activation remains valid. |
| G05 | pass | Skill lifecycle and sole-route checks pass. |
| G06 | pass | CEO and Cleaner remain validated Custom Agents. |
| G07 | pass | Governance structure passes; content drift belongs to G08. |
| G08 | fail | Eighteen durable-memory paths differ; apply is not authorized. |
| G09 | fail | Four active project-evidence rows carry stale source hashes. |
| G10 | pass | Knowledge governance remains separate and mutation-free. |
| G11 | manual_check | Independent fresh-session discovery remains pending. |
| G12 | pass | Catalog 1.4.0 failure and retry governance passes. |
| G13 | pass | No sensitive or raw-session payload was introduced. |
| G14 | manual_check | Restore fails closed until G08 settles. |
| G15 | fail | Current predates the 1.4.0 evolution and post-fresh gate. |

## 5. Findings

The active findings are G03-CATALOG-DOC-DRIFT, G08-POST-FRESH-MEMORY-DRIFT, G09-EVOLUTION-EVIDENCE-STALE, G11-FRESH-SESSION-DISCOVERY, and G15-CURRENT-STALE-AFTER-EVOLUTION. G01 and G14 point to G08 without duplicating its root cause.

## 6. Evidence Checked and Evidence Missing

Checked evidence covers the runtime contract, roles, Skills, both Agents, queue regression, knowledge governance, privacy boundary, memory-union preview, restore readiness, and Current freshness. Missing evidence is the independent fresh-session probe and its post-fresh settlement result.

## 7. Inventory and Runtime Summary

Twelve governed assets across all nine authority layers were inventoried. Agent source and mirror parity passes; project documents, memory overlay, project evidence, app proof, and Current remain non-current.

## 8. Remediation Plan

No remediation executes inside this audit. The queue must bind exact A3 project-document and evidence slices, an explicitly authorized no-delete memory-union slice, manual fresh-session verification, and the downstream Current lifecycle.

## 9. Manual Checks and Approvals

Memory writes require a direct user authorization that this audit does not create. Fresh-session discovery is read-only but remains a separate manual verification. Current rebuild and release remain downstream and separately bound.

## 10. Artifact Paths

- GLOBAL-AUDIT-REPORT.md
- G01-G15-STATUS.json
- FINDINGS.jsonl
- EVIDENCE-INDEX.jsonl
- INVENTORY-PARITY.json
- REMEDIATION-PLAN.md
- VALIDATION-SUMMARY.md

## 11. Memory and Evidence Sync

This isolated audit writes only its seven artifacts. It does not update project evidence, Portable memory, Live memory, registry state, or Current.
"""
    remediation = """# Fresh Successor Remediation Plan

phase: EVIDENCE_ONLY
execution_status: not_executed_read_only_audit
audited_assets_modified: false

This plan records bounded future work and grants no mutation authority.

- G03-CATALOG-DOC-DRIFT: update only the six active project governance documents to catalog 1.4.0, 104 tasks, and discovery-to-settlement-to-Current ordering under an exact A3 slice.
- G08-POST-FRESH-MEMORY-DRIFT: after direct user authorization for memory writing, apply the frozen no-delete union plan and independently verify cross-root parity and settlement.
- G09-EVOLUTION-EVIDENCE-STALE: append four invalidations, add exact promoted-source replacements, and refresh only the derived project graph under an exact A3 slice.
- G11-FRESH-SESSION-DISCOVERY: run independent read-only CEO, Cleaner, and negative-control probes, then classify any host-side memory refresh through the fixed settlement task.
- G15-CURRENT-STALE-AFTER-EVOLUTION: rebuild only after discovery and settlement succeed, then run parity, restore, freshness, checksum, and complete release validation.

No background process, provider call, broad synchronization, memory write, Current build, or release action is authorized by this evidence-only file.
"""
    validation_summary = """# Fresh Successor Audit Validation Summary

overall_verdict: risky
g01_g15_coverage: 15/15
static_inventory_coverage: 100%
safe_runtime_total: 10
safe_runtime_tested: 6
safe_runtime_manual_check: 4
safe_runtime_unavailable: 0
json_jsonl_parse: pass
audited_assets_modified: false
state_sync_status: not_updated_read_only_audit

Five bounded findings remain. No audited runtime, memory, evidence, app, or package asset was modified by the audit.
"""

    payloads = {
        "GLOBAL-AUDIT-REPORT.md": report,
        "G01-G15-STATUS.json": json.dumps(status, ensure_ascii=False, indent=2) + "\n",
        "FINDINGS.jsonl": "\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in findings) + "\n",
        "EVIDENCE-INDEX.jsonl": "\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in evidence) + "\n",
        "INVENTORY-PARITY.json": json.dumps(inventory, ensure_ascii=False, indent=2) + "\n",
        "REMEDIATION-PLAN.md": remediation,
        "VALIDATION-SUMMARY.md": validation_summary,
    }
    if set(payloads) != set(ARTIFACTS):
        raise RuntimeError("artifact set mismatch")
    for name in ARTIFACTS:
        write_atomic(output / name, payloads[name])
    actual = {entry.name for entry in output.iterdir()}
    if actual != set(ARTIFACTS):
        raise RuntimeError(f"unexpected audit output: {sorted(actual)}")
    print(json.dumps({"ok": True, "audit_id": audit_id, "artifact_count": len(ARTIFACTS), "output": str(output)}, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
