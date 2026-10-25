#!/usr/bin/env python3
"""Validate PAISHU application-delivery schemas and bound evidence instances."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
CONTRACT_ROOT = PROJECT / "00_RUNTIME_GOVERNANCE/contracts/application-delivery"
SCHEMAS = {
    "profile": CONTRACT_ROOT / "project-execution-profile-v1.schema.json",
    "evidence": CONTRACT_ROOT / "app-delivery-evidence-v1.schema.json",
    "protected": CONTRACT_ROOT / "protected-assets-manifest-v1.schema.json",
}
EXPECTED_IDS = {
    "profile": "paishu://schemas/project-execution-profile-v1",
    "evidence": "paishu://schemas/app-delivery-evidence-v1",
    "protected": "paishu://schemas/protected-assets-manifest-v1",
}
EXPECTED_VERSIONS = {
    "profile": "paishu/project-execution-profile-v1",
    "evidence": "paishu/app-delivery-evidence-v1",
    "protected": "paishu/protected-assets-manifest-v1",
}
SHA256 = re.compile(r"^sha256:[0-9a-f]{64}$")
ENV_NAME = re.compile(r"^[A-Z][A-Z0-9_]*$")
ENV_BINDING_FIELDS = {"name", "source", "required", "sensitivity", "description"}
ENV_SOURCES = {"process-env", "host-injected", "secret-manager-reference", "runtime-generated", "config-reference"}
ENV_SENSITIVITIES = {"public", "non-secret", "secret-reference"}
TOP_LEVEL_FIELDS = {
    "profile": {
        "schema_version", "profile_id", "project_root", "source_sha256",
        "participants", "lifecycle", "environment_bindings",
        "protected_assets_manifest", "mutation_authority", "created_at",
        "updated_at",
    },
    "evidence": {
        "schema_version", "evidence_id", "profile_id", "profile_sha256",
        "source_snapshot", "dev_render", "build_render",
        "baseline_divergence", "source_changed_after_build",
        "evidence_status", "mutation_authority", "validated_at",
    },
    "protected": {
        "schema_version", "manifest_id", "project_root", "source_sha256",
        "protected_assets", "required_mounts", "required_config_markers",
        "allowed_edit_scope", "deletion_policy", "validation_command",
        "mutation_authority", "updated_at",
    },
}
FORBIDDEN_PLATFORM_MARKERS = (
    "/workspace",
    "0.0.0.0:8080",
    "127.0.0.1:8081",
    "Grok",
    "Vercel",
    "TanStack",
    "XAI_API_KEY",
)


def load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"not-object:{path}")
    return payload


def validate_schema_documents() -> list[str]:
    errors: list[str] = []
    required_fields = {
        "profile": {
            "schema_version", "profile_id", "project_root", "source_sha256",
            "participants", "lifecycle", "protected_assets_manifest",
            "mutation_authority",
        },
        "evidence": {
            "schema_version", "evidence_id", "profile_id", "profile_sha256",
            "source_snapshot", "dev_render", "build_render",
            "baseline_divergence", "source_changed_after_build",
            "evidence_status", "mutation_authority",
        },
        "protected": {
            "schema_version", "manifest_id", "project_root", "source_sha256",
            "protected_assets", "required_mounts", "required_config_markers",
            "allowed_edit_scope", "deletion_policy", "validation_command",
            "mutation_authority",
        },
    }
    for name, path in SCHEMAS.items():
        try:
            schema = load_json(path)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            errors.append(f"schema-unreadable:{name}:{exc}")
            continue
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            errors.append(f"schema-draft-invalid:{name}")
        if schema.get("$id") != EXPECTED_IDS[name]:
            errors.append(f"schema-id-invalid:{name}")
        if schema.get("additionalProperties") is not False:
            errors.append(f"schema-open-object:{name}")
        if set(schema.get("required", [])) != required_fields[name]:
            errors.append(f"schema-required-fields-invalid:{name}")
        version = schema.get("properties", {}).get("schema_version", {}).get("const")
        if version != EXPECTED_VERSIONS[name]:
            errors.append(f"schema-version-invalid:{name}")
        if schema.get("properties", {}).get("mutation_authority", {}).get("const") is not False:
            errors.append(f"schema-mutation-authority-invalid:{name}")
        raw = path.read_text(encoding="utf-8")
        for marker in FORBIDDEN_PLATFORM_MARKERS:
            if marker in raw:
                errors.append(f"schema-platform-specific:{name}:{marker}")
    return errors


def require_fields(payload: dict[str, Any], fields: tuple[str, ...], prefix: str) -> list[str]:
    return [f"{prefix}-missing:{field}" for field in fields if field not in payload]


def reject_unknown_fields(payload: dict[str, Any], kind: str) -> list[str]:
    unknown = sorted(set(payload) - TOP_LEVEL_FIELDS[kind])
    return [f"{kind}-unknown-fields:{','.join(unknown)}"] if unknown else []


def valid_sha(value: object) -> bool:
    return isinstance(value, str) and bool(SHA256.fullmatch(value))


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def normalized_root(raw: object, document_path: Path) -> Path | None:
    if not isinstance(raw, str) or not raw:
        return None
    root = Path(raw)
    if not root.is_absolute():
        root = document_path.resolve().parent / root
    return root.resolve()


def validate_profile(payload: dict[str, Any]) -> list[str]:
    errors = reject_unknown_fields(payload, "profile")
    errors.extend(require_fields(
        payload,
        ("schema_version", "profile_id", "project_root", "source_sha256", "participants", "lifecycle", "protected_assets_manifest", "mutation_authority"),
        "profile",
    ))
    if payload.get("schema_version") != EXPECTED_VERSIONS["profile"]:
        errors.append("profile-schema-version-invalid")
    if not valid_sha(payload.get("source_sha256")):
        errors.append("profile-source-sha256-invalid")
    if payload.get("mutation_authority") is not False:
        errors.append("profile-mutation-authority-invalid")
    participants = payload.get("participants")
    if not isinstance(participants, dict):
        errors.append("profile-participants-invalid")
    else:
        errors.extend(require_fields(participants, ("user_access_surface", "agent_execution_surface", "user_visible_delivery_surface", "verification_owner", "unavailable_user_actions", "platform_permission_required"), "participants"))
    lifecycle = payload.get("lifecycle")
    if not isinstance(lifecycle, dict):
        errors.append("profile-lifecycle-invalid")
    else:
        errors.extend(require_fields(lifecycle, ("entrypoint", "working_directory", "start_argv", "health_probe", "idempotent", "non_blocking", "recovery_triggers", "secret_policy"), "lifecycle"))
        if lifecycle.get("idempotent") is not True:
            errors.append("profile-lifecycle-not-idempotent")
        if lifecycle.get("non_blocking") is not True:
            errors.append("profile-lifecycle-blocking")
        if lifecycle.get("secret_policy") != "no-secrets-in-profile-or-entrypoint":
            errors.append("profile-secret-policy-invalid")
    manifest = payload.get("protected_assets_manifest")
    if not isinstance(manifest, dict) or not valid_sha(manifest.get("sha256")):
        errors.append("profile-protected-manifest-binding-invalid")
    bindings = payload.get("environment_bindings", [])
    if not isinstance(bindings, list):
        errors.append("profile-environment-bindings-must-be-reference-list")
    else:
        seen_names: set[str] = set()
        for index, binding in enumerate(bindings):
            prefix = f"profile-environment-binding:{index}"
            if not isinstance(binding, dict):
                errors.append(f"{prefix}:invalid")
                continue
            unexpected = sorted(set(binding) - ENV_BINDING_FIELDS)
            if unexpected:
                errors.append(f"{prefix}:literal-or-unknown-fields:{','.join(unexpected)}")
            errors.extend(require_fields(binding, ("name", "source", "required", "sensitivity"), prefix))
            name = binding.get("name")
            if not isinstance(name, str) or not ENV_NAME.fullmatch(name):
                errors.append(f"{prefix}:name-invalid")
            elif name in seen_names:
                errors.append(f"{prefix}:duplicate-name")
            else:
                seen_names.add(name)
            if binding.get("source") not in ENV_SOURCES:
                errors.append(f"{prefix}:source-invalid")
            if not isinstance(binding.get("required"), bool):
                errors.append(f"{prefix}:required-invalid")
            if binding.get("sensitivity") not in ENV_SENSITIVITIES:
                errors.append(f"{prefix}:sensitivity-invalid")
    return errors


def validate_viewport(viewport: object, prefix: str, passed: bool) -> list[str]:
    if not isinstance(viewport, dict):
        return [f"{prefix}-invalid"]
    errors = require_fields(viewport, ("width", "height", "visible_content", "blank_page", "horizontal_overflow", "console_errors", "resource_errors", "screenshot_path", "screenshot_sha256"), prefix)
    if not valid_sha(viewport.get("screenshot_sha256")):
        errors.append(f"{prefix}-screenshot-sha256-invalid")
    if passed:
        if viewport.get("visible_content") is not True:
            errors.append(f"{prefix}-visible-content-missing")
        if viewport.get("blank_page") is not False:
            errors.append(f"{prefix}-blank-page")
        if viewport.get("horizontal_overflow") is not False:
            errors.append(f"{prefix}-horizontal-overflow")
        if viewport.get("console_errors") != []:
            errors.append(f"{prefix}-console-errors")
        if viewport.get("resource_errors") != []:
            errors.append(f"{prefix}-resource-errors")
    return errors


def validate_render_surface(surface: object, prefix: str, source_sha: object, passed: bool) -> list[str]:
    if not isinstance(surface, dict):
        return [f"{prefix}-invalid"]
    errors = require_fields(surface, ("artifact_sha256", "source_sha256", "desktop", "mobile"), prefix)
    if not valid_sha(surface.get("artifact_sha256")):
        errors.append(f"{prefix}-artifact-sha256-invalid")
    if surface.get("source_sha256") != source_sha:
        errors.append(f"{prefix}-source-binding-drift")
    errors.extend(validate_viewport(surface.get("desktop"), f"{prefix}-desktop", passed))
    errors.extend(validate_viewport(surface.get("mobile"), f"{prefix}-mobile", passed))
    return errors


def validate_evidence(payload: dict[str, Any]) -> list[str]:
    errors = reject_unknown_fields(payload, "evidence")
    errors.extend(require_fields(payload, ("schema_version", "evidence_id", "profile_id", "profile_sha256", "source_snapshot", "dev_render", "build_render", "baseline_divergence", "source_changed_after_build", "evidence_status", "mutation_authority"), "evidence"))
    if payload.get("schema_version") != EXPECTED_VERSIONS["evidence"]:
        errors.append("evidence-schema-version-invalid")
    if not valid_sha(payload.get("profile_sha256")):
        errors.append("evidence-profile-sha256-invalid")
    if payload.get("mutation_authority") is not False:
        errors.append("evidence-mutation-authority-invalid")
    status = payload.get("evidence_status")
    changed = payload.get("source_changed_after_build")
    if changed is True and status != "invalidated":
        errors.append("evidence-source-changed-must-invalidate")
    if changed is False and status == "invalidated":
        errors.append("evidence-invalidated-without-source-change")
    passed = status == "passed"
    snapshot = payload.get("source_snapshot")
    source_sha = snapshot.get("sha256") if isinstance(snapshot, dict) else None
    if not valid_sha(source_sha):
        errors.append("evidence-source-snapshot-invalid")
    errors.extend(validate_render_surface(payload.get("dev_render"), "dev-render", source_sha, passed))
    errors.extend(validate_render_surface(payload.get("build_render"), "build-render", source_sha, passed))
    baseline = payload.get("baseline_divergence")
    if not isinstance(baseline, dict):
        errors.append("evidence-baseline-invalid")
    elif passed:
        if baseline.get("diverges") is not False or baseline.get("reasons") != []:
            errors.append("evidence-passed-with-baseline-divergence")
        if not valid_sha(baseline.get("baseline_evidence_sha256")):
            errors.append("evidence-baseline-sha256-invalid")
    return errors


def validate_protected(payload: dict[str, Any]) -> list[str]:
    errors = reject_unknown_fields(payload, "protected")
    errors.extend(require_fields(payload, ("schema_version", "manifest_id", "project_root", "source_sha256", "protected_assets", "required_mounts", "required_config_markers", "allowed_edit_scope", "deletion_policy", "validation_command", "mutation_authority"), "protected"))
    if payload.get("schema_version") != EXPECTED_VERSIONS["protected"]:
        errors.append("protected-schema-version-invalid")
    if not valid_sha(payload.get("source_sha256")):
        errors.append("protected-source-sha256-invalid")
    if payload.get("mutation_authority") is not False:
        errors.append("protected-mutation-authority-invalid")
    if payload.get("deletion_policy") not in {"deny", "exact-plan-bound-only"}:
        errors.append("protected-deletion-policy-invalid")
    assets = payload.get("protected_assets")
    if not isinstance(assets, list) or not assets:
        errors.append("protected-assets-empty")
    command = payload.get("validation_command")
    if not isinstance(command, dict) or not isinstance(command.get("argv"), list) or not command.get("argv"):
        errors.append("protected-validation-command-invalid")
    return errors


def validate_cross_bindings(
    profile: dict[str, Any],
    evidence: dict[str, Any],
    protected: dict[str, Any],
    profile_path: Path,
    protected_path: Path,
) -> list[str]:
    errors: list[str] = []
    actual_profile_sha = file_sha256(profile_path)
    actual_protected_sha = file_sha256(protected_path)
    if evidence.get("profile_sha256") != actual_profile_sha:
        errors.append("cross-binding-evidence-profile-sha256-mismatch")
    if evidence.get("profile_id") != profile.get("profile_id"):
        errors.append("cross-binding-profile-id-mismatch")
    snapshot = evidence.get("source_snapshot")
    evidence_source_sha = snapshot.get("sha256") if isinstance(snapshot, dict) else None
    source_hashes = {
        profile.get("source_sha256"),
        protected.get("source_sha256"),
        evidence_source_sha,
    }
    if len(source_hashes) != 1 or not valid_sha(evidence_source_sha):
        errors.append("cross-binding-source-sha256-mismatch")
    manifest = profile.get("protected_assets_manifest")
    if not isinstance(manifest, dict):
        errors.append("cross-binding-protected-manifest-missing")
        return errors
    if manifest.get("sha256") != actual_protected_sha:
        errors.append("cross-binding-protected-manifest-sha256-mismatch")

    profile_root = normalized_root(profile.get("project_root"), profile_path)
    protected_root = normalized_root(protected.get("project_root"), protected_path)
    if profile_root is None or protected_root is None or profile_root != protected_root:
        errors.append("cross-binding-project-root-mismatch")
    declared = manifest.get("path")
    if not isinstance(declared, str) or not declared:
        errors.append("cross-binding-protected-manifest-path-invalid")
        return errors
    declared_path = Path(declared)
    if declared_path.is_absolute():
        resolved_declared = declared_path.resolve()
    elif profile_root is not None:
        resolved_declared = (profile_root / declared_path).resolve()
    else:
        errors.append("cross-binding-protected-manifest-path-unresolved")
        return errors
    if profile_root is not None and not resolved_declared.is_relative_to(profile_root):
        errors.append("cross-binding-protected-manifest-path-escapes-project")
    if resolved_declared != protected_path.resolve():
        errors.append("cross-binding-protected-manifest-path-mismatch")
    return errors


def validate_current_source_binding(evidence: dict[str, Any], current_source_sha256: str) -> list[str]:
    if not valid_sha(current_source_sha256):
        return ["current-source-sha256-invalid"]
    snapshot = evidence.get("source_snapshot")
    snapshot_sha = snapshot.get("sha256") if isinstance(snapshot, dict) else None
    if not valid_sha(snapshot_sha):
        return ["current-source-snapshot-sha256-invalid"]
    actual_changed = current_source_sha256 != snapshot_sha
    declared_changed = evidence.get("source_changed_after_build")
    errors: list[str] = []
    if declared_changed is not actual_changed:
        errors.append("current-source-change-flag-mismatch")
    if actual_changed and evidence.get("evidence_status") != "invalidated":
        errors.append("current-source-change-requires-invalidated-status")
    if not actual_changed and evidence.get("evidence_status") == "invalidated":
        errors.append("current-source-unchanged-but-status-invalidated")
    return errors


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--profile", type=Path)
    result.add_argument("--evidence", type=Path)
    result.add_argument("--protected-assets", type=Path)
    result.add_argument("--current-source-sha256")
    return result


def main() -> None:
    args = parser().parse_args()
    errors = validate_schema_documents()
    loaded: dict[str, dict[str, Any]] = {}
    validators = (
        ("profile", args.profile, validate_profile),
        ("evidence", args.evidence, validate_evidence),
        ("protected", args.protected_assets, validate_protected),
    )
    for name, path, validator in validators:
        if path is None:
            continue
        try:
            loaded[name] = load_json(path)
            errors.extend(validator(loaded[name]))
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            errors.append(f"instance-unreadable:{path}:{exc}")
    if all(key in loaded for key in ("profile", "evidence", "protected")):
        errors.extend(
            validate_cross_bindings(
                loaded["profile"],
                loaded["evidence"],
                loaded["protected"],
                args.profile,
                args.protected_assets,
            )
        )
    if args.current_source_sha256 is not None:
        evidence = loaded.get("evidence")
        if evidence is None:
            errors.append("current-source-sha256-requires-evidence")
        else:
            errors.extend(validate_current_source_binding(evidence, args.current_source_sha256))
    report = {
        "schema_version": "paishu/app-delivery-contract-validation-v1",
        "ok": not errors,
        "schema_count": len(SCHEMAS),
        "errors": errors,
        "mutation_authority": False,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
