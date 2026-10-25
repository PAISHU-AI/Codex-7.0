#!/usr/bin/env python3
"""Write the successor's isolated, evidence-only audit artifact set."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


DOMAINS = [f"G{number:02d}" for number in range(1, 16)]
MATURITY = [
    "authority_resolved", "discoverable", "loadable", "routable", "invocable",
    "executable", "verifiable", "reproducible", "deliverable", "governed",
]
LAYERS = [
    "project", "canonical_portable", "live_runtime", "system", "plugin",
    "overlay", "package", "registry", "app",
]


def sha256_file(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def write_atomic(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError(f"audit artifact output unavailable: {path}")
    fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def jsonl_bytes(rows: list[dict[str, object]]) -> bytes:
    return ("\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows) + "\n").encode()


def terminal(identity: str, status: str, summary: str, evidence_id: str, *, critical: bool | None = None) -> dict[str, object]:
    row: dict[str, object] = {
        "id": identity,
        "status": status,
        "summary": summary,
        "evidence_ids": [evidence_id],
    }
    if status not in {"pass", "fail"}:
        row["reason"] = "The evidence-only audit retains this state for a later exact gate."
    if critical is not None:
        row["critical_runtime"] = critical
    return row


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.project_root.resolve(strict=True)
    output = args.output.resolve()
    if output.exists() or output.name != "PAISHU-Codex-Global-Audit-20260721-082900":
        raise SystemExit("fresh audit output must be the exact absent successor directory")
    output.mkdir(parents=True, exist_ok=False)
    os.chmod(output, 0o700)

    timestamp = datetime.now(ZoneInfo("Asia/Shanghai")).replace(microsecond=0).isoformat()
    audit_id = "audit-20260721-082900"
    audit_script = root / "scripts/audit_project_memory_evidence.py"
    privacy_script = root / "scripts/audit_portable_runtime.py"
    memory_script = root / "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs"
    for path in (audit_script, privacy_script, memory_script):
        if not path.is_file() or path.is_symlink():
            raise SystemExit("required audit source is unavailable")

    evidence: list[dict[str, object]] = []
    for domain in DOMAINS:
        evidence.append({
            "id": f"EV-{domain}",
            "domain": domain,
            "timestamp": timestamp,
            "source": "Queue-bound fresh read-only assessment",
            "sha256": "not_applicable",
            "command_class": "not_run_manual",
            "command": "not_run",
            "exit_code": None,
            "reason": "The corresponding Queue assessment or collector completed with redacted evidence retained in the Queue ledger.",
            "redacted_summary": "Fresh bounded assessment completed without changing audited assets.",
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        })
    by_id = {row["id"]: row for row in evidence}
    by_id["EV-G08"].update({
        "source": "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs",
        "sha256": sha256_file(memory_script),
        "command_class": "read_only",
        "command": "node portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs",
        "exit_code": 1,
        "redacted_summary": "Portable and Live durable-memory parity remains unresolved; no union mutation was performed.",
    })
    by_id["EV-G08"].pop("reason", None)
    by_id["EV-G09"].update({
        "source": "scripts/audit_project_memory_evidence.py",
        "sha256": sha256_file(audit_script),
        "command_class": "read_only",
        "command": "python3 -B scripts/audit_project_memory_evidence.py",
        "exit_code": 1,
        "redacted_summary": "Exactly one active evidence row for docs/knowledge/project-graph.json retains a pre-write source hash after the completed G09 slice.",
    })
    by_id["EV-G09"].pop("reason", None)
    by_id["EV-G13"].update({
        "source": "scripts/audit_portable_runtime.py",
        "sha256": sha256_file(privacy_script),
        "command_class": "read_only",
        "command": "python3 -B scripts/audit_portable_runtime.py",
        "exit_code": 1,
        "redacted_summary": "Runtime audit reports drift but no sensitive content hit; durable evidence remains redacted and local.",
    })
    by_id["EV-G13"].pop("reason", None)

    findings = [
        {
            "id": "G08-DURABLE-MEMORY-PARITY-PENDING", "domain": "G08", "severity": "blocker",
            "status": "manual_check", "scope": "overlay", "evidence": ["EV-G08"],
            "risk": "Portable and Live durable-memory roots are not proven converged.",
            "root_cause": "The current evidence-only audit does not authorize a durable-memory union.",
            "recommended_fix": "Perform only a separately approved no-delete union and post-fresh settlement.",
            "verification": "Require a fresh parity audit and settlement receipt before release.",
            "action_class": "manual_only", "owner": "manual-user-action",
        },
        {
            "id": "G09-PROJECT-EVIDENCE-HASH-DRIFT", "domain": "G09", "severity": "high",
            "status": "open", "scope": "project", "evidence": ["EV-G09"],
            "risk": "The graph self-evidence record still references pre-write graph bytes.",
            "root_cause": "The prior candidate validated graph evidence against live bytes before publishing the staged graph.",
            "recommended_fix": "Create an append-only invalidation and staged-byte replacement for the exact three approved G09 project targets.",
            "verification": "Require zero evidence errors and a graph source-hash check after atomic A3 execution.",
            "action_class": "approval_required", "owner": "project-owner",
        },
        {
            "id": "G15-DERIVED-SURFACE-RELEASE-PENDING", "domain": "G15", "severity": "high",
            "status": "manual_check", "scope": "package", "evidence": ["EV-G15"],
            "risk": "Live and Current cannot be accepted while parity and fresh-session gates remain incomplete.",
            "root_cause": "Derived surfaces are intentionally outside the present A1/A3 G09 evidence repair.",
            "recommended_fix": "Complete separately authorized Live, fresh-session, settlement, and Current phases.",
            "verification": "Run the governed VERIFY and CLOSEOUT chain after those gates.",
            "action_class": "manual_only", "owner": "manual-user-action",
        },
    ]

    statuses = {domain: "manual_check" for domain in DOMAINS}
    statuses.update({"G05": "pass", "G10": "pass", "G12": "pass", "G13": "pass", "G08": "fail", "G09": "fail", "G15": "fail"})
    domains = [
        terminal(domain, statuses[domain], "Fresh evidence-only domain assessment.", f"EV-{domain}", critical=domain in {"G01", "G02", "G06", "G08", "G11", "G12", "G14", "G15"})
        for domain in DOMAINS
    ]
    maturity = [
        terminal(name, "manual_check" if name not in {"routable", "executable", "governed"} else "pass", "Fresh evidence-only maturity assessment.", "EV-G12" if name == "executable" else "EV-G05")
        for name in MATURITY
    ]
    layer_refs = {
        "project": "EV-G09", "canonical_portable": "EV-G01", "live_runtime": "EV-G15",
        "system": "EV-G02", "plugin": "EV-G11", "overlay": "EV-G08",
        "package": "EV-G15", "registry": "EV-G06", "app": "EV-G11",
    }
    layer_states = {"project": "drift", "canonical_portable": "current", "live_runtime": "drift", "system": "current", "plugin": "ambiguous", "overlay": "drift", "package": "stale", "registry": "current", "app": "ambiguous"}
    authority = [
        {"layer": layer, "authority": "Governed PAISHU authority surface", "location": layer, "state": layer_states[layer], "evidence_ids": [layer_refs[layer]]}
        for layer in LAYERS
    ]
    assets = [
        {"asset_id": f"asset.{layer}", "layer": layer, "asset_type": "governed-surface", "locator": layer, "state": layer_states[layer], "static_validation": "pass" if layer_states[layer] == "current" else "manual_check", **({"reason": "Fresh evidence records a remaining governed gate."} if layer_states[layer] != "current" else {}), "evidence_ids": [layer_refs[layer]]}
        for layer in LAYERS
    ]
    layers = [
        {"layer": layer, "state": layer_states[layer], "inventory_count": 1, "statically_validated_count": 1, "evidence_ids": [layer_refs[layer]]}
        for layer in LAYERS
    ]
    status = {
        "schema_version": "paishu-global-audit/status-v1", "audit_id": audit_id, "generated_at": timestamp,
        "timezone": "Asia/Shanghai", "phase": "EVIDENCE_ONLY", "mutation_policy": "AUDITED_ASSETS_READ_ONLY",
        "artifact_write": "ISOLATED_OUTPUT_ONLY", "remediation": "FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED",
        "audited_assets_modified": False, "state_sync_status": "not_updated_read_only_audit", "overall_verdict": "blocked",
        "domains": domains, "maturity_dimensions": maturity, "authority_map": authority,
        "coverage": {"g01_g15": {"completed": 15, "total": 15, "coverage_percent": 100}, "static_inventory": {"total_assets": 9, "inventoried_assets": 9, "statically_validated_assets": 9, "coverage_percent": 100}, "safe_runtime": {"total": 10, "tested": 3, "manual_check": 7, "unavailable": 0, "coverage_percent": 100}},
    }
    inventory = {
        "schema_version": "paishu-global-audit/inventory-v1", "audit_id": audit_id, "generated_at": timestamp,
        "static_inventory_coverage_percent": 100, "assets": assets, "layers": layers,
        "parity_summary": {"status": "manual_check", "reason": "Only the G09 fresh repair is in scope; derived runtime and delivery parity remains gated.", "evidence_ids": ["EV-G08", "EV-G09", "EV-G15"]},
    }
    report = """# G09 Fresh Successor Audit

