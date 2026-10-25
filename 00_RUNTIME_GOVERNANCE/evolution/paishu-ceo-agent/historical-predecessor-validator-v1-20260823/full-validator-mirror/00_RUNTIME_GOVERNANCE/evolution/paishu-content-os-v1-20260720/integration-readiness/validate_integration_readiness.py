#!/usr/bin/env python3
"""Read-only proof for the PAISHU Content OS vertical-to-engine call path."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


CONTRACT_SCHEMA = "paishu-content-os/vertical-engine-integration-v1"
PREVIEW_SCHEMA = "paishu-content-os/a3-integration-readiness-preview-v1"
STAGE_SCHEMA = "paishu-content-os/integration-stage-v1"
REGISTRY_SCHEMA = "paishu-content-vertical-registry/v1"
ENGINE_SKILL = "paishu-content-production-engine"
JOB_SCHEMA = "paishu-content-job/v1"
RESULT_SCHEMA = "paishu-content-engine-result/v1"
OWNER_MARKER_PREFIX = "PAISHU-CONTENT-OS-INTEGRATION:vertical:v1:"
ROUTER_MARKER = "PAISHU-CONTENT-OS-INTEGRATION:router:v1"
VERTICAL_ID = re.compile(r"[a-z0-9][a-z0-9.-]{2,95}")
OWNER_SKILL = re.compile(r"[a-z0-9][a-z0-9-]{2,95}")


class ReadinessError(RuntimeError):
    """Raised when the integration evidence is incomplete or stale."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ReadinessError(message)


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReadinessError(f"cannot read JSON {path}: {exc}") from exc


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def normalized_tree(path: Path) -> tuple[str, int]:
    rows: list[tuple[str, str]] = []
    for item in path.rglob("*"):
        if (
            item.is_file()
            and item.name != ".DS_Store"
            and "__pycache__" not in item.parts
            and item.suffix not in {".pyc", ".pyo"}
        ):
            rows.append((item.relative_to(path).as_posix(), hashlib.sha256(item.read_bytes()).hexdigest()))
    payload = "".join(f"{digest}  ./{relative}\n" for relative, digest in sorted(rows)).encode()
    return sha256_bytes(payload), len(rows)


def contract_path(candidate_root: Path) -> Path:
    return candidate_root / "contracts" / "vertical-engine-integration-v1.json"


def registry_path(candidate_root: Path) -> Path:
    return candidate_root / "generated" / "vertical-registry-v1.json"


def validate_vertical_pair(vertical_id: Any, owner: Any) -> tuple[str, str]:
    require(isinstance(vertical_id, str) and VERTICAL_ID.fullmatch(vertical_id) is not None, "unsafe vertical ID")
    require(isinstance(owner, str) and OWNER_SKILL.fullmatch(owner) is not None, "unsafe owner skill name")
    return vertical_id, owner


def confined_file(root: Path, relative: Path, label: str) -> Path:
    require(not relative.is_absolute() and ".." not in relative.parts, f"{label} path escapes the skills root")
    target = root / relative
    require(target.is_file() and not target.is_symlink(), f"{label} is unavailable or linked: {relative}")
    resolved_root = root.resolve()
    resolved = target.resolve()
    try:
        resolved.relative_to(resolved_root)
    except ValueError as exc:
        raise ReadinessError(f"{label} resolves outside the skills root: {relative}") from exc
    return target


