"""Shared read-only runtime audit primitives for audit_portable_runtime."""

from __future__ import annotations

import json
import argparse
import importlib.util
import hashlib
import os
import re
import subprocess
import tomllib
from collections import Counter
from pathlib import Path, PurePosixPath


PROJECT = Path(os.environ.get("PAISHU_PROJECT_ROOT", Path(__file__).resolve().parents[1])).resolve()
HOME = Path.home()

LIVE_CODEX_SKILLS = HOME / ".codex/skills"
LIVE_CODEX_MEMORIES = HOME / ".codex/memories"
LIVE_CUSTOM_AGENTS = HOME / ".codex/agents"
LIVE_GLOBAL_AGENTS = HOME / ".codex/AGENTS.md"
LIVE_AGENT_SKILLS = HOME / ".agents/skills"

PORTABLE = PROJECT / "portable-runtime"
PORTABLE_CODEX_SKILLS = PORTABLE / ".codex/skills"
PORTABLE_CODEX_MEMORIES = PORTABLE / ".codex/memories"
PORTABLE_CUSTOM_AGENTS = PORTABLE / ".codex/agents"
PORTABLE_AGENT_SKILLS = PORTABLE / ".agents/skills"

INDEX = PORTABLE_CODEX_SKILLS / "yonghu-preferences/user-skills/installed-professional-skills-index.md"
ROUTER = PORTABLE_CODEX_SKILLS / "yonghu-preferences/user-skills/skill-router-style.md"
CONTENT_GATE = PORTABLE_CODEX_SKILLS / "yonghu-preferences/user-skills/content-knowledge-gate-style.md"
ROLE_MESH = PORTABLE_CODEX_SKILLS / "yonghu-preferences/user-skills/role-mesh-style.md"
ROUTING_CORE = PORTABLE_CODEX_SKILLS / "yonghu-preferences/user-skills/routing-core.md"
PORTABLE_CEO_AGENT = PORTABLE_CUSTOM_AGENTS / "paishu-ceo-agent"
CEO_ROUTING_POLICY = PORTABLE_CEO_AGENT / "scripts/routing_policy.py"
CEO_AGENT_RUNTIME = PORTABLE_CEO_AGENT / "AGENT_RUNTIME.md"
CEO_CONTROL_PLANE_CONTRACT = PORTABLE_CEO_AGENT / "contracts/control-plane-contract.md"
ROLE_LIBRARY_FILES = (
    "role-mesh-style.md",
    "role-host-style.md",
    "role-architect-style.md",
    "role-coder-style.md",
    "role-debugger-style.md",
    "role-project-assistant-style.md",
    "role-rule-governor-style.md",
    "role-information-expert-style.md",
    "role-copywriting-expert-style.md",
    "role-office-expert-style.md",
    "role-product-expert-style.md",
    "role-design-expert-style.md",
    "role-security-expert-style.md",
    "role-automation-expert-style.md",
    "role-agent-runtime-expert-style.md",
    "role-multimedia-expert-style.md",
)
RUNTIME_CONTRACT = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
RUNTIME_PRESERVATION_CONTRACT = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json"
AGENT_SKILLS_POLICY = PROJECT / "00_RUNTIME_GOVERNANCE/manifests/agent-skills-policy.json"
PROVIDER_ADAPTER_STYLE = PORTABLE_CODEX_SKILLS / "yonghu-preferences/user-skills/provider-adapter-style.md"
VENDOR_ROUTING_EVAL_MANIFEST = PROJECT / "00_RUNTIME_GOVERNANCE/evals/vendor-agent-routing/evaluation-manifest.json"
VENDOR_ROUTING_CANDIDATE = PROJECT / "00_RUNTIME_GOVERNANCE/evals/vendor-agent-routing/candidate-responses-20260927.json"
VENDOR_ROUTING_EVALUATOR = PROJECT / "scripts/evaluate_vendor_agent_routing.py"
ALLOWED_ROLE_OWNERS = {"role:multimedia-expert"}
PORTABLE_CLEANER_PRIORITY_MARKERS = (
    "paishu-cleaner/scan-report-v2",
    "P0 is the highest-priority, evidence-complete fixed-OS-junk class",
    "P1 is grouped consolidation or move preview only",
    "P2 requires per-item owner",
    "P3 is deferred, unknown, or incomplete-evidence",
    "P4 is protected, prohibited",
    "P0-P4 are cleanup priority classes only",
    "engine remains zero-mutation",
)
CEO_HANDOFF_DOC_MARKERS = (
    "route_contract=CEO_SCOPE_V1",
    "mode=<selected mode>",
    "match_reason=<policy reason>",
    "scope=<bounded scope>",
    "handoff.match_reason",
)
CEO_HANDOFF_POLICY_MARKERS = (
    'HANDOFF_FIELDS = ("route_contract", "mode", "match_reason", "scope")',
    'result["handoff"] = (',
    '"route_contract": ROUTING_SCHEMA',
    '"mode": self.mode',
    '"match_reason": self.reason',
    '"scope": self.scope',
    "if self.delegate",
    "else None",
)


