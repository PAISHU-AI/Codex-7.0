#!/usr/bin/env python3
"""Data model and static policy for the PAISHU score review."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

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
    "gpt_image_governance": "docs/governance/gpt-image-skill-system.md",
    "ecommerce_validator": "scripts/validate_ecommerce_six_blades.py",
    "content_system_validator": "portable-runtime/.codex/skills/paishu-content-system-engine/scripts/validate_content_system.py",
}


RESIDUE_CANDIDATES = [
    ".DS_Store",
    "PAISHU Knowledge Base/.DS_Store",
    "PAISHU Knowledge Base/PAISHU个人长期记忆/PAISHU个人长期记忆/.DS_Store",
    "PAISHU Knowledge Base/PAISHU个人长期记忆/PAISHU个人长期记忆/Codex自动写入/.DS_Store",
]