def validate_semantic_contract(candidate_root: Path) -> dict[str, Any]:
    contract = load_json(contract_path(candidate_root))
    registry = load_json(registry_path(candidate_root))
    require(isinstance(contract, dict), "integration contract root must be an object")
    require(contract.get("schema_version") == CONTRACT_SCHEMA, "integration contract schema mismatch")
    require(registry.get("schema_version") == REGISTRY_SCHEMA, "vertical registry schema mismatch")
    require(contract.get("system") == registry.get("system") == "PAISHU Content OS", "system mismatch")
    require(contract.get("active_route") == registry.get("active_route") == "PAISHU Source Route", "route mismatch")
    require(contract.get("engine_skill") == registry.get("engine_candidate") == ENGINE_SKILL, "engine mismatch")
    require(contract.get("engine_job_schema") == JOB_SCHEMA, "job schema mismatch")
    require(contract.get("engine_result_schema") == RESULT_SCHEMA, "result schema mismatch")
    activation = contract.get("activation_contract")
    require(isinstance(activation, dict), "activation contract is missing")
    expected_activation = {
        "host_selects_primary_vertical_before_engine": True,
        "implicit_global_router": False,
        "runtime_skill_dispatch": False,
        "engine_is_support_only": True,
        "vertical_remains_single_final_owner": True,
    }
    for field, expected in expected_activation.items():
        require(activation.get(field) is expected, f"activation contract mismatch: {field}")
    require(
        activation.get("allowed_invocation_modes")
        == ["user-explicit-content-os", "host-controlled-support-after-primary-owner-selection"],
        "controlled invocation modes changed",
    )
    contract_verticals = contract.get("verticals", [])
    registry_verticals = registry.get("verticals", [])
    require(all(isinstance(item, dict) for item in contract_verticals), "integration vertical rows must be objects")
    require(all(isinstance(item, dict) for item in registry_verticals), "registry vertical rows must be objects")
    contract_pairs = [validate_vertical_pair(item.get("vertical_id"), item.get("owner_skill")) for item in contract_verticals]
    registry_pairs = [validate_vertical_pair(item.get("vertical_id"), item.get("owner_skill")) for item in registry_verticals]
    require(len(contract_pairs) == len(set(contract_pairs)) == 12, "integration contract requires 12 unique vertical-owner pairs")
    require(contract_pairs == registry_pairs, "integration contract does not exactly match the generated registry")
    closed_loop = contract.get("closed_loop")
    require(isinstance(closed_loop, list) and len(closed_loop) == 7, "closed loop must contain seven ordered stages")
    require(closed_loop[0] == "host-selects-one-registered-vertical-owner", "closed loop must start at the host router")
    require(closed_loop[-1] == "selected-vertical-emits-the-only-user-visible-final", "closed loop must return to the vertical")
    return contract


def owner_hook(vertical: dict[str, Any]) -> str:
    vertical_id = vertical["vertical_id"]
    owner = vertical["owner_skill"]
    return (
        f"\n\n## PAISHU Content OS controlled support hook\n\n"
        f"<!-- {OWNER_MARKER_PREFIX}{vertical_id} -->\n"
        f"This Skill is the single final owner for `{vertical_id}`. After the host has selected "
        f"`{owner}` as that owner, use `$paishu-content-production-engine` only for an explicit "
        f"PAISHU Content OS request or a host-controlled system-level support pass.\n\n"
        f"Compile `paishu-content-job/v1` with `vertical_id={vertical_id}`, "
        f"`primary_owner={owner}`, and `single_final_owner=true`. Accept only "
        f"`paishu-content-engine-result/v1` whose `primary_owner` and `return_to.owner_skill` "
        f"both equal `{owner}` and whose `engine_user_visible_final_allowed` is `false`. "
        f"This vertical validates the returned invariants and emits the only user-visible final.\n\n"
        f"Do not use registry presence as proof of invocation, do not let the engine select or "
        f"dispatch a vertical, and do not invoke the engine for simple one-off work that does not "
        f"meet the controlled support gate.\n"
    )


def router_hook(verticals: list[dict[str, Any]]) -> str:
    rows = "\n".join(f"| `{item['vertical_id']}` | `{item['owner_skill']}` |" for item in verticals)
    return (
        "\n\n## PAISHU Content OS controlled support routing\n\n"
        f"<!-- {ROUTER_MARKER} -->\n"
        "PAISHU Content OS is a support path inside `PAISHU Source Route`, not a global router. "
        "First select exactly one primary vertical through the normal routing table. Then include "
        "`$paishu-content-production-engine` only when the user explicitly requests PAISHU Content "
        "OS or the selected owner requests a host-controlled system-level pass. The host compiles "
        "`paishu-content-job/v1`; the engine returns `paishu-content-engine-result/v1`; the same "
        "vertical owner validates `return_to` and emits the only user-visible final. The engine "
        "never selects or dispatches a Skill.\n\n"
        "| Vertical ID | Single final owner |\n"
        "|---|---|\n"
        f"{rows}\n"
    )


def append_hook(text: str, hook: str, marker: str) -> str:
    require(marker not in text, f"integration marker already exists: {marker}")
    return text.rstrip() + hook + "\n"


def hook_is_complete(text: str, *, marker: str, vertical_id: str | None = None, owner: str | None = None) -> bool:
    required = [marker, ENGINE_SKILL, JOB_SCHEMA, RESULT_SCHEMA]
    if vertical_id is not None:
        required.append(vertical_id)
    if owner is not None:
        required.extend([owner, "engine_user_visible_final_allowed", "single final owner"])
    return all(token in text for token in required)