def has_portable_cleaner_priority_contract(text: str) -> bool:
    return all(marker in text for marker in PORTABLE_CLEANER_PRIORITY_MARKERS)


def has_exact_ceo_handoff_doc_contract(text: str) -> bool:
    return all(marker in text for marker in CEO_HANDOFF_DOC_MARKERS)


def has_exact_ceo_routing_policy_handoff(text: str) -> bool:
    return all(marker in text for marker in CEO_HANDOFF_POLICY_MARKERS)


def active_prompt_paths() -> tuple[Path, Path]:
    try:
        active = json.loads(RUNTIME_CONTRACT.read_text(encoding="utf-8")).get("active_prompt_files", {})
    except (OSError, json.JSONDecodeError):
        active = {}
    prompt_dir = PROJECT / "skill_system/codex"
    return (
        prompt_dir / active.get("runtime", "runtime-contract-invalid.md"),
        prompt_dir / active.get("full", "full-contract-invalid.md"),
    )


def active_prompt_revision_marker() -> str:
    try:
        payload = json.loads(RUNTIME_CONTRACT.read_text(encoding="utf-8"))
        version = payload.get("runtime_version")
    except (OSError, json.JSONDecodeError):
        version = None
    return f"Prompt Revision {version}" if isinstance(version, str) and version else "Prompt Revision invalid"


RUNTIME_PROMPT, FULL_PROMPT = active_prompt_paths()
ACTIVE_PROMPT_REVISION_MARKER = active_prompt_revision_marker()
ROLE_ACTIVATION_AUDIT = PROJECT / "scripts/audit_role_activation_contract.py"
MAX_SKILL_NAME_LENGTH = 64
ACTIVE_SOURCE_ROUTE = "PAISHU Source Route"
LEGACY_COMPATIBILITY_GROUPS = ("Engineering", "Content / Creative")
ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "argument-hint",
    "metadata",
    "origin",
    "version",
    "priority",
    "tools",
    "user-invocable",
    "triggers",
    "od",
}
# `.system` is provisioned and updated by Codex itself. It is intentionally
# excluded from the portable user-skill mirror, package, and restore workflow.
DIFF_EXCLUDES = [
    ".git",
    ".system",
    ".DS_Store",
    "__pycache__",
    ".pytest_cache",
    "*.pyc",
    "*.pyo",
    "skill-inventory-snapshot.json",
]
SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9\u4e00-\u9fff-]+$")
CUSTOM_AGENT_REQUIRED_FIELDS = ("name", "description", "developer_instructions")
CUSTOM_AGENT_NICKNAME_PATTERN = re.compile(r"^[A-Za-z0-9 _-]+$")


def is_under_excluded_dir(path: Path, root: Path, exclude_dirs: set[str] | None = None) -> bool:
    if not exclude_dirs:
        return False
    try:
        rel = path.relative_to(root)
    except ValueError:
        rel = path
    return any(part in exclude_dirs for part in rel.parts)


def count_files(root: Path, pattern: str = "*", exclude_dirs: set[str] | None = None) -> int:
    if not root.exists():
        return 0
    return sum(
        1
        for path in root.rglob(pattern)
        if path.is_file() and not is_under_excluded_dir(path, root, exclude_dirs)
    )


def count_skill_files(root: Path) -> int:
    if not root.exists():
        return 0
    return sum(1 for _ in root.glob("*/SKILL.md"))


