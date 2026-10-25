#!/usr/bin/env python3
"""Validate the A1 source contract for PAISHU Knowledge OS 2.0."""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path
import sys


PROJECT = Path(__file__).resolve().parents[1]
SERVICE = PROJECT / "services/paishu-vector-knowledge-service"
PORTABLE = PROJECT / "portable-runtime/.codex/skills"

FILES = {
    "architecture": PROJECT / "docs/knowledge/paishu-knowledge-os-2.0.md",
    "architect_skill": PORTABLE / "knowledge-base-architect/SKILL.md",
    "architect_contract": PORTABLE
    / "knowledge-base-architect/references/knowledge-os-2-contract.md",
    "parser_skill": PORTABLE / "structured-text-pipeline/SKILL.md",
    "retrieval_skill": PORTABLE / "paishu-vector-knowledge-service/SKILL.md",
    "core": SERVICE / "app/paishu_kb/knowledge_os.py",
    "api": SERVICE / "app/paishu_kb/main.py",
    "database": SERVICE / "app/paishu_kb/db.py",
    "cli": SERVICE / "app/paishu_kb/cli.py",
    "ingestion": SERVICE / "app/paishu_kb/ingestion.py",
    "migration": SERVICE / "migrations/003_knowledge_os_2.sql",
    "tests": SERVICE / "tests/test_knowledge_os.py",
    "db_tests": SERVICE / "tests/test_knowledge_os_db_contract.py",
    "api_tests": SERVICE / "tests/test_knowledge_os_api.py",
    "benchmark": SERVICE / "evals/knowledge-os-2-production-benchmark-v1.jsonl",
    "benchmark_contract": PROJECT / "docs/knowledge/knowledge-os-2-production-benchmark.md",
    "legacy_coverage": PROJECT / "docs/knowledge/knowledge-os-2-legacy-coverage.md",
    "legacy_queue": PROJECT / "docs/knowledge/knowledge-os-2-legacy-review-queue.json",
}

REQUIRED = {
    "architecture": (
        "PAISHU Knowledge OS 2.0",
        "paishu/knowledge-unit-v2",
        "paishu-context-pack/v1",
        "A1 source-ready",
        "A2 runtime-active",
    ),
    "architect_skill": ("version: v3.0", "fact", "judgment", "action"),
    "architect_contract": (
        "governed source",
        "retrieval projection",
        "execution authority",
    ),
    "parser_skill": ("paishu/knowledge-unit-v2", "source_span"),
    "retrieval_skill": (
        "version: v2.0",
        "paishu-context-pack/v1",
        "semantic-only request must fail honestly",
    ),
    "core": ("class QueryRoute", "def governance_rerank", "def build_context_pack"),
    "api": ("/v1/context/compile", "/v1/context/feedback", 'version="2.0.0"'),
    "database": (
        "retrieval_channels",
        "valid_from",
        "valid_until",
        "record_context_feedback",
    ),
    "cli": ('subparsers.add_parser("context"', '"--mode"', '"--knowledge-type"'),
    "ingestion": ("knowledge_types", "related_ids", "valid_from", "valid_until"),
    "migration": ("kb_documents_metadata_relationship_idx", "jsonb_ops"),
    "tests": ("test_auto_router", "test_embedding_fallback", "test_context_pack"),
    "db_tests": ("test_all_retrieval_channels", "requires a query embedding"),
    "api_tests": ("test_exact_route", "test_auto_hybrid", "test_explicit_semantic_failure"),
    "benchmark": ('"ground_truth_status":"pending_human_label"', '"metrics_status":"not_run"'),
    "benchmark_contract": ("at least 30 real-work questions", "not_run", "no network call"),
    "legacy_coverage": ("Manual-review records: 91", "Automatic backfill: forbidden"),
    "legacy_queue": ('"mutation_authority": false', '"automatic_backfill_allowed": false'),
}