def router_relative_path(contract: dict[str, Any]) -> Path:
    value = contract.get("router_hook", {}).get("target_relative_path")
    require(isinstance(value, str) and value, "router relative path is missing")
    return Path(value)


def audit_current(candidate_root: Path, portable_skills_root: Path) -> dict[str, Any]:
    contract = validate_semantic_contract(candidate_root)
    missing: list[dict[str, str]] = []
    observed: list[dict[str, Any]] = []
    for vertical in contract["verticals"]:
        relative = Path(vertical["owner_skill"]) / "SKILL.md"
        target = confined_file(portable_skills_root, relative, "vertical target")
        text = target.read_text(encoding="utf-8")
        marker = OWNER_MARKER_PREFIX + vertical["vertical_id"]
        complete = owner_hook(vertical).strip() in text
        row = {
            "target_relative_path": relative.as_posix(),
            "target_sha256": sha256_file(target),
            "hook_complete": complete,
        }
        observed.append(row)
        if not complete:
            missing.append({"target_relative_path": relative.as_posix(), "missing": "vertical-engine-hook"})
    router_relative = router_relative_path(contract)
    router_target = confined_file(portable_skills_root, router_relative, "router target")
    router_text = router_target.read_text(encoding="utf-8")
    router_complete = router_hook(contract["verticals"]).strip() in router_text
    observed.append({
        "target_relative_path": router_relative.as_posix(),
        "target_sha256": sha256_file(router_target),
        "hook_complete": router_complete,
    })
    if not router_complete:
        missing.append({"target_relative_path": router_relative.as_posix(), "missing": "router-engine-hook"})
    tree_hash, file_count = normalized_tree(candidate_root)
    return {
        "schema_version": "paishu-content-os/current-integration-audit-v1",
        "ok": True,
        "finding_id": None if not missing else "A2I01_VERTICAL_ENGINE_CALL_PATH_UNPROVEN",
        "candidate_tree_sha256": tree_hash,
        "candidate_file_count": file_count,
        "vertical_count": 12,
        "required_existing_target_count": 13,
        "observed_targets": observed,
        "missing_hook_count": len(missing),
        "missing_hooks": missing,
        "current_closed_loop_ready": not missing,
        "registry_declaration_counted_as_invocation_evidence": False,
        "runtime_mutation_performed": False,
    }