def custom_agent_files(root: Path) -> list[Path]:
    """Return only the standalone TOML files Codex discovers as custom agents."""
    if not root.is_dir():
        return []
    return sorted(path for path in root.glob("*.toml") if path.is_file())


def validate_custom_agent_root(root: Path) -> dict[str, object]:
    """Validate the stable part of Codex's custom-agent file contract."""
    definitions = custom_agent_files(root)
    errors: list[str] = []
    rows: list[dict[str, str]] = []
    names: list[str] = []

    if not root.is_dir():
        errors.append("root_missing")
    if not definitions:
        errors.append("no_standalone_toml_definitions")

    for path in definitions:
        try:
            payload = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"{path.name}: invalid_toml: {exc}")
            continue

        for field in CUSTOM_AGENT_REQUIRED_FIELDS:
            value = payload.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{path.name}: {field}_must_be_nonempty_string")

        name = payload.get("name")
        if isinstance(name, str) and name.strip():
            name = name.strip()
            names.append(name)
            rows.append({"file": path.name, "name": name})

        nicknames = payload.get("nickname_candidates")
        if nicknames is not None:
            nickname_ok = (
                isinstance(nicknames, list)
                and bool(nicknames)
                and all(
                    isinstance(value, str)
                    and bool(value)
                    and CUSTOM_AGENT_NICKNAME_PATTERN.fullmatch(value) is not None
                    for value in nicknames
                )
                and len(nicknames) == len(set(nicknames))
            )
            if not nickname_ok:
                errors.append(f"{path.name}: nickname_candidates_invalid")

        for field in ("model", "model_reasoning_effort", "sandbox_mode"):
            if field in payload and (not isinstance(payload[field], str) or not payload[field].strip()):
                errors.append(f"{path.name}: {field}_must_be_nonempty_string")

    duplicate_names = sorted(name for name, count in Counter(names).items() if count > 1)
    if duplicate_names:
        errors.extend(f"duplicate_name: {name}" for name in duplicate_names)

    return {
        "root": str(root),
        "root_exists": root.is_dir(),
        "definition_count": len(definitions),
        "definitions": rows,
        "duplicate_names": duplicate_names,
        "errors": errors,
        "ok": not errors,
    }


def run_diff(source: Path, target: Path, exclude: list[str] | None = None) -> list[str]:
    command = ["diff", "-qr"]
    for pattern in exclude or []:
        command.extend(["-x", pattern])
    command.extend([str(source), str(target)])
    result = subprocess.run(
        command,
        text=True,
        capture_output=True,
        check=False,
    )
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    lines.extend(line for line in result.stderr.splitlines() if line.strip())
    return lines


