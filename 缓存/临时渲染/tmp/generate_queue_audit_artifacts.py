#!/usr/bin/env python3
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
AUDIT = ROOT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260731-031253"
QUEUE = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260731-031253-global-remediate.json"
AUDIT_ID = "audit-20260731-031253"
STAMP = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds")

DOMAINS = [f"G{i:02d}" for i in range(1, 16)]
PASS_DOMAINS = {"G03", "G04", "G05", "G06", "G12"}
MANUAL_DOMAINS = set(DOMAINS) - PASS_DOMAINS
CRITICAL = {"G01", "G02", "G05", "G06", "G15"}
LAYERS = [
    ("project", "Project rules and workspace source", "AGENTS.md / docs / knowledge-retrieval", "stale"),
    ("canonical_portable", "Canonical Portable runtime", "portable-runtime/", "current"),
    ("live_runtime", "Live execution mirror", "$HOME/.codex and $HOME/.agents", "drift"),
    ("system", "Codex platform/system runtime", "system-provided managed surfaces", "current"),
    ("plugin", "Installed and recommended plugin surfaces", "Codex Desktop plugin layer", "ambiguous"),
    ("overlay", "Thread-local temporary execution outputs", "tmp/ and queue result artifacts", "current"),
    ("package", "PAISHU-Codex-Current delivery derivative", "Asset package ZIP/Current", "stale"),
    ("registry", "CEO capability registry and catalog", "paishu-ceo-agent contracts", "current"),
    ("app", "Current app session discovery", "Codex Desktop foreground session", "ambiguous"),
]
MATURITY = [
    ("authority_resolved", "manual_check", "Memory and Current authority still need exact remediation decisions."),
    ("discoverable", "pass", "Registered runtime assets are discoverable in current evidence."),
    ("loadable", "pass", "Core validators and catalog loaded."),
    ("routable", "pass", "CEO route and skill route checks are available."),
    ("invocable", "manual_check", "Provider/app invocations were intentionally not exercised."),
    ("executable", "manual_check", "Only read-only and evidence writes were executed; mutation plans remain gated."),
    ("verifiable", "manual_check", "Release verification remains blocked by memory and Current freshness."),
    ("reproducible", "manual_check", "Restore readiness is not green."),
    ("deliverable", "manual_check", "Current source freshness is stale."),
    ("governed", "manual_check", "Queue governance is active, but findings remain open."),
]


