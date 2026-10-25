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
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Dimension:
    code: str
    name: str
    weight: int
    owner: str
    question: str


@dataclass(frozen=True)
class Evidence:
    level: str
    source: str
    summary: str
    currentness: str = "current"


@dataclass
class Finding:
    finding_id: str
    dimension: str
    severity: str
    evidence_level: str
    evidence_sources: list[dict[str, str]]
    current_risk: str
    recommended_owner: str
    needs_governance_master: bool = False
    needs_paishu_cleaner: bool = False
    auto_execution_allowed: bool = False
    recommended_next_step: str = ""


@dataclass
class DimensionResult:
    dimension: Dimension
    score: int
    evidence_level: str
    evidence: list[Evidence] = field(default_factory=list)
    deductions: list[str] = field(default_factory=list)
    repair_priority: str = "P2"
    findings: list[Finding] = field(default_factory=list)


DIMENSIONS = [
    Dimension(
        "ARCH",
        "Architecture",
        15,
        "Rule Governor + Project assistant",
        "Are Canonical Portable, Live, Current, CEO, owners, Skills, memory, and packages separated?",
    ),
    Dimension(
        "ROUTE",
        "Routing System",
        15,
        "Rule Governor + Runtime Agent Expert",
        "Do CEO_SCOPE_V1, CLEANER_SCOPE_V1, GOVERNANCE_MASTER_SCOPE_V1, narrow owners, and Skills preserve order?",
    ),
    Dimension(
        "CTRL",
        "Dispatch And Control Plane",
        15,
        "Runtime Agent Expert + Rule Governor",
        "Are queues, catalog tasks, leases, Finding lifecycle, and VERIFY order current and fail-closed?",
    ),
    Dimension(
        "GOV",
        "Governance And Authority Boundary",
        15,
        "Rule Governor",
        "Are approval, platform permission, Portable, Live, and Current correctly separated?",
    ),
    Dimension(
        "SEC",
        "Security And Permission",
        15,
        "Security Expert + Rule Governor",
        "Are secrets, provider actions, deletion, overwrite, package, and restore paths protected?",
    ),
    Dimension(
        "MAINT",
        "Maintainability",
        10,
        "Project assistant + Coder",
        "Are contracts, validators, docs, scripts, role rules, indexes, and complexity maintainable?",
    ),
    Dimension(
        "READY",
        "Current Runtime Readiness",
        15,
        "Rule Governor + Runtime Agent Expert",
        "Do current validation, parity, checksum, restore, freshness, discovery, evidence, and closeout prove deliverability now?",
    ),
    Dimension(
        "CONTENT",
        "Content Insight And Expression",
        10,
        "Content Expert + Product Expert",
        "Does the system evaluate real audience insight, source grounding, proposition strength, expression clarity, and action handoff?",
    ),
    Dimension(
        "BRAND",
        "Brand Identity And Consistency",
        10,
        "Content Expert + Design Expert",
        "Does the system evaluate brand recognition, tone, visual-language consistency, and reusable brand memory?",
    ),
    Dimension(
        "IP",
        "IP Worldview And Narrative Extensibility",
        10,
        "Content Expert + Multimedia Expert",
        "Does the system evaluate role, setting, symbol, story, and serial-extension potential when the artifact is IP-shaped?",
    ),
    Dimension(
        "COMMERCE",
        "Commerce Conversion And Persuasion",
        10,
        "Product Expert + Commerce owner",
        "Does the system evaluate sellable offer logic, proof, objections, platform fit, CTA, and conversion path?",
    ),
    Dimension(
        "VALUE",
        "Values User Relationship And Risk",
        10,
        "Rule Governor + Content Expert",
        "Does the system evaluate user trust, long-term relationship, compliance, unsupported claims, and harmful persuasion risk?",
    ),
]


MAX_SCORE = sum(dimension.weight for dimension in DIMENSIONS)

FULL_SCORE_BANDS = [
    {
        "range": "135-139",
        "label": "强成熟系统",
        "acceptance": "Personal main-runtime use is strong, but startup cost, routing evidence, or dashboard visibility still needs tightening.",
    },
    {
        "range": "140-144",
        "label": "高可靠系统",
        "acceptance": "Migration, restore, package freshness, routing, and release evidence are reproducible with current machine checks.",
    },
    {
        "range": "145-150",
        "label": "产品级 Runtime",
        "acceptance": "Low-context startup, low false routing, machine-readable acceptance, stable error codes, and handoff-ready documentation are all present.",
    },
]