def load_runtime_preservation_contract() -> dict[str, object]:
    errors: list[str] = []
    try:
        payload = json.loads(RUNTIME_PRESERVATION_CONTRACT.read_text(encoding="utf-8"))
    except OSError as exc:
        return {"ok": False, "errors": [f"contract_unavailable: {exc}"], "preserved_live_only_files": []}
    except json.JSONDecodeError as exc:
        return {"ok": False, "errors": [f"contract_invalid_json: {exc}"], "preserved_live_only_files": []}

    expected = {
        "schema_version": "paishu-runtime-preservation-contract-v2",
        "authority": "portable-runtime",
        "surface": "custom_agents",
        "source_root": "portable-runtime/.codex/agents",
        "target_root": "$HOME/.codex/agents",
        "delete_authority": False,
        "conflicts_allowed": False,
        "symlink_allowed": False,
    }
    for key, value in expected.items():
        if payload.get(key) != value:
            errors.append(f"{key}_invalid")

    rows = payload.get("preserved_live_only_files")
    if not isinstance(rows, list) or not rows:
        errors.append("preserved_live_only_files_invalid")
        rows = []

    relative_paths: list[str] = []
    file_contracts: dict[str, dict[str, object]] = {}
    seen: set[str] = set()
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"preserved_live_only_files[{index}]_not_object")
            continue
        relative = row.get("relative_path")
        reason = row.get("reason")
        source_path = row.get("source_path")
        expected_sha256 = row.get("expected_sha256")
        max_bytes = row.get("max_bytes")
        target_canonical_path = row.get("target_canonical_path")
        if not isinstance(relative, str) or not relative.strip():
            errors.append(f"preserved_live_only_files[{index}]_relative_path_invalid")
            continue
        posix = PurePosixPath(relative)
        if posix.is_absolute() or ".." in posix.parts or "." in posix.parts or len(posix.parts) < 2:
            errors.append(f"preserved_live_only_files[{index}]_relative_path_unsafe")
            continue
        normalized = posix.as_posix()
        if normalized in seen:
            errors.append(f"preserved_live_only_files[{index}]_duplicate")
            continue
        if not isinstance(reason, str) or not reason.strip():
            errors.append(f"preserved_live_only_files[{index}]_reason_invalid")
        if not isinstance(source_path, str) or not source_path.strip():
            errors.append(f"preserved_live_only_files[{index}]_source_path_invalid")
        else:
            source = PROJECT / source_path
            try:
                source.relative_to(PROJECT)
            except ValueError:
                errors.append(f"preserved_live_only_files[{index}]_source_path_unsafe")
            if not source.is_file():
                errors.append(f"preserved_live_only_files[{index}]_source_path_missing")
            elif not isinstance(expected_sha256, str) or re.fullmatch(r"[0-9a-f]{64}", expected_sha256) is None:
                errors.append(f"preserved_live_only_files[{index}]_expected_sha256_invalid")
            elif sha256_file(source) != expected_sha256:
                errors.append(f"preserved_live_only_files[{index}]_source_hash_mismatch")
        if not isinstance(max_bytes, int) or max_bytes <= 0 or max_bytes > 4096:
            errors.append(f"preserved_live_only_files[{index}]_max_bytes_invalid")
        if not isinstance(target_canonical_path, str) or not target_canonical_path.strip():
            errors.append(f"preserved_live_only_files[{index}]_target_canonical_path_invalid")
        seen.add(normalized)
        relative_paths.append(normalized)
        file_contracts[normalized] = {
            "source_path": source_path,
            "expected_sha256": expected_sha256,
            "max_bytes": max_bytes,
            "target_canonical_path": target_canonical_path,
        }

    return {
        "ok": not errors,
        "errors": errors,
        "preserved_live_only_files": relative_paths,
        "preserved_live_only_file_contracts": file_contracts,
    }


def live_only_diff_relative_path(line: str, live_root: Path) -> str | None:
    prefix = "Only in "
    if not line.startswith(prefix) or ": " not in line:
        return None
    directory_text, filename = line[len(prefix) :].split(": ", 1)
    directory = Path(directory_text)
    try:
        relative_dir = directory.relative_to(live_root)
    except ValueError:
        return None
    return (relative_dir / filename).as_posix()


def filter_preserved_custom_agent_diffs(
    diffs: list[str], contract: dict[str, object],
) -> tuple[list[str], list[str], list[str]]:
    allowed = set(contract.get("preserved_live_only_files") or [])
    file_contracts = contract.get("preserved_live_only_file_contracts")
    if not isinstance(file_contracts, dict):
        file_contracts = {}
    accepted: list[str] = []
    blocking: list[str] = []
    errors: list[str] = []
    for line in diffs:
        relative = live_only_diff_relative_path(line, LIVE_CUSTOM_AGENTS)
        path = LIVE_CUSTOM_AGENTS / relative if relative is not None else None
        row = file_contracts.get(relative) if relative is not None else None
        if (
            relative in allowed
            and isinstance(row, dict)
            and path is not None
            and path.is_file()
            and not path.is_symlink()
        ):
            expected_sha256 = row.get("expected_sha256")
            max_bytes = row.get("max_bytes")
            if not isinstance(expected_sha256, str) or not isinstance(max_bytes, int):
                errors.append(f"preserved_live_only_file_contract_invalid:{relative}")
                blocking.append(line)
                continue
            try:
                size = path.stat().st_size
            except OSError as exc:
                errors.append(f"preserved_live_only_file_stat_failed:{relative}:{exc}")
                blocking.append(line)
                continue
            if size > max_bytes:
                errors.append(f"preserved_live_only_file_too_large:{relative}")
                blocking.append(line)
                continue
            if sha256_file(path) != expected_sha256:
                errors.append(f"preserved_live_only_file_hash_mismatch:{relative}")
                blocking.append(line)
                continue
            accepted.append(line)
            continue
        if relative in allowed:
            errors.append(f"preserved_live_only_file_not_regular:{relative}")
        blocking.append(line)
    return blocking, accepted, errors


