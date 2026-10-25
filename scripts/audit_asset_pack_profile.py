#!/usr/bin/env python3
"""Verify the privacy boundary and archive integrity of a profile-based asset pack."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tomllib
import zipfile
from pathlib import Path

from colleague_rights import approved_paishu_content


IGNORED_PARTS = {".DS_Store", "__MACOSX", ".git", "__pycache__"}
FORBIDDEN_COLLEAGUE_BRAND_MARKERS = {
    "PAISHU": re.compile(r"PAISHU", re.I),
    "SHENLAN": re.compile(r"SHENLAN", re.I),
}
FORBIDDEN_COLLEAGUE_IDENTITY_MARKERS = {
    "PAI总": re.compile(r"PAI\s*总", re.I),
    "PAI-zong": re.compile(r"PAI-zong", re.I),
    "刘亦菲": re.compile(r"刘亦菲"),
    "local-user": re.compile(r"hinchamtsang", re.I),
    "local-workspace": re.compile(r"/Users/[^/]+/GPT Codex", re.I),
}
SECRET_MARKERS = {
    "private-key": re.compile(r"-----BEGIN (RSA |DSA |EC |OPENSSH |)PRIVATE KEY-----", re.I),
    "hardcoded-api-key": re.compile(
        r"(api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret)\s*[:=]\s*['\"][A-Za-z0-9_./+=-]{20,}['\"]",
        re.I,
    ),
    "browser-profile": re.compile(r"(Chrome|Chromium|Firefox|Safari).{0,80}(Cookies|Login Data|Session Storage)", re.I),
}
COLLEAGUE_FORBIDDEN_PATH_PARTS = {
    ".ai_project.md",
    "knowledge-retrieval",
    "memory_staging",
    "overlays",
}
COLLEAGUE_FORBIDDEN_MEMORY_NAMES = {
    "MEMORY.md",
    "memory_summary.md",
    "raw_memories.md",
    "rollout_summaries",
    "extensions",
}
README_REQUIREMENTS = (
    "--dry-run",
    "--apply",
    "paishu-ceo-agent",
    "ceo_scope_v1",
    "global audit",
)
DAILY_REQUIRED_SCOPES = {
    "project",
    "portable-codex-skills",
    "portable-codex-memories",
    "portable-custom-agents",
    "portable-agent-skills",
}
DAILY_REQUIRED_CATEGORIES = {
    "skills",
    "rules-and-prompts",
    "memories",
    "user-preferences-persona-overlay",
    "custom-agents",
    "agent-skills",
    "project-governance-knowledge",
    "migration-validation",
}
DAILY_FORBIDDEN_PARTS = {".git", ".system", "__pycache__", ".pytest_cache"}
SELF_DESCRIBING_AUDIT_FILES = {
    "scripts/audit_asset_pack_profile.py",
    "docs/release/commercial-pack-marker-policy.json",
    "docs/release/commercial-pack-content-audit.md",
}
COLLEAGUE_VECTOR_KIT_REQUIRED_FILES = (
    "INSTALL-macOS.sh",
    "INGEST-KNOWLEDGE.sh",
    "INSTALL-Windows.ps1",
    "INGEST-KNOWLEDGE.ps1",
    "README.md",
    "BUILD-METADATA.txt",
    "CHECKSUMS.sha256",
    "service-source/pyproject.toml",
    "service-source/scripts/install_local_service.sh",
    "skills/knowledge-base-architect/SKILL.md",
    "skills/structured-text-pipeline/SKILL.md",
    "skills/paihang-vector-knowledge-service/SKILL.md",
)
COLLEAGUE_VECTOR_KIT_FORBIDDEN_PARTS = {
    ".env",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    "data",
    "build",
}
COLLEAGUE_FRAMEWORK_REQUIRED_FILES = (
    "README.md",
    "RUN-FIRST.md",
    "CHECKSUMS.sha256",
    "agents/template-registry.json",
    "agents/templates/agent-definition-template.toml",
    "agents/templates/agent-runtime-template.md",
    "runtime-memory-template/README.md",
    "runtime-memory-template/MEMORY.md",
    "runtime-memory-template/PROFILE.md",
    "runtime-memory-template/WORKING_STYLE.md",
    "runtime-memory-template/DECISIONS.md",
    "knowledge-root-template/README.md",
    "governance-template/AGENTS.template.md",
    "governance-template/agent-routing-policy.template.md",
    "governance-template/local-knowledge-base-workflow.template.md",
    "rules/README.md",
    "rules/visual-layout-rules.md",
    "rules/content-file-output-rules.md",
)
COLLEAGUE_FRAMEWORK_REQUIRED_AGENT_KEYS = {
    "ceo",
    "cto",
    "cfo",
    "cio",
    "coo",
    "cro",
    "cmo",
    "cdo",
    "cco",
    "cbo",
    "cno",
    "cqo",
    "cgo",
    "cleaner",
    "content-design",
    "fde",
}
COLLEAGUE_FRAMEWORK_FORBIDDEN_PARTS = {
    ".env",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    "portable-runtime",
    ".codex",
    ".agents",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def should_include(path: Path) -> bool:
    return not any(part in IGNORED_PARTS or part.startswith("._") for part in path.parts)


def directory_inventory(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): sha256_file(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and should_include(path.relative_to(root))
    }


def tree_fingerprint(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if not path.is_file() or not should_include(path.relative_to(root)):
            continue
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(sha256_file(path).encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def custom_agent_contract_errors(root: Path) -> list[str]:
    errors: list[str] = []
    definitions = sorted(path for path in root.glob("*.toml") if path.is_file()) if root.is_dir() else []
    if not root.is_dir():
        return ["root-missing"]
    if not definitions:
        return ["definitions-missing"]

    names: list[str] = []
    for path in definitions:
        try:
            payload = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
            errors.append(f"{path.name}:invalid-toml")
            continue
        for field in ("name", "description", "developer_instructions"):
            value = payload.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{path.name}:{field}")
        name = payload.get("name")
        if isinstance(name, str) and name.strip():
            names.append(name.strip())
        nicknames = payload.get("nickname_candidates")
        if nicknames is not None and (
            not isinstance(nicknames, list)
            or not nicknames
            or any(
                not isinstance(value, str)
                or re.fullmatch(r"[A-Za-z0-9 _-]+", value) is None
                for value in nicknames
            )
            or len(nicknames) != len(set(nicknames))
        ):
            errors.append(f"{path.name}:nickname-candidates")
    duplicate_names = sorted(name for name in set(names) if names.count(name) > 1)
    errors.extend(f"duplicate-name:{name}" for name in duplicate_names)
    return errors


def archive_inventory(archive: Path, payload_name: str) -> tuple[dict[str, str], list[str]]:
    inventory: dict[str, str] = {}
    entries: list[str] = []
    prefix = f"{payload_name}/"
    with zipfile.ZipFile(archive) as handle:
        for item in handle.infolist():
            name = item.filename
            entries.append(name)
            if item.is_dir() or not name.startswith(prefix):
                continue
            relative = name[len(prefix) :]
            if not relative or not should_include(Path(relative)):
                continue
            digest = hashlib.sha256()
            with handle.open(item) as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            inventory[relative] = digest.hexdigest()
    return inventory, entries


def checksum_ok(archive: Path, checksum: Path) -> bool:
    if not archive.is_file() or not checksum.is_file():
        return False
    line = next((line.strip() for line in checksum.read_text(encoding="utf-8").splitlines() if line.strip()), "")
    fields = line.split()
    return len(fields) >= 2 and fields[-1].lstrip("*") == archive.name and fields[0].lower() == sha256_file(archive)


def text_content(path: Path) -> str | None:
    try:
        raw = path.read_bytes()
    except OSError:
        return None
    if b"\0" in raw:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def find_pattern_hits(payload: Path, patterns: dict[str, re.Pattern[str]], *, ignore_audit_policy: bool = False) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for path in sorted(payload.rglob("*")):
        relative = path.relative_to(payload)
        if not should_include(relative):
            continue
        path_text = relative.as_posix()
        if ignore_audit_policy and any(
            path_text == policy or path_text.endswith(f"/{policy}")
            for policy in SELF_DESCRIBING_AUDIT_FILES
        ):
            continue
        for marker, pattern in patterns.items():
            if pattern.search(path_text):
                findings.append({"file": path_text, "rule": f"path-{marker}"})
        if not path.is_file():
            continue
        content = text_content(path)
        if content is None:
            continue
        for marker, pattern in patterns.items():
            if pattern.search(content):
                findings.append({"file": path_text, "rule": f"content-{marker}"})
    return findings


def has_forbidden_colleague_path(payload: Path) -> bool:
    for path in payload.rglob("*"):
        relative = path.relative_to(payload)
        if not should_include(relative):
            continue
        parts = set(relative.parts)
        if parts & COLLEAGUE_FORBIDDEN_PATH_PARTS:
            return True
        if "docs" in parts and ({"memory", "maintenance"} & parts or relative.name in {"roadmap.md", "project-structure.md"}):
            return True
    return False


def has_forbidden_vector_kit_state(root: Path) -> bool:
    if not root.is_dir():
        return True
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if any(part in COLLEAGUE_VECTOR_KIT_FORBIDDEN_PARTS for part in relative.parts):
            return True
        if any(part.startswith(".env.") for part in relative.parts):
            return True
        if path.name.endswith((".pyc", ".pyo", ".egg-info")):
            return True
    return False


def expected_checksum_inventory(root: Path, checksum_name: str = "CHECKSUMS.sha256") -> dict[str, str]:
    checksum_path = root / checksum_name
    result: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path == checksum_path:
            continue
        relative = path.relative_to(root)
        if not should_include(relative):
            continue
        result[relative.as_posix()] = sha256_file(path)
    return result


def colleague_framework_contract_ok(root: Path) -> bool:
    if not root.is_dir():
        return False
    if not all((root / relative).is_file() for relative in COLLEAGUE_FRAMEWORK_REQUIRED_FILES):
        return False
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if any(part in COLLEAGUE_FRAMEWORK_FORBIDDEN_PARTS for part in relative.parts):
            return False
        if path.name.endswith((".pyc", ".pyo", ".egg-info")):
            return False
    registry = read_json(root / "agents/template-registry.json")
    agents = registry.get("agents")
    if not isinstance(agents, list):
        return False
    keys = {
        str(agent.get("key"))
        for agent in agents
        if isinstance(agent, dict) and isinstance(agent.get("key"), str)
    }
    if (
        registry.get("schema") != "colleague-full-capability-framework-template/v1"
        or registry.get("template_agent_count") != 16
        or keys != COLLEAGUE_FRAMEWORK_REQUIRED_AGENT_KEYS
        or registry.get("payload_custom_agent_files") != 0
        or registry.get("source_owner_private_assets_included") is not False
    ):
        return False
    for agent in agents:
        if not isinstance(agent, dict):
            return False
        generated_toml = agent.get("generated_toml")
        if not isinstance(generated_toml, str):
            return False
        lowered = generated_toml.lower()
        if "paishu-" in lowered or "/portable-runtime/" in lowered or "/.codex/agents/paishu-" in lowered:
            return False
    try:
        tomllib.loads((root / "agents/templates/agent-definition-template.toml").read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
        return False
    declared = checksum_inventory(root / "CHECKSUMS.sha256")
    return declared == expected_checksum_inventory(root)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("personal", "colleague", "daily"), required=True)
    parser.add_argument("--delivery-dir", required=True, help="Folder containing README.md, payload folder, ZIP, and checksum.")
    parser.add_argument("--state-file", help="Accepted daily state used to verify base-state continuity.")
    return parser.parse_args()


def read_json(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return value if isinstance(value, dict) else {}


def checksum_inventory(path: Path) -> dict[str, str] | None:
    if not path.is_file():
        return None
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        fields = line.split(maxsplit=1)
        if len(fields) != 2:
            return None
        digest, relative = fields
        if not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
            return None
        result[relative.lstrip("*")] = digest.lower()
    return result


def safe_daily_path(value: object) -> bool:
    if not isinstance(value, str) or not value:
        return False
    path = Path(value)
    return (
        not path.is_absolute()
        and ".." not in path.parts
        and not any(part in DAILY_FORBIDDEN_PARTS or part.startswith("._") for part in path.parts)
        and not value.startswith(("输出/", "缓存/", "output/", "outputs/", "memory_staging/"))
    )


def valid_fingerprint(value: object, *, nullable: bool = False) -> bool:
    return (nullable and value is None) or (isinstance(value, str) and bool(re.fullmatch(r"[0-9a-f]{64}", value)))


def daily_category_for(relative: str) -> str:
    if relative.startswith("portable-runtime/.codex/skills/yonghu-preferences/"):
        return "user-preferences-persona-overlay"
    if relative.startswith("portable-runtime/.codex/overlays/"):
        return "user-preferences-persona-overlay"
    if relative.startswith("portable-runtime/.codex/skills/"):
        return "skills"
    if relative.startswith("portable-runtime/.codex/memories/"):
        return "memories"
    if relative.startswith("portable-runtime/.codex/agents/"):
        return "custom-agents"
    if relative.startswith("portable-runtime/.agents/skills/"):
        return "agent-skills"
    if relative.startswith("skill_system/codex/"):
        return "rules-and-prompts"
    if relative.startswith(("scripts/", "tests/")) or relative in {
        "START_HERE.md",
        "RESTORE_ON_NEW_MAC.md",
        "package.json",
    }:
        return "migration-validation"
    return "project-governance-knowledge"


def state_fingerprint(files: dict[str, dict[str, object]]) -> str:
    digest = hashlib.sha256()
    for relative, item in sorted(files.items()):
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(str(item.get("sha256", "")).encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def audit_daily(
    payload: Path,
    metadata: dict[str, object],
    checks: dict[str, bool],
    errors: list[str],
    state_file: Path | None,
) -> None:
    manifest = read_json(payload / "MANIFEST.json")
    deletion_manifest = read_json(payload / "DELETE-MANIFEST.json")
    entries = manifest.get("entries") if isinstance(manifest.get("entries"), list) else []
    delete_entries = deletion_manifest.get("entries") if isinstance(deletion_manifest.get("entries"), list) else []

    declared_scopes = metadata.get("declared_scopes")
    declared_categories = metadata.get("declared_categories")
    checks["daily_metadata"] = (
        metadata.get("package_type") == "daily-minimal-migration"
        and metadata.get("package_kind") == "complete-governed-asset-change-set"
        and metadata.get("authority") == "portable-runtime/.codex/skills"
        and isinstance(declared_scopes, list)
        and set(declared_scopes) == DAILY_REQUIRED_SCOPES
        and isinstance(declared_categories, list)
        and set(declared_categories) == DAILY_REQUIRED_CATEGORIES
        and metadata.get("coverage_policy") == "complete-governed-change-set-since-accepted-state"
        and metadata.get("selection_policy") == "sha256-content-hash-against-explicit-accepted-state"
        and metadata.get("state_update_policy") == "after-successful-profile-audit-only"
        and isinstance(metadata.get("window_started_at"), str)
        and isinstance(metadata.get("window_ended_at"), str)
        and valid_fingerprint(metadata.get("base_state_fingerprint"))
        and valid_fingerprint(metadata.get("result_state_fingerprint"))
        and valid_fingerprint(metadata.get("merge_plan_id"))
    )
    if not checks["daily_metadata"]:
        errors.append("daily-metadata")

    checks["deletions_are_proposals"] = (
        metadata.get("deletions_are_proposals") is True
        and deletion_manifest.get("mode") == "proposal-only"
    )
    if not checks["deletions_are_proposals"]:
        errors.append("daily-delete-policy")

    entry_paths = [entry.get("path") for entry in entries if isinstance(entry, dict)]
    delete_paths = [entry.get("path") for entry in delete_entries if isinstance(entry, dict)]
    checks["safe_daily_paths"] = (
        len(entry_paths) == len(entries)
        and len(delete_paths) == len(delete_entries)
        and len(set(entry_paths)) == len(entry_paths)
        and len(set(delete_paths)) == len(delete_paths)
        and set(entry_paths).isdisjoint(delete_paths)
        and all(safe_daily_path(path) for path in (*entry_paths, *delete_paths))
    )
    if not checks["safe_daily_paths"]:
        errors.append("unsafe-daily-path")

    delta = payload / "delta"
    actual = directory_inventory(delta) if delta.is_dir() else {}
    declared = {
        str(entry.get("path")): str(entry.get("sha256", "")).lower()
        for entry in entries
        if isinstance(entry, dict)
    }
    checks["daily_manifest_matches_delta"] = declared == actual
    if not checks["daily_manifest_matches_delta"]:
        errors.append("daily-manifest-delta-mismatch")

    expected_checksums = {f"delta/{path}": digest for path, digest in actual.items()}
    checks["daily_checksums"] = checksum_inventory(payload / "CHECKSUMS.txt") == expected_checksums
    if not checks["daily_checksums"]:
        errors.append("daily-checksums")

    checks["daily_counts"] = (
        metadata.get("changed_count") == len(entries)
        and metadata.get("deletion_count") == len(delete_entries)
        and bool(entries or delete_entries)
    )
    if not checks["daily_counts"]:
        errors.append("daily-counts")

    checks["daily_category_contract"] = all(
        isinstance(entry, dict)
        and isinstance(entry.get("path"), str)
        and entry.get("category") == daily_category_for(entry["path"])
        and entry.get("category") in DAILY_REQUIRED_CATEGORIES
        for entry in (*entries, *delete_entries)
    )
    if not checks["daily_category_contract"]:
        errors.append("daily-category-contract")

    embedded_base = read_json(payload / "BASE-STATE.json")
    expected_base = metadata.get("base_state_fingerprint")
    checks["daily_embedded_base_state"] = (
        isinstance(embedded_base.get("files"), dict)
        and embedded_base.get("snapshot_fingerprint") == expected_base
        and state_fingerprint(embedded_base["files"]) == expected_base
    )
    if not checks["daily_embedded_base_state"]:
        errors.append("daily-embedded-base-state")

    if state_file is not None or checks["daily_embedded_base_state"]:
        accepted = read_json(state_file) if state_file is not None and state_file.is_file() else embedded_base
        actual_base = accepted.get("snapshot_fingerprint") if accepted else None
        checks["daily_base_state_match"] = expected_base == actual_base
        if not checks["daily_base_state_match"]:
            errors.append("daily-base-state-mismatch")

        accepted_files = accepted.get("files") if isinstance(accepted.get("files"), dict) else {}
        projected: dict[str, dict[str, object]] = {
            str(path): dict(item)
            for path, item in accepted_files.items()
            if isinstance(path, str) and isinstance(item, dict)
        }
        checks["daily_minimal_delta"] = all(
            path not in projected or projected[path].get("sha256") != declared[path]
            for path in declared
        ) and all(path in projected for path in delete_paths)
        if not checks["daily_minimal_delta"]:
            errors.append("daily-nonminimal-delta")
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
                continue
            projected[entry["path"]] = {
                "sha256": entry.get("sha256"),
                "size": entry.get("size"),
                "scope": entry.get("scope"),
                "category": entry.get("category"),
            }
        for path in delete_paths:
            if isinstance(path, str):
                projected.pop(path, None)
        checks["daily_result_state_match"] = (
            state_fingerprint(projected) == metadata.get("result_state_fingerprint")
        )
        if not checks["daily_result_state_match"]:
            errors.append("daily-result-state-mismatch")
    else:
        checks["daily_base_state_match"] = False
        checks["daily_minimal_delta"] = False
        checks["daily_result_state_match"] = False
        errors.append("daily-state-required")


def main() -> int:
    args = parse_args()
    delivery = Path(args.delivery_dir).resolve()
    errors: list[str] = []
    findings: list[dict[str, str]] = []
    checks: dict[str, bool] = {}

    candidates = [path for path in delivery.iterdir() if path.is_dir() and not path.name.startswith(".")] if delivery.is_dir() else []
    if len(candidates) != 1:
        errors.append("payload-directory")
        payload = None
    else:
        payload = candidates[0]

    readme = delivery / "README.md"
    readme_content = text_content(readme) if readme.is_file() else None
    checks["external_readme"] = bool(readme_content) and all(term in readme_content.lower() for term in README_REQUIREMENTS)
    if not checks["external_readme"]:
        errors.append("external-readme")

    if payload is None:
        result = {"ok": False, "profile": args.profile, "delivery": str(delivery), "checks": checks, "errors": errors, "findings": findings}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1

    archive = delivery / f"{payload.name}.zip"
    checksum = delivery / f"{payload.name}.SHA256.txt"
    try:
        archive_files, archive_entries = archive_inventory(archive, payload.name)
    except (FileNotFoundError, zipfile.BadZipFile):
        archive_files, archive_entries = {}, []
        errors.append("archive")

    checks["checksum"] = checksum_ok(archive, checksum)
    if not checks["checksum"]:
        errors.append("checksum")
    checks["archive_matches_payload"] = bool(archive_files) and archive_files == directory_inventory(payload)
    if not checks["archive_matches_payload"]:
        errors.append("archive-payload-mismatch")
    checks["readme_outside_archive"] = f"{payload.name}/README.md" not in archive_entries and "README.md" not in archive_entries
    if not checks["readme_outside_archive"]:
        errors.append("readme-inside-archive")

    profile_file = payload / "PACKAGE_PROFILE.json"
    metadata = read_json(profile_file)
    checks["profile_metadata"] = metadata.get("profile") == args.profile
    if not checks["profile_metadata"]:
        errors.append("profile-metadata")

    for finding in find_pattern_hits(payload, SECRET_MARKERS, ignore_audit_policy=True):
        findings.append(finding)
        errors.append("secret-marker")

    if args.profile == "daily":
        state_file = Path(args.state_file).expanduser().resolve() if args.state_file else None
        audit_daily(payload, metadata, checks, errors, state_file)
    elif args.profile == "colleague":
        owner = payload / "portable-runtime/.codex/skills/yonghu-preferences/references/owner.json"
        communication = payload / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/communication-style.md"
        checks["colleague_package_contract"] = (
            metadata.get("package_kind") == "shareable-codex-install-asset-pack"
            and metadata.get("privacy_policy") == "depersonalized-and-commercial-sensitive-redacted"
        )
        if not checks["colleague_package_contract"]:
            errors.append("colleague-package-contract")
        checks["paihang_markers"] = (
            metadata.get("brand") == "PAIHANG"
            and metadata.get("fixed_ending") == "PAIHANG Cool Job"
            and metadata.get("build_origin") == "staging-copy"
            and bool(metadata.get("portable_input_fingerprint"))
            and bool(metadata.get("sanitized_runtime_fingerprint"))
            and owner.is_file()
            and "PAIHANG" in (text_content(owner) or "")
            and communication.is_file()
            and "PAIHANG Cool Job" in (text_content(communication) or "")
        )
        if not checks["paihang_markers"]:
            errors.append("paihang-markers")
        memories = payload / "portable-runtime/.codex/memories"
        runtime_rules = memories / "RUNTIME_RULES.md"
        memory_entries = (
            [path.relative_to(memories).as_posix() for path in memories.rglob("*") if path.is_file()]
            if memories.is_dir()
            else []
        )
        checks["retired_runtime_rule_memory_absent"] = not runtime_rules.exists()
        if not checks["retired_runtime_rule_memory_absent"]:
            errors.append("retired-runtime-rule-memory")
        checks["no_colleague_memory_files"] = not memory_entries
        if not checks["no_colleague_memory_files"]:
            errors.append("unexpected-colleague-memory")
        competing_skills = [
            payload / "portable-runtime/.codex/skills/codex-asset-pack-operator",
            payload / "portable-runtime/.codex/skills/codex-asset-pack-manager",
        ]
        checks["competing_runtime_asset_skills_absent"] = not any(
            path.exists() for path in competing_skills
        )
        if not checks["competing_runtime_asset_skills_absent"]:
            errors.append("competing-runtime-asset-skill-present")
        checks["portable_runtime_authority"] = metadata.get("skill_authority") == "portable-runtime/.codex/skills"
        if not checks["portable_runtime_authority"]:
            errors.append("portable-runtime-authority")
        capability_exclusions = metadata.get("capability_exclusions")
        capability_inclusions = metadata.get("capability_inclusions")
        vector_skill = payload / "portable-runtime/.codex/skills/paihang-vector-knowledge-service"
        vector_source = payload / "services/paihang-vector-knowledge-service"
        vector_kit = payload / "tools/vector-knowledge-service-kit"
        framework_kit = payload / "tools/colleague-full-framework"
        personalizer = payload / "tools/personalize/create_personal_codex_capabilities.py"
        checks["source_bound_capability_boundary"] = (
            isinstance(capability_inclusions, dict)
            and "local-vector-knowledge-service" in capability_inclusions
            and vector_skill.joinpath("SKILL.md").is_file()
            and personalizer.is_file()
            and all((vector_kit / relative).is_file() for relative in COLLEAGUE_VECTOR_KIT_REQUIRED_FILES)
            and not vector_source.exists()
            and not has_forbidden_vector_kit_state(vector_kit)
        )
        if not checks["source_bound_capability_boundary"]:
            errors.append("source-bound-capability-boundary")
        checks["colleague_full_framework_boundary"] = (
            isinstance(capability_inclusions, dict)
            and "personal-full-capability-framework" in capability_inclusions
            and "visual-layout-rule-pack" in capability_inclusions
            and personalizer.is_file()
            and colleague_framework_contract_ok(framework_kit)
            and isinstance(metadata.get("install_time_personal_agent_framework"), dict)
            and "blank-personal-runtime-memory-framework" in capability_inclusions
            and metadata["install_time_personal_agent_framework"].get("generated_agent_count_full") == 16
            and metadata["install_time_personal_agent_framework"].get("source_owner_custom_agents_in_payload") is False
        )
        if not checks["colleague_full_framework_boundary"]:
            errors.append("colleague-full-framework-boundary")
        custom_agents = payload / "portable-runtime/.codex/agents"
        checks["no_personal_custom_agents"] = (
            not custom_agents.exists()
            and metadata.get("custom_agent_policy") == "excluded-personal-custom-agents"
            and metadata.get("custom_agent_count") == 0
            and isinstance(capability_exclusions, dict)
            and "personal-custom-agents" in capability_exclusions
        )
        if not checks["no_personal_custom_agents"]:
            errors.append("personal-custom-agents-present-or-policy-missing")
        checks["no_personal_or_project_memory"] = not has_forbidden_colleague_path(payload)
        if not checks["no_personal_or_project_memory"]:
            errors.append("personal-or-project-memory")
        checks["no_personal_overlay"] = not any(path.name == "overlays" for path in payload.rglob("overlays"))
        if not checks["no_personal_overlay"]:
            errors.append("personal-overlay")
        brand_hits = find_pattern_hits(
            payload,
            FORBIDDEN_COLLEAGUE_BRAND_MARKERS,
            ignore_audit_policy=True,
        )
        brand_hits = [
            hit for hit in brand_hits
            if hit["rule"] != "content-PAISHU"
            or not approved_paishu_content(
                Path(hit["file"]),
                text_content(payload / hit["file"]) or "",
            )
        ]
        identity_hits = find_pattern_hits(payload, FORBIDDEN_COLLEAGUE_IDENTITY_MARKERS)
        findings.extend(brand_hits)
        findings.extend(identity_hits)
        if brand_hits:
            errors.append("brand-leak")
        if identity_hits:
            errors.append("identity-leak")
        checks["brand_clean"] = not brand_hits
        checks["identity_clean"] = not identity_hits
    else:
        checks["personal_package_contract"] = (
            metadata.get("package_kind") == "complete-full-owner-codex-migration-install-pack"
        )
        if not checks["personal_package_contract"]:
            errors.append("personal-package-contract")
        required = (
            "portable-runtime/.codex/skills",
            "portable-runtime/.codex/memories/MEMORY.md",
            "portable-runtime/.codex/agents",
            "portable-runtime/.agents/skills",
            "services/paishu-vector-knowledge-service/pyproject.toml",
        )
        checks["complete_personal_runtime"] = all((payload / path).exists() for path in required)
        if not checks["complete_personal_runtime"]:
            errors.append("incomplete-personal-runtime")
        personal_custom_agents = payload / "portable-runtime/.codex/agents"
        custom_agent_errors = custom_agent_contract_errors(personal_custom_agents)
        checks["personal_custom_agent_contract"] = (
            not custom_agent_errors
            and metadata.get("custom_agent_authority") == "portable-runtime/.codex/agents"
            and metadata.get("custom_agent_policy") == "complete-personal-custom-agent-runtime"
            and metadata.get("custom_agent_count")
            == len(list(personal_custom_agents.glob("*.toml")))
            and metadata.get("custom_agent_count", 0) > 0
        )
        if not checks["personal_custom_agent_contract"]:
            errors.append("personal-custom-agent-contract")
            findings.extend(
                {"file": "portable-runtime/.codex/agents", "rule": item}
                for item in custom_agent_errors
            )
        portable = payload / "portable-runtime"
        checks["personal_runtime_fingerprint"] = (
            portable.is_dir()
            and isinstance(metadata.get("portable_runtime_fingerprint"), str)
            and metadata.get("portable_runtime_fingerprint") == tree_fingerprint(portable)
        )
        if not checks["personal_runtime_fingerprint"]:
            errors.append("personal-runtime-fingerprint")

    errors = sorted(set(errors))
    result = {
        "ok": not errors,
        "profile": args.profile,
        "delivery": str(delivery),
        "payload": str(payload),
        "checks": checks,
        "errors": errors,
        "findings": findings,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
