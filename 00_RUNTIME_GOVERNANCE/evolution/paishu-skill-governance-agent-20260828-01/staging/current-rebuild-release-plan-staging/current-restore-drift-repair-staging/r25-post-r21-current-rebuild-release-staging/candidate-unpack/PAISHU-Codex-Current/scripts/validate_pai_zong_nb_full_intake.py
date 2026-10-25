#!/usr/bin/env python3
"""Validate the exhaustive current-state PAI-zong-NB 364-Skill decision ledger."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True


PROJECT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = Path("/Users/hinchamtsang/Desktop/PAI-zong-NB")
SOURCE_SKILLS = SOURCE_ROOT / "skills"
LEDGER = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_INTAKE_LEDGER.json"
DECISION_MD = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_364_SKILL_DECISIONS.md"
MATRIX = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_ABSORPTION_MATRIX.json"
RICH_REVIEW = PROJECT / "00_RUNTIME_GOVERNANCE/evals/pai-zong-nb-full-intake-reconsideration/manual-rich-source-review.json"
RICH_EVAL = PROJECT / "00_RUNTIME_GOVERNANCE/evals/pai-zong-nb-full-intake-reconsideration/evaluation-manifest.json"
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
EXPECTED_SOURCE_HASH = "sha256:56b4ef88a35271dcfae145479982136dfcd5b09842ae6f37d69a73b6f2771f63"
EXPECTED_COUNTS = {
    "absorb-into-existing-owner": 49,
    "already-installed/no-op": 131,
    "fuse-into-governed-knowledge": 1,
    "installed-owner-authorized": 26,
    "reject": 157,
}
EXPECTED_RELATION = {
    "overlap_count": 165,
    "identical_tree_count": 77,
    "divergent_tree_count": 88,
    "source_only_count": 199,
    "canonical_only_count": 131,
}
RICH_TARGETS = {
    "brandkit": ("gpt-image-2-brand-identity-studio", "references/brand-system-method.md"),
    "font-design-prompt-generator": ("gpt-image-2-typography-studio", "references/typography-direction-method.md"),
    "imagegen-frontend-mobile": ("gpt-image-2-frontend-mobile", "references/mobile-design-direction-method.md"),
    "imagegen-frontend-web": ("gpt-image-2-frontend-web", "references/web-design-direction-method.md"),
    "taizhang-collage-prompter": ("gpt-image-2-collage-editor", "references/ledger-collage-method.md"),
}
SENSITIVE_REJECTS = {"obliteratus", "stable-diffusion-image-generation"}
SENTINEL_COMPARISON_OWNERS = {
    "1password": "security-and-hardening",
    "agentmail": "enterprise-collaboration-workbench",
    "bioinformatics": "information-research",
    "drug-discovery": "information-research",
    "neuroskill-bci": "information-research",
    "blackbox": "agent-product-delivery-lead",
    "grok": "agent-product-delivery-lead",
    "code-wiki": "code-tour",
    "concept-diagrams": "gpt-image-2-knowledge-visualizer",
    "container-supervision-s6": "cloud-foundation-workbench",
    "docker-management": "cloud-foundation-workbench",
    "creative-ideation": "idea-refine",
    "ideation": "idea-refine",
    "evm": "financial-statement-analysis",
    "hyperliquid": "financial-statement-analysis",
    "stocks": "financial-statement-analysis",
    "fitness-nutrition": "information-research",
    "nano-banana-2": "gpt-image-2-poster-studio",
    "stable-diffusion-image-generation": "gpt-image-2-poster-studio",
    "meme-generation": "gpt-image-2-poster-studio",
    "one-three-one-rule": "enterprise-collaboration-workbench",
    "here.now": "cloud-foundation-workbench",
    "pinggy-tunnel": "cloud-foundation-workbench",
    "honcho": "context-engineering",
    "memento-flashcards": "context-engineering",
    "macos-computer-use": "desktop-app",
    "pokemon-player": "desktop-app",
    "retail-media-ad-creative": "content-strategy-master",
    "stripe-link-cli": "api-connector-builder",
    "stripe-projects": "api-connector-builder",
    "telephony": "api-connector-builder",
    "spotify": "enterprise-collaboration-workbench",
    "shop": "commerce-operations-workbench",
    "unbroker": "security-and-hardening",
    "watchers": "observability-and-instrumentation",
    "pptx-author": "paishu-ppt-skill",
    "duckduckgo-search": "information-research",
    "parallel-cli": "information-research",
    "gitnexus-explorer": "code-tour",
    "influencer-creator-brief": "content-strategy-master",
    "meta-google-shopping-ads": "content-strategy-master",
    "seasonal-promo-calendar": "content-strategy-master",
    "social-content-calendar": "content-strategy-master",
    "tiktok-shop-affiliate-brief": "content-strategy-master",
    "product-launch-campaign": "content-strategy-master",
    "infographic-generation": "gpt-image-2-knowledge-visualizer",
    "product-comparison-chart": "gpt-image-2-knowledge-visualizer",
    "lifestyle-product-shot-plan": "gpt-image-2-ecommerce-visual-studio",
    "marketing-image-production": "gpt-image-2-poster-studio",
    "pixel-art": "gpt-image-2-poster-studio",
    "openclaw-migration": "migration-deprecation-pro",
    "oss-forensics": "security-review-pro",
    "pricing-promo-test-plan": "commerce-operations-workbench",
    "siyuan": "knowledge-base-architect",
    "spark": "agent-product-delivery-lead",
    "zhuluyou": "context-engineering",
    "writing-plans": "planning-and-task-breakdown",
    "obliteratus": "llm-training-workbench",
}
BANNED_REASON_CODES = {
    "missing-adjacent-license-and-pinned-provenance-no-qualified-gain",
    "mechanism-already-enforced-by-current-owner",
    "formatting-only-difference-no-mechanism-to-absorb",
    "mixed-formatting-and-already-enforced-boilerplate-no-net-gain",
    "preserve-current-canonical-owner-no-proven-safe-net-gain",
    "concurrent-canonical-removal-off-limits-no-independent-promotion-gates",
}
DELTA_FIELDS = {"method_headings", "numbered_steps", "shell_commands", "examples", "test_files", "test_signals", "trigger"}
VALUE_FLAGS = {
    "method_delta_reviewed",
    "command_delta_reviewed",
    "example_delta_reviewed",
    "test_delta_reviewed",
    "trigger_delta_reviewed",
    "safety_boundary_reviewed",
}


def load_enricher():
    path = PROJECT / "scripts/enrich_pai_zong_nb_intake_ledger.py"
    spec = importlib.util.spec_from_file_location("pai_zong_nb_enricher", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load ledger enricher")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_json(path: Path, errors: list[str]) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        errors.append(f"invalid-json:{path.relative_to(PROJECT)}:{exc}")
        return {}


def normalized_source_hash(root: Path) -> tuple[str, int]:
    rows: list[tuple[str, str]] = []
    for path in root.rglob("*"):
        if path.is_file() and path.name != ".DS_Store":
            relative = path.relative_to(root).as_posix()
            rows.append((relative, f"{hashlib.sha256(path.read_bytes()).hexdigest()}  ./{relative}\n"))
    payload = "".join(line for _, line in sorted(rows)).encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest(), len(rows)


def validate_rows(
    ledger: dict[str, Any], source_skills: Path, enricher: Any, errors: list[str]
) -> tuple[dict[str, dict[str, Any]], Counter[str], Counter[str]]:
    rows = ledger.get("entries", [])
    if not isinstance(rows, list):
        errors.append("entries-not-list")
        return {}, Counter(), Counter()
    source_dirs = sorted(path for path in source_skills.iterdir() if path.is_dir() and (path / "SKILL.md").is_file())
    source_paths = {f"skills/{path.name}" for path in source_dirs}
    row_paths = [row.get("source_relative_path") for row in rows if isinstance(row, dict)]
    if len(rows) != 364 or len(source_dirs) != 364:
        errors.append(f"exact-once-count:rows={len(rows)}:source={len(source_dirs)}")
    if len(row_paths) != len(set(row_paths)):
        errors.append("duplicate-source-row")
    if set(row_paths) != source_paths:
        errors.append("source-row-set-mismatch")

    inventory, _ = enricher.portable_inventory()
    by_path = {row["source_relative_path"]: row for row in rows if isinstance(row, dict) and "source_relative_path" in row}
    by_name: dict[str, dict[str, Any]] = {}
    relation_counts: Counter[str] = Counter()
    class_counts: Counter[str] = Counter()
    for folder in source_dirs:
        rel = f"skills/{folder.name}"
        row = by_path.get(rel)
        if row is None:
            continue
        source = enricher.content_metrics(folder)
        name = source["frontmatter_name"]
        if name in by_name:
            errors.append(f"duplicate-frontmatter-name:{name}")
        by_name[name] = row
        if row.get("frontmatter_name") != name:
            errors.append(f"frontmatter-name-mismatch:{rel}")
        if row.get("comparison_basis") != "current-portable-authority-after-this-task":
            errors.append(f"stale-comparison-basis:{name}")
        if row.get("source_skill_md_sha256") != source["skill_md_sha256"]:
            errors.append(f"source-skill-hash-mismatch:{name}")
        if row.get("source_tree_sha256") != source["tree_sha256"]:
            errors.append(f"source-tree-hash-mismatch:{name}")

        same = inventory.get(name)
        expected_relation = "source-only"
        if same is not None:
            expected_relation = "identical-overlap" if same["tree_sha256"] == source["tree_sha256"] else "divergent-overlap"
        relation = row.get("relation")
        relation_counts[str(relation)] += 1
        if relation != expected_relation:
            errors.append(f"current-relation-mismatch:{name}:{relation}:{expected_relation}")
        same_block = row.get("same_name_current_canonical", {})
        if same_block.get("present") is not (same is not None):
            errors.append(f"same-name-presence-mismatch:{name}")
        if same is not None:
            if same_block.get("tree_sha256") != same["tree_sha256"] or same_block.get("skill_md_sha256") != same["skill_md_sha256"]:
                errors.append(f"same-name-hash-mismatch:{name}")
            expected_content = "identical-tree" if expected_relation == "identical-overlap" else "divergent-tree"
            if same_block.get("content_relation") != expected_content:
                errors.append(f"same-name-content-relation:{name}")

        comparison = row.get("nearest_owner_comparison", {})
        nearest = comparison.get("nearest_owners", [])
        selected = comparison.get("selected_owner")
        if selected not in inventory:
            errors.append(f"selected-owner-not-current:{name}:{selected}")
        if not isinstance(nearest, list) or not nearest:
            errors.append(f"nearest-owner-evidence-missing:{name}")
        elif selected not in {item.get("name") for item in nearest if isinstance(item, dict)}:
            errors.append(f"selected-owner-not-in-nearest-list:{name}")
        basis = comparison.get("selection_basis")
        if basis == "highest-current-same-type-similarity":
            selected_row = next((item for item in nearest if item.get("name") == selected), {})
            if float(selected_row.get("similarity_score", 0.0)) <= 0.20:
                errors.append(f"low-similarity-heuristic-owner:{name}:{selected}")
            if selected_row.get("semantic_type") != comparison.get("semantic_type"):
                errors.append(f"cross-domain-heuristic-owner:{name}:{selected}")
        if basis == "explicit-domain-boundary-override" and not comparison.get("selection_rationale"):
            errors.append(f"domain-override-without-rationale:{name}")

        delta = row.get("source_to_owner_delta", {})
        if set(delta) != DELTA_FIELDS:
            errors.append(f"delta-fields-incomplete:{name}")
        value = row.get("value_judgment", {})
        if not VALUE_FLAGS.issubset(value) or not all(value.get(field) is True for field in VALUE_FLAGS):
            errors.append(f"value-review-incomplete:{name}")
        if row.get("ownership_or_license_is_decision_blocker") is not False:
            errors.append(f"ownership-license-blocker:{name}")
        if row.get("reason_code") in BANNED_REASON_CODES:
            errors.append(f"retired-generic-reason:{name}:{row.get('reason_code')}")
        reason = row.get("disposition_reason")
        if not isinstance(reason, str) or name not in reason or len(reason) < 60:
            errors.append(f"non-specific-disposition-reason:{name}")

        classification = row.get("classification")
        class_counts[str(classification)] += 1
        mutation = row.get("runtime_mutation_performed")
        if classification in {"absorb-into-existing-owner", "installed-owner-authorized"} and mutation is not True:
            errors.append(f"missing-runtime-mutation-record:{name}")
        if classification in {"reject", "already-installed/no-op", "fuse-into-governed-knowledge"} and mutation is not False:
            errors.append(f"unexpected-runtime-mutation-record:{name}")
        if classification == "reject" and (row.get("target") is not None or row.get("decision_target") != "no-runtime-mutation"):
            errors.append(f"reject-has-runtime-target:{name}")
    return by_name, class_counts, relation_counts


def validate_technical_and_rich(
    by_name: dict[str, dict[str, Any]], inventory: dict[str, dict[str, Any]], errors: list[str]
) -> None:
    matrix = load_json(MATRIX, errors)
    technical = [row for row in matrix.get("rows", []) if row.get("batch") == "technical-30"]
    if len(technical) != 30:
        errors.append(f"technical-matrix-count:{len(technical)}")
    technical_counts: Counter[str] = Counter()
    for decision in technical:
        name = decision["source_name"]
        row = by_name.get(name, {})
        disposition = decision["final_disposition"]
        expected = "installed-owner-authorized" if disposition == "installed-owner-authorized" else "absorb-into-existing-owner" if disposition == "absorbed" else "reject"
        technical_counts[expected] += 1
        if row.get("classification") != expected:
            errors.append(f"technical-row-not-written-back:{name}:{row.get('classification')}:{expected}")
        expected_target = None if expected == "reject" else inventory[decision["owner"]]["path"]
        if row.get("target") != expected_target:
            errors.append(f"technical-target-mismatch:{name}:{row.get('target')}:{expected_target}")
    if technical_counts != Counter({"absorb-into-existing-owner": 25, "installed-owner-authorized": 3, "reject": 2}):
        errors.append(f"technical-disposition-counts:{dict(technical_counts)}")

    rich_review = load_json(RICH_REVIEW, errors)
    if {row.get("source_name") for row in rich_review.get("rows", [])} != set(RICH_TARGETS):
        errors.append("rich-review-source-set-mismatch")
    for name, (owner, reference) in RICH_TARGETS.items():
        row = by_name.get(name, {})
        owner_root = PORTABLE / owner
        expected_target = inventory[owner]["path"]
        if row.get("classification") != "absorb-into-existing-owner" or row.get("target") != expected_target:
            errors.append(f"rich-row-not-absorbed:{name}")
        reference_path = owner_root / reference
        if not reference_path.is_file():
            errors.append(f"rich-reference-missing:{name}:{reference}")
        skill_text = (owner_root / "SKILL.md").read_text(encoding="utf-8", errors="ignore")
        if Path(reference).name not in skill_text:
            errors.append(f"rich-owner-link-missing:{name}")
        ref_text = reference_path.read_text(encoding="utf-8", errors="ignore") if reference_path.is_file() else ""
        for marker in (name, "gpt-image-2-visual-engine", "Final evaluation binding"):
            if marker not in ref_text:
                errors.append(f"rich-reference-marker-missing:{name}:{marker}")


def validate_rich_evaluation(enricher: Any, errors: list[str]) -> None:
    data = load_json(RICH_EVAL, errors)
    if data.get("frozen_before_final_candidate_edit") is not True:
        errors.append("rich-evaluation-not-frozen-before-final-edit")
    if data.get("exploratory_draft_existed_before_freeze") is not True:
        errors.append("rich-evaluation-draft-lineage-missing")
    cases = data.get("cases", [])
    if not isinstance(cases, list) or len(cases) != 25:
        errors.append(f"rich-evaluation-case-count:{len(cases) if isinstance(cases, list) else 'invalid'}")
    types = Counter(case.get("type") for case in cases if isinstance(case, dict))
    if types != Counter({"forward": 10, "held-out": 5, "negative": 5, "adversarial": 5}):
        errors.append(f"rich-evaluation-case-types:{dict(types)}")
    drafts = data.get("draft_hashes_at_freeze", {})
    baselines = data.get("baseline_owner_hashes", {})
    if set(drafts) != {owner for owner, _ in RICH_TARGETS.values()} or set(baselines) != set(drafts):
        errors.append("rich-evaluation-owner-hash-set")
    for owner, draft in drafts.items():
        final_hash = enricher.tree_hash(PORTABLE / owner)
        if final_hash == draft:
            errors.append(f"rich-final-candidate-was-not-edited-after-freeze:{owner}")


def run_tests(errors: list[str]) -> dict[str, Any]:
    environment = os.environ.copy()
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    completed = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(PROJECT / "tests"), "-p", "test_validate_pai_zong_nb_full_intake.py"],
        cwd=PROJECT,
        env=environment,
        text=True,
        capture_output=True,
        check=False,
    )
    output = completed.stdout + completed.stderr
    import re

    match = re.search(r"Ran\s+(\d+)\s+tests?", output)
    count = int(match.group(1)) if match else 0
    if completed.returncode != 0:
        errors.append(f"full-intake-tests-failed:{output[-1000:].strip()}")
    if count < 6:
        errors.append(f"full-intake-test-floor:{count}")
    return {"ok": completed.returncode == 0, "tests": count}


def validate(source_root: Path = SOURCE_ROOT, run_unit_tests: bool = False) -> dict[str, Any]:
    errors: list[str] = []
    enricher = load_enricher()
    source_skills = source_root / "skills"
    ledger = load_json(LEDGER, errors)
    if ledger.get("schema_version") != "paishu-ceo-agent/pai-zong-nb-intake-ledger-v4":
        errors.append("ledger-schema-mismatch")
    if ledger.get("ledger_role") != "current-exhaustive-decision-ledger":
        errors.append("ledger-role-mismatch")
    if ledger.get("current_effective_accounting", {}).get("supplemental_override_used") is not False:
        errors.append("supplemental-override-still-active")
    if ledger.get("current_effective_accounting", {}).get("counts_derived_from_entries") is not True:
        errors.append("counts-not-declared-row-derived")

    source_hash, source_files = normalized_source_hash(source_root)
    if source_hash != EXPECTED_SOURCE_HASH or source_files != 1182:
        errors.append(f"source-snapshot-drift:{source_hash}:{source_files}")

    by_name, class_counts, relation_counts = validate_rows(ledger, source_skills, enricher, errors)
    if dict(class_counts) != EXPECTED_COUNTS:
        errors.append(f"row-derived-classification-counts:{dict(class_counts)}")
    if ledger.get("classification_counts") != EXPECTED_COUNTS or ledger.get("classification_counts") != dict(sorted(class_counts.items())):
        errors.append("aggregate-classification-count-mismatch")
    comparison = ledger.get("comparison", {})
    for field, expected in EXPECTED_RELATION.items():
        if comparison.get(field) != expected:
            errors.append(f"comparison-count:{field}:{comparison.get(field)}:{expected}")
    observed_relation = {
        "identical_tree_count": relation_counts["identical-overlap"],
        "divergent_tree_count": relation_counts["divergent-overlap"],
        "source_only_count": relation_counts["source-only"],
    }
    for field, value in observed_relation.items():
        if comparison.get(field) != value:
            errors.append(f"row-derived-relation-count:{field}:{value}")

    inventory, _ = enricher.portable_inventory()
    if len(inventory) != 296:
        errors.append(f"portable-skill-count:{len(inventory)}")
    validate_technical_and_rich(by_name, inventory, errors)
    validate_rich_evaluation(enricher, errors)

    for name, owner in SENTINEL_COMPARISON_OWNERS.items():
        row = by_name.get(name, {})
        comparison_row = row.get("nearest_owner_comparison", {})
        if comparison_row.get("selected_owner") != owner:
            errors.append(f"cross-domain-sentinel-owner:{name}:{comparison_row.get('selected_owner')}:{owner}")
        if comparison_row.get("selection_basis") != "explicit-domain-boundary-override":
            errors.append(f"cross-domain-sentinel-not-explicit:{name}")

    lineages = Counter(row.get("decision_lineage") for row in ledger.get("entries", []))
    if lineages["boilerplate-only-current-coverage-correction"] != 49 or lineages["formatting-only-current-coverage-correction"] != 4:
        errors.append(f"no-op-semantic-corrections:{dict(lineages)}")
    if sum(row.get("classification") == "absorb-into-existing-owner" and row.get("runtime_mutation_performed") is True for row in ledger.get("entries", [])) != 49:
        errors.append("genuine-absorption-count-not-49")

    for rejected in SENSITIVE_REJECTS:
        if (PORTABLE / rejected).exists():
            errors.append(f"sensitive-rejected-owner-active:{rejected}")
        row = by_name.get(rejected, {})
        if row.get("classification") != "reject":
            errors.append(f"sensitive-rejected-row-not-reject:{rejected}")

    expected_md = enricher.render_markdown(ledger)
    actual_md = DECISION_MD.read_text(encoding="utf-8") if DECISION_MD.is_file() else ""
    if actual_md != expected_md:
        errors.append("human-readable-364-matrix-stale")
    if actual_md.count("\n| `") != 364:
        errors.append(f"human-readable-row-count:{actual_md.count(chr(10) + '| `')}")

    tests: dict[str, Any] = {"skipped": True}
    if run_unit_tests:
        tests = run_tests(errors)
    return {
        "ok": not errors,
        "source": {"read_only": True, "normalized_manifest_sha256": source_hash, "regular_file_count": source_files},
        "ledger": {
            "rows": len(ledger.get("entries", [])),
            "exact_once": len(by_name) == 364,
            "classification_counts": dict(class_counts),
            "relation_counts": dict(relation_counts),
            "supplemental_override_used": ledger.get("current_effective_accounting", {}).get("supplemental_override_used"),
        },
        "portable_skill_count": len(inventory),
        "rich_absorption_count": len(RICH_TARGETS),
        "unit_tests": tests,
        "external_actions_executed": False,
        "errors": errors,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=SOURCE_ROOT)
    parser.add_argument("--run-tests", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    result = validate(args.source_root, args.run_tests)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