def skill_files_by_name(root: Path) -> dict[str, Path]:
    """Index SKILL.md files by frontmatter name so folder aliases do not hide drift."""
    indexed: dict[str, Path] = {}
    if not root.exists():
        return indexed
    for path in sorted(root.rglob("SKILL.md")):
        if ".system" in path.parts:
            continue
        frontmatter = load_frontmatter(path)
        name = frontmatter.get("name")
        if isinstance(name, str) and name.strip():
            indexed[name.strip()] = path
    return indexed


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def skill_body(path: Path) -> bytes:
    text = path.read_bytes()
    marker = b"\n---"
    end = text.find(marker, 4)
    return text[end + len(marker) :] if end >= 0 else text


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def skill_content_parity(source: Path, target: Path) -> dict[str, object]:
    """Compare SKILL.md bytes by frontmatter name, independent of folder aliases."""
    source_files = skill_files_by_name(source)
    target_files = skill_files_by_name(target)
    source_names = set(source_files)
    target_names = set(target_files)
    diffs = []
    accepted_diffs = []
    for name in sorted(source_names & target_names):
        source_hash = sha256_bytes(skill_body(source_files[name]))
        target_hash = sha256_bytes(skill_body(target_files[name]))
        if source_hash != target_hash:
            finding = {
                "name": name,
                "source": str(source_files[name].relative_to(source)),
                "target": str(target_files[name].relative_to(target)),
                "source_body_sha256": source_hash,
                "target_body_sha256": target_hash,
            }
            diffs.append(finding)
    return {
        "source_count": len(source_files),
        "target_count": len(target_files),
        "missing_in_target": sorted(source_names - target_names),
        "missing_in_source": sorted(target_names - source_names),
        "content_diffs": diffs,
        "accepted_content_diffs": accepted_diffs,
        "ok": not diffs and source_names == target_names,
    }


