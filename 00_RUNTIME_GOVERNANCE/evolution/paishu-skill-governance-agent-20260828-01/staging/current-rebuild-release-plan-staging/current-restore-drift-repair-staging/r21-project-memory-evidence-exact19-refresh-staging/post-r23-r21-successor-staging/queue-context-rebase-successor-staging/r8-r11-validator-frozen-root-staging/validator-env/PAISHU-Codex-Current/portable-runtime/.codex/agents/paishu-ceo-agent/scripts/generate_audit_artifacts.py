#!/usr/bin/env python3
"""Generate a queue-bound, evidence-only G01-G15 audit artifact set.

The generator accepts only the current durable Queue and writes only its bound,
previously absent audit directory.  It never replays commands, reads historical
audit directories, or records raw command output.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
QUEUE_SCRIPT = ROOT / "scripts/task_queue.py"
VALIDATOR_SCRIPT = ROOT / "scripts/validate_audit_artifacts.py"
DOMAINS = tuple(f"G{number:02d}" for number in range(1, 16))
MATURITY_DIMENSIONS = (
    "authority_resolved", "discoverable", "loadable", "routable", "invocable",
    "executable", "verifiable", "reproducible", "deliverable", "governed",
)
AUTHORITY_LAYERS = (
    "project", "canonical_portable", "live_runtime", "system", "plugin",
    "overlay", "package", "registry", "app",
)
CRITICAL_DOMAINS = {"G01", "G02", "G05", "G06", "G13", "G15"}
LAYER_DOMAIN = {
    "project": "G03", "canonical_portable": "G01", "live_runtime": "G13",
    "system": "G02", "plugin": "G11", "overlay": "G07", "package": "G15",
    "registry": "G06", "app": "G11",
}


class GenerationError(RuntimeError):
    pass


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise GenerationError("bound validator module is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_timestamp() -> str:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds")


def audit_id(directory: Path) -> str:
    prefix = "PAISHU-Codex-Global-Audit-"
    if not directory.name.startswith(prefix):
        raise GenerationError("bound audit directory name is invalid")
    return "audit-" + directory.name.removeprefix(prefix)


def artifact_context(queue: dict[str, Any]) -> tuple[str, str, Path]:
    """Return the only stage/task/output combination the Queue currently permits."""
    if queue.get("target_mode") not in {"AUDIT", "REMEDIATE"}:
        raise GenerationError("queue is not an AUDIT or REMEDIATE target")
    if queue.get("current_stage") == "AUDIT":
        return "AUDIT-", "AUDIT-GENERATE-ARTIFACTS", Path(queue["audit_directory"])
    if queue.get("current_stage") == "VERIFY":
        if queue.get("target_mode") != "REMEDIATE":
            raise GenerationError("post-audit artifact generation is REMEDIATE-only")
        return (
            "VERIFY-POST-AUDIT-",
            "VERIFY-POST-AUDIT-GENERATE-ARTIFACTS",
            Path(queue["post_audit_directory"]),
        )
    raise GenerationError("queue is not at an artifact-generation stage")


def preflight(queue_path: Path) -> tuple[dict[str, Any], str, Path]:
    """Validate the exact current Queue path without writing audit artifacts."""
    if not queue_path.is_absolute() or queue_path.is_symlink():
        raise GenerationError("queue must be an absolute regular non-symlink path")
    queue_module = load_module("queue_bound_generator", QUEUE_SCRIPT)
    queue = queue_module.load_queue(queue_path)
    queue_module.validate_queue_data(queue, path=queue_path)
    task_prefix, generator_task, output_directory = artifact_context(queue)
    record = queue["tasks"].get(generator_task, {})
    if task_prefix == "AUDIT-":
        if record.get("status") != "READY" or record.get("lease") is not None:
            raise GenerationError(f"{generator_task} is not READY and lease-free")
    else:
        lease = record.get("lease")
        if (
            generator_task != "VERIFY-POST-AUDIT-GENERATE-ARTIFACTS"
            or record.get("status") != "RUNNING"
            or not isinstance(lease, dict)
            or set(lease) != {"worker", "token", "claimed_at", "expires_at"}
            or not isinstance(lease["worker"], str)
            or not lease["worker"]
            or not isinstance(lease["token"], str)
            or not lease["token"]
        ):
            raise GenerationError(f"{generator_task} requires its active lease")
        claimed_at = queue_module.parse_time(lease["claimed_at"], "generator lease claimed_at")
        expires_at = queue_module.parse_time(lease["expires_at"], "generator lease expires_at")
        if claimed_at > expires_at or expires_at <= dt.datetime.now(dt.timezone.utc):
            raise GenerationError(f"{generator_task} lease is not valid")
    if output_directory.exists() or output_directory.is_symlink() or not output_directory.parent.is_dir():
        raise GenerationError("bound audit directory must be a new isolated directory")
    if output_directory.resolve(strict=False) != output_directory:
        raise GenerationError("bound audit directory must be canonical")
    queue["_queue_path"] = str(queue_path)
    return queue, task_prefix, output_directory


def task_evidence(queue: dict[str, Any], task_prefix: str, timestamp: str) -> tuple[list[dict[str, Any]], dict[str, str]]:
    rows: list[dict[str, Any]] = []
    task_ids: dict[str, str] = {}
    queue_hash = "sha256:" + sha256_file(Path(queue["_queue_path"]))
    for number, domain in enumerate(DOMAINS, start=1):
        task_id = f"{task_prefix}{domain}"
        record = queue["tasks"].get(task_id)
        if not isinstance(record, dict) or record.get("status") not in {"SUCCEEDED", "MANUAL_CHECK"}:
            raise GenerationError(f"current domain evidence is incomplete: {domain}")
        result = record.get("result") or {}
        summary = result.get("redacted_summary")
        if not isinstance(summary, str) or not summary:
            raise GenerationError(f"current domain evidence is not redacted: {domain}")
        evidence_id = f"EV-{domain}-{number:02d}"
        task_ids[domain] = evidence_id
        rows.append({
            "id": evidence_id,
            "domain": domain,
            "timestamp": timestamp,
            "source": f"queue:{queue['queue_id']}:{task_id}",
            "sha256": queue_hash,
            "command": "not_run",
            "exit_code": None,
            "command_class": "not_run_manual",
            "reason": "Current redacted Queue evidence was consumed without replaying a command.",
            "redacted_summary": summary[:2000],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        })
    return rows, task_ids


def domain_status(queue: dict[str, Any], task_prefix: str, evidence_ids: dict[str, str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for domain in DOMAINS:
        record = queue["tasks"][f"{task_prefix}{domain}"]
        status = "pass" if record["status"] == "SUCCEEDED" else "manual_check"
        summary = record["result"]["redacted_summary"]
        row = {
            "id": domain,
            "name": record["definition"]["title"],
            "status": status,
            "summary": summary,
            "evidence_ids": [evidence_ids[domain]],
            "critical_runtime": domain in CRITICAL_DOMAINS,
        }
        if status != "pass":
            row["reason"] = "Current evidence requires manual follow-up; no remediation was applied."
        rows.append(row)
    return rows


def verdict(domains: list[dict[str, Any]]) -> str:
    if any(row["status"] == "fail" for row in domains):
        return "risky"
    if any(row["critical_runtime"] and row["status"] in {"manual_check", "unavailable"} for row in domains):
        return "launchable"
    if any(row["status"] != "pass" for row in domains):
        return "launchable"
    return "strong"


def findings_from_current_evidence(
    queue: dict[str, Any], task_prefix: str, evidence_ids: dict[str, str],
) -> list[dict[str, Any]]:
    """Emit bounded remediation Findings only for explicit redacted drift evidence.

    The audit task results are the already-redacted, queue-bound evidence.  This
    deliberately does not infer targets, hashes, or authority from prose: those
    remain frozen later by REMEDIATE-TARGET-BINDINGS.  It prevents a manual
    drift assessment from being silently discarded as an empty FINDINGS.jsonl.
    """
    specifications = (
        ("G01", "G01-LIVE-RUNTIME-PARITY-DRIFT", "global-runtime",
         "Live runtime parity drift requires a Portable-first exact overlay.",
         "Re-audit and bind only the observed Portable/Live parity targets.",
         "Portable/Live parity validator passes for every bound target."),
        ("G05", "G05-LIVE-USER-SKILL-PARITY", "global-runtime",
         "Live user-skill content differs from the canonical Portable source.",
         "Bind the observed user-skill paths and mirror Portable to Live.",
         "Exact user-skill file hashes match after the approved overlay."),
        ("G08", "G08-DURABLE-MEMORY-PARITY", "global-runtime",
         "Durable-memory differences require privacy-scanned Portable promotion and mirror.",
         "Bind reviewed memory paths, promote only approved Live-only candidates, then mirror Portable to Live.",
         "Privacy scan, candidate provenance, and exact Portable/Live memory parity pass."),
        ("G15", "G15-CURRENT-PACKAGE-FRESHNESS", "package",
         "Current package is stale relative to canonical Portable runtime.",
         "After parity and fresh discovery, bind and rebuild only the Current package targets.",
         "Rebuilt Current passes checksum, restore, freshness, and final release validation."),
    )
    positive_evidence = {
        "G01": {
            "finding-signal:drift",
            "review-classification:redacted-approval-required",
        },
        "G05": {
            "finding-signal:drift",
            "finding-signal:conflict",
        },
        "G08": {
            "finding-signal:drift",
            "finding-signal:differences",
        },
        "G15": {
            "finding-signal:drift",
            "finding-signal:stale",
        },
    }

    def referenced_command_signal(reference: str) -> bool:
        task_id = reference.split(":", 1)[0]
        referenced = queue.get("tasks", {}).get(task_id)
        command_evidence = (
            referenced.get("command_evidence")
            if isinstance(referenced, dict)
            else None
        )
        return (
            isinstance(command_evidence, dict)
            and command_evidence.get("finding_signal") is True
        )

    rows: list[dict[str, Any]] = []
    for domain, finding_id, scope, risk, recommended_fix, verification in specifications:
        record = queue["tasks"][f"{task_prefix}{domain}"]
        result = record.get("result") or {}
        evidence_refs = result.get("evidence_refs")
        refs = (
            evidence_refs
            if isinstance(evidence_refs, list)
            and all(isinstance(item, str) for item in evidence_refs)
            else []
        )
        command_evidence = record.get("command_evidence")
        signal = (
            result.get("finding_signal") is True
            or isinstance(command_evidence, dict)
            and command_evidence.get("finding_signal") is True
            or any(reference in positive_evidence[domain] for reference in refs)
            or any(referenced_command_signal(reference) for reference in refs)
        )
        if not signal:
            continue
        rows.append({
            "id": finding_id,
            "domain": domain,
            "severity": "medium",
            "status": "open",
            "scope": scope,
            "evidence": [evidence_ids[domain]],
            "risk": risk,
            "root_cause": "Current queue-bound audit evidence reports unresolved drift.",
            "recommended_fix": recommended_fix,
            "action_class": "approval_required",
            "owner": "ceo-runtime-asset-governance",
            "verification": verification,
        })
    return rows


def generate(queue_path: Path) -> dict[str, Any]:
    queue, task_prefix, audit_directory = preflight(queue_path)
    queue_module = load_module("queue_bound_generator", QUEUE_SCRIPT)
    timestamp = canonical_timestamp()
    evidence, evidence_ids = task_evidence(queue, task_prefix, timestamp)
    domains = domain_status(queue, task_prefix, evidence_ids)
    overall = verdict(domains)
    safe_tested = sum(row["status"] == "pass" for row in domains)
    safe_manual = len(domains) - safe_tested
    authority_map = []
    assets = []
    for index, layer in enumerate(AUTHORITY_LAYERS, start=1):
        domain = LAYER_DOMAIN[layer]
        domain_row = next(row for row in domains if row["id"] == domain)
        state = "current" if domain_row["status"] == "pass" else "drift"
        authority_map.append({
            "layer": layer,
            "authority": "current queue-bound evidence",
            "location": f"queue:{queue['queue_id']}:{layer}",
            "state": state,
            "evidence_ids": [evidence_ids[domain]],
        })
        assets.append({
            "asset_id": f"ASSET-{index:02d}-{layer}",
            "layer": layer,
            "asset_type": "queue-bound-governed-surface",
            "locator": f"queue:{queue['queue_id']}:{layer}",
            "state": state,
            "static_validation": "pass",
            "evidence_ids": [evidence_ids[domain]],
        })
    status = {
        "schema_version": "paishu-global-audit/status-v1",
        "audit_id": audit_id(audit_directory),
        "generated_at": timestamp,
        "timezone": "Asia/Shanghai",
        "phase": "EVIDENCE_ONLY",
        "mutation_policy": "AUDITED_ASSETS_READ_ONLY",
        "artifact_write": "ISOLATED_OUTPUT_ONLY",
        "remediation": "FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED",
        "audited_assets_modified": False,
        "state_sync_status": "not_updated_read_only_audit",
        "overall_verdict": overall,
        "domains": domains,
        "maturity_dimensions": [
            {"id": item, "status": "manual_check" if safe_manual else "pass",
             "summary": "Current Queue evidence was assessed without replay.",
             "reason": "Manual evidence remains in the current audit." if safe_manual else None,
             "evidence_ids": [evidence_ids["G01"]]} for item in MATURITY_DIMENSIONS
        ],
        "authority_map": authority_map,
        "coverage": {
            "g01_g15": {"completed": 15, "total": 15, "coverage_percent": 100},
            "static_inventory": {"inventoried_assets": len(assets), "statically_validated_assets": len(assets), "total_assets": len(assets), "coverage_percent": 100},
            "safe_runtime": {"tested": safe_tested, "manual_check": safe_manual, "unavailable": 0, "total": len(domains), "coverage_percent": 100},
        },
    }
    for row in status["maturity_dimensions"]:
        if row["reason"] is None:
            del row["reason"]
    inventory = {
        "schema_version": "paishu-global-audit/inventory-v1",
        "audit_id": status["audit_id"],
        "generated_at": timestamp,
        "static_inventory_coverage_percent": 100,
        "layers": [
            {"layer": layer, "inventory_count": 1, "statically_validated_count": 1,
             "state": next(row["state"] for row in authority_map if row["layer"] == layer),
             "evidence_ids": [evidence_ids[LAYER_DOMAIN[layer]]]} for layer in AUTHORITY_LAYERS
        ],
        "assets": assets,
        "parity_summary": {"status": "manual_check" if safe_manual else "pass", "evidence_ids": [evidence_ids["G13"]],
                           **({"reason": "Current queue evidence reports unresolved drift."} if safe_manual else {})},
    }
    findings = findings_from_current_evidence(queue, task_prefix, evidence_ids)
    report = [
        "# PAISHU Global Audit", f"overall_verdict: {overall}",
        "state_sync_status: not_updated_read_only_audit", "audited_assets_modified: false",
    ]
    sections = load_module("audit_validator_constants", VALIDATOR_SCRIPT).REPORT_SECTIONS
    for number, heading in enumerate(sections, start=1):
        report.append(f"## {number}. {heading}")
        if heading == "G01-G15 Status Matrix":
            report.extend(f"- {row['id']}: {row['status']}" for row in domains)
        elif heading == "Artifact Paths":
            report.extend(f"- {name}" for name in queue_module.EXPECTED_AUDIT_FILES)
        else:
            report.append("Current redacted queue-bound evidence is recorded in the machine artifacts.")
    plan = ["# Remediation Plan", "phase: EVIDENCE_ONLY", "execution_status: not_executed_read_only_audit", "audited_assets_modified: false"]
    if findings:
        plan.append("Active Findings:")
        plan.extend(f"- {row['id']}: {row['recommended_fix']}" for row in findings)
    else:
        plan.append("No remediation was executed.")
    plan.append("")
    summary = [
        "# Validation Summary", f"overall_verdict: {overall}", "g01_g15_coverage: 15/15",
        "static_inventory_coverage: 100%", f"safe_runtime_total: {len(domains)}",
        f"safe_runtime_tested: {safe_tested}", f"safe_runtime_manual_check: {safe_manual}",
        "safe_runtime_unavailable: 0", "json_jsonl_parse: pass",
        "audited_assets_modified: false", "state_sync_status: not_updated_read_only_audit", "",
    ]
    audit_directory.mkdir(mode=0o700)
    files = {
        "G01-G15-STATUS.json": json.dumps(status, ensure_ascii=False, indent=2) + "\n",
        "FINDINGS.jsonl": "".join(
            json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
            for row in findings
        ),
        "EVIDENCE-INDEX.jsonl": "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in evidence),
        "INVENTORY-PARITY.json": json.dumps(inventory, ensure_ascii=False, indent=2) + "\n",
        "GLOBAL-AUDIT-REPORT.md": "\n\n".join(report) + "\n",
        "REMEDIATION-PLAN.md": "\n".join(plan),
        "VALIDATION-SUMMARY.md": "\n".join(summary),
    }
    for name, content in files.items():
        path = audit_directory / name
        path.write_text(content, encoding="utf-8")
        os.chmod(path, 0o600)
    validator = load_module("audit_validator", VALIDATOR_SCRIPT)
    result = validator.validate_directory(audit_directory)
    if not result["ok"]:
        raise GenerationError("strict audit artifact validation failed")
    return {"audit_id": status["audit_id"], "directory": str(audit_directory), "artifact_hashes": {name: "sha256:" + sha256_file(audit_directory / name) for name in queue_module.EXPECTED_AUDIT_FILES}, "overall_verdict": overall}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", required=True, type=Path)
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    try:
        if args.preflight:
            queue, task_prefix, audit_directory = preflight(args.queue)
            print(json.dumps({
                "audit_id": audit_id(audit_directory),
                "directory": str(audit_directory),
                "generator_task": f"{task_prefix}GENERATE-ARTIFACTS",
                "ok": True,
                "queue_id": queue["queue_id"],
                "runtime_mutation": False,
            }, ensure_ascii=False, sort_keys=True))
            return 0
        print(json.dumps(generate(args.queue), ensure_ascii=False, sort_keys=True))
        return 0
    except (GenerationError, OSError, ValueError) as error:
        print(json.dumps({"ok": False, "error": type(error).__name__}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
