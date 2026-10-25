#!/usr/bin/env python3
"""Validate the PAISHU CEO custom Agent and its governance boundary.

The default mode is a release gate: the canonical Portable definition and the
personal Live definition must both exist and be byte-identical, while the
superseded Skill carrier must be absent from both runtimes.  Migration tooling
may use ``--portable-only`` and ``--allow-legacy-skill`` explicitly while the
replacement is staged, but the default remains strict.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path
from typing import Any

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import validate_paishu_ceo_support as _ceo_support
from validate_paishu_ceo_support import *


PROJECT = Path(__file__).resolve().parents[1]
AGENT_NAME = "paishu-ceo-agent"
PORTABLE_CODEX_HOME = PROJECT / "portable-runtime/.codex"
PORTABLE_AGENTS = PORTABLE_CODEX_HOME / "agents"
PORTABLE_CONFIG = PORTABLE_AGENTS / f"{AGENT_NAME}.toml"
AGENT_RESOURCES = PORTABLE_AGENTS / AGENT_NAME
LIVE_CODEX_HOME = Path(
    os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))
).expanduser()
LIVE_CONFIG = LIVE_CODEX_HOME / "agents" / f"{AGENT_NAME}.toml"
RUNTIME_PRESERVATION_CONTRACT = (
    PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json"
)


def preserved_live_only_agent_files(errors: list[str]) -> set[str]:
    _ceo_support.PROJECT = PROJECT
    _ceo_support.AGENT_RESOURCES = AGENT_RESOURCES
    _ceo_support.RUNTIME_PRESERVATION_CONTRACT = RUNTIME_PRESERVATION_CONTRACT
    return _ceo_support.preserved_live_only_agent_files(errors)


def resource_tree_parity(live_root: Path, errors: list[str]) -> bool:
    _ceo_support.PROJECT = PROJECT
    _ceo_support.AGENT_RESOURCES = AGENT_RESOURCES
    _ceo_support.RUNTIME_PRESERVATION_CONTRACT = RUNTIME_PRESERVATION_CONTRACT
    return _ceo_support.resource_tree_parity(live_root, errors)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


LEGACY_SKILLS = (
    PORTABLE_CODEX_HOME / "skills" / AGENT_NAME,
    LIVE_CODEX_HOME / "skills" / AGENT_NAME,
)

MIN_UNIT_TESTS = 150
MIN_EVAL_CASES = 24
MIN_NEGATIVE_EVALS = 10
MIN_POSITIVE_EVALS = 12
MIN_UNNAMED_POSITIVE_EVALS = 4
MIN_NEAR_MISS_NEGATIVE_EVALS = 4
MIN_GOVERNANCE_MASTER_EVALS = 8


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--portable-only",
        action="store_true",
        help="validate canonical Portable assets without requiring the Live mirror",
    )
    parser.add_argument(
        "--allow-legacy-skill",
        action="store_true",
        help=(
            "temporarily report a same-name Portable/Live Skill as a warning; "
            "never use this flag for a final release gate"
        ),
    )
    parser.add_argument("--package-runtime", action="store_true", help="validate an evidence-bound materialized Current runtime, not developer regressions")
    parser.add_argument("--package-runtime-preflight", action="store_true", help="read-only materialized Current profile proof only")
    return parser.parse_args()


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT))
    except ValueError:
        return str(path)


def read_text(path: Path, errors: list[str]) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"cannot read {display_path(path)}: {exc}")
        return ""


def load_toml(path: Path, errors: list[str]) -> dict[str, Any]:
    try:
        with path.open("rb") as handle:
            value = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        errors.append(f"invalid custom Agent TOML {display_path(path)}: {exc}")
        return {}
    if not isinstance(value, dict):
        errors.append("custom Agent TOML must contain a top-level table")
        return {}
    return value


def require_tokens(
    label: str,
    text: str,
    tokens: tuple[str, ...] | list[str],
    errors: list[str],
    *,
    case_sensitive: bool = False,
) -> None:
    haystack = text if case_sensitive else text.casefold()
    for token in tokens:
        needle = token if case_sensitive else token.casefold()
        if needle not in haystack:
            errors.append(f"{label} missing governance token: {token}")


def require_any_phrase(
    label: str,
    text: str,
    phrases: tuple[str, ...],
    errors: list[str],
) -> None:
    lowered = text.casefold()
    if not any(phrase.casefold() in lowered for phrase in phrases):
        errors.append(f"{label} missing required statement: {' | '.join(phrases)}")


def compile_python(path: Path) -> str | None:
    try:
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
    except (OSError, SyntaxError, UnicodeError) as exc:
        return str(exc)
    return None


def historical_v3_contract_fixture() -> bytes | None:
    """Derive the frozen v3 test source from the reviewed V7 path rotation."""
    if os.environ.get("PAISHU_CURRENT_PROFILE_TEST_SOURCE"):
        return None
    source = (PROJECT / "scripts/current_package_contract.py").read_bytes()
    digest = hashlib.sha256(source).hexdigest()
    if digest == PACKAGE_RUNTIME_CP_SHA256_DOCS:
        # Preserve the exact historical engine fixture while current package
        # validation retains its independently reviewed documentation allowance.
        row = b"    'docs/operations/memory-freshness-resolver.md': 'de13a71f7101ea20a2ae24c6fbc1eaa46e86c6cb828bd879164d4f7bceb27a26',\n"
        if source.count(row) != 1:
            raise ValueError("historical_v3_fixture_document_allowance_drift")
        historical = source.replace(row, b"", 1)
        if hashlib.sha256(historical).hexdigest() != PACKAGE_RUNTIME_CP_SHA256:
            raise ValueError("historical_v3_fixture_frozen_hash_mismatch")
        return historical
    if digest == PACKAGE_RUNTIME_CP_SHA256:
        return None
    if digest != PACKAGE_RUNTIME_CP_SHA256_V5:
        raise ValueError("historical_v3_fixture_unreviewed_current_contract")
    replacements = (
        (b'    "skill_system/codex",', b'    "skill_system/codex-v5",'),
        (b'"Current.system-prompt-runtime.md": "skill_system/codex/codex-prompt-v7.0-runtime.md"',
         b'"Current.system-prompt-runtime.md": "skill_system/codex-v5/codex-prompt-v6.0-runtime.md"'),
        (b'"Current.system-prompt-full.md": "skill_system/codex/codex-prompt-v7.0-full.md"',
         b'"Current.system-prompt-full.md": "skill_system/codex-v5/codex-prompt-v6.0-full.md"'),
    )
    for current, historical in replacements:
        if source.count(current) != 1:
            raise ValueError("historical_v3_fixture_path_rotation_drift")
        source = source.replace(current, historical, 1)
    if hashlib.sha256(source).hexdigest() != PACKAGE_RUNTIME_CP_SHA256:
        raise ValueError("historical_v3_fixture_frozen_hash_mismatch")
    return source


UNIT_TEST_TIMEOUT_SECONDS = 600


def run_tests() -> tuple[int, str | None]:
    tests_dir = AGENT_RESOURCES / "tests"
    if not tests_dir.is_dir():
        return 0, f"missing test directory: {display_path(tests_dir)}"
    try:
        with tempfile.TemporaryDirectory(prefix="paishu-v3-contract-test-") as scratch:
            # Developer fixture tests must not inherit a production Root context.
            root_context_keys = {
                "PAISHU_CURRENT_PROFILE_PROJECT", "PAISHU_CURRENT_PROFILE_QUEUE_ID",
                "PAISHU_CURRENT_PROFILE_ENVELOPE", "PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256",
                "PAISHU_POSTBUILD_ROOT_CONTEXT", "PAISHU_POSTBUILD_ROOT_CONTEXT_SHA256",
                "PAISHU_POSTBUILD_CONSUMER_VIEW",
            }
            test_env = {key: value for key, value in os.environ.items()
                        if key not in root_context_keys}
            historical = historical_v3_contract_fixture()
            if historical is not None:
                fixture = Path(scratch) / "current_package_contract_v3.py"
                fixture.write_bytes(historical)
                fixture.chmod(0o600)
                test_env = {**test_env, "PAISHU_CURRENT_PROFILE_TEST_SOURCE": str(fixture)}
            result = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "unittest",
                    "discover",
                    "-s",
                    str(tests_dir),
                    "-v",
                ],
                cwd=AGENT_RESOURCES,
                env=test_env,
                text=True,
                capture_output=True,
                check=False,
                timeout=UNIT_TEST_TIMEOUT_SECONDS,
            )
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        if isinstance(stdout, bytes):
            stdout = stdout.decode("utf-8", errors="replace")
        if isinstance(stderr, bytes):
            stderr = stderr.decode("utf-8", errors="replace")
        combined = stdout + stderr
        match = re.search(r"Ran (\d+) tests?", combined)
        count = int(match.group(1)) if match else 0
        return count, f"UNIT_TEST_TIMEOUT timeout_seconds={UNIT_TEST_TIMEOUT_SECONDS} partial_count={count}"
    except OSError as exc:
        return 0, f"UNIT_TEST_LAUNCH_FAILURE {exc}"
    except ValueError as exc:
        return 0, f"UNIT_TEST_FIXTURE_FAILURE {exc}"
    combined = result.stdout + result.stderr
    match = re.search(r"Ran (\d+) tests?", combined)
    count = int(match.group(1)) if match else 0
    return count, None if result.returncode == 0 else combined[-6000:]


def eval_activation(case: dict[str, Any]) -> bool | None:
    for key in ("must_route", "should_activate", "expected_activation"):
        value = case.get(key)
        if isinstance(value, bool):
            return value
    return None


def load_eval_cases(errors: list[str]) -> list[dict[str, Any]]:
    path = AGENT_RESOURCES / "evals/cases.json"
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeError) as exc:
        errors.append(f"invalid eval cases: {exc}")
        return []

    if isinstance(raw, dict):
        raw = raw.get("cases")
    if not isinstance(raw, list):
        errors.append("eval suite must be a list or an object with a cases list")
        return []

    cases: list[dict[str, Any]] = []
    ids: set[str] = set()
    for position, value in enumerate(raw, start=1):
        if not isinstance(value, dict):
            errors.append(f"eval case {position} must be an object")
            continue
        case_id = value.get("id")
        prompt = value.get("prompt")
        if not isinstance(case_id, str) or not case_id.strip():
            errors.append(f"eval case {position} has no non-empty id")
        elif case_id in ids:
            errors.append(f"duplicate eval case id: {case_id}")
        else:
            ids.add(case_id)
        if not isinstance(prompt, str) or not prompt.strip():
            errors.append(f"eval case {case_id or position} has no non-empty prompt")
        if eval_activation(value) is None:
            errors.append(
                f"eval case {case_id or position} must declare must_route, "
                "should_activate, or expected_activation as a boolean"
            )
        cases.append(value)
    return cases


def run_eval_cases() -> tuple[int, int, str | None]:
    policy = AGENT_RESOURCES / "scripts/routing_policy.py"
    cases = AGENT_RESOURCES / "evals/cases.json"
    try:
        result = subprocess.run(
            [sys.executable, "-B", str(policy), "--eval-cases", str(cases)],
            cwd=AGENT_RESOURCES,
            text=True,
            capture_output=True,
            check=False,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 0, 0, str(exc)
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return 0, 0, (result.stdout + result.stderr)[-6000:]
    results = payload.get("results") if isinstance(payload, dict) else None
    passed = len(results) if isinstance(results, list) and payload.get("ok") is True else 0
    total = len(results) if isinstance(results, list) else 0
    failure = None if result.returncode == 0 and passed == total else json.dumps(payload, ensure_ascii=False)[-6000:]
    return passed, total, failure


def run_governance_master_eval_cases() -> tuple[int, int, str | None]:
    policy = AGENT_RESOURCES / "scripts/governance_master_policy.py"
    cases = AGENT_RESOURCES / "evals/governance-master-cases.json"
    try:
        result = subprocess.run(
            [sys.executable, "-B", str(policy), "--eval-cases", str(cases)],
            cwd=AGENT_RESOURCES,
            text=True,
            capture_output=True,
            check=False,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 0, 0, str(exc)
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return 0, 0, (result.stdout + result.stderr)[-6000:]
    results = payload.get("results") if isinstance(payload, dict) else None
    passed = len(results) if isinstance(results, list) and payload.get("ok") is True else 0
    total = len(results) if isinstance(results, list) else 0
    failure = None if result.returncode == 0 and passed == total else json.dumps(payload, ensure_ascii=False)[-6000:]
    return passed, total, failure


def run_internal_capability_gate() -> tuple[dict[str, Any] | None, str | None]:
    validator = AGENT_RESOURCES / "scripts/validate_internal_capabilities.py"
    try:
        result = subprocess.run(
            [sys.executable, "-B", str(validator)],
            cwd=AGENT_RESOURCES,
            text=True,
            capture_output=True,
            check=False,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, str(exc)
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return None, (result.stdout + result.stderr)[-6000:]
    if result.returncode != 0 or not isinstance(payload, dict) or payload.get("ok") is not True:
        return None, (result.stdout + result.stderr)[-6000:]
    return payload, None














def validate_governance_files(errors: list[str]) -> tuple[int, int, int, str | None]:
    runtime = read_text(AGENT_RESOURCES / "AGENT_RUNTIME.md", errors)
    control = read_text(
        AGENT_RESOURCES / "contracts/control-plane-contract.md", errors
    )
    single_entry = read_text(
        AGENT_RESOURCES / "contracts/single-entry-contract.md", errors
    )
    capability_registry = read_text(
        AGENT_RESOURCES / "contracts/internal-capability-registry.json", errors
    )
    runtime_assets = read_text(
        AGENT_RESOURCES / "contracts/runtime-asset-governance-contract.md", errors
    )
    capsule = read_text(
        AGENT_RESOURCES / "contracts/owner-environment-capsule.md", errors
    )
    audit = read_text(AGENT_RESOURCES / "contracts/g01-g15-audit.md", errors)
    audit_validator = read_text(
        AGENT_RESOURCES / "scripts/validate_audit_artifacts.py", errors
    )
    queue_contract = read_text(
        AGENT_RESOURCES / "contracts/status-audit-remediate-queue.md", errors
    )
    task_queue = read_text(AGENT_RESOURCES / "scripts/task_queue.py", errors)
    evolution = read_text(
        AGENT_RESOURCES / "contracts/skill-evolution-contract.md", errors
    )
    self_evolution = read_text(
        AGENT_RESOURCES / "contracts/agent-self-evolution-contract.md", errors
    )
    routing_policy = read_text(
        AGENT_RESOURCES / "scripts/routing_policy.py", errors
    )
    governance_master_policy = read_text(
        AGENT_RESOURCES / "scripts/governance_master_policy.py", errors
    )
    governance_master_contract = read_text(
        AGENT_RESOURCES / "contracts/governance-master-contract.md", errors
    )
    capsule_builder = read_text(
        AGENT_RESOURCES / "scripts/build_owner_capsule.py", errors
    )
    skill_factory = read_text(
        AGENT_RESOURCES / "scripts/skill_factory.py", errors
    )
    export_script = read_text(
        AGENT_RESOURCES / "scripts/export_visible_threads.py", errors
    )

    require_tokens(
        "AGENT_RUNTIME.md",
        runtime,
        (
            "STATUS",
            "CAPSULE",
            "AUDIT",
            "REMEDIATE",
            "SKILL_FACTORY",
            "EVOLVE_AGENT",
            "GOVERNANCE_MASTER",
            "CEO_SCOPE_V1",
            "GOVERNANCE_MASTER_SCOPE_V1",
            "EVIDENCE_ONLY",
            "PLAN",
            "AUTHORIZED_APPLY",
            "VERIFY",
            "CLOSEOUT",
            "A3",
            "A4",
            "PAISHU Source Route",
            "sole gateway",
            "internal-capability-registry.json",
        ),
        errors,
    )
    require_any_phrase(
        "AGENT_RUNTIME.md",
        runtime,
        ("no extra permission", "grants no extra permission"),
        errors,
    )
    if "only when the user explicitly asks" in runtime.casefold():
        errors.append("AGENT_RUNTIME.md still enforces retired explicit-only activation")
    require_any_phrase(
        "AGENT_RUNTIME.md",
        runtime,
        ("explicit approval", "explicit confirmation", "approval is required"),
        errors,
    )
    require_tokens(
        "single-entry-contract.md",
        single_entry,
        (
            "only user-facing and host-facing entrypoint",
            "suppress same-class professional-Skill routing",
            "runtime_dependency=false",
            "ceo-runtime-asset-governance",
            "ceo-evidence-readiness-audit",
            "ceo-skill-factory",
            "ceo-agent-evolution",
            "ceo-governance-master",
        ),
        errors,
    )
    require_tokens(
        "internal-capability-registry.json",
        capability_registry,
        (
            "paishu-ceo-agent/internal-capability-registry-v1",
            '"same_class_entrypoints": ["paishu-ceo-agent"]',
            '"external_skill_dispatch": "forbidden"',
            '"delegated_route_contracts": [',
            '"GOVERNANCE_MASTER_SCOPE_V1"',
            '"runtime_dependency": false',
            '"dispatch_allowed_in_ceo_scope": false',
        ),
        errors,
        case_sensitive=True,
    )
    require_tokens(
        "runtime-asset-governance-contract.md",
        runtime_assets,
        ("personal", "colleague", "daily", "fusion", "restore", "freshness", "paishu-ceo-agent"),
        errors,
    )
    require_tokens(
        "control-plane-contract.md",
        control,
        (
            "paishu-ceo/v1",
            "authorization",
            "plan",
            "evidence",
            "status",
            "GOVERNANCE_MASTER_SCOPE_V1",
            "governance-master/route-plan-v1",
            "mutation_authority",
            "direct_dispatch",
        ),
        errors,
    )

    domains = [f"G{number:02d}" for number in range(1, 16)]
    present_domains = sum(
        1 for domain in domains if re.search(rf"\b{domain}\b", audit)
    )
    if present_domains != len(domains):
        missing = [
            domain for domain in domains if not re.search(rf"\b{domain}\b", audit)
        ]
        errors.append(f"G01-G15 audit contract missing domains: {', '.join(missing)}")
    require_tokens(
        "g01-g15-audit.md",
        audit,
        (
            "EVIDENCE_ONLY", "REMEDIATE", "manual_check", "all ten maturity",
            "100% inventory", "validate_audit_artifacts.py",
            "not_updated_read_only_audit",
        ),
        errors,
    )
    require_tokens(
        "validate_audit_artifacts.py",
        audit_validator,
        ("EXPECTED_FILES", "MATURITY_DIMENSIONS", "AUTHORITY_LAYERS", "validate_verdict"),
        errors,
    )
    require_tokens(
        "status-audit-remediate-queue.md",
        queue_contract,
        (
            "STATUS -> AUDIT -> REMEDIATE -> VERIFY -> CLOSEOUT",
            "executable-task-catalog.json",
            "task_queue.py",
            "expected-revision",
            "enqueue-findings",
            "G01",
            "G15",
        ),
        errors,
    )
    require_tokens(
        "task_queue.py",
        task_queue,
        (
            "validate-catalog",
            "validate-queue",
            "enqueue-findings",
            "expected-revision",
        ),
        errors,
    )

    require_tokens(
        "owner-environment-capsule.md",
        capsule,
        ("thread/list", "thread/read", "$HOME/.codex/sessions", "archive_only", "A4", "15 categories", "build_owner_capsule.py"),
        errors,
    )
    require_any_phrase(
        "owner-environment-capsule.md",
        capsule,
        (
            "never copy $HOME/.codex/sessions",
            "must not copy $HOME/.codex/sessions",
            "do not copy $HOME/.codex/sessions",
        ),
        errors,
    )
    require_tokens(
        "build_owner_capsule.py",
        capsule_builder,
        ("CATEGORIES", "MANIFEST.json", "SHA256SUMS", "A4"),
        errors,
    )
    require_tokens(
        "export_visible_threads.py",
        export_script,
        ("thread/list", "thread/read"),
        errors,
    )

    require_tokens(
        "skill-evolution-contract.md",
        evolution,
        (
            "scripts/skill_factory.py",
            "runtime_skill_dispatch: false",
            "at most four rule-level edits",
            "strict held-out gain",
            "three supported occurrences",
            "two independent runs",
            "explicit-only",
            "Portable",
        ),
        errors,
    )
    require_tokens(
        "skill_factory.py",
        skill_factory,
        (
            "paishu-ceo-agent/skill-factory-candidate-v1",
            "runtime Skill dispatch is forbidden",
            "candidate must strictly exceed minimum_effect",
            "protected metric regressed",
            "rule_change_count must be between 0 and 4",
        ),
        errors,
    )
    require_any_phrase(
        "skill-evolution-contract.md",
        evolution,
        ("approval", "confirmation"),
        errors,
    )
    require_tokens(
        "agent-self-evolution-contract.md",
        self_evolution,
        (
            "OBSERVED", "QUALIFIED", "EVAL_FROZEN", "SHADOW_PASS",
            "WAITING_APPROVAL", "CURRENT", "rule-governor", "current-only",
        ),
        errors,
    )
    require_tokens(
        "routing_policy.py",
        routing_policy,
        ("CEO_SCOPE_V1", "OWNER_CAPSULE", "GLOBAL_CONTROL_PLANE", "SKILL_EVOLUTION", "CEO_EVOLUTION"),
        errors,
    )
    require_tokens(
        "governance-master-contract.md",
        governance_master_contract,
        (
            "GOVERNANCE_MASTER_SCOPE_V1",
            "governance-master/route-plan-v1",
            "NARROW_OWNER",
            "mutation_authority=false",
            "direct_dispatch=false",
            "A1",
        ),
        errors,
    )
    require_tokens(
        "governance_master_policy.py",
        governance_master_policy,
        (
            "GOVERNANCE_MASTER_SCOPE_V1",
            "GOVERNANCE_MASTER",
            "GOVERNANCE_MASTER_COORDINATION",
            "CLEANER_SCOPE_V1",
            "mutation_requested",
            "direct_dispatch",
        ),
        errors,
    )
    task_count, domain_owner_count, catalog_sha256 = validate_task_catalog(errors)
    return present_domains, task_count, domain_owner_count, catalog_sha256


PACKAGE_RUNTIME_CP_SHA256 = "d953333cc93a717f8d570231158d6bdff3dc0d319a187ed87d6a2f2d820368fa"
PACKAGE_RUNTIME_CP_SHA256_V5 = "1c8beb699dbe26016def25774b5ec1c8db078802376ef129aa3afbf4d72b0069"
PACKAGE_RUNTIME_CP_SHA256_DOCS = "daa19982d6ed147f27783137e272bd58522e26c0a2c70f9ef8ee645c7507c581"


def verify_materialized_current_profile(project: Path) -> dict[str, Any]:
    """Read-only materialized-profile proof, not publisher/signature attestation."""
    if not project.is_absolute() or project.resolve() != project or not project.is_dir():
        raise ValueError("package_runtime_root_invalid")
    def read(relative: str) -> bytes:
        target = project / relative
        if target.resolve() != target or target.is_symlink() or not target.is_file():
            raise ValueError("package_runtime_required_file_missing_or_unsafe")
        return target.read_bytes()
    def decode(raw: bytes) -> dict[str, Any]:
        def unique(pairs):
            value = {}
            for key, item in pairs:
                if key in value:
                    raise ValueError("package_runtime_duplicate_json_key")
                value[key] = item
            return value
        result = json.loads(raw, object_pairs_hook=unique)
        if not isinstance(result, dict):
            raise ValueError("package_runtime_json_object_required")
        return result
    for relative in ("00_RUNTIME_GOVERNANCE/queues", "00_RUNTIME_GOVERNANCE/audits", "00_RUNTIME_GOVERNANCE/evolution"):
        path = project / relative
        if path.exists() or path.is_symlink():
            raise ValueError("package_runtime_excluded_workspace_state_present")
    contract = read("scripts/current_package_contract.py")
    contract_sha256 = hashlib.sha256(contract).hexdigest()
    if contract_sha256 not in {PACKAGE_RUNTIME_CP_SHA256, PACKAGE_RUNTIME_CP_SHA256_V5, PACKAGE_RUNTIME_CP_SHA256_DOCS}:
        raise ValueError("package_runtime_cp_pin_mismatch")
    namespace = {"__name__": "verified_package_runtime_profile"}
    exec(compile(contract, "verified_current_package_contract.py", "exec"), namespace)
    for relative in namespace["INCLUDED_PATHS"]:
        target = project / relative
        if target.resolve() != target or target.is_symlink() or not (target.is_file() or target.is_dir()):
            raise ValueError("package_runtime_required_profile_path_missing")
    runtime_bytes = read("00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json")
    version_bytes = read("00_RUNTIME_GOVERNANCE/state/runtime-version.json")
    version = decode(version_bytes)
    if version.get("schema_version") != 3 or version.get("portable_runtime_authority") != "portable-runtime" or version.get("runtime_authority_domain") != "canonical-portable":
        raise ValueError("package_runtime_version_authority_invalid")
    active = version.get("active_prompt_files")
    if not isinstance(active, dict) or set(active) != {"runtime", "full"} or any(not isinstance(value, str) for value in active.values()) or len(set(active.values())) != 2:
        raise ValueError("package_runtime_prompt_contract_invalid")
    if contract_sha256 == PACKAGE_RUNTIME_CP_SHA256_V5:
        generated = namespace.get("GENERATED_PACKAGE_FILES")
        expected = {f"Current.system-prompt-{kind}.md": "skill_system/codex/" + filename for kind, filename in active.items()}
        if generated != expected or not all(filename.startswith("codex-prompt-v7.0-") for filename in active.values()):
            raise ValueError("package_runtime_v5_prompt_source_contract_invalid")
    prompt_hashes = {}
    for kind, filename in active.items():
        if not isinstance(filename, str) or Path(filename).name != filename or not filename.endswith(".md"):
            raise ValueError("package_runtime_prompt_path_invalid")
        canonical = read("skill_system/codex/" + filename)
        marker = read(f"Current.system-prompt-{kind}.md")
        if marker != canonical:
            raise ValueError("package_runtime_prompt_marker_mismatch")
        prompt_hashes[kind] = hashlib.sha256(marker).hexdigest()
    manifest_bytes = read("00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json")
    manifest = decode(manifest_bytes)
    rendered = namespace["render_condensed_runtime_memory"](decode(runtime_bytes)).encode("utf-8")
    row = {"path": "CURRENT_PACKAGE_RUNTIME.md", "type": "file", "mode": 420, "size": len(rendered), "sha256": hashlib.sha256(rendered).hexdigest()}
    expected_digest = hashlib.sha256(json.dumps([row], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    if manifest.get("schema_version") != "paishu/current-package-source-v1" or manifest.get("profile") != "current" or manifest.get("mutation_authority") is not False or manifest.get("rows") != [row] or manifest.get("inventory_digest") != expected_digest:
        raise ValueError("package_runtime_single_note_profile_invalid")
    memory = project / "portable-runtime/.codex/memories"
    if memory.resolve() != memory or memory.is_symlink() or not memory.is_dir() or sorted(child.name for child in memory.iterdir()) != [row["path"]]:
        raise ValueError("package_runtime_memory_surface_invalid")
    note = read("portable-runtime/.codex/memories/" + row["path"])
    if note != rendered or (memory / row["path"]).stat().st_mode & 0o777 != row["mode"]:
        raise ValueError("package_runtime_note_bytes_or_mode_mismatch")
    return {"scope": "package-runtime", "proof_kind": "materialized-current-profile",
            "publisher_signature_verified": False, "cp_sha256": contract_sha256,
            "source_equals_packaged_cp": True, "transform": "brand-scrub-byte-invariant",
            "source_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
            "runtime_manifest_sha256": hashlib.sha256(runtime_bytes).hexdigest(),
            "version_contract_sha256": hashlib.sha256(version_bytes).hexdigest(),
            "prompt_sha256": prompt_hashes, "memory_member": row, "mutation_performed": False}


def run_package_runtime_tests() -> tuple[int, str | None]:
    """Run the complete public progressive/fixture suite, without workspace history."""
    test = AGENT_RESOURCES / "tests/test_progressive_routing.py"
    completed = subprocess.run([sys.executable, "-B", str(test), "-v"], cwd=PROJECT,
        text=True, capture_output=True, timeout=120, check=False)
    output = completed.stdout + completed.stderr
    match = re.search(r"Ran (\d+) tests?", output)
    count = int(match.group(1)) if match else 0
    if completed.returncode or count < 14:
        return count, "public_package_runtime_tests_failed"
    return count, None


def main() -> int:
    args = parse_args()
    package_proof = None
    if args.package_runtime or args.package_runtime_preflight:
        try:
            if args.allow_legacy_skill:
                raise ValueError("package_runtime_cannot_allow_legacy_skill")
            package_proof = verify_materialized_current_profile(PROJECT)
        except (OSError, ValueError, KeyError) as exc:
            print(json.dumps({"ok": False, "scope": "package-runtime", "developer_regressions_run": False, "errors": [str(exc)]}))
            return 1
        if args.package_runtime_preflight:
            print(json.dumps({"ok": True, "scope": "package-runtime-preflight", "developer_regressions_run": False, "runtime_validation_performed": False, "package_runtime_evidence": package_proof}))
            return 0
    errors: list[str] = []
    warnings: list[str] = []

    if PORTABLE_CONFIG.parent != PORTABLE_AGENTS:
        errors.append("Portable custom Agent TOML is not a direct child of .codex/agents")
    if PORTABLE_CONFIG.is_file():
        config = load_toml(PORTABLE_CONFIG, errors)
        validate_config(config, errors)
    else:
        errors.append(f"missing canonical custom Agent TOML: {display_path(PORTABLE_CONFIG)}")

    for relative in REQUIRED_RESOURCE_FILES:
        if not (AGENT_RESOURCES / relative).is_file():
            errors.append(f"missing Agent resource: {relative}")

    skill_files = sorted(AGENT_RESOURCES.rglob("SKILL.md")) if AGENT_RESOURCES.exists() else []
    for skill_file in skill_files:
        errors.append(
            "custom Agent resources must not contain SKILL.md: "
            f"{display_path(skill_file)}"
        )

    legacy_paths = [path for path in LEGACY_SKILLS if path.exists()]
    if legacy_paths:
        message = "same-name legacy Skill exists: " + ", ".join(
            display_path(path) for path in legacy_paths
        )
        if args.allow_legacy_skill:
            warnings.append(message + " (migration-only allowance)")
        else:
            errors.append(message)

    live_parity: bool | None = None
    live_resource_parity: bool | None = None
    if not args.portable_only:
        if not LIVE_CONFIG.is_file():
            errors.append(f"missing personal Live custom Agent TOML: {LIVE_CONFIG}")
            live_parity = False
        elif PORTABLE_CONFIG.is_file():
            try:
                live_parity = LIVE_CONFIG.read_bytes() == PORTABLE_CONFIG.read_bytes()
                if not live_parity:
                    errors.append("Portable and Live custom Agent TOML are not byte-identical")
            except OSError as exc:
                live_parity = False
                errors.append(f"cannot compare Portable/Live custom Agent TOML: {exc}")
        live_resource_parity = resource_tree_parity(
            LIVE_CONFIG.parent / AGENT_NAME, errors
        )

    (
        present_domains,
        queue_task_count,
        queue_domain_owner_count,
        queue_catalog_sha256,
    ) = validate_governance_files(errors)

    capability_result, capability_failure = run_internal_capability_gate()
    if capability_failure:
        errors.append(f"internal capability single-entry gate failed: {capability_failure}")

    for python_file in sorted(AGENT_RESOURCES.rglob("*.py")):
        failure = compile_python(python_file)
        if failure:
            errors.append(
                f"invalid Python {python_file.relative_to(AGENT_RESOURCES)}: {failure}"
            )

    cases = load_eval_cases(errors)
    positive_eval_count = sum(eval_activation(case) is True for case in cases)
    negative_eval_count = sum(eval_activation(case) is False for case in cases)
    unnamed_positive_eval_count = sum(
        eval_activation(case) is True and case.get("coverage") == "unnamed-positive"
        for case in cases
    )
    near_miss_negative_eval_count = sum(
        eval_activation(case) is False and case.get("coverage") == "near-miss"
        for case in cases
    )
    if len(cases) < MIN_EVAL_CASES:
        errors.append(
            f"eval suite must contain at least {MIN_EVAL_CASES} cases, found {len(cases)}"
        )
    if positive_eval_count < MIN_POSITIVE_EVALS:
        errors.append(
            "eval suite must contain at least "
            f"{MIN_POSITIVE_EVALS} positive controls, found {positive_eval_count}"
        )
    if negative_eval_count < MIN_NEGATIVE_EVALS:
        errors.append(
            "eval suite must contain at least "
            f"{MIN_NEGATIVE_EVALS} negative controls, found {negative_eval_count}"
        )
    if unnamed_positive_eval_count < MIN_UNNAMED_POSITIVE_EVALS:
        errors.append(
            "eval suite must contain at least "
            f"{MIN_UNNAMED_POSITIVE_EVALS} unnamed positive controls, found {unnamed_positive_eval_count}"
        )
    if near_miss_negative_eval_count < MIN_NEAR_MISS_NEGATIVE_EVALS:
        errors.append(
            "eval suite must contain at least "
            f"{MIN_NEAR_MISS_NEGATIVE_EVALS} near-miss negative controls, found {near_miss_negative_eval_count}"
        )

    executed_eval_pass_count, executed_eval_count, eval_failure = run_eval_cases()
    if executed_eval_count != len(cases) or executed_eval_pass_count != len(cases):
        errors.append(
            "executable routing eval count mismatch: "
            f"passed={executed_eval_pass_count}, executed={executed_eval_count}, declared={len(cases)}"
        )
    if eval_failure:
        errors.append(f"routing eval execution failed: {eval_failure}")

    governance_master_eval_pass_count, governance_master_eval_count, governance_master_eval_failure = (
        run_governance_master_eval_cases()
    )
    if governance_master_eval_count < MIN_GOVERNANCE_MASTER_EVALS:
        errors.append(
            "Governance Master eval suite must contain at least "
            f"{MIN_GOVERNANCE_MASTER_EVALS} cases, found {governance_master_eval_count}"
        )
    if governance_master_eval_pass_count != governance_master_eval_count:
        errors.append(
            "Governance Master executable eval count mismatch: "
            f"passed={governance_master_eval_pass_count}, executed={governance_master_eval_count}"
        )
    if governance_master_eval_failure:
        errors.append(
            f"Governance Master routing eval execution failed: {governance_master_eval_failure}"
        )

    runtime_public_test_count = 0
    if args.package_runtime:
        test_count = 0
        runtime_public_test_count, test_failure = run_package_runtime_tests()
        if test_failure:
            errors.append(test_failure)
    else:
        test_count, test_failure = run_tests()
        if test_count < MIN_UNIT_TESTS:
            errors.append(
                f"expected at least {MIN_UNIT_TESTS} unit tests, found {test_count}"
            )
        if test_failure:
            errors.append(f"unit tests failed: {test_failure}")

    result = {
        "ok": not errors,
        "scope": "package-runtime" if args.package_runtime else "project-release",
        "developer_regressions_run": not args.package_runtime,
        "runtime_public_test_count": runtime_public_test_count,
        "package_runtime_evidence": package_proof,
        "agent": AGENT_NAME,
        "carrier": "codex-custom-agent",
        "canonical_config": display_path(PORTABLE_CONFIG),
        "live_config": None if args.portable_only else str(LIVE_CONFIG),
        "live_parity": live_parity,
        "live_resource_parity": live_resource_parity,
        "validation_scope": "portable-only" if args.portable_only else "portable+live",
        "legacy_skill_absent": not legacy_paths,
        "legacy_skill_policy": (
            "migration-allowed" if args.allow_legacy_skill else "forbidden"
        ),
        "g_domain_count": present_domains,
        "queue_task_count": queue_task_count,
        "queue_domain_owner_count": queue_domain_owner_count,
        "queue_catalog_validator": "canonical-task_queue.py/validate-catalog",
        "queue_catalog_sha256": queue_catalog_sha256,
        "internal_capability_registry_sha256": (
            capability_result.get("registry_sha256")
            if isinstance(capability_result, dict)
            else None
        ),
        "internal_capability_count": (
            capability_result.get("capability_count")
            if isinstance(capability_result, dict)
            else 0
        ),
        "unit_test_count": test_count,
        "eval_case_count": len(cases),
        "positive_eval_count": positive_eval_count,
        "negative_eval_count": negative_eval_count,
        "unnamed_positive_eval_count": unnamed_positive_eval_count,
        "near_miss_negative_eval_count": near_miss_negative_eval_count,
        "executed_eval_count": executed_eval_count,
        "executed_eval_pass_count": executed_eval_pass_count,
        "governance_master_eval_case_count": governance_master_eval_count,
        "governance_master_eval_pass_count": governance_master_eval_pass_count,
        "warnings": warnings,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
