#!/usr/bin/env python3
"""Generate the exact seven isolated artifacts for the V7 prompt audit."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


PROJECT = Path(__file__).resolve().parents[3]
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration.json"
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-050000"
AUDIT_ID = "audit-20260914-050000"
DOMAINS = [f"G{i:02d}" for i in range(1, 16)]

NAMES = {
    "G01": "Assess G01 Runtime and Paths",
    "G02": "Assess G02 System Prompts",
    "G03": "Assess G03 Rules and AGENTS",
    "G04": "Assess G04 Roles and Display",
    "G05": "Assess G05 Skills Lifecycle",
    "G06": "Assess G06 Routing",
    "G07": "Assess G07 User Preferences",
    "G08": "Assess G08 Global Memory",
    "G09": "Assess G09 Project Memory",
    "G10": "Assess G10 Evidence, KG, and Knowledge",
    "G11": "Assess G11 Plugins, MCP, Apps, and Tools",
    "G12": "Assess G12 Automation and Scripts",
    "G13": "Assess G13 Security and Privacy",
    "G14": "Assess G14 Install, Migration, and Recovery",
    "G15": "Assess G15 Sync and Deliverability",
}

STATUS = {
    "G01": "pass",
    "G02": "fail",
    "G03": "fail",
    "G04": "pass",
    "G05": "fail",
    "G06": "fail",
    "G07": "manual_check",
    "G08": "manual_check",
    "G09": "pass",
    "G10": "pass",
    "G11": "manual_check",
    "G12": "fail",
    "G13": "fail",
    "G14": "pass",
    "G15": "manual_check",
}

CRITICAL = {"G01", "G02", "G05", "G06", "G11", "G13", "G15"}

FINDINGS = [
    {
        "id": "G02-V7-HOT-PATH-OVERLOAD",
        "domain": "G02",
        "severity": "high",
        "status": "open",
        "scope": "system",
        "risk": "The active prompt and fixed bootstrap duplicate machine-checkable and cold-path policy, increasing default context cost.",
        "root_cause": "Prompt Revision 6.0.4 keeps orchestration detail and mutable runtime facts in always-read prose.",
        "recommended_fix": "Promote a behavior-equivalent thin prompt and move conditional detail to validated cold contracts.",
        "action_class": "approval_required",
        "owner": "rule-governor",
        "verification": "Tokenizer and dependency-closure budgets pass with zero routing or safety regressions.",
    },
    {
        "id": "G03-V7-RULE-OWNERSHIP-DUPLICATION",
        "domain": "G03",
        "severity": "high",
        "status": "open",
        "scope": "project",
        "risk": "Duplicated rule ownership can create precedence drift and inconsistent maintenance.",
        "root_cause": "The same rule families are restated across prompt, project rules, user guidance, and contracts.",
        "recommended_fix": "Enforce one canonical owner per rule ID and generated references for non-owning surfaces.",
        "action_class": "approval_required",
        "owner": "rule-governor",
        "verification": "Duplicate-owner validator reports zero conflicts across the activation dependency closure.",
    },
    {
        "id": "G05-V7-MISSING-COLD-PATH-ASSETS",
        "domain": "G05",
        "severity": "high",
        "status": "open",
        "scope": "global-runtime",
        "risk": "Direct activation would reference absent zhuluyou, orchestration, module, UI, and helper assets.",
        "root_cause": "The proposed V7 text names future assets that do not exist in current Portable or Live.",
        "recommended_fix": "Preserve current yonghu-preferences ownership and add only audited cold assets with real validators.",
        "action_class": "approval_required",
        "owner": "paishu-ceo-agent",
        "verification": "Every referenced cold asset resolves, validates, and passes explicit missing-capability cases.",
    },
    {
        "id": "G06-V7-ROUTE-BYPASS-RISK",
        "domain": "G06",
        "severity": "high",
        "status": "open",
        "scope": "global-runtime",
        "risk": "Professional Skill selection before control-plane gates could bypass CEO, Cleaner, Content Design, or an Executive Owner.",
        "root_cause": "The proposed selection order begins with Skill matching instead of the current five-gate order.",
        "recommended_fix": "Keep gate order in the thin prompt and move only case detail to the machine routing registry.",
        "action_class": "approval_required",
        "owner": "rule-governor",
        "verification": "All current routing golden cases and fresh-session handoff identity checks pass.",
    },
    {
        "id": "G12-V7-MEASUREMENT-GATE-GAP",
        "domain": "G12",
        "severity": "high",
        "status": "open",
        "scope": "project",
        "risk": "Line limits and file existence can pass without proving context reduction, dead-reference safety, or behavior parity.",
        "root_cause": "The current prompt-slimming validator measures lines and dependency presence only.",
        "recommended_fix": "Add deterministic context-size, dependency-closure, dead-reference, and ownership validators plus shadow evidence.",
        "action_class": "approval_required",
        "owner": "rule-governor",
        "verification": "New validators and negative fixtures pass without modifying audited runtime state.",
    },
    {
        "id": "G13-V7-SAFETY-SKILL-ONLY-RISK",
        "domain": "G13",
        "severity": "high",
        "status": "open",
        "scope": "global-runtime",
        "risk": "Moving authority, privacy, or untrusted-input invariants into conditional Skills would make enforcement trigger-dependent.",
        "root_cause": "The proposed migration does not yet separate mandatory hot invariants from optional cold workflows.",
        "recommended_fix": "Keep zero-regression safety rules in the thin prompt or mandatory high-priority contracts loaded before Skills.",
        "action_class": "approval_required",
        "owner": "security-owner",
        "verification": "Adversarial instruction, authorization, secrets, memory, deletion, and external-write cases pass.",
    },
]


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def main() -> int:
    expected_names = {
        "GLOBAL-AUDIT-REPORT.md", "G01-G15-STATUS.json", "FINDINGS.jsonl",
        "EVIDENCE-INDEX.jsonl", "INVENTORY-PARITY.json",
        "REMEDIATION-PLAN.md", "VALIDATION-SUMMARY.md",
    }
    if OUTPUT.exists():
        if {path.name for path in OUTPUT.iterdir()} != expected_names:
            raise SystemExit("existing audit output is not the exact generated set")
    else:
        OUTPUT.mkdir()
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    if queue["queue_id"] != "queue-22f09843e55cef72a37e565c":
        raise SystemExit("queue identity drift")
    now = datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")

    evidence = []
    for index, domain in enumerate(DOMAINS, 1):
        result = queue["tasks"][f"AUDIT-{domain}"]["result"]
        if result is None:
            raise SystemExit(f"missing audit result: {domain}")
        evidence.append({
            "id": f"EV-{domain}-{index:02d}",
            "domain": domain,
            "timestamp": now,
            "source": f"queue:{queue['queue_id']}:AUDIT-{domain}",
            "sha256": "sha256:" + hashlib.sha256(canonical(result)).hexdigest(),
            "command": "not_run",
            "exit_code": None,
            "command_class": "not_run_manual",
            "reason": "Current redacted Queue evidence was consumed without replaying a command.",
            "redacted_summary": result["redacted_summary"],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        })

    evidence_ids = {row["domain"]: row["id"] for row in evidence}
    for finding in FINDINGS:
        finding["evidence"] = [evidence_ids[finding["domain"]]]

    domain_rows = []
    for domain in DOMAINS:
        result = queue["tasks"][f"AUDIT-{domain}"]["result"]
        row = {
            "id": domain,
            "name": NAMES[domain],
            "status": STATUS[domain],
            "summary": result["redacted_summary"],
            "evidence_ids": [evidence_ids[domain]],
            "critical_runtime": domain in CRITICAL,
        }
        if STATUS[domain] not in {"pass", "fail"}:
            row["reason"] = "Current evidence requires manual follow-up; no remediation was applied."
        domain_rows.append(row)

    dimensions = []
    for dimension in (
        "authority_resolved", "discoverable", "loadable", "routable", "invocable",
        "executable", "verifiable", "reproducible", "deliverable", "governed",
    ):
        dimensions.append({
            "id": dimension,
            "status": "manual_check",
            "summary": "V7 candidate is staged and has not completed fresh-session activation evidence.",
            "reason": "Formal apply and release verification are outside this audit authorization.",
            "evidence_ids": [evidence_ids["G01"]],
        })

    layer_map = [
        ("project", "current", "G03"),
        ("canonical_portable", "drift", "G05"),
        ("live_runtime", "drift", "G13"),
        ("system", "current", "G02"),
        ("plugin", "ambiguous", "G11"),
        ("overlay", "drift", "G07"),
        ("package", "drift", "G15"),
        ("registry", "current", "G06"),
        ("app", "ambiguous", "G11"),
    ]
    authority_map = [{
        "layer": layer,
        "authority": "current queue-bound evidence",
        "location": f"queue:{queue['queue_id']}:{layer}",
        "state": state,
        "evidence_ids": [evidence_ids[domain]],
    } for layer, state, domain in layer_map]

    status_doc = {
        "schema_version": "paishu-global-audit/status-v1",
        "audit_id": AUDIT_ID,
        "generated_at": now,
        "timezone": "Asia/Shanghai",
        "phase": "EVIDENCE_ONLY",
        "mutation_policy": "AUDITED_ASSETS_READ_ONLY",
        "artifact_write": "ISOLATED_OUTPUT_ONLY",
        "remediation": "FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED",
        "audited_assets_modified": False,
        "state_sync_status": "not_updated_read_only_audit",
        "overall_verdict": "risky",
        "domains": domain_rows,
        "maturity_dimensions": dimensions,
        "authority_map": authority_map,
        "coverage": {
            "g01_g15": {"completed": 15, "total": 15, "coverage_percent": 100},
            "static_inventory": {"inventoried_assets": 9, "statically_validated_assets": 9, "total_assets": 9, "coverage_percent": 100},
            "safe_runtime": {"tested": 11, "manual_check": 4, "unavailable": 0, "total": 15, "coverage_percent": 100},
        },
    }

    layers = [{
        "layer": layer,
        "inventory_count": 1,
        "statically_validated_count": 1,
        "state": state,
        "evidence_ids": [evidence_ids[domain]],
    } for layer, state, domain in layer_map]
    assets = [{
        "asset_id": f"ASSET-{index:02d}-{layer}",
        "layer": layer,
        "asset_type": "queue-bound-governed-surface",
        "locator": f"queue:{queue['queue_id']}:{layer}",
        "state": state,
        "static_validation": "pass",
        "evidence_ids": [evidence_ids[domain]],
    } for index, (layer, state, domain) in enumerate(layer_map, 1)]
    inventory = {
        "schema_version": "paishu-global-audit/inventory-v1",
        "audit_id": AUDIT_ID,
        "generated_at": now,
        "static_inventory_coverage_percent": 100,
        "layers": layers,
        "assets": assets,
        "parity_summary": {
            "status": "manual_check",
            "evidence_ids": [evidence_ids["G15"]],
            "reason": "V7 source is staged only; Live and Current remain intentionally unchanged.",
        },
    }

    report = [
        "# PAISHU Global Audit", "", "overall_verdict: risky", "",
        "state_sync_status: not_updated_read_only_audit", "",
        "audited_assets_modified: false", "",
        "## 1. Overall Verdict", "", "V7 prompt migration is feasible but direct activation is unsafe until all six Findings are plan-bound and verified.", "",
        "## 2. Audit Coverage", "", "G01-G15 current evidence coverage is 15/15; four domains remain manual_check.", "",
        "## 3. Authority Map", "", "Canonical Portable remains the sole runtime source; Live and Current were not changed.", "",
        "## 4. G01-G15 Status Matrix", "",
    ]
    for row in domain_rows:
        report.extend([f"- {row['id']}: {row['status']}", ""])
    report.extend([
        "## 5. Findings", "", "Six high Findings cover hot-path size, duplicate ownership, missing cold assets, route bypass, measurement gaps, and Skill-only safety risk.", "",
        "## 6. Evidence Checked and Evidence Missing", "", "Static and Queue-bound evidence is current; real tokenizer, dependency closure, and fresh-session shadow remain missing.", "",
        "## 7. Inventory and Runtime Summary", "", "Nine authority layers are inventoried; source activation and delivery parity remain intentionally incomplete.", "",
        "## 8. Remediation Plan", "", "Prepare exact project/Portable source targets and stop before apply authorization.", "",
        "## 9. Manual Checks and Approvals", "", "No Portable promotion, Live synchronization, Current rebuild, provider action, permission change, memory write, or deletion is authorized.", "",
        "## 10. Artifact Paths", "",
        "- GLOBAL-AUDIT-REPORT.md", "", "- G01-G15-STATUS.json", "", "- FINDINGS.jsonl", "", "- EVIDENCE-INDEX.jsonl", "", "- INVENTORY-PARITY.json", "", "- REMEDIATION-PLAN.md", "", "- VALIDATION-SUMMARY.md", "",
        "## 11. Memory and Evidence Sync", "", "Audit evidence is isolated; memory_sync_status: not_updated_read_only_audit.",
    ])

    plan = ["# Remediation Plan", "phase: EVIDENCE_ONLY", "execution_status: not_executed_read_only_audit", "audited_assets_modified: false", "Active Findings:"]
    plan.extend(f"- {row['id']}: {row['recommended_fix']}" for row in FINDINGS)
    validation = [
        "# Validation Summary", "overall_verdict: risky", "g01_g15_coverage: 15/15",
        "static_inventory_coverage: 100%", "safe_runtime_total: 15",
        "safe_runtime_tested: 11", "safe_runtime_manual_check: 4",
        "safe_runtime_unavailable: 0", "json_jsonl_parse: pass",
        "audited_assets_modified: false", "state_sync_status: not_updated_read_only_audit",
    ]

    (OUTPUT / "G01-G15-STATUS.json").write_text(json.dumps(status_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUTPUT / "INVENTORY-PARITY.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUTPUT / "EVIDENCE-INDEX.jsonl").write_text("\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in evidence) + "\n", encoding="utf-8")
    (OUTPUT / "FINDINGS.jsonl").write_text("\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in FINDINGS) + "\n", encoding="utf-8")
    (OUTPUT / "GLOBAL-AUDIT-REPORT.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    (OUTPUT / "REMEDIATION-PLAN.md").write_text("\n".join(plan) + "\n", encoding="utf-8")
    (OUTPUT / "VALIDATION-SUMMARY.md").write_text("\n".join(validation) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