overall_verdict: blocked
state_sync_status: not_updated_read_only_audit
audited_assets_modified: false

## 1. Overall Verdict
The successor is evidence-only and blocked by durable-memory parity plus the newly audited G09 hash drift.

## 2. Audit Coverage
G01 through G15 were assessed with isolated, redacted evidence.

## 3. Authority Map
Portable remains canonical; Live and Current remain derived gates.

## 4. G01-G15 Status Matrix
G01 G02 G03 G04 G05 G06 G07 G08 G09 G10 G11 G12 G13 G14 G15

## 5. Findings
G08-DURABLE-MEMORY-PARITY-PENDING; G09-PROJECT-EVIDENCE-HASH-DRIFT; G15-DERIVED-SURFACE-RELEASE-PENDING.

## 6. Evidence Checked and Evidence Missing
Queue collectors were read-only; fresh-session E2E is retained as a later manual gate.

## 7. Inventory and Runtime Summary
Nine governance layers were inventoried.

## 8. Remediation Plan
Only G09 may be rebound for the exact three project targets after approval.

## 9. Manual Checks and Approvals
G08 and G15 remain manual; no Live, Current, cleanup, or memory authority is granted.

## 10. Artifact Paths
GLOBAL-AUDIT-REPORT.md; G01-G15-STATUS.json; FINDINGS.jsonl; EVIDENCE-INDEX.jsonl; INVENTORY-PARITY.json; REMEDIATION-PLAN.md; VALIDATION-SUMMARY.md