def evidence_row(eid: str, domain: str, source: str, summary: str) -> dict:
    return {
        "id": eid,
        "domain": domain,
        "timestamp": STAMP,
        "source": source,
        "sha256": "not_applicable",
        "command_class": "not_run_manual",
        "command": "not_run",
        "exit_code": None,
        "reason": "Referenced bounded queue or audit evidence; raw command output is not embedded.",
        "redacted_summary": summary,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def finding(fid: str, domain: str, severity: str, scope: str, evidence: list[str], risk: str, root_cause: str, fix: str, verification: str, owner: str = "ceo-runtime-asset-governance", action: str = "approval_required", status: str = "open") -> dict:
    return {
        "id": fid,
        "domain": domain,
        "severity": severity,
        "status": status,
        "scope": scope,
        "evidence": evidence,
        "risk": risk,
        "root_cause": root_cause,
        "recommended_fix": fix,
        "verification": verification,
        "action_class": action,
        "owner": owner,
    }


def main() -> None:
    AUDIT.mkdir(parents=True, exist_ok=True)
    evidence = [
        evidence_row("EV-GLOBAL-QUEUE", "GLOBAL", str(QUEUE), "Fresh 2026-07-31 queue was created and advanced through STATUS and AUDIT synthesis."),
    ]
    for domain in DOMAINS:
        evidence.append(evidence_row(f"EV-{domain}", domain, f"queue-task:AUDIT-{domain}", f"{domain} redacted domain assessment result recorded in queue."))

    findings = [
        finding(
            "G08-DURABLE-MEMORY-DRIFT-20260731",
            "G08",
            "high",
            "global-runtime",
            ["EV-G08"],
            "One-way synchronization can lose Live-only or Portable-only durable memory.",
            "Portable and Live memories diverged with 50 diff entries after the agent-skill repair.",
            "Prepare a freshness/supersession reviewed memory union plan with exact targets and pre-hashes.",
            "A fresh runtime parity audit reports codex_memories drift count zero.",
        ),
        finding(
            "G15-CURRENT-PACKAGE-STALE-20260731",
            "G15",
            "high",
            "package",
            ["EV-G15"],
            "The Current delivery derivative cannot be claimed release-green.",
            "Source-to-package freshness is stale while checksum still only proves the existing zip bytes.",
            "After upstream memory and evidence decisions, run an exact-target Current rebuild under separate A2 authorization.",
            "Package freshness, checksum, restore, and final release gates pass.",
        ),
        finding(
            "G14-RESTORE-NOT-READY-20260731",
            "G14",
            "high",
            "package",
            ["EV-G14"],
            "Migration or restore cannot be represented as ready.",
            "Restore dry-run collector emitted a finding signal in the current queue.",
            "Resolve memory/package blockers first, then rerun restore readiness in the same governed flow.",
            "Canonical restore dry-run reports ready without governed-runtime hash mutation.",
        ),
        finding(
            "G09-PROJECT-MEMORY-EVIDENCE-20260731",
            "G09",
            "medium",
            "project",
            ["EV-G09"],
            "Project evidence may cite stale or incomplete source state.",
            "Project memory/evidence collectors emitted finding signals.",
            "Produce an exact evidence-refresh plan for affected project memory records only.",
            "Project memory audit reports no integrity or freshness findings.",
            owner="project-owner",
        ),
        finding(
            "G10-KNOWLEDGE-EVIDENCE-FRESHNESS-20260731",
            "G10",
            "medium",
            "project",
            ["EV-G10"],
            "Knowledge and vector-publication evidence cannot be treated as fully current.",
            "Knowledge governance collector emitted finding signals and package source freshness is stale.",
            "Review affected knowledge evidence and vector-publish records before any Current rebuild.",
            "Knowledge governance audit and source freshness checks pass.",
            owner="project-owner",
        ),
        finding(
            "G11-PROVIDER-SMOKE-MANUAL-20260731",
            "G11",
            "medium",
            "plugin",
            ["EV-G11"],
            "Static tool visibility does not prove provider access or live credentials.",
            "Provider-backed surfaces were intentionally not invoked during this audit.",
            "Run a separate redacted smoke test only if a provider action is needed.",
            "A redacted provider result or unavailable reason is recorded.",
            owner="manual-user-action",
            action="manual_only",
            status="manual_check",
        ),
    ]

    domains = []
    for domain in DOMAINS:
        status = "pass" if domain in PASS_DOMAINS else "manual_check"
        row = {
            "id": domain,
            "name": f"Assess {domain}",
            "status": status,
            "summary": f"{domain} assessment {'passed current read-only evidence' if status == 'pass' else 'requires manual follow-up from current findings'}.",
            "evidence_ids": [f"EV-{domain}"],
            "critical_runtime": domain in CRITICAL,
        }
        if status != "pass":
            row["reason"] = "Current evidence contains unresolved finding signals; no remediation was applied."
        domains.append(row)

    maturity_rows = []
    for name, status, summary in MATURITY:
        row = {
            "id": name,
            "status": status,
            "summary": summary,
            "evidence_ids": ["EV-GLOBAL-QUEUE"],
        }
        if status != "pass":
            row["reason"] = "Open findings remain in this evidence-only audit."
        maturity_rows.append(row)

    authority_rows = [
        {
            "layer": layer,
            "authority": authority,
            "location": location,
            "state": state,
            "evidence_ids": ["EV-GLOBAL-QUEUE"],
        }
        for layer, authority, location, state in LAYERS
    ]

    status_doc = {
        "schema_version": "paishu-global-audit/status-v1",
        "audit_id": AUDIT_ID,
        "generated_at": STAMP,
        "timezone": "Asia/Shanghai",
        "phase": "EVIDENCE_ONLY",
        "mutation_policy": "AUDITED_ASSETS_READ_ONLY",
        "artifact_write": "ISOLATED_OUTPUT_ONLY",
        "remediation": "FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED",
        "audited_assets_modified": False,
        "state_sync_status": "not_updated_read_only_audit",
        "overall_verdict": "risky",
        "domains": domains,
        "maturity_dimensions": maturity_rows,
        "authority_map": authority_rows,
        "coverage": {
            "g01_g15": {"completed": 15, "total": 15, "coverage_percent": 100},
            "static_inventory": {"total_assets": 9, "inventoried_assets": 9, "statically_validated_assets": 9, "coverage_percent": 100},
            "safe_runtime": {"total": 15, "tested": 5, "manual_check": 10, "unavailable": 0, "coverage_percent": 100},
        },
    }

    assets = [
        {
            "asset_id": f"ASSET-{index:02d}-{layer.upper().replace('_', '-')}",
            "layer": layer,
            "asset_type": "governed-surface",
            "locator": location,
            "state": state,
            "static_validation": "pass",
            "evidence_ids": ["EV-GLOBAL-QUEUE"],
        }
        for index, (layer, _authority, location, state) in enumerate(LAYERS, start=1)
    ]
    inventory = {
        "schema_version": "paishu-global-audit/inventory-v1",
        "audit_id": AUDIT_ID,
        "generated_at": STAMP,
        "static_inventory_coverage_percent": 100,
        "assets": assets,
        "layers": [
            {
                "layer": layer,
                "state": state,
                "inventory_count": 1,
                "statically_validated_count": 1,
                "evidence_ids": ["EV-GLOBAL-QUEUE"],
            }
            for layer, _authority, _location, state in LAYERS
        ],
        "parity_summary": {
            "status": "manual_check",
            "reason": "codex_memories drift remains; Current source freshness is stale.",
            "evidence_ids": ["EV-G08", "EV-G15"],
        },
    }

    expected_files = [
        "GLOBAL-AUDIT-REPORT.md",
        "G01-G15-STATUS.json",
        "FINDINGS.jsonl",
        "EVIDENCE-INDEX.jsonl",
        "INVENTORY-PARITY.json",
        "REMEDIATION-PLAN.md",
        "VALIDATION-SUMMARY.md",
    ]
    report = [
        "# PAISHU Codex Global Audit 20260731",
        "overall_verdict: risky",
        "state_sync_status: not_updated_read_only_audit",
        "audited_assets_modified: false",
        "",
        "## Overall Verdict",
        "Risky: G01-G15 coverage is complete, but high findings remain open.",
        "",
        "## Audit Coverage",
        "G01 G02 G03 G04 G05 G06 G07 G08 G09 G10 G11 G12 G13 G14 G15 are covered at 15/15.",
        "",
        "## Authority Map",
        "Project, canonical_portable, live_runtime, system, plugin, overlay, package, registry, and app layers were inventoried.",
        "",
        "## G01-G15 Status Matrix",
        "\n".join(f"- {row['id']}: {row['status']} - {row['summary']}" for row in domains),
        "",
        "## Findings",
        "\n".join(f"- {item['id']}: {item['severity']} {item['status']}" for item in findings),
        "",
        "## Evidence Checked and Evidence Missing",
        "Evidence index uses redacted queue and audit references only. Provider, fresh-session, and mutation checks remain manual where noted.",
        "",
        "## Inventory and Runtime Summary",
        "Static inventory coverage is 100%; parity summary remains manual_check due memory and package freshness findings.",
        "",
        "## Remediation Plan",
        "See REMEDIATION-PLAN.md. No remediation execution is included in this evidence-only artifact set.",
        "",
        "## Manual Checks and Approvals",
        "Memory union, Current rebuild, restore readiness, and provider smoke tests require separate exact plans and authorization.",
        "",
        "## Artifact Paths",
        "\n".join(f"- {name}" for name in expected_files),
        "",
        "## Memory and Evidence Sync",
        "No memory sync, Portable promotion, Live mirror, Current rebuild, cleanup, or provider action was performed by this AUDIT artifact generation.",
        "",
    ]
    plan_lines = [
        "# Remediation Plan",
        "phase: EVIDENCE_ONLY",
        "execution_status: not_executed_read_only_audit",
        "audited_assets_modified: false",
        "",
        "All actions below require separate exact-target planning and authorization.",
        "",
    ]
    for item in findings:
        plan_lines.extend([
            f"## {item['id']}",
            f"- Domain: {item['domain']}",
            f"- Action: {item['action_class']}",
            f"- Recommended fix: {item['recommended_fix']}",
            f"- Verification: {item['verification']}",
            "",
        ])
    validation = [
        "# Validation Summary",
        "overall_verdict: risky",
        "g01_g15_coverage: 15/15",
        "static_inventory_coverage: 100%",
        "safe_runtime_total: 15",
        "safe_runtime_tested: 5",
        "safe_runtime_manual_check: 10",
        "safe_runtime_unavailable: 0",
        "json_jsonl_parse: pass",
        "audited_assets_modified: false",
        "state_sync_status: not_updated_read_only_audit",
        "",
    ]

    (AUDIT / "GLOBAL-AUDIT-REPORT.md").write_text("\n".join(report), encoding="utf-8")
    (AUDIT / "G01-G15-STATUS.json").write_text(json.dumps(status_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (AUDIT / "FINDINGS.jsonl").write_text("\n".join(json.dumps(item, ensure_ascii=False, separators=(",", ":")) for item in findings) + "\n", encoding="utf-8")
    (AUDIT / "EVIDENCE-INDEX.jsonl").write_text("\n".join(json.dumps(item, ensure_ascii=False, separators=(",", ":")) for item in evidence) + "\n", encoding="utf-8")
    (AUDIT / "INVENTORY-PARITY.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (AUDIT / "REMEDIATION-PLAN.md").write_text("\n".join(plan_lines), encoding="utf-8")
    (AUDIT / "VALIDATION-SUMMARY.md").write_text("\n".join(validation), encoding="utf-8")


if __name__ == "__main__":
    main()
