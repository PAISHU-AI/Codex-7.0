#!/usr/bin/env python3
"""Validate PAISHU knowledge skill closed-loop documentation consistency."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
RUN_CARD = PROJECT / "docs/knowledge/knowledge-skill-closed-loop-run-card.md"
WORKFLOW = PROJECT / "docs/knowledge/local-knowledge-base-workflow.md"
KNOWLEDGE_README = PROJECT / "knowledge-retrieval/README.md"
DOCS_README = PROJECT / "docs/knowledge/README.md"
DOCS_INDEX = PROJECT / "docs/INDEX.md"
PROJECT_MEMORY = PROJECT / ".ai_project.md"
PROJECT_RULES = PROJECT / "AGENTS.md"
MARKDOWN_STANDARD = PROJECT / "docs/knowledge/markdown-first-knowledge-ingestion-standard.md"
MARKDOWN_VALIDATOR = PROJECT / "scripts/validate_markdown_first_knowledge_assets.py"
ROOT_MARKER = PROJECT / "knowledge-retrieval/.paishu-knowledge-root.json"
PIPELINE_SKILL = PROJECT / "portable-runtime/.codex/skills/paishu-knowledge-pipeline/SKILL.md"
PIPELINE_SCRIPT = PROJECT / "portable-runtime/.codex/skills/paishu-knowledge-pipeline/scripts/ingest_status_aware.py"
PIPELINE_TEST = PROJECT / "portable-runtime/.codex/skills/paishu-knowledge-pipeline/tests/test_ingest_status_aware.py"
PIPELINE_OPENAI = PROJECT / "portable-runtime/.codex/skills/paishu-knowledge-pipeline/agents/openai.yaml"
VECTOR_SKILL = PROJECT / "portable-runtime/.codex/skills/paishu-vector-knowledge-service/SKILL.md"
RESEARCH_SYSTEM = PROJECT / "portable-runtime/.codex/skills/paishu-knowledge-research-system/SKILL.md"
RETIRED_COLLECTIONS = ("paishu-global-v2", "paishu-global-v3-siliconflow-qwen3vl")

THREE_SKILL_CHAIN = (
    "knowledge-base-architect",
    "structured-text-pipeline",
    "paishu-vector-knowledge-service",
)
OPTIONAL_COORDINATOR = "paishu-knowledge-pipeline"
COMPILED_SKILL_OWNER = "knowledge-graph-skill-builder"


def read(path: Path, errors: list[str]) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"missing_or_unreadable:{path.relative_to(PROJECT)}:{exc}")
        return ""


def compact(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def contains_ordered(text: str, parts: tuple[str, ...]) -> bool:
    cursor = 0
    for part in parts:
        index = text.find(part, cursor)
        if index < 0:
            return False
        cursor = index + len(part)
    return True


def require_contains(
    text: str,
    required: tuple[str, ...],
    path: Path,
    errors: list[str],
) -> None:
    for phrase in required:
        if phrase not in text:
            errors.append(f"{path.relative_to(PROJECT)}:missing:{phrase}")


def main() -> int:
    errors: list[str] = []
    files = {
        "run_card": read(RUN_CARD, errors),
        "workflow": read(WORKFLOW, errors),
        "knowledge_readme": read(KNOWLEDGE_README, errors),
        "docs_readme": read(DOCS_README, errors),
        "docs_index": read(DOCS_INDEX, errors),
        "project_memory": read(PROJECT_MEMORY, errors),
        "project_rules": read(PROJECT_RULES, errors),
        "markdown_standard": read(MARKDOWN_STANDARD, errors),
        "markdown_validator": read(MARKDOWN_VALIDATOR, errors),
        "root_marker": read(ROOT_MARKER, errors),
        "pipeline_skill": read(PIPELINE_SKILL, errors),
        "pipeline_script": read(PIPELINE_SCRIPT, errors),
        "pipeline_test": read(PIPELINE_TEST, errors),
        "pipeline_openai": read(PIPELINE_OPENAI, errors),
        "research_system": read(RESEARCH_SYSTEM, errors),
        "vector_skill": read(VECTOR_SKILL, errors),
    }

    run_card = files["run_card"]
    run_card_compact = compact(run_card)
    if not contains_ordered(run_card, THREE_SKILL_CHAIN):
        errors.append("run_card:three_skill_chain_order_missing")
    require_contains(
        run_card,
        (
            "The deployment/package contract is exactly three skills",
            "`paishu-knowledge-pipeline` is a project-local optional coordinator",
            "required member of the cross-platform three-skill package",
            "`knowledge-graph-skill-builder` is not part of normal source ingestion",
            "Do not infer deployment from corpus existence",
            "Do not infer source truth from vector chunks",
        ),
        RUN_CARD,
        errors,
    )
    if "fourth required package member" not in run_card:
        errors.append("run_card:missing_fourth_member_guard")

    workflow = files["workflow"]
    if not contains_ordered(workflow, THREE_SKILL_CHAIN):
        errors.append("workflow:three_skill_chain_order_missing")
    require_contains(
        workflow,
        (
            "Use `docs/knowledge/knowledge-skill-closed-loop-run-card.md`",
            "`paishu-knowledge-pipeline` is a project-local optional coordinator",
            "It is not a fourth required member",
        ),
        WORKFLOW,
        errors,
    )

    knowledge_readme = files["knowledge_readme"]
    require_contains(
        knowledge_readme,
        (
            "Use `knowledge-base-architect` as the primary skill",
            "Use `structured-text-pipeline` only when repeated",
            "Use `paishu-vector-knowledge-service` only after source assets are governed",
            "Use `paishu-knowledge-pipeline` as an optional project-local coordinator",
            "not a fourth required member",
            "Use `knowledge-graph-skill-builder` when converting",
            "docs/knowledge/knowledge-skill-closed-loop-run-card.md",
        ),
        KNOWLEDGE_README,
        errors,
    )

    require_contains(
        files["docs_readme"],
        (
            "knowledge-skill-closed-loop-run-card.md",
            "paishu-global-v4-siliconflow-qwen3-text06b",
            "knowledge `.skill`",
        ),
        DOCS_README,
        errors,
    )
    require_contains(
        files["docs_index"],
        ("docs/knowledge/knowledge-skill-closed-loop-run-card.md", "Knowledge Skill Closed-Loop Run Card"),
        DOCS_INDEX,
        errors,
    )
    require_contains(
        files["project_memory"],
        (
            "knowledge-skill-closed-loop-run-card.md",
            "optional `paishu-knowledge-pipeline`",
            "exactly `knowledge-base-architect -> structured-text-pipeline ->",
            "Markdown-First Knowledge Landing Governance",
        ),
        PROJECT_MEMORY,
        errors,
    )

    require_contains(
        files["project_rules"],
        (
            "Markdown-First Knowledge Landing",
            "00_知识源文件_SOURCE/",
            "10_知识文档_KB/",
            "20_治理索引_GOVERNANCE/",
            "validate_markdown_first_knowledge_assets.py",
        ),
        PROJECT_RULES,
        errors,
    )
    require_contains(
        files["markdown_standard"],
        (
            "KNOWLEDGE_INDEX.md",
            "SOURCE_INDEX.md",
            "VERSION_INDEX.md",
            "TAG_INDEX.md",
            "last_verified_at",
            "review_due_at",
            "effective_until",
            "Legacy And Migration Boundary",
        ),
        MARKDOWN_STANDARD,
        errors,
    )
    require_contains(
        files["root_marker"],
        ("**/10_知识文档_KB/**/*.md",),
        ROOT_MARKER,
        errors,
    )
    markdown_asset_validation: dict[str, object] = {}
    if MARKDOWN_VALIDATOR.is_file():
        completed = subprocess.run(
            [
                sys.executable,
                "-B",
                str(MARKDOWN_VALIDATOR),
                "--root",
                str(PROJECT / "knowledge-retrieval"),
                "--format",
                "json",
            ],
            cwd=PROJECT,
            capture_output=True,
            text=True,
            check=False,
        )
        try:
            parsed = json.loads(completed.stdout)
            markdown_asset_validation = parsed if isinstance(parsed, dict) else {}
        except json.JSONDecodeError:
            markdown_asset_validation = {}
        if completed.returncode != 0 or markdown_asset_validation.get("ok") is not True:
            errors.append("markdown_first_assets:validation_failed")
    else:
        errors.append("markdown_first_assets:validator_missing")

    pipeline_skill = files["pipeline_skill"]
    require_contains(
        pipeline_skill,
        (
            "Project-local lightweight orchestrator",
            "Delegate the domain work instead of duplicating it",
            "Never delete the legacy collection or source files",
            "Do not use it for deep course/article distillation",
        ),
        PIPELINE_SKILL,
        errors,
    )
    if re.search(r"required member|fourth required|deployment package member", pipeline_skill, re.IGNORECASE):
        errors.append("pipeline_skill:must_not_claim_required_package_membership")
    # Retired collection names are forbidden in executable instructions and the
    # agent prompt.  The implementation must retain the exact denylist values so
    # it can reject them at runtime; mentioning them there is safety logic, not
    # an active default.
    for label in ("pipeline_skill", "pipeline_openai"):
        text = files[label]
        for collection in RETIRED_COLLECTIONS:
            if collection in text:
                errors.append(f"{label}:retired_collection:{collection}")
    for collection in RETIRED_COLLECTIONS:
        if collection not in files["pipeline_script"]:
            errors.append(f"pipeline_script:missing_retired_denylist:{collection}")
    require_contains(
        files["pipeline_script"],
        ("resolve_collection", ".paishu-knowledge-root.json", "explicit collection does not match", "retired vector collection is forbidden"),
        PIPELINE_SCRIPT,
        errors,
    )
    require_contains(
        files["pipeline_test"],
        (
            "test_rejects_explicit_collection_mismatch",
            "test_rejects_retired_collection_in_marker",
            "test_rejects_multiple_sole_active_collections",
            "test_rejects_missing_registered_marker",
        ),
        PIPELINE_TEST,
        errors,
    )
    if "not promoted to" in files["research_system"] or "A3/A4 plan" in files["research_system"]:
        errors.append("research_system:stale_candidate_lifecycle")
    require_contains(
        files["research_system"],
        ("installed in Canonical Portable", "mirrored", "explicit-only", "support-only"),
        RESEARCH_SYSTEM,
        errors,
    )

    vector_skill = files["vector_skill"]
    require_contains(
        vector_skill,
        (
            "Run `paishu-kb health` before claiming the backend is available",
            "The service deduplicates unchanged files by content hash",
            "Read the returned source URI and metadata before relying on a result",
        ),
        VECTOR_SKILL,
        errors,
    )

    for name in THREE_SKILL_CHAIN + (OPTIONAL_COORDINATOR, COMPILED_SKILL_OWNER):
        if name not in run_card_compact:
            errors.append(f"run_card:missing_skill_name:{name}")

    result = {
        "ok": not errors,
        "validator": "knowledge-skill-closed-loop-v1",
        "checked_files": {
            key: str(path.relative_to(PROJECT))
            for key, path in {
                "run_card": RUN_CARD,
                "workflow": WORKFLOW,
                "knowledge_readme": KNOWLEDGE_README,
                "docs_readme": DOCS_README,
                "docs_index": DOCS_INDEX,
                "project_memory": PROJECT_MEMORY,
                "project_rules": PROJECT_RULES,
                "markdown_standard": MARKDOWN_STANDARD,
                "markdown_validator": MARKDOWN_VALIDATOR,
                "root_marker": ROOT_MARKER,
                "pipeline_skill": PIPELINE_SKILL,
                "pipeline_script": PIPELINE_SCRIPT,
                "pipeline_test": PIPELINE_TEST,
                "pipeline_openai": PIPELINE_OPENAI,
                "research_system": RESEARCH_SYSTEM,
                "vector_skill": VECTOR_SKILL,
            }.items()
        },
        "three_skill_chain": list(THREE_SKILL_CHAIN),
        "optional_coordinator": OPTIONAL_COORDINATOR,
        "compiled_skill_owner": COMPILED_SKILL_OWNER,
        "markdown_first_assets": markdown_asset_validation,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
