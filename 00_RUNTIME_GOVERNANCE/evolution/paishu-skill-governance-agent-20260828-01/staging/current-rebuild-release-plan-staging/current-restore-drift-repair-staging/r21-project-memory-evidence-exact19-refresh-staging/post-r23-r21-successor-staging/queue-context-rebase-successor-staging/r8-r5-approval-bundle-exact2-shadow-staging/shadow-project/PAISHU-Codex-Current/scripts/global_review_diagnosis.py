#!/usr/bin/env python3
"""Read-only PAISHU global review diagnosis orchestrator.

This script is the one-command report entry for the PAISHU Global Review
Diagnosis System. It composes the CEO-owned G01-G15 audit evidence input, the
downstream score review report, Governance Master route-plan requests, and PAISHU
Cleaner scan requests. It never creates queues, dispatches Agents, mutates
Portable/Live/Current, deletes, moves, archives, installs, changes permissions,
or calls providers.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]

G01_G15_DOMAINS = [
    ("G01", "Runtime and paths"),
    ("G02", "System prompts"),
    ("G03", "Rules and AGENTS"),
    ("G04", "Roles and display"),
    ("G05", "Skills lifecycle"),
    ("G06", "Routing"),
    ("G07", "User preferences"),
    ("G08", "Global memory"),
    ("G09", "Project memory"),
    ("G10", "Evidence, KG, and knowledge"),
    ("G11", "Plugins, MCP, apps, and tools"),
    ("G12", "Automation and scripts"),
    ("G13", "Security and privacy"),
    ("G14", "Install, migration, and recovery"),
    ("G15", "Sync and deliverability"),
]

REQUIRED_G01_G15_FILES = [
    "GLOBAL-AUDIT-REPORT.md",
    "G01-G15-STATUS.json",
    "FINDINGS.jsonl",
    "EVIDENCE-INDEX.jsonl",
    "INVENTORY-PARITY.json",
    "REMEDIATION-PLAN.md",
    "VALIDATION-SUMMARY.md",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a read-only PAISHU global review diagnosis report.")
    parser.add_argument("--root", type=Path, default=PROJECT, help="Project root to inspect. Defaults to this script's project.")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Print format. No files are written.")
    parser.add_argument("--score-evidence-json", type=Path, help="Optional read-only evidence JSON for the downstream score review.")
    parser.add_argument("--g01-g15-audit-dir", type=Path, help="Optional existing evidence-only G01-G15 audit artifact directory.")
    return parser.parse_args()


def load_score_module(root: Path) -> Any:
    script = root / "scripts/score_review_system.py"
    spec = importlib.util.spec_from_file_location("score_review_system_for_global_review", script)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load score review executor from {script}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["score_review_system_for_global_review"] = module
    spec.loader.exec_module(module)
    return module


def read_json(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, "missing"
    except UnicodeDecodeError:
        return None, "not_utf8"
    except json.JSONDecodeError as exc:
        return None, f"invalid_json:{exc}"
    if not isinstance(payload, dict):
        return None, "not_object"
    return payload, None


def finding(
    finding_id: str,
    severity: str,
    evidence_level: str,
    source: str,
    risk: str,
    owner: str,
    next_step: str,
    *,
    needs_governance_master: bool = False,
    needs_paishu_cleaner: bool = False,
) -> dict[str, Any]:
    return {
        "finding_id": finding_id,
        "dimension": "Global Review Diagnosis",
        "severity": severity,
        "evidence_level": evidence_level,
        "evidence_sources": [{"path_or_source": source, "currentness": "current"}],
        "current_risk": risk,
        "recommended_owner": owner,
        "needs_governance_master": needs_governance_master,
        "needs_paishu_cleaner": needs_paishu_cleaner,
        "auto_execution_allowed": False,
        "recommended_next_step": next_step,
    }


def unavailable_g01_g15(source: str, reason: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    matrix = [
        {
            "domain": domain,
            "coverage": coverage,
            "status": "unavailable",
            "evidence_level": "D",
            "source": source,
            "summary": reason,
        }
        for domain, coverage in G01_G15_DOMAINS
    ]
    findings = [
        finding(
            "PGRD-G01-G15-CURRENT-EVIDENCE-MISSING",
            "P1",
            "D",
            source,
            reason,
            "paishu-ceo-agent/G01-G15",
            "Run a bounded CEO-owned evidence-only G01-G15 audit and pass its artifact directory to --g01-g15-audit-dir.",
        )
    ]
    request = {
        "handoff_type": "paishu-ceo-agent/g01-g15-audit-request-v1",
        "mutation_authority": False,
        "direct_dispatch": False,
        "queue_authority": False,
        "requested_mode": "AUDIT",
        "scope": "complete bounded PAISHU Runtime G01-G15 evidence-only diagnosis",
        "blocked_actions": forbidden_actions(),
        "next_foreground_task": "Start the normal CEO-owned evidence-only G01-G15 audit in a separate authorized foreground flow.",
    }
    return matrix, findings, request


def evidence_level_for_status(status: str) -> str:
    if status == "pass":
        return "B"
    if status == "fail":
        return "X"
    if status in {"not_applicable", "out_of_scope"}:
        return "C"
    return "D"


def build_g01_g15_section(audit_dir: Path | None) -> dict[str, Any]:
    if audit_dir is None:
        matrix, findings, request = unavailable_g01_g15(
            "missing --g01-g15-audit-dir",
            "No current G01-G15 audit artifact directory was supplied to this read-only orchestrator.",
        )
        return {
            "status": "request_pending",
            "audit_dir": None,
            "overall_verdict": "unknown",
            "artifact_completeness": "unknown",
            "matrix": matrix,
            "findings": findings,
            "ceo_g01_g15_request": request,
        }

    directory = audit_dir.resolve()
    if not directory.is_dir():
        matrix, findings, request = unavailable_g01_g15(
            str(directory),
            "The supplied G01-G15 audit artifact directory does not exist.",
        )
        return {
            "status": "request_pending",
            "audit_dir": str(directory),
            "overall_verdict": "unknown",
            "artifact_completeness": "missing_directory",
            "matrix": matrix,
            "findings": findings,
            "ceo_g01_g15_request": request,
        }

    artifact_presence = {name: (directory / name).is_file() for name in REQUIRED_G01_G15_FILES}
    missing = [name for name, present in artifact_presence.items() if not present]
    status_payload, error = read_json(directory / "G01-G15-STATUS.json")
    if status_payload is None:
        matrix, findings, request = unavailable_g01_g15(
            str(directory / "G01-G15-STATUS.json"),
            f"G01-G15-STATUS.json could not be read as current JSON evidence: {error}.",
        )
        return {
            "status": "request_pending",
            "audit_dir": str(directory),
            "overall_verdict": "unknown",
            "artifact_completeness": "status_unreadable",
            "artifact_presence": artifact_presence,
            "matrix": matrix,
            "findings": findings,
            "ceo_g01_g15_request": request,
        }

    rows = status_payload.get("domains")
    by_domain = {row.get("id"): row for row in rows if isinstance(row, dict)} if isinstance(rows, list) else {}
    matrix: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    for domain, coverage in G01_G15_DOMAINS:
        row = by_domain.get(domain)
        if not isinstance(row, dict):
            status = "unavailable"
            level = "D"
            summary = "Domain row missing from supplied G01-G15 status file."
        else:
            status = str(row.get("status", "unavailable"))
            level = evidence_level_for_status(status)
            summary = str(row.get("summary") or row.get("reason") or "Current G01-G15 status row supplied.")
        matrix.append(
            {
                "domain": domain,
                "coverage": coverage,
                "status": status,
                "evidence_level": level,
                "source": str(directory / "G01-G15-STATUS.json"),
                "summary": summary,
            }
        )
        if level in {"D", "X"}:
            severity = "P0" if domain in {"G01", "G13", "G15"} and level == "X" else "P1"
            findings.append(
                finding(
                    f"PGRD-{domain}-{status.upper()}",
                    severity,
                    level,
                    str(directory / "G01-G15-STATUS.json"),
                    f"{domain} {coverage} is {status}: {summary}",
                    "paishu-ceo-agent/G01-G15",
                    "Resolve or refresh this G01-G15 audit evidence before claiming global diagnosis closure.",
                    needs_governance_master=level == "X",
                )
            )

    if missing:
        findings.append(
            finding(
                "PGRD-G01-G15-ARTIFACT-SET-INCOMPLETE",
                "P1",
                "D",
                str(directory),
                f"The supplied G01-G15 audit directory is missing required files: {', '.join(missing)}.",
                "paishu-ceo-agent/G01-G15",
                "Provide the complete seven-file evidence-only audit artifact set.",
            )
        )

    schema_ok = status_payload.get("schema_version") == "paishu-global-audit/status-v1"
    if not schema_ok:
        findings.append(
            finding(
                "PGRD-G01-G15-STATUS-SCHEMA",
                "P1",
                "D",
                str(directory / "G01-G15-STATUS.json"),
                "G01-G15 status schema_version is not paishu-global-audit/status-v1.",
                "paishu-ceo-agent/G01-G15",
                "Regenerate or supply a valid G01-G15 status artifact.",
            )
        )

    complete = not missing and schema_ok and len(by_domain) == 15
    return {
        "status": "consumed_current_files",
        "audit_dir": str(directory),
        "overall_verdict": status_payload.get("overall_verdict", "unknown"),
        "artifact_completeness": "complete" if complete else "incomplete",
        "artifact_presence": artifact_presence,
        "matrix": matrix,
        "findings": findings,
        "ceo_g01_g15_request": None if complete else {
            "handoff_type": "paishu-ceo-agent/g01-g15-audit-refresh-request-v1",
            "mutation_authority": False,
            "direct_dispatch": False,
            "queue_authority": False,
            "requested_mode": "AUDIT",
            "scope": "refresh incomplete G01-G15 audit artifacts",
            "blocked_actions": forbidden_actions(),
            "next_foreground_task": "Regenerate the complete seven-file evidence-only G01-G15 audit set.",
        },
    }


def forbidden_actions() -> list[str]:
    return [
        "create_or_advance_queue",
        "dispatch_agent_or_skill",
        "execute_governance_master_route_plan",
        "execute_cleaner_scan_or_delete",
        "modify_portable_live_or_current",
        "sync_live",
        "rebuild_current",
        "delete_move_archive_or_overwrite_files",
        "install_skill_or_agent",
        "change_permissions",
        "call_provider",
        "treat_approval_as_platform_permission",
        "use_historical_audit_as_current_proof",
    ]


def merge_findings(score_report: dict[str, Any], g01_g15: dict[str, Any]) -> list[dict[str, Any]]:
    return list(g01_g15["findings"]) + list(score_report["top_findings"])


def overall_rating(score_report: dict[str, Any], g01_g15: dict[str, Any], findings: list[dict[str, Any]]) -> str:
    if any(item.get("severity") == "P0" for item in findings):
        return "当前不可交付"
    if g01_g15["status"] == "request_pending":
        return "架构可用但证据不足"
    if any(row["evidence_level"] in {"D", "X"} for row in g01_g15["matrix"]):
        return "架构可用但证据不足"
    return str(score_report["rating"])


def build_report(root: Path, score_evidence_json: Path | None = None, g01_g15_audit_dir: Path | None = None) -> dict[str, Any]:
    root = root.resolve()
    score_module = load_score_module(root)
    score_report = score_module.build_report(root, score_evidence_json)
    g01_g15 = build_g01_g15_section(g01_g15_audit_dir)
    findings = merge_findings(score_report, g01_g15)
    rating = overall_rating(score_report, g01_g15, findings)
    governance_requests = list(score_report["governance_master_handoffs"])
    governance_requests.extend(
        {
            "handoff_type": "governance-master/route-plan-request-v1",
            "mutation_authority": False,
            "direct_dispatch": False,
            "source_finding_ids": [item["finding_id"]],
            "domains": ["g01_g15", "runtime_state", "authority_boundary"],
            "primary_owner_hint": item["recommended_owner"],
            "handoff_owner_hints": ["Rule Governor", "Runtime Agent Expert", "Project assistant"],
            "blocked_actions": forbidden_actions(),
            "next_foreground_task": item["recommended_next_step"],
        }
        for item in g01_g15["findings"]
        if item["needs_governance_master"]
    )
    cleaner_requests = list(score_report["cleaner_handoffs"])
    return {
        "schema": "paishu-global-review-diagnosis-report/v1",
        "system_role": "upstream_global_review_diagnosis_orchestrator",
        "mutation_authority": False,
        "direct_dispatch": False,
        "queue_authority": False,
        "auto_execution_allowed": False,
        "root": str(root),
        "rating": rating,
        "summary": f"Global diagnosis composed G01-G15 evidence status, score review, Governance Master requests, and Cleaner requests; mutation authority remains false.",
        "orchestration": {
            "g01_g15": g01_g15["status"],
            "score_review": "completed_read_only",
            "governance_master": "request_packet_generated" if governance_requests else "no_cross_domain_request",
            "paishu_cleaner": "request_packet_generated" if cleaner_requests else "no_cleanup_request",
        },
        "g01_g15": g01_g15,
        "score_review": score_report,
        "top_findings": findings[:8],
        "governance_master_route_plan_requests": governance_requests,
        "paishu_cleaner_scan_requests": cleaner_requests,
        "forbidden_actions": forbidden_actions(),
        "next_foreground_task": next_foreground_task(g01_g15, score_report, findings),
    }


def next_foreground_task(g01_g15: dict[str, Any], score_report: dict[str, Any], findings: list[dict[str, Any]]) -> str:
    if g01_g15.get("ceo_g01_g15_request"):
        return g01_g15["ceo_g01_g15_request"]["next_foreground_task"]
    if findings:
        return str(findings[0]["recommended_next_step"])
    steps = score_report.get("next_steps", [])
    return str(steps[0]) if steps else "No foreground action requested by the read-only diagnosis."


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# PAISHU Global Review Diagnosis Report",
        "",
        f"评级：{report['rating']}",
        f"一句话总评：{report['summary']}",
        "",
        "## 编排状态",
        f"- G01-G15：{report['orchestration']['g01_g15']}",
        f"- 评分审查：{report['orchestration']['score_review']}",
        f"- Governance Master：{report['orchestration']['governance_master']}",
        f"- PAISHU Cleaner：{report['orchestration']['paishu_cleaner']}",
        "",
        "## G01-G15 覆盖矩阵",
        "| Domain | Coverage | Status | Evidence | Source |",
        "|---|---|---|---|---|",
    ]
    for row in report["g01_g15"]["matrix"]:
        lines.append(f"| {row['domain']} | {row['coverage']} | {row['status']} | {row['evidence_level']} | {row['source']} |")
    lines.extend(
        [
            "",
            "## 评分审查",
            f"- 总分：{report['score_review']['total_score']}/{report['score_review']['max_score']}",
            f"- 评级：{report['score_review']['rating']}",
            "",
            "## Top Findings",
        ]
    )
    if report["top_findings"]:
        for item in report["top_findings"]:
            lines.append(f"- {item['finding_id']} [{item['severity']}/{item['evidence_level']}]: {item['current_risk']}")
    else:
        lines.append("- 无")
    lines.append("")
    lines.append("## Governance Master 交接请求")
    if report["governance_master_route_plan_requests"]:
        for item in report["governance_master_route_plan_requests"]:
            lines.append(f"- {', '.join(item['source_finding_ids'])} -> {item['next_foreground_task']}")
    else:
        lines.append("- 无")
    lines.append("")
    lines.append("## Cleaner 交接请求")
    if report["paishu_cleaner_scan_requests"]:
        for item in report["paishu_cleaner_scan_requests"]:
            lines.append(f"- {', '.join(item['source_finding_ids'])}: {', '.join(item.get('candidate_paths', []))}")
    else:
        lines.append("- 无")
    lines.append("")
    lines.append("## 禁止执行项")
    lines.extend(f"- {item}" for item in report["forbidden_actions"])
    lines.append("")
    lines.append("## 下一前台任务")
    lines.append(f"- {report['next_foreground_task']}")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    report = build_report(args.root, args.score_evidence_json, args.g01_g15_audit_dir)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