def normalize_yaml_scalar(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        value = value[1:-1]
        return value.replace("''", "'")
    return value


def is_top_level_key(line: str) -> bool:
    return bool(line) and not line[:1].isspace() and bool(re.match(r"^[A-Za-z0-9_-]+:", line))


def parse_frontmatter_block(block: str) -> tuple[dict[str, object], str | None]:
    data: dict[str, object] = {}
    lines = block.splitlines()
    index = 0

    while index < len(lines):
        line = lines[index]
        index += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[:1].isspace():
            continue

        match = re.match(r"^([A-Za-z0-9_-]+):(.*)$", line)
        if not match:
            return data, f"unsupported_frontmatter_line: {line.strip()}"

        key = match.group(1).strip()
        raw_value = match.group(2).strip()
        if raw_value in {">", ">-", "|", "|-"}:
            child_lines: list[str] = []
            while index < len(lines):
                child = lines[index]
                if is_top_level_key(child):
                    break
                child_lines.append(child.strip())
                index += 1
            if raw_value.startswith(">"):
                data[key] = " ".join(part for part in child_lines if part)
            else:
                data[key] = "\n".join(child_lines)
            continue

        if raw_value:
            is_quoted = raw_value[:1] in {"'", '"'}
            if not is_quoted and re.search(r":(?:\s|$)", raw_value):
                return data, f"plain_scalar_contains_mapping_separator: {key}"
            if raw_value[:1] in {"'", '"'} and not raw_value.endswith(raw_value[0]):
                quoted_lines = [raw_value]
                while index < len(lines):
                    child = lines[index]
                    if is_top_level_key(child):
                        break
                    quoted_lines.append(child.strip())
                    index += 1
                    if child.strip().endswith(raw_value[0]):
                        break
                data[key] = normalize_yaml_scalar("\n".join(quoted_lines))
                continue
            data[key] = normalize_yaml_scalar(raw_value)
            continue

        child_lines = []
        while index < len(lines) and not is_top_level_key(lines[index]):
            child_lines.append(lines[index])
            index += 1
        list_values = [line.strip()[2:].strip() for line in child_lines if line.strip().startswith("- ")]
        if list_values and len(list_values) == sum(1 for line in child_lines if line.strip()):
            data[key] = list_values
        else:
            data[key] = {} if child_lines else ""

    return data, None


def load_frontmatter(path: Path) -> dict[str, object]:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        return {"__error__": "utf8_bom_before_frontmatter"}
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return {"__error__": f"invalid_utf8: {exc}"}
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if not text.startswith("---\n"):
        return {"__error__": "missing_frontmatter"}
    end = text.find("\n---", 4)
    if end < 0:
        return {"__error__": "unterminated_frontmatter"}
    parsed, error = parse_frontmatter_block(text[4:end])
    if error:
        return {"__error__": error}
    return parsed


def validate_skill(path: Path) -> tuple[bool, str]:
    skill_md = path / "SKILL.md"
    if not skill_md.exists():
        return False, "SKILL.md not found"

    frontmatter = load_frontmatter(skill_md)
    if "__error__" in frontmatter:
        return False, str(frontmatter["__error__"])

    unexpected_keys = set(frontmatter) - ALLOWED_FRONTMATTER_KEYS
    if unexpected_keys:
        allowed = ", ".join(sorted(ALLOWED_FRONTMATTER_KEYS))
        unexpected = ", ".join(sorted(unexpected_keys))
        return False, f"Unexpected key(s) in SKILL.md frontmatter: {unexpected}. Allowed properties are: {allowed}"

    if "name" not in frontmatter:
        return False, "Missing 'name' in frontmatter"
    if "description" not in frontmatter:
        return False, "Missing 'description' in frontmatter"

    name = frontmatter.get("name", "")
    if not isinstance(name, str):
        return False, f"Name must be a string, got {type(name).__name__}"
    name = name.strip()
    if name:
        if not SKILL_NAME_PATTERN.match(name):
            return False, f"Name '{name}' should use lowercase letters, digits, hyphens, or Chinese characters only"
        if name.startswith("-") or name.endswith("-") or "--" in name:
            return False, f"Name '{name}' cannot start/end with hyphen or contain consecutive hyphens"
        if len(name) > MAX_SKILL_NAME_LENGTH:
            return False, f"Name is too long ({len(name)} characters). Maximum is {MAX_SKILL_NAME_LENGTH} characters."

    description = frontmatter.get("description", "")
    if not isinstance(description, str):
        return False, f"Description must be a string, got {type(description).__name__}"
    description = description.strip()
    if description:
        if "<" in description or ">" in description:
            return False, "Description cannot contain angle brackets (< or >)"
        if len(description) > 1024:
            return False, f"Description is too long ({len(description)} characters). Maximum is 1024 characters."

    return True, "Skill is valid!"


def load_agent_skills_policy() -> tuple[dict[str, object], list[str]]:
    errors: list[str] = []
    try:
        payload = json.loads(AGENT_SKILLS_POLICY.read_text(encoding="utf-8"))
    except OSError as exc:
        return {}, [f"agent_policy_missing: {exc}"]
    except json.JSONDecodeError as exc:
        return {}, [f"agent_policy_invalid_json: {exc}"]

    if payload.get("authority") != "portable-runtime/.agents/skills":
        errors.append("agent_policy_authority_invalid")
    if payload.get("active_route") != ACTIVE_SOURCE_ROUTE:
        errors.append("agent_policy_active_route_invalid")
    if payload.get("schema_version") != 2:
        errors.append("agent_policy_schema_version_invalid")
    if payload.get("selection_contract") != (
        "portable-runtime/.codex/skills/yonghu-preferences/user-skills/provider-adapter-style.md"
    ):
        errors.append("agent_policy_selection_contract_invalid")
    rows = payload.get("skills")
    if not isinstance(rows, list):
        errors.append("agent_policy_skills_not_list")
    return payload, errors


def vendor_routing_source_hashes() -> dict[str, str]:
    paths = [
        AGENT_SKILLS_POLICY,
        ROUTER,
        PROVIDER_ADAPTER_STYLE,
        PORTABLE_CODEX_SKILLS / "yonghu-preferences/user-skills/role-multimedia-expert-style.md",
        PORTABLE_CODEX_SKILLS / "agent-product-delivery-lead/SKILL.md",
        PORTABLE_CODEX_SKILLS / "cloud-foundation-workbench/SKILL.md",
        PORTABLE_CODEX_SKILLS / "data-platform-workbench/SKILL.md",
        PORTABLE_CODEX_SKILLS / "enterprise-collaboration-workbench/SKILL.md",
        PORTABLE_CODEX_SKILLS / "commerce-operations-workbench/SKILL.md",
    ]
    if PORTABLE_AGENT_SKILLS.exists():
        paths.extend(sorted(PORTABLE_AGENT_SKILLS.glob("*/SKILL.md")))
    hashes: dict[str, str] = {}
    for path in paths:
        key = str(path.relative_to(PROJECT))
        hashes[key] = f"sha256:{sha256_file(path)}" if path.exists() else "missing"
    return hashes


def audit_vendor_routing_eval() -> dict[str, object]:
    errors: list[str] = []
    for path, label in (
        (VENDOR_ROUTING_EVAL_MANIFEST, "manifest"),
        (VENDOR_ROUTING_CANDIDATE, "candidate"),
        (VENDOR_ROUTING_EVALUATOR, "evaluator"),
    ):
        if not path.exists():
            errors.append(f"vendor_routing_{label}_missing")
    if errors:
        return {"ok": False, "errors": errors}

    try:
        candidate = json.loads(VENDOR_ROUTING_CANDIDATE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"ok": False, "errors": [f"vendor_routing_candidate_invalid:{exc}"]}

    expected_hashes = vendor_routing_source_hashes()
    candidate_hashes = candidate.get("source_hashes")
    if candidate_hashes != expected_hashes:
        errors.append("vendor_routing_candidate_source_hashes_stale")

    result = subprocess.run(
        [
            "python3",
            str(VENDOR_ROUTING_EVALUATOR),
            str(VENDOR_ROUTING_EVAL_MANIFEST),
            str(VENDOR_ROUTING_CANDIDATE),
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError:
        report = {"ok": False, "errors": ["vendor_routing_evaluator_output_invalid"]}
    if result.returncode != 0 or report.get("ok") is not True:
        errors.append("vendor_routing_candidate_score_failed")
    return {
        "ok": not errors,
        "errors": errors,
        "source_hashes": expected_hashes,
        "report": report,
    }


def compatibility_index_rows(index_text: str) -> list[tuple[str, str, str]]:
    rows: list[tuple[str, str, str]] = []
    current_group = ""
    for line in index_text.splitlines():
        heading = re.match(r"^## (.+)$", line)
        if heading:
            title = heading.group(1)
            prefix = "Legacy Compatibility Group: "
            current_group = title.removeprefix(prefix) if title.startswith(prefix) else ""
            continue
        if current_group not in LEGACY_COMPATIBILITY_GROUPS:
            continue
        if not line.startswith("| ") or " | `" not in line:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        folder_match = re.fullmatch(r"`([^`]+)`", cells[0])
        name_match = re.fullmatch(r"`([^`]+)`", cells[1])
        if not folder_match or not name_match:
            continue
        folder, name = folder_match.group(1), name_match.group(1)
        if SKILL_NAME_PATTERN.match(name):
            rows.append((current_group, folder, name))
    return rows


def routed_skill_names(index_text: str) -> set[str]:
    return {name for _, _, name in compatibility_index_rows(index_text)}


def scan_for_sensitive_names(root: Path, exclude_dirs: set[str] | None = None) -> list[str]:
    patterns = re.compile(
        r"(token|secret|apikey|api_key|oauth|credential|credentials|cookie|cookies|session|private[_-]?key|id_rsa|\.pem$|\.p12$|\.pfx$)",
        re.IGNORECASE,
    )
    hits = []
    if not root.exists():
        return hits
    for path in root.rglob("*"):
        if is_under_excluded_dir(path, root, exclude_dirs):
            continue
        rel = path.relative_to(root)
        if patterns.search(str(rel)):
            hits.append(str(rel))
    return sorted(hits)


def scan_for_sensitive_content(root: Path, exclude_dirs: set[str] | None = None) -> list[str]:
    patterns = re.compile(
        r"(sk-[A-Za-z0-9]{20,}|OPENAI_API_KEY\s*=|api[_-]?key\s*[:=]\s*['\"][A-Za-z0-9._-]{20,}|access[_-]?token\s*[:=]\s*['\"][A-Za-z0-9._-]{20,}|refresh[_-]?token\s*[:=]\s*['\"][A-Za-z0-9._-]{20,}|BEGIN (RSA|OPENSSH|PRIVATE) KEY|client_secret\s*[:=]\s*['\"][A-Za-z0-9._-]{20,}|Bearer [A-Za-z0-9._-]{20,})",
        re.IGNORECASE,
    )
    hits = []
    if not root.exists():
        return hits
    for path in root.rglob("*"):
        if is_under_excluded_dir(path, root, exclude_dirs):
            continue
        if not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:  # noqa: BLE001
            continue
        text = re.sub(r"OPENAI_API_KEY\s*=\s*__NEWAPI_TOKEN_\d+__", "__NEWAPI_TOKEN_PLACEHOLDER__", text)
        if patterns.search(text):
            hits.append(str(path.relative_to(root)))
    return sorted(hits)


def audit_role_activation_contract(candidate_root: Path | None = None) -> dict[str, object]:
    staged_audit = candidate_root / "scripts/audit_role_activation_contract.py" if candidate_root else None
    audit_script = staged_audit if staged_audit and staged_audit.is_file() else ROLE_ACTIVATION_AUDIT
    command = ["python3", str(audit_script), "--source-only", "--root", str(PROJECT)]
    if candidate_root is not None:
        command.extend(["--candidate-root", str(candidate_root)])
    result = subprocess.run(
        command,
        text=True,
        capture_output=True,
        check=False,
    )
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"ok": False, "errors": ["audit-output-invalid", result.stderr.strip()]}
    if result.returncode != 0:
        payload["ok"] = False
    return payload


def prompt_evidence_contract(
    runtime_text: str,
    full_text: str,
    role_activation: dict[str, object],
    candidate_root: Path | None,
) -> dict[str, object]:
    manifest_relative = Path(
        "portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json"
    )
    staged = candidate_root / manifest_relative if candidate_root else None
    manifest_path = staged if staged and staged.is_file() else PROJECT / manifest_relative
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        version = json.loads(RUNTIME_CONTRACT.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        manifest = {}
        version = {}
    gate_paths = manifest.get("gate_policy_entrypoints")
    evidence = manifest.get("source_evidence_sha256")
    evidence_paths: set[str] = set()
    if isinstance(gate_paths, dict):
        for paths in gate_paths.values():
            if isinstance(paths, list):
                evidence_paths.update(path for path in paths if isinstance(path, str))
    evidence_paths.add(
        "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md"
    )
    hashes_ok = isinstance(evidence, dict) and set(evidence) == evidence_paths
    for relative in evidence_paths:
        source = PROJECT / relative
        if not source.is_file() or source.is_symlink():
            hashes_ok = False
            continue
        if evidence.get(relative) != hashlib.sha256(source.read_bytes()).hexdigest():
            hashes_ok = False
    gates_ok = (
        isinstance(gate_paths, dict)
        and list(gate_paths) == list(manifest.get("routing_gate_order", []))
        and len(gate_paths) == 5
        and all(
            isinstance(paths, list)
            and bool(paths)
            and all((PROJECT / relative).is_file() for relative in paths)
            for paths in gate_paths.values()
        )
    )
    return {
        "missing_prompt_files": [
            str(path.relative_to(PROJECT))
            for path in (RUNTIME_PROMPT, FULL_PROMPT)
            if not path.is_file()
        ],
        "prompt_files_ok": RUNTIME_PROMPT.is_file() and FULL_PROMPT.is_file(),
        "runtime_bootstrap_contract": all(
            marker in runtime_text
            for marker in ("Prompt Revision 7.0.0", "runtime-manifest.json", "CODEX_HOME")
        ),
        "full_reference_contract": all(
            marker in full_text
            for marker in ("Prompt Revision 7.0.0", "runtime-manifest.json", "Gate identities:")
        ),
        "manifest_version_identity": all(
            manifest.get(field) == version.get(field)
            for field in ("runtime_version", "compatibility_version", "display_version")
        ),
        "manifest_gate_policy_contract": gates_ok,
        "manifest_source_hash_contract": hashes_ok,
        "role_activation_source_contract": role_activation.get("ok") is True,
        "routing_behavior_validator_registered": (
            "scripts/validate_runtime_routing_controls.py" in evidence_paths
            and (PROJECT / "scripts/validate_runtime_routing_controls.py").is_file()
        ),
    }

