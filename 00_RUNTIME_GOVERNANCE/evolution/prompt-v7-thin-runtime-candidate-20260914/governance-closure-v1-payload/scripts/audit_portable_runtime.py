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
VENDOR_ROUTING_CANDIDATE = PROJECT / "00_RUNTIME_GOVERNANCE/evals/vendor-agent-routing/candidate-responses.json"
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
    prompt_dir = PROJECT / "skill_system/codex-v5"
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
    try:
        text = raw.decode("utf-8-sig")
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--current-memory-profile-queue", type=Path)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--candidate-root", type=Path)
    args = parser.parse_args()
    candidate_root = args.candidate_root.resolve() if args.candidate_root else None
    portable_system_root = PORTABLE_CODEX_SKILLS / ".system"
    portable_system_entries = sorted(
        str(path.relative_to(PORTABLE_CODEX_SKILLS))
        for path in portable_system_root.rglob("SKILL.md")
        if path.is_file()
    ) if portable_system_root.exists() else []
    portable_skill_dirs = sorted(p for p in PORTABLE_CODEX_SKILLS.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
    frontmatters = {p.name: load_frontmatter(p / "SKILL.md") for p in portable_skill_dirs}
    names = [fm.get("name") for fm in frontmatters.values() if "__error__" not in fm]
    duplicate_names = sorted(name for name, count in Counter(names).items() if name and count > 1)
    frontmatter_errors = {name: fm["__error__"] for name, fm in frontmatters.items() if "__error__" in fm}

    validator_failures = []
    for skill_dir in portable_skill_dirs:
        ok, output = validate_skill(skill_dir)
        if not ok:
            validator_failures.append({"skill": skill_dir.name, "output": output})

    portable_agent_skill_dirs = sorted(
        p for p in PORTABLE_AGENT_SKILLS.iterdir() if p.is_dir() and (p / "SKILL.md").exists()
    )
    agent_frontmatters = {p.name: load_frontmatter(p / "SKILL.md") for p in portable_agent_skill_dirs}
    agent_names = [fm.get("name") for fm in agent_frontmatters.values() if "__error__" not in fm]
    agent_duplicate_names = sorted(name for name, count in Counter(agent_names).items() if name and count > 1)
    agent_frontmatter_errors = {
        name: fm["__error__"] for name, fm in agent_frontmatters.items() if "__error__" in fm
    }
    agent_validator_failures = []
    for skill_dir in portable_agent_skill_dirs:
        ok, output = validate_skill(skill_dir)
        if not ok:
            agent_validator_failures.append({"skill": skill_dir.name, "output": output})

    agent_policy, agent_policy_errors = load_agent_skills_policy()
    agent_policy_rows = agent_policy.get("skills", []) if isinstance(agent_policy.get("skills"), list) else []
    policy_names = [row.get("name") for row in agent_policy_rows if isinstance(row, dict)]
    duplicate_policy_names = sorted(name for name, count in Counter(policy_names).items() if name and count > 1)
    installed_agent_names = {name for name in agent_names if isinstance(name, str)}
    declared_agent_names = {name for name in policy_names if isinstance(name, str)}
    missing_declared_agent_skills = sorted(declared_agent_names - installed_agent_names)
    unlisted_agent_skills = sorted(installed_agent_names - declared_agent_names)
    provider_policy_errors = []
    for row in agent_policy_rows:
        if not isinstance(row, dict):
            provider_policy_errors.append("provider_policy_row_invalid")
            continue
        name = row.get("name")
        if not isinstance(name, str):
            provider_policy_errors.append("provider_policy_name_invalid")
            continue
        if row.get("activation") != "explicit-or-paishu-selected":
            provider_policy_errors.append(f"{name}: activation_invalid")
        if not isinstance(row.get("capability_domain"), str) or not row.get("capability_domain"):
            provider_policy_errors.append(f"{name}: capability_domain_missing")
        owner = row.get("paishu_owner")
        owner_exists = isinstance(owner, str) and (
            owner in ALLOWED_ROLE_OWNERS or (PORTABLE_CODEX_SKILLS / owner / "SKILL.md").exists()
        )
        if not owner_exists:
            provider_policy_errors.append(f"{name}: paishu_owner_invalid")
        if row.get("setup_policy") != "report-only-unless-authorized":
            provider_policy_errors.append(f"{name}: setup_policy_invalid")
        skill_dir = PORTABLE_AGENT_SKILLS / name
        openai_yaml = skill_dir / "agents/openai.yaml"
        if not openai_yaml.exists():
            provider_policy_errors.append(f"{name}: openai_yaml_missing")
            continue
        openai_text = openai_yaml.read_text(encoding="utf-8")
        if "allow_implicit_invocation: false" not in openai_text:
            provider_policy_errors.append(f"{name}: implicit_invocation_not_disabled")
        if f"${name}" not in openai_text:
            provider_policy_errors.append(f"{name}: default_prompt_missing_skill_token")
        skill_text = (skill_dir / "SKILL.md").read_text(encoding="utf-8") if (skill_dir / "SKILL.md").exists() else ""
        if "PAISHU" not in skill_text:
            provider_policy_errors.append(f"{name}: paishu_ownership_boundary_missing")

    nested_agent_skill_entries = sorted(
        str(path.relative_to(PORTABLE_AGENT_SKILLS))
        for path in PORTABLE_AGENT_SKILLS.glob("*/*/SKILL.md")
    )
    if nested_agent_skill_entries:
        provider_policy_errors.extend(f"nested_agent_skill:{path}" for path in nested_agent_skill_entries)
    if (PORTABLE_CODEX_SKILLS / "workctl").exists():
        provider_policy_errors.append("workctl_duplicate_codex_skill_present")
    if not PROVIDER_ADAPTER_STYLE.exists():
        provider_policy_errors.append("provider_adapter_style_missing")

    agent_validation_ok = not any(
        (
            agent_validator_failures,
            agent_frontmatter_errors,
            agent_duplicate_names,
            agent_policy_errors,
            duplicate_policy_names,
            missing_declared_agent_skills,
            unlisted_agent_skills,
            provider_policy_errors,
        )
    )

    portable_custom_agent_validation = validate_custom_agent_root(PORTABLE_CUSTOM_AGENTS)
    live_custom_agent_validation = validate_custom_agent_root(LIVE_CUSTOM_AGENTS)
    raw_custom_agent_diffs = run_diff(
        LIVE_CUSTOM_AGENTS,
        PORTABLE_CUSTOM_AGENTS,
        exclude=DIFF_EXCLUDES,
    )
    preservation_contract = load_runtime_preservation_contract()
    custom_agent_diffs, accepted_custom_agent_diffs, preservation_errors = filter_preserved_custom_agent_diffs(
        raw_custom_agent_diffs,
        preservation_contract,
    )
    if preservation_errors:
        preservation_contract["errors"] = list(preservation_contract.get("errors") or []) + preservation_errors
        preservation_contract["ok"] = False
    custom_agent_validation_ok = (
        portable_custom_agent_validation["ok"] is True
        and live_custom_agent_validation["ok"] is True
        and preservation_contract["ok"] is True
        and not custom_agent_diffs
    )

    index_text = INDEX.read_text(encoding="utf-8")
    router_text = ROUTER.read_text(encoding="utf-8")
    compatibility_rows = compatibility_index_rows(index_text)
    routed_name_counts = Counter(name for _, _, name in compatibility_rows)
    routed = set(routed_name_counts)
    installed_names = set(names)
    installed_dirs = set(frontmatters)
    missing_routed = sorted(name for name in routed if name not in installed_names and name not in installed_dirs)
    unassigned_skills = sorted(installed_names - routed)
    duplicate_compatibility_mappings = sorted(
        name for name, count in routed_name_counts.items() if count != 1
    )
    unknown_compatibility_mappings = sorted(routed - installed_names)
    active_routes = re.findall(r"^\| Active route \| `([^`]+)` \|$", index_text, flags=re.MULTILINE)
    legacy_compatibility_groups = re.findall(
        r"^## Legacy Compatibility Group: (Engineering|Content / Creative)$",
        index_text,
        flags=re.MULTILINE,
    )

    # A missing prompt is a release-blocking audit finding, not a reason for
    # this diagnostic script to crash before it can report the remaining state.
    runtime_text = RUNTIME_PROMPT.read_text(encoding="utf-8") if RUNTIME_PROMPT.exists() else ""
    full_text = FULL_PROMPT.read_text(encoding="utf-8") if FULL_PROMPT.exists() else ""
    missing_prompt_files = [
        str(path.relative_to(PROJECT))
        for path in (RUNTIME_PROMPT, FULL_PROMPT)
        if not path.exists()
    ]
    portable_role_root = PORTABLE_CODEX_SKILLS / "yonghu-preferences/user-skills"
    live_role_root = LIVE_CODEX_SKILLS / "yonghu-preferences/user-skills"
    missing_portable_role_files = [name for name in ROLE_LIBRARY_FILES if not (portable_role_root / name).exists()]
    missing_live_role_files = [name for name in ROLE_LIBRARY_FILES if not (live_role_root / name).exists()]
    role_activation_contract = audit_role_activation_contract(candidate_root)

    full_diffs = {
        "codex_skills": run_diff(LIVE_CODEX_SKILLS, PORTABLE_CODEX_SKILLS, exclude=DIFF_EXCLUDES),
        "codex_memories": run_diff(LIVE_CODEX_MEMORIES, PORTABLE_CODEX_MEMORIES, exclude=DIFF_EXCLUDES),
        "custom_agents": custom_agent_diffs,
        "agent_skills": run_diff(LIVE_AGENT_SKILLS, PORTABLE_AGENT_SKILLS, exclude=DIFF_EXCLUDES),
    }


    result = {
        "managed_system_boundary": {
            "authority": "live Codex-managed .system only",
            "portable_system_root": str(portable_system_root),
            "portable_system_entries": portable_system_entries,
            "ok": not portable_system_entries,
        },
        "portable_counts": {
            "codex_skills": count_skill_files(PORTABLE_CODEX_SKILLS),
            "custom_agents": len(custom_agent_files(PORTABLE_CUSTOM_AGENTS)),
            "agent_skills": count_skill_files(PORTABLE_AGENT_SKILLS),
            "memory_files": count_files(PORTABLE_CODEX_MEMORIES, exclude_dirs={".git"}),
        },
        "live_counts": {
            "codex_skills": count_skill_files(LIVE_CODEX_SKILLS),
            "custom_agents": len(custom_agent_files(LIVE_CUSTOM_AGENTS)),
            "agent_skills": count_skill_files(LIVE_AGENT_SKILLS),
            "memory_files": count_files(LIVE_CODEX_MEMORIES, exclude_dirs={".git"}),
        },
        "diffs": {name: lines[:50] for name, lines in full_diffs.items()},
        "diff_summary": {
            name: {"total": len(lines), "returned": min(len(lines), 50), "truncated": len(lines) > 50}
            for name, lines in full_diffs.items()
        },
        "skill_content_parity": {
            "live_vs_portable": skill_content_parity(LIVE_CODEX_SKILLS, PORTABLE_CODEX_SKILLS),
            "authority": "portable-runtime/.codex/skills",
        },
        "skill_validation": {
            "portable_skill_dirs": len(portable_skill_dirs),
            "validator_failures": validator_failures,
            "frontmatter_errors": frontmatter_errors,
            "duplicate_frontmatter_names": duplicate_names,
        },
        "agent_skill_validation": {
            "portable_skill_dirs": len(portable_agent_skill_dirs),
            "validator_failures": agent_validator_failures,
            "frontmatter_errors": agent_frontmatter_errors,
            "duplicate_frontmatter_names": agent_duplicate_names,
            "policy_errors": agent_policy_errors,
            "duplicate_policy_names": duplicate_policy_names,
            "missing_declared_skills": missing_declared_agent_skills,
            "unlisted_skills": unlisted_agent_skills,
            "provider_policy_errors": provider_policy_errors,
            "explicit_policy_errors": provider_policy_errors,
            "ok": agent_validation_ok,
        },
        "custom_agent_validation": {
            "authority": "portable-runtime/.codex/agents",
            "live_mirror": "$HOME/.codex/agents",
            "portable": portable_custom_agent_validation,
            "live": live_custom_agent_validation,
            "parity_diffs": custom_agent_diffs,
            "accepted_preserved_live_only_diffs": accepted_custom_agent_diffs,
            "preservation_contract": preservation_contract,
            "ok": custom_agent_validation_ok,
        },
        "vendor_agent_routing": audit_vendor_routing_eval(),
        "routing": {
            "routed_skill_count": len(routed),
            "missing_routed_skills": missing_routed,
            "unassigned_skills": unassigned_skills,
            "duplicate_compatibility_mappings": duplicate_compatibility_mappings,
            "unknown_compatibility_mappings": unknown_compatibility_mappings,
            "compatibility_index_complete": not any(
                (unassigned_skills, duplicate_compatibility_mappings, unknown_compatibility_mappings)
            ),
            "active_route": active_routes[0] if len(active_routes) == 1 else None,
            "active_route_count": len(active_routes),
            "active_route_ok": active_routes == [ACTIVE_SOURCE_ROUTE],
            "legacy_compatibility_groups": legacy_compatibility_groups,
            "legacy_compatibility_groups_ok": legacy_compatibility_groups == list(LEGACY_COMPATIBILITY_GROUPS),
            "legacy_groups_are_not_routes": "They are not active routes." in index_text,
        },
        "role_library": {
            "expected_files": len(ROLE_LIBRARY_FILES),
            "missing_live_files": missing_live_role_files,
            "missing_portable_files": missing_portable_role_files,
        },
        "role_activation_contract": role_activation_contract,
        "special_assets": {
            "brand_visual_skill": (PORTABLE_CODEX_SKILLS / "brand-visual-asset-system/SKILL.md").exists(),
            "gpt_image_2_skill": (PORTABLE_CODEX_SKILLS / "gpt-image-2-visual-engine/SKILL.md").exists(),
            "paishu_content_skill": (PORTABLE_CODEX_SKILLS / "paishu-content-file-design/SKILL.md").exists(),
            "agently_mail_skill": (PORTABLE_AGENT_SKILLS / "agently-mail/SKILL.md").exists(),
            "paishu_ceo_custom_agent": (PORTABLE_CUSTOM_AGENTS / "paishu-ceo-agent.toml").is_file(),
            "paishu_cleaner_custom_agent": (PORTABLE_CUSTOM_AGENTS / "paishu-cleaner-agent.toml").is_file(),
        },
        "prompt_constants": {
            "missing_prompt_files": missing_prompt_files,
            "prompt_files_ok": not missing_prompt_files,
            "runtime_has_portable_runtime": "PORTABLE_RUNTIME_ROOT" in runtime_text,
            "runtime_has_custom_agents": (
                "PORTABLE_CODEX_AGENTS" in runtime_text and "$CODEX_HOME/agents" in runtime_text
            ),
            "runtime_has_restore_rule": (
                "restore `portable-runtime/.codex/skills`" in runtime_text
                or ("portable-runtime/.codex/skills" in runtime_text and "$HOME/.codex/skills" in runtime_text)
            ),
            "runtime_has_local_knowledge": "LOCAL_KNOWLEDGE_ROOT" in runtime_text and "LOCAL_KNOWLEDGE_RULES" in runtime_text,
            "runtime_has_passive_trigger_rule": "Passive trigger rule" in runtime_text or "被动触发规则" in runtime_text,
            "runtime_has_content_knowledge_gate": "content-knowledge-gate-style.md" in runtime_text,
            "runtime_has_role_mesh": "role-mesh-style.md" in runtime_text and "KG0-KG3" in runtime_text,
            "runtime_has_minimal_role_activation": "最小角色激活" in runtime_text,
            "runtime_has_dependency_version_gate": "运行时依赖一致性" in runtime_text,
            "runtime_has_ceo_scope_auto_delegation": (
                "CEO_SCOPE_V1" in runtime_text and "paishu-ceo-agent" in runtime_text and "自动派出" in runtime_text
            ),
            "runtime_has_exact_ceo_handoff_schema": has_exact_ceo_handoff_doc_contract(
                runtime_text
            ),
            "runtime_has_cleaner_scope_auto_delegation": (
                "CLEANER_SCOPE_V1" in runtime_text
                and "paishu-cleaner-agent" in runtime_text
                and "CEO_SCOPE_V1" in runtime_text
                and "只读 `SCAN`" in runtime_text
            ),
            "runtime_has_cleaner_priority_contract": all(
                marker in runtime_text
                for marker in (
                    "paishu-cleaner/scan-report-v2",
                    "P0 是最高优先级、证据完备的固定 OS 垃圾类别",
                    "P1 是分组合并或移动预览",
                    "P2 逐项复核",
                    "P3 是延后、未知或证据不完整",
                    "P4 是保护、禁止或明确保留",
                    "P0-P4 只是清理优先级",
                )
            ),
            "runtime_has_cleaner_high_risk_contract": all(
                marker in runtime_text
                for marker in (
                    "AUDIT_HIGH_RISK",
                    "REVIEW_HIGH_RISK_SELECTION",
                    "paishu-cleaner/high-risk-audit-report-v1",
                    "paishu-cleaner/high-risk-review-intake-v1",
                    "【PAISHU 高风险治理资产选择单 v1】",
                    "长记忆",
                    "Live",
                    "Current",
                    "mutation_authority=false",
                )
            ),
            "runtime_has_governance_master_scope_auto_delegation": all(
                marker in runtime_text
                for marker in (
                    "GOVERNANCE_MASTER_SCOPE_V1",
                    "GOVERNANCE_MASTER",
                    "paishu-ceo-agent",
                    "mutation_authority=false",
                    "direct_dispatch=false",
                )
            ),
            "runtime_has_content_design_scope_auto_delegation": all(
                marker in runtime_text
                for marker in (
                    "CONTENT_DESIGN_SCOPE_V1",
                    "paishu-content-design-agent",
                    "content brief",
                    "knowledge-gate receipt",
                    "mutation_authority=false",
                    "waiting_input",
                )
            ),
            "runtime_has_executive_owner_dispatch": all(
                marker in runtime_text
                for marker in (
                    "EXECUTIVE_OWNER_DISPATCH_V1",
                    "Host -> Owner Agent -> Skill",
                    "executive-skill-capability-map.json",
                    "恰好一个 primary Owner",
                )
            ),
            "runtime_has_patch_action_bridge": all(
                marker in runtime_text
                for marker in (
                    ACTIVE_PROMPT_REVISION_MARKER,
                    "A1 -> legacy/internal A3",
                    "A2 -> legacy/internal A4",
                )
            ),
            "live_global_agents_matches_runtime": (
                LIVE_GLOBAL_AGENTS.is_file()
                and RUNTIME_PROMPT.is_file()
                and LIVE_GLOBAL_AGENTS.read_bytes() == RUNTIME_PROMPT.read_bytes()
            ),
            "full_has_portable_runtime": (
                "Portable runtime mirror" in full_text or "Canonical portable runtime" in full_text
            ),
            "full_has_custom_agents": (
                "Canonical personal custom agents" in full_text and "$CODEX_HOME/agents" in full_text
            ),
            "full_has_passive_trigger_note": (
                "passive routing capabilities" in full_text
                or "passive trigger discipline" in full_text
                or "被动路由能力" in full_text
            ),
            "full_has_content_knowledge_gate": "content-knowledge-gate-style.md" in full_text,
            "full_has_role_mesh": "role-mesh-style.md" in full_text and "Role Mesh" in full_text,
            "full_has_minimal_role_activation": "最小角色激活" in full_text,
            "full_has_dependency_version_gate": "运行时依赖一致性" in full_text,
            "full_has_ceo_scope_auto_delegation": (
                "CEO_SCOPE_V1" in full_text and "paishu-ceo-agent" in full_text and "自动派出" in full_text
            ),
            "full_has_exact_ceo_handoff_schema": has_exact_ceo_handoff_doc_contract(
                full_text
            ),
            "full_has_cleaner_scope_auto_delegation": (
                "CLEANER_SCOPE_V1" in full_text
                and "paishu-cleaner-agent" in full_text
                and "CEO_SCOPE_V1" in full_text
                and "P0-P4" in full_text
            ),
            "full_has_cleaner_priority_contract": all(
                marker in full_text
                for marker in (
                    "paishu-cleaner/scan-report-v2",
                    "P0 是最高优先级、证据完备的固定 OS 垃圾类别",
                    "P1 是分组合并或移动预览",
                    "P2 逐项复核",
                    "P3 延后/未知/证据不完整",
                    "P4 保护/禁止/明确保留",
                    "P0-P4 只是清理优先级",
                )
            ),
            "full_has_cleaner_high_risk_contract": all(
                marker in full_text
                for marker in (
                    "AUDIT_HIGH_RISK",
                    "REVIEW_HIGH_RISK_SELECTION",
                    "paishu-cleaner/high-risk-audit-report-v1",
                    "paishu-cleaner/high-risk-review-intake-v1",
                    "【PAISHU 高风险治理资产选择单 v1】",
                    "长记忆",
                    "Live",
                    "Current",
                    "mutation_authority=false",
                )
            ),
            "full_has_governance_master_scope_auto_delegation": all(
                marker in full_text
                for marker in (
                    "GOVERNANCE_MASTER_SCOPE_V1",
                    "GOVERNANCE_MASTER",
                    "paishu-ceo-agent",
                    "mutation_authority=false",
                    "direct_dispatch=false",
                )
            ),
            "full_has_content_design_scope_auto_delegation": all(
                marker in full_text
                for marker in (
                    "CONTENT_DESIGN_SCOPE_V1",
                    "paishu-content-design-agent",
                    "content brief",
                    "knowledge-gate receipt",
                    "mutation_authority=false",
                    "waiting_input",
                )
            ),
            "full_has_executive_owner_dispatch": all(
                marker in full_text
                for marker in (
                    "EXECUTIVE_OWNER_DISPATCH_V1",
                    "Host -> Owner Agent -> Skill",
                    "executive-skill-capability-map.json",
                    "恰好一个 primary Owner",
                )
            ),
            "full_has_patch_action_bridge": all(
                marker in full_text
                for marker in (
                    ACTIVE_PROMPT_REVISION_MARKER,
                    "A1 -> legacy/internal A3",
                    "A2 -> legacy/internal A4",
                )
            ),
            "portable_has_content_knowledge_gate": CONTENT_GATE.exists(),
            "portable_has_role_mesh": ROLE_MESH.exists(),
            "portable_has_ceo_scope_routing": (
                ROUTING_CORE.is_file()
                and "CEO_SCOPE_V1" in ROUTING_CORE.read_text(encoding="utf-8")
                and "paishu-ceo-agent" in ROUTING_CORE.read_text(encoding="utf-8")
            ),
            "portable_has_exact_ceo_handoff_schema": (
                ROUTING_CORE.is_file()
                and has_exact_ceo_handoff_doc_contract(
                    ROUTING_CORE.read_text(encoding="utf-8")
                )
                and CEO_AGENT_RUNTIME.is_file()
                and has_exact_ceo_handoff_doc_contract(
                    CEO_AGENT_RUNTIME.read_text(encoding="utf-8")
                )
                and CEO_ROUTING_POLICY.is_file()
                and has_exact_ceo_routing_policy_handoff(
                    CEO_ROUTING_POLICY.read_text(encoding="utf-8")
                )
                and CEO_CONTROL_PLANE_CONTRACT.is_file()
                and all(
                    marker in CEO_CONTROL_PLANE_CONTRACT.read_text(encoding="utf-8")
                    for marker in (
                        '"route_contract": "CEO_SCOPE_V1"',
                        '"mode": "<selected mode>"',
                        '"match_reason": "<policy reason>"',
                        '"scope": "<bounded scope>"',
                        "handoff.match_reason",
                        "handoff=null",
                    )
                )
            ),
            "portable_has_cleaner_scope_routing": (
                ROUTING_CORE.is_file()
                and "CLEANER_SCOPE_V1" in ROUTING_CORE.read_text(encoding="utf-8")
                and "paishu-cleaner-agent" in ROUTING_CORE.read_text(encoding="utf-8")
                and ROUTING_CORE.read_text(encoding="utf-8").find("CEO_SCOPE_V1 Automatic")
                < ROUTING_CORE.read_text(encoding="utf-8").find("CLEANER_SCOPE_V1 Automatic")
            ),
            "portable_has_cleaner_priority_contract": (
                ROUTING_CORE.is_file()
                and has_portable_cleaner_priority_contract(
                    ROUTING_CORE.read_text(encoding="utf-8")
                )
            ),
            "portable_has_cleaner_high_risk_contract": (
                ROUTING_CORE.is_file()
                and all(
                    marker in ROUTING_CORE.read_text(encoding="utf-8")
                    for marker in (
                        "AUDIT_HIGH_RISK",
                        "REVIEW_HIGH_RISK_SELECTION",
                        "paishu-cleaner/high-risk-audit-report-v1",
                        "paishu-cleaner/high-risk-review-intake-v1",
                        "【PAISHU 高风险治理资产选择单 v1】",
                        "platform/long memory",
                        "Live runtime",
                        "Current package artifacts",
                        "mutation_authority=false",
                    )
                )
            ),
            "portable_has_governance_master_scope_routing": (
                ROUTING_CORE.is_file()
                and "GOVERNANCE_MASTER_SCOPE_V1" in ROUTING_CORE.read_text(encoding="utf-8")
                and "paishu-ceo-agent" in ROUTING_CORE.read_text(encoding="utf-8")
                and ROUTING_CORE.read_text(encoding="utf-8").find("CLEANER_SCOPE_V1 Automatic")
                < ROUTING_CORE.read_text(encoding="utf-8").find("GOVERNANCE_MASTER_SCOPE_V1 Post-Gate")
            ),
            "portable_has_content_design_scope_routing": (
                ROUTING_CORE.is_file()
                and "CONTENT_DESIGN_SCOPE_V1" in ROUTING_CORE.read_text(encoding="utf-8")
                and "paishu-content-design-agent" in ROUTING_CORE.read_text(encoding="utf-8")
                and "paishu-content-design-agent/routing-signals-v1" in ROUTING_CORE.read_text(encoding="utf-8")
                and "content_asset_package_requires_content_design_control_plane" in ROUTING_CORE.read_text(encoding="utf-8")
                and ROUTING_CORE.read_text(encoding="utf-8").find("GOVERNANCE_MASTER_SCOPE_V1 Post-Gate")
                < ROUTING_CORE.read_text(encoding="utf-8").find("CONTENT_DESIGN_SCOPE_V1 Automatic")
            ),
            "portable_has_executive_owner_dispatch": (
                ROUTING_CORE.is_file()
                and all(
                    marker in ROUTING_CORE.read_text(encoding="utf-8")
                    for marker in (
                        "EXECUTIVE_OWNER_DISPATCH_V1 Post-Gate Owner Dispatch",
                        "Host -> Owner Agent -> Skill",
                        "executive-skill-capability-map.json",
                        "exactly one primary Owner",
                    )
                )
                and ROUTING_CORE.read_text(encoding="utf-8").find("CONTENT_DESIGN_SCOPE_V1 Automatic")
                < ROUTING_CORE.read_text(encoding="utf-8").find("EXECUTIVE_OWNER_DISPATCH_V1 Post-Gate")
            ),
            "portable_has_governance_master_read_only_contract": (
                ROUTING_CORE.is_file()
                and all(
                    marker in ROUTING_CORE.read_text(encoding="utf-8")
                    for marker in (
                        "governance-master/route-plan-v1",
                        "mutation_authority=false",
                        "direct_dispatch=false",
                        "cannot create",
                        "two governance domains",
                    )
                )
            ),
            "role_activation_contract_ok": role_activation_contract.get("ok") is True,
        },
        "sensitive_name_hits": scan_for_sensitive_names(PORTABLE, exclude_dirs={".git"}),
        "sensitive_content_hits": scan_for_sensitive_content(PORTABLE, exclude_dirs={".git"}),
    }

    result["prompt_constants"] = prompt_evidence_contract(
        runtime_text, full_text, role_activation_contract, candidate_root
    )
    validation = result.get("skill_validation", {})
    routing_state = result.get("routing", {})
    prompt_state = result.get("prompt_constants", {})
    source_ok = bool(
        result.get("managed_system_boundary", {}).get("ok") is True
        and not validation.get("validator_failures")
        and not validation.get("frontmatter_errors")
        and not validation.get("duplicate_frontmatter_names")
        and result.get("agent_skill_validation", {}).get("ok") is True
        and result.get("custom_agent_validation", {}).get("ok") is True
        and result.get("vendor_agent_routing", {}).get("ok") is True
        and not routing_state.get("missing_routed_skills")
        and not routing_state.get("unassigned_skills")
        and not routing_state.get("duplicate_compatibility_mappings")
        and not routing_state.get("unknown_compatibility_mappings")
        and routing_state.get("compatibility_index_complete") is True
        and routing_state.get("active_route") == ACTIVE_SOURCE_ROUTE
        and routing_state.get("active_route_count") == 1
        and routing_state.get("active_route_ok") is True
        and routing_state.get("legacy_compatibility_groups_ok") is True
        and routing_state.get("legacy_groups_are_not_routes") is True
        and result.get("role_activation_contract", {}).get("ok") is True
        and not result.get("sensitive_content_hits")
        and bool(prompt_state)
        and not prompt_state.get("missing_prompt_files")
        and all(
            value is True
            for key, value in prompt_state.items()
            if key != "missing_prompt_files"
        )
    )
    result["source_ok"] = source_ok
    result["mirror_ok"] = not any(result.get("diffs", {}).values())
    result["ok"] = source_ok and result["mirror_ok"]
    exit_ok = source_ok if args.source_only else result["ok"]
    if args.current_memory_profile_queue is not None:
        spec = importlib.util.spec_from_file_location("current_profile_queue_gate", PORTABLE_CEO_AGENT / "scripts/task_queue.py")
        engine = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(engine)
        profile = engine.current_profile_exit_gate(args.current_memory_profile_queue, PROJECT)
        non_memory_ok = bool(
            result.get("managed_system_boundary", {}).get("ok") is True
            and not any(lines for name, lines in result.get("diffs", {}).items() if name != "codex_memories" and not (profile.get("scope")=="current-profile-v4" and name=="codex_skills"))
            and not validation.get("validator_failures")
            and not validation.get("frontmatter_errors")
            and not validation.get("duplicate_frontmatter_names")
            and result.get("agent_skill_validation", {}).get("ok") is True
            and result.get("custom_agent_validation", {}).get("ok") is True
            and result.get("vendor_agent_routing", {}).get("ok") is True
            and not routing_state.get("missing_routed_skills")
            and not routing_state.get("unassigned_skills")
            and not routing_state.get("duplicate_compatibility_mappings")
            and not routing_state.get("unknown_compatibility_mappings")
            and routing_state.get("compatibility_index_complete") is True
            and routing_state.get("active_route") == ACTIVE_SOURCE_ROUTE
            and routing_state.get("active_route_count") == 1
            and routing_state.get("active_route_ok") is True
            and routing_state.get("legacy_compatibility_groups_ok") is True
            and routing_state.get("legacy_groups_are_not_routes") is True
            and result.get("role_activation_contract", {}).get("ok") is True
            and not result.get("sensitive_content_hits")
            and bool(prompt_state)
            and not prompt_state.get("missing_prompt_files")
            and all(
                value is True
                for key, value in prompt_state.items()
                if key != "missing_prompt_files"
            )
        )
        result["raw_audit_ok"] = result["ok"]
        result["current_profile"] = profile
        result["current_profile_ok"] = bool(non_memory_ok)
        result["exit_contract"] = "explicit-current-profile-v4" if profile.get("scope")=="current-profile-v4" else "explicit-current-profile-v3"
        exit_ok = result["current_profile_ok"]
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if exit_ok is not True:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
