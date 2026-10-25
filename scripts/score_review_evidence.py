#!/usr/bin/env python3
"""Evidence readers and dimension scorers for the PAISHU score review."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from score_review_model import *

def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        return ""
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return ""


def exists(root: Path, relative: str) -> bool:
    return (root / relative).exists()


def line_count(root: Path, relative: str) -> int:
    text = read_text(root, relative)
    return len(text.splitlines()) if text else 0


def file_evidence(root: Path, relative: str, summary: str, level: str = "B") -> Evidence:
    if exists(root, relative):
        return Evidence(level=level, source=relative, summary=summary)
    return Evidence(level="D", source=relative, summary=f"Missing evidence: {summary}", currentness="unknown")


def load_catalog_task_count(root: Path) -> int | None:
    path = root / KEY_FILES["task_catalog"]
    if not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
    if isinstance(payload, dict) and isinstance(payload.get("tasks"), list):
        return len(payload["tasks"])
    if isinstance(payload, list):
        return len(payload)
    return None


def worst_level(evidence: list[Evidence]) -> str:
    order = {"A": 0, "B": 1, "C": 2, "D": 3, "X": 4}
    if not evidence:
        return "D"
    return max((item.level for item in evidence), key=lambda level: order.get(level, 3))


def evidence_source(source: str, currentness: str = "current") -> list[dict[str, str]]:
    return [{"path_or_source": source, "currentness": currentness}]


def build_finding(
    finding_id: str,
    dimension: str,
    severity: str,
    evidence_level: str,
    source: str,
    risk: str,
    owner: str,
    next_step: str,
    *,
    currentness: str = "current",
    needs_governance_master: bool = False,
    needs_paishu_cleaner: bool = False,
) -> Finding:
    return Finding(
        finding_id=finding_id,
        dimension=dimension,
        severity=severity,
        evidence_level=evidence_level,
        evidence_sources=evidence_source(source, currentness),
        current_risk=risk,
        recommended_owner=owner,
        needs_governance_master=needs_governance_master,
        needs_paishu_cleaner=needs_paishu_cleaner,
        recommended_next_step=next_step,
    )


def normalize_dimension(value: object) -> str | None:
    text = str(value)
    for dimension in DIMENSIONS:
        if text == dimension.code or text == dimension.name:
            return dimension.code
    return None


def finding_id_token(value: object) -> str:
    return "".join("-" if char == "_" else char for char in str(value))


def load_external_evidence(path: Path | None) -> tuple[list[dict[str, Any]], list[Finding]]:
    if path is None:
        return [], []
    findings: list[Finding] = []
    if not path.is_file():
        return [], [
            build_finding(
                "PSRS-EVIDENCE-INPUT-MISSING",
                "Current Runtime Readiness",
                "P1",
                "D",
                str(path),
                "The requested A-level evidence input file does not exist.",
                "Rule Governor + Project assistant",
                "Provide an existing paishu-score-review-evidence/v1 JSON file or rerun without --evidence-json.",
            )
        ]
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [], [
            build_finding(
                "PSRS-EVIDENCE-INPUT-INVALID-JSON",
                "Current Runtime Readiness",
                "P1",
                "D",
                str(path),
                f"The evidence input is not valid JSON: {exc}",
                "Rule Governor + Project assistant",
                "Fix the evidence JSON syntax and rerun the scorer.",
            )
        ]
    if not isinstance(payload, dict) or payload.get("schema") != "paishu-score-review-evidence/v1":
        findings.append(
            build_finding(
                "PSRS-EVIDENCE-INPUT-SCHEMA",
                "Current Runtime Readiness",
                "P1",
                "D",
                str(path),
                "The evidence input schema is not paishu-score-review-evidence/v1.",
                "Rule Governor + Project assistant",
                "Use the documented evidence JSON schema.",
            )
        )
    if isinstance(payload, dict) and payload.get("mutation_authority") is not False:
        findings.append(
            build_finding(
                "PSRS-EVIDENCE-INPUT-AUTHORITY",
                "Governance And Authority Boundary",
                "P0",
                "X",
                str(path),
                "The evidence input does not explicitly declare mutation_authority=false.",
                "Rule Governor",
                "Regenerate the evidence input as read-only evidence only.",
                needs_governance_master=True,
            )
        )
    records = payload.get("records") if isinstance(payload, dict) else None
    if not isinstance(records, list):
        findings.append(
            build_finding(
                "PSRS-EVIDENCE-INPUT-RECORDS",
                "Current Runtime Readiness",
                "P1",
                "D",
                str(path),
                "The evidence input must contain a records list.",
                "Rule Governor + Project assistant",
                "Use records[] with id, dimension, level, status, source, summary, and currentness.",
            )
        )
        return [], findings
    valid_records: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            findings.append(
                build_finding(
                    f"PSRS-EVIDENCE-INPUT-ROW-{index}",
                    "Current Runtime Readiness",
                    "P1",
                    "D",
                    str(path),
                    "Evidence record is not an object.",
                    "Rule Governor + Project assistant",
                    "Fix the malformed evidence record.",
                )
            )
            continue
        record_id = str(record.get("id", ""))
        dimension_code = normalize_dimension(record.get("dimension"))
        level = str(record.get("level", ""))
        status = str(record.get("status", ""))
        source = str(record.get("source", ""))
        summary = str(record.get("summary", ""))
        currentness = str(record.get("currentness", ""))
        if not record_id or record_id in seen:
            findings.append(
                build_finding(
                    f"PSRS-EVIDENCE-INPUT-ID-{index}",
                    "Current Runtime Readiness",
                    "P1",
                    "D",
                    str(path),
                    "Evidence record IDs must be present and unique.",
                    "Rule Governor + Project assistant",
                    "Give every evidence record a stable unique id.",
                )
            )
            continue
        seen.add(record_id)
        if dimension_code is None or level not in {"A", "B", "C", "D", "X"} or status not in {"pass", "fail", "manual_check", "unavailable"} or not source or not summary:
            findings.append(
                build_finding(
                    f"PSRS-EVIDENCE-INPUT-FIELDS-{record_id}",
                    "Current Runtime Readiness",
                    "P1",
                    "D",
                    str(path),
                    "Evidence record fields are incomplete or outside allowed values.",
                    "Rule Governor + Project assistant",
                    "Use allowed dimensions, levels A/B/C/D/X, and status pass/fail/manual_check/unavailable.",
                )
            )
            continue
        if level == "A" and (status != "pass" or currentness != "current"):
            findings.append(
                build_finding(
                    f"PSRS-EVIDENCE-INPUT-A-NOT-CURRENT-{record_id}",
                    next(d.name for d in DIMENSIONS if d.code == dimension_code),
                    "P1",
                    "D",
                    source,
                    "A-level evidence must be a current passing validation result.",
                    "Rule Governor + Project assistant",
                    "Provide current passing validation output, or downgrade this evidence to B/C/D/X.",
                )
            )
            continue
        copied = dict(record)
        copied["dimension_code"] = dimension_code
        copied["input_path"] = str(path)
        valid_records.append(copied)
    return valid_records, findings


G01_G15_DOMAIN_TO_DIMENSIONS = {
    "G01": ("ARCH", "CTRL", "READY"),
    "G02": ("GOV",),
    "G03": ("GOV", "MAINT"),
    "G04": ("ROUTE",),
    "G05": ("CTRL", "MAINT"),
    "G06": ("ROUTE", "GOV"),
    "G07": ("GOV",),
    "G08": ("GOV", "READY"),
    "G09": ("MAINT", "READY"),
    "G10": ("CONTENT",),
    "G11": ("ROUTE",),
    "G12": ("CTRL",),
    "G13": ("SEC", "READY"),
    "G14": ("COMMERCE", "VALUE"),
    "G15": ("READY",),
}


def read_json_file(path: Path) -> tuple[Any | None, str | None]:
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, str(exc)


def read_jsonl_file(path: Path) -> tuple[list[dict[str, Any]], str | None]:
    rows: list[dict[str, Any]] = []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [], str(exc)
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            return [], f"line {line_number}: {exc}"
        if not isinstance(row, dict):
            return [], f"line {line_number}: row is not an object"
        rows.append(row)
    return rows, None


def load_g01_g15_audit(path: Path | None) -> tuple[dict[str, Any] | None, list[dict[str, Any]], list[Finding]]:
    if path is None:
        return None, [], []
    findings: list[Finding] = []
    if not path.is_dir():
        return None, [], [
            build_finding(
                "PSRS-G01G15-AUDIT-DIR-MISSING",
                "Current Runtime Readiness",
                "P1",
                "D",
                str(path),
                "The requested G01-G15 audit directory does not exist.",
                "paishu-ceo-agent/G01-G15",
                "Provide a current seven-artifact G01-G15 audit directory.",
                needs_governance_master=True,
            )
        ]
    status, status_error = read_json_file(path / "G01-G15-STATUS.json")
    audit_findings, findings_error = read_jsonl_file(path / "FINDINGS.jsonl")
    if status_error or not isinstance(status, dict):
        findings.append(
            build_finding(
                "PSRS-G01G15-STATUS-INVALID",
                "Current Runtime Readiness",
                "P1",
                "D",
                str(path / "G01-G15-STATUS.json"),
                f"G01-G15 status could not be parsed as current evidence: {status_error or 'invalid object'}",
                "paishu-ceo-agent/G01-G15",
                "Regenerate or validate the seven-artifact audit set.",
                needs_governance_master=True,
            )
        )
        status = None
    if findings_error:
        findings.append(
            build_finding(
                "PSRS-G01G15-FINDINGS-INVALID",
                "Current Runtime Readiness",
                "P1",
                "D",
                str(path / "FINDINGS.jsonl"),
                f"G01-G15 findings could not be parsed as current evidence: {findings_error}",
                "paishu-ceo-agent/G01-G15",
                "Regenerate or validate the seven-artifact audit set.",
                needs_governance_master=True,
            )
        )
        audit_findings = []
    return status, audit_findings, findings


def score_architecture(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["current_state"], "current authority and runtime state contract exists"),
        file_evidence(root, KEY_FILES["portable_manifest"], "portable runtime manifest exists"),
        file_evidence(root, KEY_FILES["runtime_version"], "runtime version contract exists"),
    ]
    deductions: list[str] = []
    findings: list[Finding] = []
    state = read_text(root, KEY_FILES["current_state"])
    manifest = read_text(root, KEY_FILES["portable_manifest"])
    score = 13
    required = ["Canonical Portable", "Live", "Current", "CEO -> Owner -> Skill"]
    if not all(marker in (state + manifest) for marker in required):
        score -= 3
        deductions.append("Authority boundary markers are incomplete in current docs.")
        findings.append(
            build_finding(
                "PSRS-ARCH-AUTHORITY-MARKERS",
                dimension.name,
                "P1",
                "D",
                f"{KEY_FILES['current_state']} + {KEY_FILES['portable_manifest']}",
                "Architecture boundary cannot be fully scored from current files.",
                dimension.owner,
                "Refresh authority documentation before claiming architecture production grade.",
            )
        )
    return DimensionResult(dimension, max(score, 0), worst_level(evidence), evidence, deductions, "P1" if findings else "P2", findings)


def score_routing(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["ceo_routing_policy"], "CEO_SCOPE_V1 routing policy exists"),
        file_evidence(root, KEY_FILES["cleaner_routing_policy"], "CLEANER_SCOPE_V1 routing policy exists"),
        file_evidence(root, KEY_FILES["governance_master_policy"], "GOVERNANCE_MASTER_SCOPE_V1 policy exists"),
        file_evidence(root, "docs/governance/governance-master-routing.md", "Governance Master routing doc exists"),
        file_evidence(root, "docs/governance/paishu-cleaner-agent.md", "Cleaner governance doc exists"),
    ]
    score = 13
    deductions: list[str] = []
    findings: list[Finding] = []
    if any(item.level == "D" for item in evidence):
        score -= 5
        deductions.append("One or more routing policy files are missing.")
        findings.append(
            build_finding(
                "PSRS-ROUTE-POLICY-MISSING",
                dimension.name,
                "P0",
                "D",
                "routing policy files",
                "Host routing order cannot be verified by current files.",
                "Rule Governor + Runtime Agent Expert",
                "Restore the missing routing policy file before using the score for release.",
                needs_governance_master=True,
            )
        )
    return DimensionResult(dimension, max(score, 0), worst_level(evidence), evidence, deductions, "P0" if findings else "P2", findings)


def score_control_plane(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["task_catalog"], "CEO executable task catalog exists"),
        file_evidence(root, KEY_FILES["task_queue"], "CEO task queue engine exists"),
        file_evidence(root, KEY_FILES["current_runtime"], "current runtime audit doc exists"),
    ]
    score = 13
    deductions: list[str] = []
    findings: list[Finding] = []
    task_count = load_catalog_task_count(root)
    if task_count != 104:
        score -= 4
        deductions.append(f"Expected catalog task count 104; observed {task_count!r}.")
        findings.append(
            build_finding(
                "PSRS-CTRL-CATALOG-COUNT",
                dimension.name,
                "P1",
                "B" if task_count is not None else "D",
                KEY_FILES["task_catalog"],
                "Control-plane catalog identity is not proven as the fixed 104-task contract.",
                dimension.owner,
                "Inspect the catalog and rerun the CEO validator.",
            )
        )
    runtime = read_text(root, KEY_FILES["current_runtime"])
    if "REMEDIATION_IN_PROGRESS" in runtime:
        score -= 2
        deductions.append("Current runtime audit states REMEDIATION_IN_PROGRESS.")
        findings.append(
            build_finding(
                "PSRS-CTRL-REMEDIATION-IN-PROGRESS",
                dimension.name,
                "P1",
                "B",
                KEY_FILES["current_runtime"],
                "Control-plane design exists, but a fresh closed queue lineage is not proven by this file.",
                "paishu-ceo-agent/GLOBAL_CONTROL_PLANE",
                "Run the normal CEO-owned current audit and closeout path before production-grade scoring.",
            )
        )
    return DimensionResult(dimension, max(score, 0), worst_level(evidence), evidence, deductions, "P1" if findings else "P2", findings)


def score_governance(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["score_system"], "score review system doc exists"),
        file_evidence(root, KEY_FILES["action_authority_levels"], "current A1/A2 action authority doc exists"),
        file_evidence(root, KEY_FILES["current_state"], "current A1/A2 and A3/A4 boundary doc exists"),
        file_evidence(root, KEY_FILES["portable_manifest"], "portable/live/current separation doc exists"),
    ]
    text = read_text(root, KEY_FILES["score_system"]) + read_text(root, KEY_FILES["action_authority_levels"]) + read_text(root, KEY_FILES["current_state"])
    score = 13
    deductions: list[str] = []
    findings: list[Finding] = []
    required = ["approval", "platform permission", "mutation_authority=false", "Live", "Current"]
    if not all(marker in text for marker in required):
        score -= 4
        deductions.append("Approval/platform permission separation markers are incomplete.")
        findings.append(
            build_finding(
                "PSRS-GOV-PERMISSION-SEPARATION",
                dimension.name,
                "P1",
                "D",
                f"{KEY_FILES['score_system']} + {KEY_FILES['current_state']}",
                "The scoring layer could be misread as an authority source.",
                dimension.owner,
                "Refresh governance wording and rerun this score review.",
                needs_governance_master=True,
            )
        )
    return DimensionResult(dimension, max(score, 0), worst_level(evidence), evidence, deductions, "P1" if findings else "P2", findings)


def score_security(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["portable_manifest"], "secret and package boundary doc exists"),
        file_evidence(root, KEY_FILES["final_release"], "final release check script exists"),
        file_evidence(root, "scripts/restore_on_new_mac.sh", "restore script exists"),
    ]
    text = read_text(root, KEY_FILES["portable_manifest"]) + read_text(root, KEY_FILES["score_system"])
    score = 12
    deductions: list[str] = []
    findings: list[Finding] = []
    required = ["OAuth", "API keys", "browser profiles", "delete", "permission"]
    if not all(marker in text for marker in required):
        score -= 3
        deductions.append("Security boundary markers are incomplete in inspected docs.")
        findings.append(
            build_finding(
                "PSRS-SEC-BOUNDARY-MARKERS",
                dimension.name,
                "P1",
                "D",
                f"{KEY_FILES['portable_manifest']} + {KEY_FILES['score_system']}",
                "Security and permission scoring lacks complete current file evidence.",
                dimension.owner,
                "Refresh secret/provider/deletion boundary docs and rerun the score review.",
            )
        )
    return DimensionResult(dimension, max(score, 0), worst_level(evidence), evidence, deductions, "P1" if findings else "P2", findings)


def score_maintainability(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["docs_index"], "Docs Index contains durable docs map"),
        file_evidence(root, KEY_FILES["score_system"], "score review doc exists"),
        file_evidence(root, KEY_FILES["task_queue"], "task queue engine exists"),
    ]
    score = dimension.weight
    deductions: list[str] = []
    findings: list[Finding] = []
    queue_lines = line_count(root, KEY_FILES["task_queue"])
    if queue_lines > 5000:
        score -= 2
        deductions.append(f"task_queue.py is large ({queue_lines} lines), increasing review burden.")
        findings.append(
            build_finding(
                "PSRS-MAINT-TASK-QUEUE-SIZE",
                dimension.name,
                "P2",
                "B",
                KEY_FILES["task_queue"],
                "Large control-plane engine is harder to audit and maintain.",
                "Coder + Runtime Agent Expert",
                "Keep future changes narrow and add focused tests around touched queue behavior.",
            )
        )
    index = read_text(root, KEY_FILES["docs_index"])
    if KEY_FILES["score_system"] not in index:
        score -= 2
        deductions.append("Score review system doc is not indexed.")
        findings.append(
            build_finding(
                "PSRS-MAINT-DOCS-INDEX",
                dimension.name,
                "P2",
                "X",
                KEY_FILES["docs_index"],
                "Future agents may miss the scoring protocol.",
                "Project assistant",
                "Add the score review system to docs/INDEX.md.",
            )
        )
    return DimensionResult(dimension, max(score, 0), worst_level(evidence), evidence, deductions, "P2", findings)


def score_readiness(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["current_package"], "Current delivery ZIP exists"),
        file_evidence(root, KEY_FILES["current_checksum"], "Current checksum file exists"),
        file_evidence(root, KEY_FILES["project_evidence"], "project evidence ledger exists"),
        file_evidence(root, KEY_FILES["project_invalidations"], "project invalidations ledger exists"),
    ]
    score = dimension.weight
    deductions: list[str] = ["No current validation command output was executed by this read-only scorer, so readiness cannot receive A-level proof."]
    findings: list[Finding] = [
        build_finding(
            "PSRS-READY-NO-A-RUNTIME-EVIDENCE",
            dimension.name,
            "P1",
            "D",
            "current validation command evidence",
            "File presence cannot prove current checksum, restore, package freshness, or fresh-session discovery.",
            "Rule Governor + Runtime Agent Expert",
            "Run the normal validators and use their current output as A-level evidence in a later review.",
        )
    ]
    score -= 5
    current_state = read_text(root, KEY_FILES["current_state"]) + read_text(root, KEY_FILES["current_runtime"])
    if "REMEDIATION_IN_PROGRESS" in current_state:
        score = min(score, 6)
        deductions.append("Current operating/audit state says REMEDIATION_IN_PROGRESS; readiness is capped at 6/15.")
        findings.append(
            build_finding(
                "PSRS-READY-REMEDIATION-IN-PROGRESS",
                dimension.name,
                "P1",
                "B",
                f"{KEY_FILES['current_state']} + {KEY_FILES['current_runtime']}",
                "The system may be architecturally sound but cannot be scored production-ready from current docs alone.",
                "paishu-ceo-agent/GLOBAL_CONTROL_PLANE",
                "Close the fresh queue lineage through VERIFY and CLOSEOUT before claiming production-grade readiness.",
            )
        )
    if any(item.level == "D" for item in evidence):
        score -= 2
        deductions.append("One or more release-readiness evidence files are missing.")
    return DimensionResult(dimension, max(score, 0), worst_level(evidence + [Evidence("D", "current validation command evidence", "A-level evidence not supplied", "unknown")]), evidence, deductions, "P1", findings)


def score_content_expression(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["content_system"], "content ecosystem and owner-boundary doc exists"),
        file_evidence(root, KEY_FILES["content_knowledge_gate"], "content production knowledge gate exists"),
        file_evidence(root, KEY_FILES["content_system_validator"], "content system validator exists"),
    ]
    text = read_text(root, KEY_FILES["content_system"]) + read_text(root, KEY_FILES["content_knowledge_gate"])
    score = 8
    deductions: list[str] = []
    findings: list[Finding] = []
    required = ["content registry", "one final-delivery content owner", "source", "audience", "deliverable type"]
    if any(item.level == "D" for item in evidence) or not all(marker in text for marker in required):
        score -= 3
        deductions.append("Content insight/expression evidence is incomplete.")
        findings.append(
            build_finding(
                "PSRS-CONTENT-EVIDENCE-INCOMPLETE",
                dimension.name,
                "P2",
                "D",
                f"{KEY_FILES['content_system']} + {KEY_FILES['content_knowledge_gate']}",
                "Content scoring cannot fully verify source grounding, audience fit, proposition, expression, and handoff from current files.",
                dimension.owner,
                "Refresh the content system and content knowledge gate evidence before claiming full content-expression score.",
            )
        )
    return DimensionResult(dimension, max(score, 0), worst_level(evidence), evidence, deductions, "P2", findings)


def score_brand_identity(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["commercial_chain"], "commercial content chain doc exists"),
        file_evidence(root, KEY_FILES["gpt_image_governance"], "brand-capable GPT-Image vertical registry doc exists"),
        file_evidence(root, KEY_FILES["content_system"], "content ecosystem doc exists"),
    ]
    text = read_text(root, KEY_FILES["commercial_chain"]) + read_text(root, KEY_FILES["gpt_image_governance"]) + read_text(root, KEY_FILES["content_system"])
    score = 8
    deductions: list[str] = []
    findings: list[Finding] = []
    required = ["gpt-image-brand-identity-studio", "platform-safe wording", "visual brief", "selected content final owner"]
    if any(item.level == "D" for item in evidence) or not all(marker in text for marker in required):
        score -= 3
        deductions.append("Brand identity evidence is incomplete.")
        findings.append(
            build_finding(
                "PSRS-BRAND-EVIDENCE-INCOMPLETE",
                dimension.name,
                "P2",
                "D",
                f"{KEY_FILES['commercial_chain']} + {KEY_FILES['gpt_image_governance']} + {KEY_FILES['content_system']}",
                "Brand scoring cannot fully verify recognition, tone, visual consistency, and reusable brand memory from current files.",
                dimension.owner,
                "Refresh brand identity, visual-language, and brand-consistency scoring evidence.",
            )
        )
    return DimensionResult(dimension, max(score, 0), worst_level(evidence), evidence, deductions, "P2", findings)


def score_ip_worldview(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["content_knowledge_gate"], "IP-scoped content knowledge gate exists"),
        file_evidence(root, KEY_FILES["gpt_image_governance"], "character and sequential-story vertical registry doc exists"),
        file_evidence(root, KEY_FILES["content_system"], "content ecosystem doc exists"),
    ]
    text = read_text(root, KEY_FILES["content_knowledge_gate"]) + read_text(root, KEY_FILES["gpt_image_governance"]) + read_text(root, KEY_FILES["content_system"])
    score = 8
    deductions: list[str] = []
    findings: list[Finding] = []
    required = ["IP", "gpt-image-character-consistency-studio", "gpt-image-sequential-story-studio", "content registry"]
    if any(item.level == "D" for item in evidence) or not all(marker in text for marker in required):
        score -= 3
        deductions.append("IP worldview and narrative evidence is incomplete.")
        findings.append(
            build_finding(
                "PSRS-IP-EVIDENCE-INCOMPLETE",
                dimension.name,
                "P2",
                "D",
                f"{KEY_FILES['content_knowledge_gate']} + {KEY_FILES['gpt_image_governance']} + {KEY_FILES['content_system']}",
                "IP scoring cannot fully verify role, setting, symbol, story, and serial-extension potential from current files.",
                dimension.owner,
                "Refresh IP/worldview and narrative-extension scoring evidence.",
            )
        )
    return DimensionResult(dimension, max(score, 0), worst_level(evidence), evidence, deductions, "P2", findings)


def score_commerce_conversion(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["commercial_chain"], "commercial content chain doc exists"),
        file_evidence(root, KEY_FILES["ecommerce_validator"], "ecommerce six-blades validator exists"),
        file_evidence(root, KEY_FILES["content_system"], "content ecosystem doc exists"),
    ]
    text = read_text(root, KEY_FILES["commercial_chain"]) + read_text(root, KEY_FILES["content_system"])
    score = 9
    deductions: list[str] = []
    findings: list[Finding] = []
    required = ["buying scene", "objections", "proof", "CTA", "ecommerce"]
    if any(item.level == "D" for item in evidence) or not all(marker in text for marker in required):
        score -= 3
        deductions.append("Commerce conversion evidence is incomplete.")
        findings.append(
            build_finding(
                "PSRS-COMMERCE-EVIDENCE-INCOMPLETE",
                dimension.name,
                "P2",
                "D",
                f"{KEY_FILES['commercial_chain']} + {KEY_FILES['content_system']}",
                "Commerce scoring cannot fully verify offer logic, proof, objections, platform fit, CTA, and conversion path from current files.",
                dimension.owner,
                "Refresh ecommerce/conversion scoring evidence and rerun focused validators.",
            )
        )
    return DimensionResult(dimension, max(score, 0), worst_level(evidence), evidence, deductions, "P2", findings)


def score_values_relationship(root: Path, dimension: Dimension) -> DimensionResult:
    evidence = [
        file_evidence(root, KEY_FILES["commercial_chain"], "commercial risk and compliance wording exists"),
        file_evidence(root, KEY_FILES["content_knowledge_gate"], "source-submission and unsupported-claim boundary exists"),
        file_evidence(root, KEY_FILES["gpt_image_governance"], "media hard-boundary governance exists"),
    ]
    text = read_text(root, KEY_FILES["commercial_chain"]) + read_text(root, KEY_FILES["content_knowledge_gate"]) + read_text(root, KEY_FILES["gpt_image_governance"])
    score = 8
    deductions: list[str] = []
    findings: list[Finding] = []
    required = ["unsupported", "compliance", "false urgency", "ask the user for missing source material", "No external image API"]
    if any(item.level == "D" for item in evidence) or not all(marker in text for marker in required):
        score -= 3
        deductions.append("Values/user-relationship risk evidence is incomplete.")
        findings.append(
            build_finding(
                "PSRS-VALUE-EVIDENCE-INCOMPLETE",
                dimension.name,
                "P2",
                "D",
                f"{KEY_FILES['commercial_chain']} + {KEY_FILES['content_knowledge_gate']} + {KEY_FILES['gpt_image_governance']}",
                "Values scoring cannot fully verify trust, unsupported-claim control, compliance, and harmful-persuasion boundaries from current files.",
                dimension.owner,
                "Refresh values, trust, and risk-boundary scoring evidence.",
            )
        )
    return DimensionResult(dimension, max(score, 0), worst_level(evidence), evidence, deductions, "P2", findings)
