#!/usr/bin/env python3
"""Read-only PAISHU score review executor.

This script implements docs/governance/paishu-score-review-system.md as a
reporting tool only. It reads bounded project evidence, assigns evidence levels,
computes a conservative 150-point score, generates Findings, and prints
handoff requests. The first 100 points keep the original runtime/governance
scorecard; the added 50 points cover content, IP, brand, commerce, and values
review. It never writes files, creates queues, syncs Live, rebuilds Current,
deletes, moves, archives, installs, changes permissions, or calls providers.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from score_review_model import *
from score_review_evidence import *



def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a read-only PAISHU score review report.")
    parser.add_argument("--root", type=Path, default=PROJECT, help="Project root to inspect. Defaults to this script's project.")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Print format. No files are written.")
    parser.add_argument("--evidence-json", type=Path, help="Optional read-only current validation evidence JSON.")
    parser.add_argument("--g01-g15-audit-dir", type=Path, help="Optional read-only current G01-G15 seven-artifact audit directory.")
    return parser.parse_args()




def apply_external_evidence(results: list[DimensionResult], records: list[dict[str, Any]]) -> None:
    by_code = {result.dimension.code: result for result in results}
    for record in records:
        result = by_code[str(record["dimension_code"])]
        status = str(record["status"])
        level = str(record["level"])
        source = str(record["source"])
        summary = str(record["summary"])
        currentness = str(record.get("currentness", "current"))
        record_id = str(record["id"])
        if status == "pass":
            result.evidence.append(Evidence(level, source, summary, currentness))
            if level == "A" and currentness == "current":
                result.score = min(result.dimension.weight, result.score + 3)
        elif status == "fail":
            result.evidence.append(Evidence("X", source, summary, "conflict"))
            result.score = max(0, result.score - 5)
            severity = "P0" if result.dimension.code in {"ROUTE", "GOV", "SEC", "READY"} else "P1"
            result.findings.append(
                build_finding(
                    f"PSRS-{result.dimension.code}-EXTERNAL-FAIL-{record_id}",
                    result.dimension.name,
                    severity,
                    "X",
                    source,
                    summary,
                    result.dimension.owner,
                    "Resolve the failing current validation before using this score for release.",
                    needs_governance_master=result.dimension.code in {"GOV", "SEC"},
                )
            )
        else:
            result.evidence.append(Evidence("D", source, summary, "unknown"))
            result.findings.append(
                build_finding(
                    f"PSRS-{result.dimension.code}-EXTERNAL-UNKNOWN-{record_id}",
                    result.dimension.name,
                    "P1",
                    "D",
                    source,
                    summary,
                    result.dimension.owner,
                    "Replace manual_check/unavailable evidence with a current pass/fail result.",
                )
            )
        result.evidence_level = worst_level(result.evidence)

    readiness = by_code["READY"]
    ready_a_ids = {
        str(record["id"])
        for record in records
        if record["dimension_code"] == "READY" and record["level"] == "A" and record["status"] == "pass" and record.get("currentness") == "current"
    }
    if ready_a_ids:
        readiness.findings = [finding for finding in readiness.findings if finding.finding_id != "PSRS-READY-NO-A-RUNTIME-EVIDENCE"]
        readiness.deductions = [item for item in readiness.deductions if "No current validation command output" not in item]
    required_ready = {"checksum", "restore_dry_run", "package_freshness", "fresh_session_discovery", "final_release", "fresh_queue_closeout"}
    if required_ready.issubset(ready_a_ids):
        readiness.findings = [finding for finding in readiness.findings if finding.finding_id != "PSRS-READY-REMEDIATION-IN-PROGRESS"]
        readiness.deductions = [item for item in readiness.deductions if "REMEDIATION_IN_PROGRESS" not in item]
        readiness.score = min(readiness.dimension.weight, max(readiness.score, 14))
        readiness.evidence_level = worst_level(readiness.evidence)

    control = by_code["CTRL"]
    control_a_ids = {
        str(record["id"])
        for record in records
        if record["dimension_code"] == "CTRL" and record["level"] == "A" and record["status"] == "pass" and record.get("currentness") == "current"
    }
    if "control_plane_validator" in control_a_ids or "fresh_queue_closeout" in ready_a_ids:
        control.findings = [finding for finding in control.findings if finding.finding_id != "PSRS-CTRL-REMEDIATION-IN-PROGRESS"]
        control.deductions = [item for item in control.deductions if "REMEDIATION_IN_PROGRESS" not in item]
        control.score = min(control.dimension.weight, max(control.score, 15))
        control.evidence_level = worst_level(control.evidence)


def apply_g01_g15_audit(
    results: list[DimensionResult],
    status: dict[str, Any] | None,
    audit_findings: list[dict[str, Any]],
    audit_dir: Path | None,
) -> list[Finding]:
    if status is None or audit_dir is None:
        return []
    by_code = {result.dimension.code: result for result in results}
    extra_findings: list[Finding] = []
    source = str(audit_dir / "G01-G15-STATUS.json")
    verdict = str(status.get("overall_verdict", ""))
    if verdict in {"blocked", "risky"}:
        severity = "P0" if verdict == "blocked" else "P1"
        extra_findings.append(
            build_finding(
                f"PSRS-G01G15-{verdict.upper()}-AUDIT",
                "Current Runtime Readiness",
                severity,
                "X",
                source,
                f"Current G01-G15 audit overall_verdict={verdict}; score review cannot present the system as deliverable.",
                "paishu-ceo-agent/G01-G15",
                "Resolve the current G01-G15 audit findings before using the score as release or delivery evidence.",
                needs_governance_master=True,
            )
        )
        readiness = by_code["READY"]
        readiness.score = min(readiness.score, 6 if verdict == "blocked" else 9)
        readiness.evidence.append(Evidence("X", source, f"G01-G15 audit verdict is {verdict}.", "conflict"))
        readiness.evidence_level = worst_level(readiness.evidence)

    domain_rows = status.get("domains")
    failed_domains = {
        str(row.get("id"))
        for row in domain_rows
        if isinstance(row, dict) and row.get("status") == "fail"
    } if isinstance(domain_rows, list) else set()
    finding_rows_by_domain: dict[str, list[dict[str, Any]]] = {}
    for row in audit_findings:
        domain = str(row.get("domain", ""))
        finding_rows_by_domain.setdefault(domain, []).append(row)

    for domain in sorted(failed_domains):
        mapped = G01_G15_DOMAIN_TO_DIMENSIONS.get(domain, ("READY",))
        rows = finding_rows_by_domain.get(domain) or [{"id": f"{domain}-UNRESOLVED", "severity": "high", "risk": f"{domain} failed in current G01-G15 audit."}]
        for code in mapped:
            result = by_code.get(code)
            if result is None:
                continue
            result.evidence.append(Evidence("X", source, f"{domain} failed in current G01-G15 audit.", "conflict"))
            result.score = min(result.score, 6 if code == "READY" else max(0, result.dimension.weight - 5))
            result.evidence_level = worst_level(result.evidence)
            result.repair_priority = "P0" if domain in {"G01", "G13", "G15"} else "P1"
        for row in rows:
            raw_severity = str(row.get("severity", "high"))
            severity = "P0" if raw_severity == "blocker" or domain in {"G01", "G13", "G15"} else "P1"
            extra_findings.append(
                build_finding(
                    f"PSRS-G01G15-{finding_id_token(row.get('id', f'{domain}-UNRESOLVED'))}",
                    next((result.dimension.name for code in mapped if (result := by_code.get(code)) is not None), "Current Runtime Readiness"),
                    severity,
                    "X",
                    str(audit_dir / "FINDINGS.jsonl"),
                    str(row.get("risk") or row.get("summary") or f"{domain} failed in current G01-G15 audit."),
                    str(row.get("owner") or "paishu-ceo-agent/G01-G15"),
                    str(row.get("recommended_fix") or "Resolve or refresh the current G01-G15 audit evidence."),
                    needs_governance_master=True,
                )
            )
    return extra_findings


def residue_findings(root: Path) -> list[Finding]:
    found = [path for path in RESIDUE_CANDIDATES if exists(root, path)]
    if not found:
        return []
    return [
        build_finding(
            "PSRS-CLEANER-RESIDUE-CANDIDATES",
            "Current Runtime Readiness",
            "P2",
            "B",
            ", ".join(found),
            "Known residue candidates exist. The score review system can only request a Cleaner scan.",
            "paishu-cleaner-agent",
            "Open a fresh bounded Cleaner SCAN if cleanup is desired; do not delete from this report.",
            needs_paishu_cleaner=True,
        )
    ]


def apply_rating(total: int, findings: list[Finding], results: list[DimensionResult]) -> str:
    if any(item.severity == "P0" for item in findings):
        return "不建议上线 / 需要重做"
    readiness = next(item for item in results if item.dimension.code == "READY")
    if readiness.score <= 6 and any(item.evidence_level in {"D", "X"} for item in readiness.findings):
        return "架构可用但证据不足"
    if total >= 140:
        return "标杆级"
    if total >= 125:
        return "优秀，可进入正式交付或投放"
    if total >= 110:
        return "合格，有明确优化空间"
    if total >= 90:
        return "可用但不强"
    return "不建议上线 / 需要重做"


def build_report(root: Path, evidence_json: Path | None = None, g01_g15_audit_dir: Path | None = None) -> dict[str, Any]:
    root = root.resolve()
    external_records, external_findings = load_external_evidence(evidence_json)
    g01_g15_status, g01_g15_rows, g01_g15_input_findings = load_g01_g15_audit(g01_g15_audit_dir)
    scorers = {
        "ARCH": score_architecture,
        "ROUTE": score_routing,
        "CTRL": score_control_plane,
        "GOV": score_governance,
        "SEC": score_security,
        "MAINT": score_maintainability,
        "READY": score_readiness,
        "CONTENT": score_content_expression,
        "BRAND": score_brand_identity,
        "IP": score_ip_worldview,
        "COMMERCE": score_commerce_conversion,
        "VALUE": score_values_relationship,
    }
    results = [scorers[dimension.code](root, dimension) for dimension in DIMENSIONS]
    apply_external_evidence(results, external_records)
    g01_g15_findings = apply_g01_g15_audit(results, g01_g15_status, g01_g15_rows, g01_g15_audit_dir)
    extra_findings = residue_findings(root)
    all_findings = [finding for result in results for finding in result.findings] + extra_findings + external_findings + g01_g15_input_findings + g01_g15_findings
    total = sum(result.score for result in results)
    rating = apply_rating(total, all_findings, results)
    return {
        "schema": "paishu-score-review-report/v1",
        "system_role": "downstream_score_review_subsystem",
        "upstream_system": "PAISHU Global Review Diagnosis System",
        "trigger_direction": {
            "global_review_diagnosis_may_trigger_score_review": True,
            "score_review_must_not_trigger_global_review_diagnosis": True,
            "score_review_must_not_trigger_g01_g15_audit": True,
        },
        "mutation_authority": False,
        "direct_dispatch": False,
        "auto_execution_allowed": False,
        "root": str(root),
        "evidence_input": str(evidence_json) if evidence_json else None,
        "g01_g15_audit_input": str(g01_g15_audit_dir) if g01_g15_audit_dir else None,
        "total_score": total,
        "max_score": MAX_SCORE,
        "score_model": "base100_plus_content_ip_brand_commerce_value50",
        "full_score_bands": FULL_SCORE_BANDS,
        "upgrade_path": UPGRADE_PATH,
        "rating": rating,
        "summary": summary_for(total, rating),
        "dimensions": [dimension_to_dict(result) for result in results],
        "top_findings": [finding_to_dict(item) for item in top_findings(all_findings)],
        "governance_master_handoffs": governance_handoffs(all_findings),
        "cleaner_handoffs": cleaner_handoffs(all_findings),
        "forbidden_actions": forbidden_actions(),
        "next_steps": next_steps(all_findings, rating),
    }


def summary_for(total: int, rating: str) -> str:
    if rating == "标杆级":
        return f"当前证据支持标杆级评分：{total}/{MAX_SCORE}。"
    if rating == "优秀，可进入正式交付或投放":
        return f"当前评分为 {total}/{MAX_SCORE}，优秀，可进入正式交付或投放。"
    if rating == "合格，有明确优化空间":
        return f"当前评分为 {total}/{MAX_SCORE}，合格，但仍有明确优化空间。"
    if rating == "可用但不强":
        return f"当前评分为 {total}/{MAX_SCORE}，可用但不强，需要强化核心证据或商业内容表现。"
    if rating == "架构可用但证据不足":
        return f"当前评分为 {total}/{MAX_SCORE}，架构可用，但当前运行证据不足以宣称高等级交付。"
    return f"当前评分为 {total}/{MAX_SCORE}，存在阻断或关键证据缺口，不建议上线或需要重做。"


def dimension_to_dict(result: DimensionResult) -> dict[str, Any]:
    return {
        "dimension": result.dimension.name,
        "weight": result.dimension.weight,
        "score": result.score,
        "evidence_level": result.evidence_level,
        "evidence": [item.__dict__ for item in result.evidence],
        "deductions": result.deductions,
        "repair_priority": result.repair_priority,
        "findings": [finding.finding_id for finding in result.findings],
    }


def finding_to_dict(finding: Finding) -> dict[str, Any]:
    return {
        "finding_id": finding.finding_id,
        "dimension": finding.dimension,
        "severity": finding.severity,
        "evidence_level": finding.evidence_level,
        "evidence_sources": finding.evidence_sources,
        "current_risk": finding.current_risk,
        "recommended_owner": finding.recommended_owner,
        "needs_governance_master": finding.needs_governance_master,
        "needs_paishu_cleaner": finding.needs_paishu_cleaner,
        "auto_execution_allowed": finding.auto_execution_allowed,
        "recommended_next_step": finding.recommended_next_step,
    }


def top_findings(findings: list[Finding]) -> list[Finding]:
    severity_rank = {"P0": 0, "P1": 1, "P2": 2}
    evidence_rank = {"X": 0, "D": 1, "B": 2, "C": 3, "A": 4}
    return sorted(findings, key=lambda item: (severity_rank.get(item.severity, 9), evidence_rank.get(item.evidence_level, 9), item.finding_id))[:5]


def governance_handoffs(findings: list[Finding]) -> list[dict[str, Any]]:
    handoffs = []
    for finding in findings:
        if not finding.needs_governance_master:
            continue
        handoffs.append(
            {
                "handoff_type": "governance-master/route-plan-request-v1",
                "mutation_authority": False,
                "direct_dispatch": False,
                "source_finding_ids": [finding.finding_id],
                "domains": ["runtime_state", "prompts_rules", "security_permissions"],
                "primary_owner_hint": finding.recommended_owner,
                "handoff_owner_hints": ["Rule Governor", "Runtime Agent Expert", "Project assistant"],
                "blocked_actions": forbidden_actions(),
                "next_foreground_task": finding.recommended_next_step,
            }
        )
    return handoffs


def cleaner_handoffs(findings: list[Finding]) -> list[dict[str, Any]]:
    handoffs = []
    for finding in findings:
        if not finding.needs_paishu_cleaner:
            continue
        paths = finding.evidence_sources[0]["path_or_source"].split(", ")
        handoffs.append(
            {
                "handoff_type": "paishu-cleaner/scan-request-v1",
                "mutation_authority": False,
                "source_finding_ids": [finding.finding_id],
                "scope_root": ".",
                "candidate_paths": paths,
                "ordinary_cleanup_or_high_risk": "ordinary_scan",
                "required_bindings_if_later_action": [
                    "run_id",
                    "plan_hash",
                    "target_path",
                    "fingerprint",
                    "current_evidence",
                    "separate_authorization",
                ],
            }
        )
    return handoffs


def forbidden_actions() -> list[str]:
    return [
        "modify_portable_live_or_current",
        "create_or_advance_queue",
        "delete_move_archive_or_overwrite_files",
        "treat_approval_as_platform_permission",
        "execute_governance_master_route_plan",
        "treat_cleaner_scan_as_deletion_authority",
        "trigger_global_review_diagnosis",
        "trigger_g01_g15_audit",
        "sync_live",
        "rebuild_current",
        "install_skill_or_agent",
        "change_permissions",
        "call_provider",
    ]


def next_steps(findings: list[Finding], rating: str) -> list[str]:
    steps = [finding.recommended_next_step for finding in top_findings(findings)]
    if rating not in {"标杆级", "优秀，可进入正式交付或投放"}:
        steps.append("Supply fresh A-level validator 输出/PPT与演示/outputs before using this score as release evidence.")
    return list(dict.fromkeys(step for step in steps if step))


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# PAISHU Score Review Report",
        "",
        f"总分：{report['total_score']}/{report['max_score']}",
        f"评级：{report['rating']}",
        f"一句话总评：{report['summary']}",
        "",
        "## 满分段",
        "| 分数段 | 标签 | 验收口径 |",
        "|---|---|---|",
    ]
    for band in report["full_score_bands"]:
        lines.append(f"| {band['range']} | {band['label']} | {band['acceptance']} |")
    lines.extend([
        "",
        "## 升级路径",
        "| 阶段 | 目标分 | 必须交付 |",
        "|---|---|---|",
    ])
    for phase in report["upgrade_path"]:
        outputs = "<br>".join(phase["required_outputs"])
        lines.append(f"| {phase['phase']} | {phase['target_score']} | {outputs} |")
    lines.extend([
        "",
        "## 评分表",
        "| 维度 | 权重 | 得分 | 证据等级 | 主要证据 | 扣分点 | 修复优先级 |",
        "|---|---:|---:|---|---|---|---|",
    ])
    for item in report["dimensions"]:
        evidence = "<br>".join(e["source"] for e in item["evidence"]) or "missing"
        deductions = "<br>".join(item["deductions"]) if item["deductions"] else "无"
        lines.append(
            f"| {item['dimension']} | {item['weight']} | {item['score']} | {item['evidence_level']} | {evidence} | {deductions} | {item['repair_priority']} |"
        )
    lines.extend(
        [
            "",
            "## Top 5 Findings",
            "| Finding ID | 维度 | 严重级别 | 证据等级 | 当前风险 | 推荐 Owner | GM | Cleaner | 自动执行 |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
    )
    if report["top_findings"]:
        for item in report["top_findings"]:
            lines.append(
                f"| {item['finding_id']} | {item['dimension']} | {item['severity']} | {item['evidence_level']} | {item['current_risk']} | {item['recommended_owner']} | {str(item['needs_governance_master']).lower()} | {str(item['needs_paishu_cleaner']).lower()} | false |"
            )
    else:
        lines.append("| 无 | - | - | - | - | - | false | false | false |")
    lines.append("")
    lines.append("## Governance Master 交接项")
    if report["governance_master_handoffs"]:
        for handoff in report["governance_master_handoffs"]:
            lines.append(f"- {handoff['source_finding_ids'][0]} -> {handoff['next_foreground_task']}")
    else:
        lines.append("- 无")
    lines.append("")
    lines.append("## Cleaner 交接项")
    if report["cleaner_handoffs"]:
        for handoff in report["cleaner_handoffs"]:
            lines.append(f"- {', '.join(handoff['source_finding_ids'])}: {', '.join(handoff['candidate_paths'])}")
    else:
        lines.append("- 无")
    lines.append("")
    lines.append("## 禁止执行项")
    lines.extend(f"- {item}" for item in report["forbidden_actions"])
    lines.append("")
    lines.append("## 下一步建议")
    lines.extend(f"- {item}" for item in report["next_steps"])
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    report = build_report(args.root, args.evidence_json, args.g01_g15_audit_dir)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
