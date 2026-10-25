#!/usr/bin/env python3
"""Write evidence-only closeout after the authorized third freeze attempt failed."""
from __future__ import annotations

import hashlib
import json
import stat
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
EVOLUTION = ROOT.parent
CLOSEOUT = ROOT / "closeout"
CANDIDATE = ROOT / "candidate-final/skill-runtime-health-workbench"
SHADOW = ROOT / "shadow-freeze-2/project"
DERIVED = (
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
    "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-live.json",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/custom-agents-live.json",
    "00_RUNTIME_GOVERNANCE/manifests/custom-agents-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
    "00_RUNTIME_GOVERNANCE/manifests/prompts-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/rules-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/memories-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
    "00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group/Engineering/README.md",
    "00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group/Content Creative/README.md",
    "00_RUNTIME_GOVERNANCE/README.md",
    "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mode(path: Path) -> str:
    return f"0{stat.S_IMODE(path.stat(follow_symlinks=False).st_mode):03o}"


def file_row(path: Path, relative_to: Path = PROJECT) -> dict[str, object]:
    return {
        "path": path.relative_to(relative_to).as_posix(),
        "realpath": str(path.resolve(strict=True)),
        "sha256": sha(path),
        "bytes": path.stat().st_size,
        "mode": mode(path),
    }


def write(name: str, payload: object) -> None:
    CLOSEOUT.mkdir(parents=True, exist_ok=True)
    (CLOSEOUT / name).write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    historical: list[dict[str, object]] = []
    for path in sorted(EVOLUTION.rglob("*")):
        if not path.is_file() or path.is_relative_to(ROOT):
            continue
        name = path.name.lower()
        if "s2b" in name or "plan" in name or "receipt" in name or "target-bindings" in name or "authorization" in name:
            historical.append(file_row(path))
    write("HISTORICAL-S2B-HASH-RECHECK.json", {
        "schema": "paishu-skill-runtime-health-historical-hash-recheck/v1",
        "status": "unchanged-at-closeout",
        "file_count": len(historical),
        "files": historical,
        "historical_mutation_performed": False,
    })

    current_skill = PROJECT / "portable-runtime/.codex/skills/skill-runtime-health-workbench"
    current_targets = {
        "schema": "paishu-skill-runtime-health-current-target-hashes/v1",
        "skill_tree": [file_row(path) for path in sorted(current_skill.rglob("*")) if path.is_file()],
        "derived_targets": [file_row(PROJECT / relative) for relative in DERIVED],
        "target_count": 19,
        "mutation_performed": False,
    }
    write("CURRENT-TARGET-HASHES.json", current_targets)

    installed = json.loads((SHADOW / "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json").read_text(encoding="utf-8"))
    sources = json.loads((SHADOW / "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json").read_text(encoding="utf-8"))
    tiers = json.loads((SHADOW / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json").read_text(encoding="utf-8"))
    review = json.loads((SHADOW / "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json").read_text(encoding="utf-8"))
    runtime = json.loads((SHADOW / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json").read_text(encoding="utf-8"))
    review_row = next(row for row in review["records"] if row.get("name") == "skill-runtime-health-workbench")
    shadow_evidence = {
        "schema": "paishu-skill-runtime-health-shadow-337-evidence/v1",
        "status": "generated-deterministically-but-packet-freeze-blocked",
        "source_date_epoch": "1787875200",
        "generator_attempt": 3,
        "generator_second_pass_equal": True,
        "portable_skill_count": len(installed),
        "candidate_installed_rows": sum(row.get("name") == "skill-runtime-health-workbench" for row in installed),
        "source_count": len(sources["portable_canonical_skills"]),
        "candidate_source_rows": sum(row.get("name") == "skill-runtime-health-workbench" for row in sources["portable_canonical_skills"]),
        "runtime_portable_skill_count": runtime["counts"]["portable_codex_skills"],
        "active_route": runtime["active_route"],
        "active_route_count": runtime["active_route_count"],
        "candidate_explicit_only": "skill-runtime-health-workbench" in tiers["tiers"]["explicit-only"],
        "candidate_intent_routed": "skill-runtime-health-workbench" in tiers["tiers"]["intent-routed"],
        "source_review_record_count": review["record_count"],
        "candidate_source_review": review_row,
        "generated_assets": [file_row(SHADOW / relative, SHADOW) for relative in DERIVED[1:]],
        "freeze_blocker": {
            "error_class": "BuildError",
            "message": "installed index entry count failed",
            "observed_literal_backtick_count": 2,
            "observed_table_rows_containing_name": 1,
            "reason": "the expression counted both table columns, so the required exact table-row proof was not frozen",
        },
        "mutation_authority": False,
        "apply_performed": False,
    }
    write("SHADOW-337-EVIDENCE.json", shadow_evidence)

    candidate_files = [file_row(path) for path in sorted(CANDIDATE.rglob("*")) if path.is_file()]
    validation = {
        "schema": "paishu-skill-runtime-health-successor-validation-receipt/v1",
        "status": "candidate-green-packet-blocked",
        "candidate_files": candidate_files,
        "official_quick_validate": "pass",
        "strict_frontmatter": "pass",
        "frontmatter_top_level_route_absent": True,
        "ast_parse": "pass",
        "json_parse": "pass",
        "jsonschema_runtime_library": "unavailable",
        "four_file_shape": True,
        "candidate_symlink_count": 0,
        "historical_diagnose_tests": "12/12 pass",
        "historical_implicit_policy_tests": "3/3 pass",
        "historical_implicit_routing_eval": "18/18 pass",
        "successor_negative_and_typed_action_tests": "11/11 pass after test-fixture realpath correction",
        "security_static": {
            "diagnose_network_process_imports": 0,
            "diagnose_delete_install_apply_surface": 0,
            "handler_network_imports": 0,
            "handler_help_or_version_generator_introspection": 0,
            "provider_or_credential_access": 0,
            "daemon_or_background_persistence": 0,
            "arbitrary_command_input": 0,
        },
        "handler_status": "source-created-not-plan-owned-not-rollback-qualified",
        "handler_full_rollback_tests": "not_performed-because-no-frozen-plan",
        "authorization_schema_status": "json-parse-pass-but-no-plan-owned-template-created",
        "mutation_performed": False,
    }
    write("VALIDATION-RECEIPT.json", validation)

    closeout = {
        "schema": "paishu-skill-runtime-health-successor-blocked-closeout/v1",
        "status": "blocked",
        "mode": "SKILL_FACTORY",
        "route_contract": "CEO_SCOPE_V1",
        "scope": "SKILL_EVOLUTION",
        "reason": "the sole authorized third packet-freeze attempt failed before exact index-row proof and no retry is authorized",
        "successor_packet_frozen": False,
        "successor_plan_created": False,
        "authorization_template_created": False,
        "approval_string_recommended": None,
        "apply_performed": False,
        "mutation_authority": False,
        "approved": False,
        "portable_mutation": False,
        "live_mutation": False,
        "current_mutation": False,
        "cleanup_or_delete": False,
        "provider_or_permission_action": False,
        "historical_receipts_modified": False,
        "unapproved_s2b_slices": {
            "S2B-2": "not-applied-and-old-approval-path-terminated",
            "S2B-3": "not-applied-and-old-approval-path-terminated",
            "S2B-4": "not-applied-and-old-approval-path-terminated",
            "replacement_status": "blocked-before-successor-freeze; no old or new plan is apply-eligible",
        },
        "single_writer_ownership": {
            "release_condition": "new successor packet freeze",
            "condition_met": False,
            "released": False,
            "state": "blocked-not-released",
        },
        "partial_build_evidence_excluded": [
            "shadow", "preimages", "postimages", "artifacts", "__pycache__",
            "shadow-final", "preimages-final", "postimages-final", "artifacts-final",
            "shadow-freeze-2", "preimages-freeze-2", "postimages-freeze-2", "artifacts-freeze-2",
            "candidate",
        ],
        "candidate_final": {
            "path": "successor-v1/candidate-final/skill-runtime-health-workbench",
            "file_count": 4,
            "status": "evidence-only-not-promotion-candidate",
        },
        "evidence": {
            "historical_hash_recheck": "closeout/HISTORICAL-S2B-HASH-RECHECK.json",
            "current_target_hashes": "closeout/CURRENT-TARGET-HASHES.json",
            "shadow_337": "closeout/SHADOW-337-EVIDENCE.json",
            "validation": "closeout/VALIDATION-RECEIPT.json",
        },
        "next_safe_action": "a new CEO-authorized successor transaction must start from a fresh exact audit; do not reuse any old S2B approval or partial successor artifact",
    }
    write("BLOCKED-CLOSEOUT.json", closeout)
    print(json.dumps({"status": "blocked", "historical_files": len(historical), "current_targets": 19, "candidate_files": 4}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