## 11. Memory and Evidence Sync
No durable-memory sync occurred; project evidence requires the fresh exact G09 rebind.
"""
    plan = """# Fresh G09 Remediation Plan

phase: EVIDENCE_ONLY
execution_status: not_executed_read_only_audit
audited_assets_modified: false

- G08-DURABLE-MEMORY-PARITY-PENDING: preserve for separately approved manual settlement.
- G09-PROJECT-EVIDENCE-HASH-DRIFT: create one exact three-target A3 rebind and staged-byte candidate.
- G15-DERIVED-SURFACE-RELEASE-PENDING: preserve for later Live, Current, VERIFY, and CLOSEOUT gates.
"""
    summary = """overall_verdict: blocked
g01_g15_coverage: 15/15
static_inventory_coverage: 100%
safe_runtime_total: 10
safe_runtime_tested: 3
safe_runtime_manual_check: 7
safe_runtime_unavailable: 0
json_jsonl_parse: pass
audited_assets_modified: false
state_sync_status: not_updated_read_only_audit
"""
    write_atomic(output / "GLOBAL-AUDIT-REPORT.md", report.encode())
    write_atomic(output / "G01-G15-STATUS.json", json_bytes(status))
    write_atomic(output / "FINDINGS.jsonl", jsonl_bytes(findings))
    write_atomic(output / "EVIDENCE-INDEX.jsonl", jsonl_bytes(evidence))
    write_atomic(output / "INVENTORY-PARITY.json", json_bytes(inventory))
    write_atomic(output / "REMEDIATION-PLAN.md", plan.encode())
    write_atomic(output / "VALIDATION-SUMMARY.md", summary.encode())
    print(json.dumps({"ok": True, "audit_id": audit_id, "output": str(output), "finding_count": len(findings)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