def expected_target_rows(contract: dict[str, Any], portable_skills_root: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for vertical in contract["verticals"]:
        relative = Path(vertical["owner_skill"]) / "SKILL.md"
        target = confined_file(portable_skills_root, relative, "vertical target")
        before = target.read_text(encoding="utf-8")
        marker = OWNER_MARKER_PREFIX + vertical["vertical_id"]
        after = append_hook(before, owner_hook(vertical), marker)
        require(hook_is_complete(after, marker=marker, vertical_id=vertical["vertical_id"], owner=vertical["owner_skill"]), "rendered owner hook is incomplete")
        rows.append({
            "target_class": "vertical-owner-body",
            "vertical_id": vertical["vertical_id"],
            "owner_skill": vertical["owner_skill"],
            "target_relative_path": relative.as_posix(),
            "target_realpath": str(target.resolve()),
            "observed_pre_sha256": sha256_bytes(before.encode()),
            "preview_post_sha256": sha256_bytes(after.encode()),
            "operation": "append-exact-controlled-support-hook",
            "hook_sha256": sha256_bytes(owner_hook(vertical).encode()),
        })
    router_relative = router_relative_path(contract)
    router_target = confined_file(portable_skills_root, router_relative, "router target")
    before = router_target.read_text(encoding="utf-8")
    hook = router_hook(contract["verticals"])
    after = append_hook(before, hook, ROUTER_MARKER)
    require(
        hook_is_complete(after, marker=ROUTER_MARKER)
        and all(item["vertical_id"] in after and item["owner_skill"] in after for item in contract["verticals"]),
        "rendered router hook is incomplete",
    )
    rows.append({
        "target_class": "host-professional-router",
        "target_relative_path": router_relative.as_posix(),
        "target_realpath": str(router_target.resolve()),
        "observed_pre_sha256": sha256_bytes(before.encode()),
        "preview_post_sha256": sha256_bytes(after.encode()),
        "operation": "append-exact-controlled-support-router-hook",
        "hook_sha256": sha256_bytes(hook.encode()),
    })
    return rows


def preview_document(candidate_root: Path, portable_skills_root: Path) -> dict[str, Any]:
    contract = validate_semantic_contract(candidate_root)
    tree_hash, file_count = normalized_tree(candidate_root)
    engine_target = portable_skills_root / ENGINE_SKILL
    return {
        "schema_version": PREVIEW_SCHEMA,
        "preview_id": "PAISHU-CONTENT-OS-INTEGRATION-A3-READINESS-20260721-01",
        "state": "non-executable-readiness-preview",
        "action_class_if_requalified": "A3",
        "plan_digest": None,
        "approval_bound": False,
        "execution_allowed": False,
        "promotion_authority": False,
        "runtime_skill_dispatch": False,
        "source": {
            "candidate_path": str(candidate_root.resolve()),
            "candidate_tree_sha256": tree_hash,
            "candidate_file_count": file_count,
            "integration_contract_sha256": sha256_file(contract_path(candidate_root)),
        },
        "engine_target": {
            "target_realpath": str(engine_target.resolve()),
            "observed_pre_hash": "absent" if not engine_target.exists() else normalized_tree(engine_target)[0],
            "operation": "create-by-byte-exact-copy-only-after-fresh-review-and-a3-approval",
        },
        "integration_target_count": 13,
        "integration_targets": expected_target_rows(contract, portable_skills_root),
        "rendered_preview_contract_complete": True,
        "current_runtime_closed_loop": False,
        "required_negative_controls": copy.deepcopy(contract["negative_controls"]),
        "blocking_findings": [
            "B01_REPETITION_THRESHOLD_NOT_MET",
            "B05_CANONICAL_PORTABLE_AUDIT_FAILS_ON_20_PREEXISTING_MEMORY_DIFFS",
            "B09_EXACT_A3_TARGETS_AND_CURRENT_APPROVAL_NOT_BOUND",
            "B10_LIVE_AND_CURRENT_REMAIN_SEPARATE_A4_WORK",
            "B11_POST_INTEGRATION_CANDIDATE_REVIEW_REBIND_REQUIRED"
        ],
        "forbidden_now": [
            "No target in integration_targets may be edited.",
            "This preview must not be hashed into a plan digest or treated as approval.",
            "Portable, Live, Current, routers, existing owners, manifests and memories remain unchanged."
        ]
    }


def validate_preview(preview: dict[str, Any], candidate_root: Path, portable_skills_root: Path) -> dict[str, Any]:
    require(isinstance(preview, dict) and preview.get("schema_version") == PREVIEW_SCHEMA, "preview schema mismatch")
    require(preview.get("state") == "non-executable-readiness-preview", "preview state is executable or unknown")
    require(preview.get("action_class_if_requalified") == "A3", "future action class mismatch")
    require(preview.get("plan_digest") is None, "readiness preview must not have a plan digest")
    require(preview.get("approval_bound") is False, "readiness preview must not bind approval")
    require(preview.get("execution_allowed") is False, "readiness preview must be non-executable")
    require(preview.get("promotion_authority") is False, "readiness preview must not grant promotion authority")
    require(preview.get("runtime_skill_dispatch") is False, "engine dispatch must remain disabled")
    expected = preview_document(candidate_root, portable_skills_root)
    require(preview == expected, "preview payload drifted from deterministic rendering")
    audit = audit_current(candidate_root, portable_skills_root)
    require(audit["current_closed_loop_ready"] is False, "current runtime unexpectedly changed; regenerate the preview")
    require(audit["missing_hook_count"] == 13, "partial current integration requires a fresh reviewed preview")
    return {
        "schema_version": "paishu-content-os/integration-readiness-validation-v1",
        "ok": True,
        "preview_id": preview["preview_id"],
        "semantic_contract_valid": True,
        "exact_vertical_owner_pairs": 12,
        "exact_existing_integration_targets": 13,
        "current_missing_hooks": 13,
        "current_closed_loop_ready": False,
        "rendered_preview_contract_complete": True,
        "plan_digest": None,
        "approval_bound": False,
        "execution_allowed": False,
        "runtime_mutation_performed": False,
    }


def expected_stage_manifest(candidate_root: Path, portable_skills_root: Path) -> dict[str, Any]:
    preview = preview_document(candidate_root, portable_skills_root)
    return {
        "schema_version": STAGE_SCHEMA,
        "state": "a2-local-staging-only",
        "candidate_tree_sha256": preview["source"]["candidate_tree_sha256"],
        "integration_contract_sha256": preview["source"]["integration_contract_sha256"],
        "target_count": preview["integration_target_count"],
        "targets": copy.deepcopy(preview["integration_targets"]),
        "portable_modified": False,
        "live_modified": False,
        "current_modified": False,
        "promotion_authority": False,
    }


def audit_stage(candidate_root: Path, portable_skills_root: Path, stage_root: Path) -> dict[str, Any]:
    require(stage_root.is_dir() and not stage_root.is_symlink(), "integration stage root is unavailable or linked")
    expected_manifest = expected_stage_manifest(candidate_root, portable_skills_root)
    manifest_path = confined_file(stage_root, Path("stage-manifest.json"), "stage manifest")
    manifest = load_json(manifest_path)
    require(manifest == expected_manifest, "integration stage manifest drifted")

    expected_files = {"stage-manifest.json"}
    observed: list[dict[str, Any]] = []
    contract = validate_semantic_contract(candidate_root)
    verticals = {item["vertical_id"]: item for item in contract["verticals"]}
    for row in expected_manifest["targets"]:
        relative = Path(row["target_relative_path"])
        expected_files.add(relative.as_posix())
        target = confined_file(stage_root, relative, "staged integration target")
        actual_hash = sha256_file(target)
        require(actual_hash == row["preview_post_sha256"], f"staged target hash drifted: {relative}")
        text = target.read_text(encoding="utf-8")
        if row["target_class"] == "vertical-owner-body":
            vertical = verticals[row["vertical_id"]]
            require(owner_hook(vertical).strip() in text, f"staged vertical hook is incomplete: {relative}")
        else:
            require(router_hook(contract["verticals"]).strip() in text, "staged router hook is incomplete")
        observed.append({
            "target_relative_path": relative.as_posix(),
            "sha256": actual_hash,
            "hook_complete": True,
        })

    actual_files = {
        item.relative_to(stage_root).as_posix()
        for item in stage_root.rglob("*")
        if item.is_file() and "__pycache__" not in item.parts and item.suffix not in {".pyc", ".pyo"}
    }
    require(actual_files == expected_files, "integration stage contains missing or unexpected files")
    return {
        "schema_version": "paishu-content-os/integration-stage-audit-v1",
        "ok": True,
        "stage_root": str(stage_root.resolve()),
        "candidate_tree_sha256": expected_manifest["candidate_tree_sha256"],
        "target_count": len(observed),
        "vertical_hook_count": sum(1 for row in expected_manifest["targets"] if row["target_class"] == "vertical-owner-body"),
        "router_hook_count": sum(1 for row in expected_manifest["targets"] if row["target_class"] == "host-professional-router"),
        "staged_integration_ready": True,
        "current_runtime_closed_loop": False,
        "observed_targets": observed,
        "portable_modified": False,
        "live_modified": False,
        "current_modified": False,
        "promotion_authority": False,
    }


def verify_runtime(candidate_root: Path, portable_skills_root: Path) -> dict[str, Any]:
    audit = audit_current(candidate_root, portable_skills_root)
    require(audit["missing_hook_count"] == 0, "runtime integration hooks are incomplete")
    require(audit["current_closed_loop_ready"] is True, "runtime integration is not closed")
    return {
        "schema_version": "paishu-content-os/runtime-integration-verification-v1",
        "ok": True,
        "candidate_tree_sha256": audit["candidate_tree_sha256"],
        "vertical_hook_count": 12,
        "router_hook_count": 1,
        "current_closed_loop_ready": True,
        "runtime_skill_dispatch": False,
    }


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--candidate-root", required=True)
    root.add_argument("--portable-skills-root", required=True)
    commands = root.add_subparsers(dest="command", required=True)
    commands.add_parser("audit-current")
    commands.add_parser("render-preview")
    validate = commands.add_parser("validate-preview")
    validate.add_argument("--preview", required=True)
    stage = commands.add_parser("audit-stage")
    stage.add_argument("--stage-root", required=True)
    commands.add_parser("verify-runtime")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    candidate_root = Path(args.candidate_root).resolve()
    portable_skills_root = Path(args.portable_skills_root).resolve()
    try:
        if args.command == "audit-current":
            result = audit_current(candidate_root, portable_skills_root)
        elif args.command == "render-preview":
            result = preview_document(candidate_root, portable_skills_root)
        elif args.command == "validate-preview":
            result = validate_preview(load_json(Path(args.preview).resolve()), candidate_root, portable_skills_root)
        elif args.command == "audit-stage":
            result = audit_stage(candidate_root, portable_skills_root, Path(args.stage_root).resolve())
        else:
            result = verify_runtime(candidate_root, portable_skills_root)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (OSError, UnicodeError, ReadinessError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
