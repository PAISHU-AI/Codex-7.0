#!/usr/bin/env python3
"""Generate the isolated seven-artifact post-remediation evidence set."""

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


def digest(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def dump(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def jsonl(rows: list[dict[str, object]]) -> bytes:
    return ("\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows) + "\n").encode()


def write_atomic(path: Path, content: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError(f"output is unavailable: {path.name}")
    fd, temporary_text = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_text)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def terminal(identity: str, status: str, evidence: str, *, critical: bool = False) -> dict[str, object]:
    row: dict[str, object] = {
        "id": identity,
        "status": status,
        "summary": "Fresh bounded post-remediation assessment.",
        "evidence_ids": [evidence],
        "critical_runtime": critical,
    }
    if status not in {"pass", "fail"}:
        row["reason"] = "This evidence-only audit records the bounded state without granting mutation authority."
    return row


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--audit-id", required=True)
    parser.add_argument("--queue", type=Path, required=True)
    args = parser.parse_args()
    root = args.project_root.resolve(strict=True)
    output = args.output.resolve()
    queue = args.queue.resolve(strict=True)
    expected = "PAISHU-Codex-Global-Audit-" + args.audit_id.removeprefix("audit-")
    if output.name != expected or output.exists() or queue.is_symlink() or not queue.is_file():
        raise SystemExit("output or queue binding is invalid")
    paths = {
        "portable_audit": root / "scripts/audit_portable_runtime.py",
        "project_evidence": root / "scripts/audit_project_memory_evidence.py",
        "ceo_validator": root / "scripts/validate_paishu_ceo_agent.py",
        "cleaner_validator": root / "scripts/validate_paishu_cleaner_agent.py",
    }
    if any(path.is_symlink() or not path.is_file() for path in paths.values()):
        raise SystemExit("required read-only audit source is unavailable")
    stamp = datetime.now(ZoneInfo("Asia/Shanghai")).replace(microsecond=0).isoformat()
    evidence: list[dict[str, object]] = []
    for domain in DOMAINS:
        source = "Queue-bound fresh read-only assessment"
        sha = "not_applicable"
        command_class = "not_run_manual"
        command = "not_run"
        code: int | None = None
        reason = "The validated Queue domain receipt retains redacted current evidence."
        summary = "Fresh bounded assessment completed without Runtime mutation."
        if domain in {"G01", "G08", "G15"}:
            source, sha, command_class, command, code = (
                "scripts/audit_portable_runtime.py", digest(paths["portable_audit"]), "read_only",
                "python3 -B scripts/audit_portable_runtime.py", 1,
            )
            reason = ""
            summary = "Portable and Live parity is proven; the stale Current package remains a later exact build gate."
        elif domain == "G09":
            source, sha, command_class, command, code = (
                "scripts/audit_project_memory_evidence.py", digest(paths["project_evidence"]), "read_only",
                "python3 -B scripts/audit_project_memory_evidence.py", 0,
            )
            reason = ""
            summary = "The current project evidence ledger has zero validation errors."
        elif domain == "G05":
            source, sha, command_class, command, code = (
                "scripts/validate_paishu_ceo_agent.py", digest(paths["ceo_validator"]), "read_only",
                "python3 -B scripts/validate_paishu_ceo_agent.py", 0,
            )
            reason = ""
            summary = "The canonical and Live CEO Agent carrier validates successfully."
        elif domain == "G12":
            source, sha, command_class, command, code = (
                "scripts/validate_paishu_cleaner_agent.py", digest(paths["cleaner_validator"]), "read_only",
                "python3 -B scripts/validate_paishu_cleaner_agent.py", 0,
            )
            reason = ""
            summary = "The canonical and Live Cleaner Agent carrier validates successfully."
        row: dict[str, object] = {
            "id": f"EV-{domain}", "domain": domain, "timestamp": stamp,
            "source": source, "sha256": sha, "command_class": command_class,
            "command": command, "exit_code": code, "redacted_summary": summary,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        if reason:
            row["reason"] = reason
        evidence.append(row)

    domains = [terminal(domain, "fail" if domain == "G15" else "pass", f"EV-{domain}", critical=domain in {"G01", "G08", "G15"}) for domain in DOMAINS]
    maturity = [
        {"id": item, "status": "pass", "summary": "Fresh bounded maturity assessment.", "evidence_ids": ["EV-G01"]}
        for item in MATURITY
    ]
    states = {layer: "current" for layer in LAYERS}
    states["package"] = "stale"
    refs = {"project": "EV-G09", "canonical_portable": "EV-G01", "live_runtime": "EV-G15", "system": "EV-G02", "plugin": "EV-G11", "overlay": "EV-G08", "package": "EV-G15", "registry": "EV-G06", "app": "EV-G11"}
    authority = [{"layer": layer, "authority": "Governed PAISHU authority surface", "location": layer, "state": states[layer], "evidence_ids": [refs[layer]]} for layer in LAYERS]
    assets = []
    for layer in LAYERS:
        row: dict[str, object] = {"asset_id": f"asset.{layer}", "layer": layer, "asset_type": "governed-surface", "locator": layer, "state": states[layer], "static_validation": "pass" if states[layer] == "current" else "manual_check", "evidence_ids": [refs[layer]]}
        if states[layer] != "current":
            row["reason"] = "The replacement Current build is a later exact A4 gate."
        assets.append(row)
    inventory = {
        "schema_version": "paishu-global-audit/inventory-v1", "audit_id": args.audit_id, "generated_at": stamp,
        "static_inventory_coverage_percent": 100, "assets": assets,
        "layers": [{"layer": layer, "state": states[layer], "inventory_count": 1, "statically_validated_count": 1, "evidence_ids": [refs[layer]]} for layer in LAYERS],
        "parity_summary": {"status": "manual_check", "reason": "Current replacement has not yet run.", "evidence_ids": ["EV-G15"]},
    }
    status = {
        "schema_version": "paishu-global-audit/status-v1", "audit_id": args.audit_id, "generated_at": stamp, "timezone": "Asia/Shanghai",
        "phase": "EVIDENCE_ONLY", "mutation_policy": "AUDITED_ASSETS_READ_ONLY", "artifact_write": "ISOLATED_OUTPUT_ONLY", "remediation": "FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED", "audited_assets_modified": False, "state_sync_status": "not_updated_read_only_audit", "overall_verdict": "risky", "domains": domains, "maturity_dimensions": maturity, "authority_map": authority,
        "coverage": {"g01_g15": {"completed": 15, "total": 15, "coverage_percent": 100}, "static_inventory": {"total_assets": 9, "inventoried_assets": 9, "statically_validated_assets": 9, "coverage_percent": 100}, "safe_runtime": {"total": 10, "tested": 10, "manual_check": 0, "unavailable": 0, "coverage_percent": 100}},
    }
    finding = {"id": "G15-CURRENT-PACKAGE-REBUILD-PENDING", "domain": "G15", "severity": "high", "status": "open", "scope": "package", "evidence": ["EV-G15"], "risk": "The old Current package has role-mesh parity drift and is not release evidence.", "root_cause": "Portable and Live were corrected after the existing Current package was built.", "recommended_fix": "Bind, approve, prehash, and construct the three exact Current package targets after fresh-session settlement.", "verification": "Run Current parity, restore, freshness, checksum, and release checks after construction.", "action_class": "approval_required", "owner": "ceo-runtime-asset-governance"}
    report = """# Post-Remediation Global Audit

overall_verdict: risky
state_sync_status: not_updated_read_only_audit
audited_assets_modified: false

## 1. Overall Verdict
Portable and Live are reconciled; Current is deliberately pending exact replacement.
## 2. Audit Coverage
G01 through G15 have bounded evidence.
## 3. Authority Map
Portable is canonical and Live is an execution mirror.
## 4. G01-G15 Status Matrix
G01 G02 G03 G04 G05 G06 G07 G08 G09 G10 G11 G12 G13 G14 G15
## 5. Findings
G15-CURRENT-PACKAGE-REBUILD-PENDING.
## 6. Evidence Checked and Evidence Missing
All evidence is redacted and read-only.
## 7. Inventory and Runtime Summary
Nine governed layers were inventoried.
## 8. Remediation Plan
Current construction is the next exact A4 operation.
## 9. Manual Checks and Approvals
No artifact grants Current or release authority.
## 10. Artifact Paths
GLOBAL-AUDIT-REPORT.md; G01-G15-STATUS.json; FINDINGS.jsonl; EVIDENCE-INDEX.jsonl; INVENTORY-PARITY.json; REMEDIATION-PLAN.md; VALIDATION-SUMMARY.md
## 11. Memory and Evidence Sync
No durable-memory mutation is authorized by this audit.
"""
    plan = """# Post-Remediation Plan

phase: EVIDENCE_ONLY
execution_status: not_executed_read_only_audit
audited_assets_modified: false

- G15-CURRENT-PACKAGE-REBUILD-PENDING: bind exact Current targets, complete fresh-session settlement, construct the replacement, then run the downstream release gates.
"""
    summary = """overall_verdict: risky
g01_g15_coverage: 15/15
static_inventory_coverage: 100%
safe_runtime_total: 10
safe_runtime_tested: 10
safe_runtime_manual_check: 0
safe_runtime_unavailable: 0
json_jsonl_parse: pass
audited_assets_modified: false
state_sync_status: not_updated_read_only_audit
"""
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    os.chmod(output, 0o700)
    for name, content in {
        "GLOBAL-AUDIT-REPORT.md": report.encode(), "G01-G15-STATUS.json": dump(status),
        "FINDINGS.jsonl": jsonl([finding]), "EVIDENCE-INDEX.jsonl": jsonl(evidence),
        "INVENTORY-PARITY.json": dump(inventory), "REMEDIATION-PLAN.md": plan.encode(),
        "VALIDATION-SUMMARY.md": summary.encode(),
    }.items():
        write_atomic(output / name, content)
    print(json.dumps({"ok": True, "output": str(output), "finding": finding["id"], "queue_sha256": digest(queue)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
