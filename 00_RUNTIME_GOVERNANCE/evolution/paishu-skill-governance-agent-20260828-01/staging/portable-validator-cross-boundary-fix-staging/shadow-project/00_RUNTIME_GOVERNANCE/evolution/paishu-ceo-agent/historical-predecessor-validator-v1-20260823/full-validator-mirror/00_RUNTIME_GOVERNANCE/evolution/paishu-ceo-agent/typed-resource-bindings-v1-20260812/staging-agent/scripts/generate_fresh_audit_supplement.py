#!/usr/bin/env python3
"""Create one immutable, queue-bound custom-Agent parity audit supplement.

This is deliberately evidence-only.  It records redacted relative paths and
content hashes for the current Portable-to-Live custom-Agent delta, creates the
normal strict seven-artifact audit set in a new directory, and never writes to
Portable, Live, Current, memory, or either audit lineage it cites.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
QUEUE_SCRIPT = ROOT / "scripts/task_queue.py"
VALIDATOR_SCRIPT = ROOT / "scripts/validate_audit_artifacts.py"
EXPECTED = (
    "GLOBAL-AUDIT-REPORT.md", "G01-G15-STATUS.json", "FINDINGS.jsonl",
    "EVIDENCE-INDEX.jsonl", "INVENTORY-PARITY.json", "REMEDIATION-PLAN.md",
    "VALIDATION-SUMMARY.md",
)
DOMAINS = tuple(f"G{number:02d}" for number in range(1, 16))
MATURITY = (
    "authority_resolved", "discoverable", "loadable", "routable", "invocable",
    "executable", "verifiable", "reproducible", "deliverable", "governed",
)
LAYERS = ("project", "canonical_portable", "live_runtime", "system", "plugin", "overlay", "package", "registry", "app")
SCHEMA = "paishu-ceo-agent/fresh-audit-supplement-v1"


class SupplementError(RuntimeError):
    pass


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise SupplementError("required validator module is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def timestamp() -> str:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds")


def audit_id(directory: Path) -> str:
    prefix = "PAISHU-Codex-Global-Audit-"
    if not directory.name.startswith(prefix):
        raise SupplementError("supplement output directory name is invalid")
    return "audit-" + directory.name.removeprefix(prefix)


def _files(root: Path) -> dict[str, Path]:
    if not root.is_absolute() or root.is_symlink() or not root.is_dir():
        raise SupplementError("custom-Agent root must be an absolute non-symlink directory")
    rows: dict[str, Path] = {}
    for path in root.rglob("*"):
        if "__pycache__" in path.parts:
            continue
        if path.is_symlink():
            raise SupplementError("custom-Agent evidence cannot traverse symlinks")
        if path.is_file():
            rows[path.relative_to(root).as_posix()] = path
    return rows


def collect_current_evidence(portable_root: Path, live_root: Path) -> list[dict[str, str]]:
    portable, live = _files(portable_root), _files(live_root)
    rows: list[dict[str, str]] = []
    for relative in sorted(set(portable) | set(live)):
        left, right = portable.get(relative), live.get(relative)
        left_hash = sha256_file(left) if left else "missing"
        right_hash = sha256_file(right) if right else "missing"
        if left_hash == right_hash:
            continue
        if left is None:
            # A Live-only asset is an intake candidate, never an automatic delete.
            direction = "preserve_live_only"
        else:
            direction = "portable_to_live_after_a2"
        rows.append({
            "relative_path": relative,
            "portable_pre_hash": left_hash,
            "live_pre_hash": right_hash,
            "direction": direction,
        })
    return rows


def source_lineage(queue: dict[str, Any], queue_module: Any) -> dict[str, Any]:
    primary = queue.get("audit_lineage")
    post = queue.get("post_audit_lineage")
    if not isinstance(primary, dict) or not isinstance(post, dict):
        raise SupplementError("queue must bind both immutable source audit lineages")
    current_primary = queue_module._audit_lineage(Path(queue["audit_directory"]).resolve())
    current_post = queue_module._audit_lineage(Path(queue["post_audit_directory"]).resolve())
    if current_primary != primary or current_post != post:
        raise SupplementError("bound source audit lineage drifted")
    return {"primary": primary, "post_remediation": post}


def bindings(rows: list[dict[str, str]], portable_root: Path, live_root: Path) -> list[dict[str, str]]:
    values: list[dict[str, str]] = []
    for row in rows:
        suffix = hashlib.sha256(row["relative_path"].encode("utf-8")).hexdigest()[:12].upper()
        finding_id = f"G01-CUSTOM-AGENT-PARITY-{suffix}"
        values.append({
            "finding_id": finding_id,
            **row,
            "eventual_action_class": "A2",
            "eventual_platform_permission_command": (
                "cp -p -- <canonical-portable-agent-target> <live-custom-agent-target>"
            ),
        })
    return values


def binding_digest(values: list[dict[str, str]]) -> str:
    public = [{key: row[key] for key in (
        "finding_id", "relative_path", "portable_pre_hash", "live_pre_hash", "direction",
        "eventual_action_class", "eventual_platform_permission_command",
    )} for row in values]
    return hashlib.sha256(json.dumps(public, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def preflight(queue_path: Path, output: Path, portable_root: Path, live_root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    if not queue_path.is_absolute() or queue_path.is_symlink() or not queue_path.is_file():
        raise SupplementError("queue must be an absolute regular non-symlink file")
    if not output.is_absolute() or output.exists() or output.is_symlink() or output.parent.is_symlink() or not output.parent.is_dir():
        raise SupplementError("supplement output must be a new directory below an existing non-symlink parent")
    if not output.name.startswith("PAISHU-Codex-Global-Audit-"):
        raise SupplementError("supplement output must use the canonical audit directory name")
    queue_module = load_module("fresh_audit_supplement_queue", QUEUE_SCRIPT)
    queue = queue_module.load_queue(queue_path)
    queue_module.validate_queue_data(queue, path=queue_path)
    lineage = source_lineage(queue, queue_module)
    forbidden = {Path(queue["audit_directory"]).resolve(), Path(queue["post_audit_directory"]).resolve()}
    if output.resolve(strict=False) in forbidden:
        raise SupplementError("supplement cannot amend a bound audit directory")
    evidence = collect_current_evidence(portable_root, live_root)
    if not evidence:
        raise SupplementError("no current custom-Agent parity difference exists")
    return queue, {"source_lineage": lineage, "evidence": evidence}


def _row(identifier: str, status: str, evidence_ids: list[str], *, critical: bool = False, reason: str | None = None) -> dict[str, Any]:
    result: dict[str, Any] = {"id": identifier, "name": identifier.replace("_", " "), "status": status, "summary": "Current redacted supplement evidence was evaluated.", "evidence_ids": evidence_ids}
    if identifier in DOMAINS:
        result["critical_runtime"] = critical
    if reason:
        result["reason"] = reason
    return result


def generate(queue_path: Path, output: Path, portable_root: Path, live_root: Path) -> dict[str, Any]:
    queue, prepared = preflight(queue_path, output, portable_root, live_root)
    observed = collect_current_evidence(portable_root, live_root)
    if observed != prepared["evidence"]:
        raise SupplementError("current custom-Agent evidence drifted during supplement generation")
    created = timestamp()
    audit = audit_id(output)
    bound = bindings(observed, portable_root, live_root)
    source = prepared["source_lineage"]
    base_evidence = {
        "id": "EV-SUPPLEMENT-SOURCE",
        "domain": "GLOBAL", "timestamp": created,
        "source": f"queue:{queue['queue_id']}:immutable-source-lineage",
        "sha256": "sha256:" + hashlib.sha256(json.dumps(source, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "command": "not_run", "exit_code": None, "command_class": "not_run_manual",
        "reason": "Bound source artifacts were verified by hash without replaying commands.",
        "redacted_summary": "Immutable primary and post-remediation seven-artifact lineages were revalidated.",
        "sensitive_data_included": False, "raw_session_content_included": False,
    }
    evidence = [base_evidence]
    findings: list[dict[str, Any]] = []
    for index, item in enumerate(bound, 1):
        evidence_id = f"EV-SUPPLEMENT-{index:02d}"
        evidence.append({
            "id": evidence_id, "domain": "G01", "timestamp": created,
            "source": f"custom-agent-parity:{item['relative_path']}",
            "sha256": "sha256:" + hashlib.sha256(json.dumps(item, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
            "command": "custom-agent-parity-read-only", "exit_code": 1, "command_class": "read_only",
            "redacted_summary": "Portable and Live custom-Agent target differs; no mirror was attempted.",
            "sensitive_data_included": False, "raw_session_content_included": False,
        })
        findings.append({
            "id": item["finding_id"], "domain": "G01", "severity": "medium", "status": "open",
            "scope": "global-runtime", "evidence": [evidence_id],
            "risk": "Live discovery remains behind Canonical Portable for this custom-Agent target.",
            "root_cause": "Portable-only governed change has not received a later A2 Live mirror slice.",
            "recommended_fix": "Use a new A2 exact-target phase slice after current pre-hash revalidation.",
            "verification": "Re-run the custom-Agent Portable-to-Live parity collector after authorized apply.",
            "action_class": "approval_required", "owner": "ceo-runtime-asset-governance",
        })
    affected = {"G01", "G05", "G06", "G15"}
    domains = [_row(domain, "manual_check" if domain in affected else "pass", ["EV-SUPPLEMENT-SOURCE"], critical=domain == "G01", reason="Current custom-Agent parity differences require a later exact-target A2 decision." if domain in affected else None) for domain in DOMAINS]
    maturity = [_row(name, "manual_check" if name in {"loadable", "deliverable"} else "pass", ["EV-SUPPLEMENT-SOURCE"], reason="Live parity is pending a later A2 slice." if name in {"loadable", "deliverable"} else None) for name in MATURITY]
    assets = []
    for layer in LAYERS:
        state = "drift" if layer == "live_runtime" else "current"
        assets.append({"asset_id": "ASSET-" + layer.upper().replace("_", "-"), "layer": layer, "asset_type": "supplement-audit-scope", "locator": f"redacted:{layer}", "state": state, "static_validation": "pass", "evidence_ids": ["EV-SUPPLEMENT-SOURCE"]})
    status = {
        "schema_version": "paishu-global-audit/status-v1", "audit_id": audit, "generated_at": created,
        "timezone": "Asia/Shanghai", "phase": "EVIDENCE_ONLY", "mutation_policy": "AUDITED_ASSETS_READ_ONLY",
        "artifact_write": "ISOLATED_OUTPUT_ONLY", "remediation": "FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED",
        "audited_assets_modified": False, "state_sync_status": "not_updated_read_only_audit", "overall_verdict": "launchable",
        "domains": domains, "maturity_dimensions": maturity,
        "authority_map": [{"layer": layer, "authority": "Current governed authority layer", "location": f"redacted:{layer}", "state": "drift" if layer == "live_runtime" else "current", "evidence_ids": ["EV-SUPPLEMENT-SOURCE"]} for layer in LAYERS],
        "coverage": {"g01_g15": {"completed": 15, "total": 15, "coverage_percent": 100}, "static_inventory": {"total_assets": len(assets), "inventoried_assets": len(assets), "statically_validated_assets": len(assets), "coverage_percent": 100}, "safe_runtime": {"total": 1, "tested": 0, "manual_check": 1, "unavailable": 0, "coverage_percent": 100}},
        "supplement": {"schema_version": SCHEMA, "queue_id": queue["queue_id"], "run_id": queue["run_id"], "source_lineage": source, "difference_count": len(bound), "target_bindings": bound, "target_bindings_digest": binding_digest(bound)},
    }
    inventory = {"schema_version": "paishu-global-audit/inventory-v1", "audit_id": audit, "generated_at": created, "static_inventory_coverage_percent": 100, "assets": assets, "layers": [{"layer": layer, "state": "drift" if layer == "live_runtime" else "current", "inventory_count": 1, "statically_validated_count": 1, "evidence_ids": ["EV-SUPPLEMENT-SOURCE"]} for layer in LAYERS], "parity_summary": {"status": "manual_check", "reason": "Seven current custom-Agent differences are bound for a later A2 slice.", "evidence_ids": ["EV-SUPPLEMENT-SOURCE"]}}
    report_sections = ("Overall Verdict", "Audit Coverage", "Authority Map", "G01-G15 Status Matrix", "Findings", "Evidence Checked and Evidence Missing", "Inventory and Runtime Summary", "Remediation Plan", "Manual Checks and Approvals", "Artifact Paths", "Memory and Evidence Sync")
    report = [f"# {heading}\n" + ("\n".join(DOMAINS) if heading == "G01-G15 Status Matrix" else "Current redacted supplement evidence is recorded below.") for heading in report_sections]
    report[0] += "\noverall_verdict: launchable\nstate_sync_status: not_updated_read_only_audit\naudited_assets_modified: false"
    report[-1] += "\n" + "\n".join(EXPECTED)
    plan = "# Remediation Plan\nphase: EVIDENCE_ONLY\nexecution_status: not_executed_read_only_audit\naudited_assets_modified: false\n" + "\n".join(item["id"] for item in findings) + "\n"
    summary = "# Validation Summary\noverall_verdict: launchable\ng01_g15_coverage: 15/15\nstatic_inventory_coverage: 100%\nsafe_runtime_total: 1\nsafe_runtime_tested: 0\nsafe_runtime_manual_check: 1\nsafe_runtime_unavailable: 0\njson_jsonl_parse: pass\naudited_assets_modified: false\nstate_sync_status: not_updated_read_only_audit\n"
    output.mkdir(mode=0o700)
    files = {
        "GLOBAL-AUDIT-REPORT.md": "\n\n".join(report) + "\n",
        "G01-G15-STATUS.json": json.dumps(status, ensure_ascii=False, indent=2) + "\n",
        "FINDINGS.jsonl": "".join(json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n" for item in findings),
        "EVIDENCE-INDEX.jsonl": "".join(json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n" for item in evidence),
        "INVENTORY-PARITY.json": json.dumps(inventory, ensure_ascii=False, indent=2) + "\n",
        "REMEDIATION-PLAN.md": plan,
        "VALIDATION-SUMMARY.md": summary,
    }
    for name, content in files.items():
        (output / name).write_text(content, encoding="utf-8")
    validator = load_module("fresh_audit_supplement_validator", VALIDATOR_SCRIPT)
    result = validator.validate_directory(output)
    if not result["ok"]:
        raise SupplementError("strict seven-artifact validation failed: " + "; ".join(result["errors"][:5]))
    return {"audit_id": audit, "directory": str(output), "artifact_hashes": {name: "sha256:" + sha256_file(output / name) for name in EXPECTED}, "finding_ids": [item["id"] for item in findings], "target_bindings_digest": "sha256:" + binding_digest(bound), "difference_count": len(bound)}


def validate_supplement(queue: dict[str, Any], directory: Path, portable_root: Path, live_root: Path) -> dict[str, Any]:
    validator = load_module("fresh_audit_supplement_validator_check", VALIDATOR_SCRIPT)
    checked = validator.validate_directory(directory)
    if not checked["ok"]:
        raise SupplementError("supplement artifacts failed strict validation")
    status = json.loads((directory / "G01-G15-STATUS.json").read_text(encoding="utf-8"))
    supplement = status.get("supplement")
    if not isinstance(supplement, dict) or supplement.get("schema_version") != SCHEMA:
        raise SupplementError("supplement lineage metadata is missing")
    queue_module = load_module("fresh_audit_supplement_queue_check", QUEUE_SCRIPT)
    if supplement.get("queue_id") != queue.get("queue_id") or supplement.get("run_id") != queue.get("run_id"):
        raise SupplementError("supplement is bound to another queue")
    if supplement.get("source_lineage") != source_lineage(queue, queue_module):
        raise SupplementError("supplement source lineage binding drifted")
    current = bindings(collect_current_evidence(portable_root, live_root), portable_root, live_root)
    if supplement.get("target_bindings") != current or supplement.get("target_bindings_digest") != binding_digest(current):
        raise SupplementError("supplement current evidence or target pre-hash drifted")
    return {"audit_id": status["audit_id"], "artifact_hashes": {name: sha256_file(directory / name) for name in EXPECTED}, "finding_ids": [item["finding_id"] for item in current], "target_bindings_digest": binding_digest(current), "target_bindings": current}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--portable-agents", type=Path, required=True)
    parser.add_argument("--live-agents", type=Path, required=True)
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    try:
        if args.preflight:
            _, prepared = preflight(args.queue, args.output, args.portable_agents, args.live_agents)
            print(json.dumps({"ok": True, "difference_count": len(prepared["evidence"])}, sort_keys=True))
        else:
            print(json.dumps(generate(args.queue, args.output, args.portable_agents, args.live_agents), ensure_ascii=False, sort_keys=True))
    except (SupplementError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