def parser_skill_version_matches(text: str) -> bool:
    """Check the controlled plain frontmatter metadata version exactly."""
    frontmatter = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", text, re.S)
    if frontmatter is None:
        return False
    metadata = re.findall(
        r"^metadata:[ \t]*\r?\n((?:[ \t]+[^\n]*\n?)*)",
        frontmatter.group(1) + "\n", re.M,
    )
    if len(metadata) != 1:
        return False
    versions = re.findall(r"^  version:[ \t]*([^\r\n]*?)[ \t]*$", metadata[0], re.M)
    return versions == ["v3.0"]


def load_core():
    path = FILES["core"]
    # A private package namespace preserves actual relative imports without
    # importing or changing the application's installed paishu_kb namespace.
    package_name = "_paishu_knowledge_os_source_contract"
    for name in list(sys.modules):
        if name == package_name or name.startswith(package_name + "."):
            sys.modules.pop(name, None)
    package_path = path.parent / "__init__.py"
    package_spec = importlib.util.spec_from_file_location(
        package_name, package_path, submodule_search_locations=[str(path.parent)],
    )
    if package_spec is None or package_spec.loader is None:
        raise RuntimeError("cannot load Knowledge OS source package")
    package = importlib.util.module_from_spec(package_spec)
    sys.modules[package_name] = package
    package_spec.loader.exec_module(package)
    name = package_name + ".knowledge_os"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load Knowledge OS core module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    errors: list[str] = []
    for name, path in FILES.items():
        if not path.is_file():
            errors.append(f"missing:{path.relative_to(PROJECT)}")
            continue
        text = path.read_text(encoding="utf-8")
        if name == "parser_skill" and not parser_skill_version_matches(text):
            errors.append(f"{path.relative_to(PROJECT)}:invalid:metadata.version:expected:v3.0")
        for phrase in REQUIRED[name]:
            if phrase not in text:
                errors.append(f"{path.relative_to(PROJECT)}:missing:{phrase}")

    route_receipts: list[dict[str, object]] = []
    try:
        core = load_core()
        cases = (
            ("FAQ-0042", "exact", False),
            ("退款政策和售后 SOP 有什么关联？", "relationship", True),
            ("客户退款应该怎么处理", "hybrid", True),
        )
        for query, expected_mode, embedding in cases:
            route = core.route_query(query)
            route_receipts.append(route.to_dict())
            if route.resolved_mode != expected_mode:
                errors.append(f"route:{query}:expected:{expected_mode}:got:{route.resolved_mode}")
            if route.requires_embedding != embedding:
                errors.append(f"route:{query}:embedding_mismatch")
        fallback = core.route_without_semantic(
            core.route_query("客户退款应该怎么处理"), "embedding_unavailable"
        )
        if "semantic" in fallback.channels or "lexical" not in fallback.channels:
            errors.append("fallback:local_channel_contract_failed")
    except Exception as exc:  # Validator output must remain compact and deterministic.
        errors.append(f"core_contract_unavailable:{type(exc).__name__}:{exc}")

    try:
        benchmark_rows = [json.loads(line) for line in FILES["benchmark"].read_text(encoding="utf-8").splitlines() if line.strip()]
        if len(benchmark_rows) < 30:
            errors.append("benchmark:fewer_than_30_cases")
        if any(row.get("metrics_status") != "not_run" for row in benchmark_rows):
            errors.append("benchmark:unverified_metrics_claim")
        legacy_queue = json.loads(FILES["legacy_queue"].read_text(encoding="utf-8"))
        if legacy_queue.get("mutation_authority") is not False or legacy_queue.get("automatic_backfill_allowed") is not False:
            errors.append("legacy_queue:mutation_boundary_invalid")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"governance_assets_unavailable:{type(exc).__name__}")

    result = {
        "ok": not errors,
        "validator": "paishu-knowledge-os-2-source-v1",
        "state": "A1_source_ready" if not errors else "source_invalid",
        "runtime_active": None,
        "runtime_validation": "not_checked_by_source_validator",
        "checked_files": [str(path.relative_to(PROJECT)) for path in FILES.values()],
        "route_receipts": route_receipts,
        "a2_out_of_scope": [
            "portable_to_live_skill_mirror",
            "service_deploy",
            "database_migration_003",
            "provider_reindex",
            "current_rebuild_and_release",
        ],
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
