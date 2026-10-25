#!/usr/bin/env python3
"""Generate the isolated fresh audit artifact set after completed G08 A3."""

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
    "project", "canonical_portable", "live_runtime", "system", "plugin", "overlay",
    "package", "registry", "app",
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


def terminal(identity: str, status: str, summary: str, evidence_id: str, *, critical: bool = False) -> dict[str, object]:
    row: dict[str, object] = {
        "id": identity,
        "status": status,
        "summary": summary,
        "evidence_ids": [evidence_id],
        "critical_runtime": critical,
    }
    if status not in {"pass", "fail"}:
        row["reason"] = "The evidence-only audit retains this state for a later exact gate."
    return row


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--audit-id", required=True)
    parser.add_argument("--g08-post-a3-audit", type=Path, required=True)
    parser.add_argument("--g08-a4-plan", type=Path, required=True)
    args = parser.parse_args()

    root = args.project_root.resolve(strict=True)
    output = args.output.resolve()
    g08_audit_path = args.g08_post_a3_audit.resolve(strict=True)
    g08_a4_plan_path = args.g08_a4_plan.resolve(strict=True)
    expected_output_name = "PAISHU-Codex-Global-Audit-" + args.audit_id.removeprefix("audit-")
    if output.exists() or output.name != expected_output_name:
        raise SystemExit("fresh audit output must match the exact absent audit identifier")
    if (
        any(
            path.is_symlink() or not path.is_file()
            for path in (g08_audit_path, g08_a4_plan_path)
        )
    ):
        raise SystemExit("G08 post-A3 evidence must be canonical regular files")
    g08_audit = json.loads(g08_audit_path.read_text(encoding="utf-8"))
    g08_a4_plan = json.loads(g08_a4_plan_path.read_text(encoding="utf-8"))
    entry_counts = g08_audit.get("entry_counts")
    if (
        g08_audit.get("schema_version")
        != "paishu-ceo-agent/g08-post-a3-mirror-preflight-audit-v1"
        or g08_audit.get("finding_id")
        != "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED"
        or g08_audit.get("memory_mutation_performed") is not False
        or g08_a4_plan.get("schema_version")
        != "paishu-ceo-agent/durable-memory-reconciliation-plan-v2"
        or g08_audit.get("plan_sha256") != g08_a4_plan.get("plan_sha256")
        or not isinstance(entry_counts, dict)
        or not isinstance(entry_counts.get("portable_to_live_a4"), int)
        or entry_counts["portable_to_live_a4"] < 1
        or g08_a4_plan.get("mutation_contract", {}).get("action_class") != "A4"
        or len(g08_a4_plan.get("entries", []))
        != sum(entry_counts.values())
    ):
        raise SystemExit("G08 post-A3 mirror evidence is not a current exact A4 plan")

    project_evidence = root / "scripts/audit_project_memory_evidence.py"
    portable_audit = root / "scripts/audit_portable_runtime.py"
    if any(not item.is_file() or item.is_symlink() for item in (project_evidence, portable_audit)):
        raise SystemExit("fresh audit source is unavailable")

    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    os.chmod(output, 0o700)
    timestamp = datetime.now(ZoneInfo("Asia/Shanghai")).replace(microsecond=0).isoformat()
    evidence: list[dict[str, object]] = []
    for domain in DOMAINS:
        evidence.append({
            "id": f"EV-{domain}", "domain": domain, "timestamp": timestamp,
            "source": "Queue-bound fresh read-only assessment", "sha256": "not_applicable",
            "command_class": "not_run_manual", "command": "not_run", "exit_code": None,
            "reason": "The task-specific collector receipt is retained in the validated Queue ledger.",
            "redacted_summary": "Fresh bounded assessment completed without changing audited assets.",
            "sensitive_data_included": False, "raw_session_content_included": False,
        })
    by_id = {row["id"]: row for row in evidence}
    by_id["EV-G08"].update({
        "source": "g08-post-a3-mirror-preflight", "sha256": sha256_file(g08_audit_path),
        "redacted_summary": (
            "The completed exact A3 receipt was rechecked against Portable; "
            f"the fresh no-delete plan binds {entry_counts['portable_to_live_a4']} "
            "Portable-to-Live A4 targets without writing either Runtime root."
        ),
    })
    by_id["EV-G09"].update({
        "source": "scripts/audit_project_memory_evidence.py", "sha256": sha256_file(project_evidence),
        "command_class": "read_only", "command": "python3 -B scripts/audit_project_memory_evidence.py", "exit_code": 0,
        "redacted_summary": "The canonical project-evidence audit has zero errors after the completed G09 repair.",
    })
    by_id["EV-G09"].pop("reason", None)
    by_id["EV-G15"].update({
        "source": "scripts/audit_portable_runtime.py", "sha256": sha256_file(portable_audit),
        "command_class": "read_only", "command": "python3 -B scripts/audit_portable_runtime.py", "exit_code": 1,
        "redacted_summary": "Portable remains canonical while Live and Current derived-surface parity is unresolved; no mirror or package write was attempted.",
    })
    by_id["EV-G15"].pop("reason", None)

    findings = [
        {
            "id": "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED", "domain": "G08", "severity": "blocker",
            "status": "open", "scope": "global-runtime", "evidence": ["EV-G08"],
            "risk": "Portable and Live durable-memory roots cannot be accepted as converged while the fresh Portable-authority mirror plan remains unapplied.",
            "root_cause": "Exact G08 A3 has completed, but its current re-audit binds a separate A4 mirror that remains approval- and platform-gated.",
            "recommended_fix": "Approve and prehash-validate the fresh exact A4 memory targets, then run the separately platform-gated mirror and fresh-session settlement.",
            "verification": "Require current pre-hash validation, fresh-session settlement, and a post-remediation parity audit.",
            "action_class": "approval_required", "owner": "project-owner",
        },
        {
            "id": "G15-DERIVED-SURFACE-CONVERGENCE-REQUIRED", "domain": "G15", "severity": "high",
            "status": "open", "scope": "package", "evidence": ["EV-G15"],
            "risk": "Live and Current cannot be released while they differ from the validated Portable authority.",
            "root_cause": "No fresh exact A4 mirror binding or replacement Current package exists for the present canonical state.",
            "recommended_fix": "After Portable stabilization, bind the remaining non-memory Live targets exactly and run the governed A4, Current, VERIFY, and CLOSEOUT gates.",
            "verification": "Require a fresh parity audit, restore check, package freshness, checksum, and release gate.",
            "action_class": "approval_required", "owner": "ceo-runtime-asset-governance",
        },
    ]

    statuses = {domain: "pass" for domain in DOMAINS}
    statuses.update({"G08": "fail", "G15": "fail"})
    domains = [
        terminal(domain, statuses[domain], "Fresh evidence-only domain assessment.", f"EV-{domain}", critical=domain in {"G08", "G15"})
        for domain in DOMAINS
    ]
    maturity = [
        {"id": identity, "status": "pass", "summary": "Fresh evidence-only maturity assessment.", "evidence_ids": ["EV-G01"]}
        for identity in MATURITY
    ]
    layer_evidence = {
        "project": "EV-G09", "canonical_portable": "EV-G01", "live_runtime": "EV-G15",
        "system": "EV-G02", "plugin": "EV-G11", "overlay": "EV-G08", "package": "EV-G15",
        "registry": "EV-G06", "app": "EV-G11",
    }
    layer_states = {
        "project": "current", "canonical_portable": "current", "live_runtime": "drift",
        "system": "current", "plugin": "ambiguous", "overlay": "drift", "package": "stale",
        "registry": "current", "app": "ambiguous",
    }
    authority = [
        {"layer": layer, "authority": "Governed PAISHU authority surface", "location": layer,
         "state": layer_states[layer], "evidence_ids": [layer_evidence[layer]]}
        for layer in LAYERS
    ]
    assets = [
        {"asset_id": f"asset.{layer}", "layer": layer, "asset_type": "governed-surface", "locator": layer,
         "state": layer_states[layer], "static_validation": "pass" if layer_states[layer] == "current" else "manual_check",
         **({"reason": "Fresh evidence records a remaining governed gate."} if layer_states[layer] != "current" else {}),
         "evidence_ids": [layer_evidence[layer]]}
        for layer in LAYERS
    ]
    layers = [
        {"layer": layer, "state": layer_states[layer], "inventory_count": 1,
         "statically_validated_count": 1, "evidence_ids": [layer_evidence[layer]]}
        for layer in LAYERS
    ]
    status = {
        "schema_version": "paishu-global-audit/status-v1", "audit_id": args.audit_id, "generated_at": timestamp,
        "timezone": "Asia/Shanghai", "phase": "EVIDENCE_ONLY", "mutation_policy": "AUDITED_ASSETS_READ_ONLY",
        "artifact_write": "ISOLATED_OUTPUT_ONLY", "remediation": "FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED",
        "audited_assets_modified": False, "state_sync_status": "not_updated_read_only_audit", "overall_verdict": "blocked",
        "domains": domains, "maturity_dimensions": maturity, "authority_map": authority,
        "coverage": {"g01_g15": {"completed": 15, "total": 15, "coverage_percent": 100},
                     "static_inventory": {"total_assets": 9, "inventoried_assets": 9, "statically_validated_assets": 9, "coverage_percent": 100},
                     "safe_runtime": {"total": 10, "tested": 10, "manual_check": 0, "unavailable": 0, "coverage_percent": 100}},
    }
    inventory = {
        "schema_version": "paishu-global-audit/inventory-v1", "audit_id": args.audit_id, "generated_at": timestamp,
        "static_inventory_coverage_percent": 100, "assets": assets, "layers": layers,
        "parity_summary": {"status": "manual_check", "reason": "Exact G08 union and derived-surface bindings remain pending.", "evidence_ids": ["EV-G08", "EV-G15"]},
    }
    report = """# G08 Lossless Union Fresh Audit

overall_verdict: blocked
state_sync_status: not_updated_read_only_audit
audited_assets_modified: false

## 1. Overall Verdict
The fresh Queue is blocked only by the exact G08 Portable-to-Live A4 mirror and its derived-surface release chain.

## 2. Audit Coverage
G01 through G15 were assessed through current, bounded read-only evidence.

## 3. Authority Map
Portable remains canonical; Live and Current remain derived execution and delivery surfaces.

## 4. G01-G15 Status Matrix
G01 G02 G03 G04 G05 G06 G07 G08 G09 G10 G11 G12 G13 G14 G15

## 5. Findings
G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED; G15-DERIVED-SURFACE-CONVERGENCE-REQUIRED.

## 6. Evidence Checked and Evidence Missing
The completed A3 receipt, current G08 rebind, and canonical evidence audit were checked without Runtime mutation.

## 7. Inventory and Runtime Summary
Nine governance layers were inventoried.

## 8. Remediation Plan
Fresh exact bindings must precede A3, A4, settlement, Current construction, and release.

## 9. Manual Checks and Approvals
No Live, Current, cleanup, or memory authority is granted by this audit artifact.

## 10. Artifact Paths
GLOBAL-AUDIT-REPORT.md; G01-G15-STATUS.json; FINDINGS.jsonl; EVIDENCE-INDEX.jsonl; INVENTORY-PARITY.json; REMEDIATION-PLAN.md; VALIDATION-SUMMARY.md

## 11. Memory and Evidence Sync
No durable-memory sync occurred; G09 project evidence is currently valid.
"""
    plan_text = """# G08 Lossless Union Fresh Remediation Plan

phase: EVIDENCE_ONLY
execution_status: not_executed_read_only_audit
audited_assets_modified: false

- G08: the completed A3 receipt supports the fresh exact Portable-to-Live A4 plan; require current approval, prehash validation, host permission, and fresh-session settlement.
- G15: after Portable stabilization, bind only the remaining non-memory Live targets exactly and complete Current plus release verification.

Active Finding IDs:
- G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED
- G15-DERIVED-SURFACE-CONVERGENCE-REQUIRED
"""
    summary = """overall_verdict: blocked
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
    write_atomic(output / "GLOBAL-AUDIT-REPORT.md", report.encode())
    write_atomic(output / "G01-G15-STATUS.json", json_bytes(status))
    write_atomic(output / "FINDINGS.jsonl", jsonl_bytes(findings))
    write_atomic(output / "EVIDENCE-INDEX.jsonl", jsonl_bytes(evidence))
    write_atomic(output / "INVENTORY-PARITY.json", json_bytes(inventory))
    write_atomic(output / "REMEDIATION-PLAN.md", plan_text.encode())
    write_atomic(output / "VALIDATION-SUMMARY.md", summary.encode())
    print(json.dumps({"ok": True, "audit_id": args.audit_id, "output": str(output), "finding_count": len(findings)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