UPGRADE_PATH = [
    {
        "phase": "Phase 1",
        "target_score": "135+",
        "required_outputs": [
            "150-point scoring and acceptance bands are explicit.",
            "Runtime health dashboard reports the current authority, parity, package, queue, and release state.",
            "User-facing action levels are collapsed to A1/A2 with historical A3/A4 kept only as internal mapping.",
        ],
    },
    {
        "phase": "Phase 2",
        "target_score": "142+",
        "required_outputs": [
            "CEO, Cleaner, and Governance Master routing decisions have script-backed positive and negative tests.",
            "Release-blocking failures use stable redacted error-code families.",
            "Prompt slimming is represented as a contract/validator handoff rather than more startup prose.",
        ],
    },
    {
        "phase": "Phase 3",
        "target_score": "145+",
        "required_outputs": [
            "Startup prompt depends on compact contracts for machine-checkable facts.",
            "Colleague and product handoff profiles have fixed acceptance cards.",
            "Current package evidence can be judged from one health/report surface before release gates are rerun.",
        ],
    },
]


KEY_FILES = {
    "score_system": "docs/governance/paishu-score-review-system.md",
    "action_authority_levels": "docs/governance/action-authority-levels.md",
    "docs_index": "docs/INDEX.md",
    "current_state": "docs/CURRENT_OPERATING_STATE.md",
    "current_runtime": "00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md",
    "portable_manifest": "portable-runtime/MANIFEST.md",
    "runtime_version": "00_RUNTIME_GOVERNANCE/state/runtime-version.json",
    "ceo_validator": "scripts/validate_paishu_ceo_agent.py",
    "cleaner_validator": "scripts/validate_paishu_cleaner_agent.py",
    "final_release": "scripts/final_release_check.sh",
    "current_package": "输出/资产包工作区/Current/PAISHU-Codex-Current.zip",
    "current_checksum": "输出/资产包工作区/Current/PAISHU-Codex-Current.SHA256.txt",
    "task_catalog": "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json",
    "task_queue": "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py",
    "ceo_routing_policy": "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/routing_policy.py",
    "cleaner_routing_policy": "portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/routing_policy.py",
    "governance_master_policy": "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/governance_master_policy.py",
    "project_evidence": "docs/memory/evidence/index.jsonl",
    "project_invalidations": "docs/memory/invalidations.jsonl",
    "content_system": "docs/governance/paishu-content-system.md",
    "content_os": "docs/governance/paishu-content-os.md",
    "commercial_chain": "docs/governance/commercial-content-three-skill-chain.md",
    "content_knowledge_gate": "docs/knowledge/content-production-knowledge-gate.md",
    "gpt_image_governance": "docs/governance/gpt-image-2-skill-system.md",
    "ecommerce_validator": "scripts/validate_ecommerce_six_blades.py",
    "content_system_validator": "portable-runtime/.codex/skills/paishu-content-system-engine/scripts/validate_content_system.py",
}


RESIDUE_CANDIDATES = [
    ".DS_Store",
    "PAISHU Knowledge Base/.DS_Store",
    "PAISHU Knowledge Base/PAISHU个人长期记忆/PAISHU个人长期记忆/.DS_Store",
    "PAISHU Knowledge Base/PAISHU个人长期记忆/PAISHU个人长期记忆/Codex自动写入/.DS_Store",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a read-only PAISHU score review report.")
    parser.add_argument("--root", type=Path, default=PROJECT, help="Project root to inspect. Defaults to this script's project.")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Print format. No files are written.")
    parser.add_argument("--evidence-json", type=Path, help="Optional read-only current validation evidence JSON.")
    parser.add_argument("--g01-g15-audit-dir", type=Path, help="Optional read-only current G01-G15 seven-artifact audit directory.")
    return parser.parse_args()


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
        file_evidence(root, KEY_FILES["gpt_image_governance"], "brand-capable GPT-Image-2 vertical registry doc exists"),
        file_evidence(root, KEY_FILES["content_system"], "content ecosystem doc exists"),
    ]
    text = read_text(root, KEY_FILES["commercial_chain"]) + read_text(root, KEY_FILES["gpt_image_governance"]) + read_text(root, KEY_FILES["content_system"])
    score = 8
    deductions: list[str] = []
    findings: list[Finding] = []
    required = ["gpt-image-2-brand-identity-studio", "platform-safe wording", "visual brief", "selected content final owner"]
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
    required = ["IP", "gpt-image-2-character-consistency-studio", "gpt-image-2-sequential-story-studio", "content registry"]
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
        输出/PPT与演示/outputs = "<br>".join(phase["required_outputs"])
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
