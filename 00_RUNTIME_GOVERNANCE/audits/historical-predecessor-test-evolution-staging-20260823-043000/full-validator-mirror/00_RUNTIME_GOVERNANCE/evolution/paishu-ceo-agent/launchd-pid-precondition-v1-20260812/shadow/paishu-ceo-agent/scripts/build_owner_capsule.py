#!/usr/bin/env python3
"""Inventory, plan, and build a fail-closed PAISHU owner environment capsule."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import stat
import sys
from pathlib import Path
from typing import Any, Iterable


SPEC_SCHEMA = "paishu-ceo-agent/owner-capsule-spec-v1"
INVENTORY_SCHEMA = "paishu-ceo-agent/owner-capsule-inventory-v1"
PLAN_SCHEMA = "paishu-ceo-agent/owner-capsule-plan-v1"
APPROVAL_SCHEMA = "paishu-ceo-agent/owner-capsule-build-approval-v1"
MANIFEST_SCHEMA = "paishu-ceo-agent/owner-capsule-manifest-v1"

CATEGORIES = (
    "runtime_paths",
    "prompts_rules",
    "roles_routing",
    "custom_agents",
    "codex_skills",
    "agent_skills",
    "preferences",
    "memories",
    "project_memory",
    "knowledge_evidence",
    "tools_reprovision",
    "automation",
    "dependencies",
    "evolution_state",
    "conversation_archive",
)

ARCHIVE_CATEGORY = "conversation_archive"
REPROVISION_CATEGORY = "tools_reprovision"
SHA256_PATTERN = re.compile(r"sha256:[0-9a-f]{64}")
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,199}")
CHUNK_SIZE = 1024 * 1024
SECRET_PATTERNS = (
    re.compile(br"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"),
    re.compile(br"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{12,}"),
    re.compile(br"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(br"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"),
    re.compile(
        br"(?i)\b(api[_-]?key|access[_-]?token|refresh[_-]?token|password|passwd|secret|cookie)"
        br"\s*[:=]\s*[^\s,;]{20,}"
    ),
)
FORBIDDEN_FILE_NAMES = {
    ".env",
    "credentials",
    "credentials.json",
    "cookies",
    "cookies.json",
    "token",
    "token.json",
    "tokens.json",
    "id_rsa",
    "id_ed25519",
}
FORBIDDEN_PARTS = {
    "browser-profile",
    "browser-profiles",
    "browser_profile",
    "browser_profiles",
    "login-state",
    "login_state",
    "plugin-cache",
    "plugin-caches",
    "plugin_cache",
    "plugin_caches",
}
EXCLUSION_POLICY = (
    "secret values and credential-bearing files",
    "raw Codex sessions and archived raw sessions",
    "Plugin caches",
    "browser profiles",
    "login state, cookies, and OAuth state",
    "symlinks and special filesystem objects",
)
SYSTEM_PATH_ALIASES = {
    Path("/tmp"): Path("/private/tmp"),
    Path("/var"): Path("/private/var"),
}


class CapsuleError(RuntimeError):
    """Raised when capsule inventory or construction cannot remain fail-closed."""


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )


def digest_value(value: Any) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(value)).hexdigest()


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def clean_absolute_path(value: Any, label: str) -> Path:
    if not isinstance(value, str) or not value or "\x00" in value:
        raise CapsuleError(f"{label} must be a non-empty absolute path")
    path = Path(value)
    if not path.is_absolute() or ".." in path.parts:
        raise CapsuleError(f"{label} must be an absolute path without '..'")
    normalized = Path(os.path.normpath(str(path)))
    if normalized == Path("/"):
        raise CapsuleError(f"{label} may not be the filesystem root")
    return normalized


def reject_symlink_components(path: Path) -> None:
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current /= part
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            return
        if stat.S_ISLNK(mode) and not (
            current in SYSTEM_PATH_ALIASES
            and current.resolve(strict=True) == SYSTEM_PATH_ALIASES[current]
        ):
            raise CapsuleError(f"symlink paths are forbidden: {current}")


def forbidden_path_reason(path: Path) -> str | None:
    lowered = [part.casefold() for part in path.parts]
    name = path.name.casefold()
    if name.startswith(".env.") and name != ".env.example":
        return "environment secret files are forbidden"
    if name in FORBIDDEN_FILE_NAMES or name.endswith((".pem", ".key", ".p12", ".pfx")):
        return "credential-bearing files are forbidden"
    if any(part in FORBIDDEN_PARTS for part in lowered):
        return "browser, login, or Plugin cache state is forbidden"
    for index, part in enumerate(lowered[:-1]):
        next_part = lowered[index + 1]
        if part == ".codex" and next_part in {"sessions", "archived_sessions"}:
            return "raw Codex sessions are forbidden"
        if part in {"plugin", "plugins"} and next_part in {"cache", "caches"}:
            return "Plugin caches are forbidden"
    return None


def scan_secret_bytes(path: Path) -> None:
    tail = b""
    with path.open("rb") as handle:
        while chunk := handle.read(CHUNK_SIZE):
            sample = tail + chunk
            if any(pattern.search(sample) for pattern in SECRET_PATTERNS):
                raise CapsuleError(f"high-confidence secret material detected: {path}")
            tail = sample[-4096:]


def hash_file(path: Path, *, scan_secrets: bool = True) -> tuple[int, str]:
    mode = path.lstat().st_mode
    if stat.S_ISLNK(mode):
        raise CapsuleError(f"symlink assets are forbidden: {path}")
    if not stat.S_ISREG(mode):
        raise CapsuleError(f"special filesystem objects are forbidden: {path}")
    reason = forbidden_path_reason(path)
    if reason:
        raise CapsuleError(f"{reason}: {path}")
    if scan_secrets:
        scan_secret_bytes(path)
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        while chunk := handle.read(CHUNK_SIZE):
            digest.update(chunk)
            size += len(chunk)
    return size, "sha256:" + digest.hexdigest()


def tree_entries(root: Path) -> Iterable[tuple[str, Path, Path]]:
    def visit(directory: Path, relative: Path) -> Iterable[tuple[str, Path, Path]]:
        entries = sorted(os.scandir(directory), key=lambda entry: entry.name)
        if relative != Path(".") and not entries:
            yield "directory", directory, relative
        for entry in entries:
            child = Path(entry.path)
            child_relative = relative / entry.name if relative != Path(".") else Path(entry.name)
            if entry.is_symlink():
                raise CapsuleError(f"symlink assets are forbidden: {child}")
            if entry.is_dir(follow_symlinks=False):
                reason = forbidden_path_reason(child)
                if reason:
                    raise CapsuleError(f"{reason}: {child}")
                yield from visit(child, child_relative)
            elif entry.is_file(follow_symlinks=False):
                yield "file", child, child_relative
            else:
                raise CapsuleError(f"special filesystem objects are forbidden: {child}")

    yield from visit(root, Path("."))


def hash_directory(path: Path, *, scan_secrets: bool = True) -> tuple[int, str]:
    reason = forbidden_path_reason(path)
    if reason:
        raise CapsuleError(f"{reason}: {path}")
    digest = hashlib.sha256()
    total_size = 0
    saw_entry = False
    for kind, child, relative in tree_entries(path):
        saw_entry = True
        relative_bytes = relative.as_posix().encode("utf-8")
        if kind == "directory":
            digest.update(b"D\0" + relative_bytes + b"\0")
            continue
        size, file_digest = hash_file(child, scan_secrets=scan_secrets)
        total_size += size
        digest.update(
            b"F\0"
            + relative_bytes
            + b"\0"
            + str(size).encode("ascii")
            + b"\0"
            + file_digest.encode("ascii")
            + b"\0"
        )
    if not saw_entry:
        digest.update(b"EMPTY-DIRECTORY\0")
    return total_size, "sha256:" + digest.hexdigest()


def inspect_path(path: Path) -> dict[str, Any]:
    reject_symlink_components(path)
    reason = forbidden_path_reason(path)
    if reason:
        raise CapsuleError(f"{reason}: {path}")
    if not path.exists():
        return {
            "realpath": str(path),
            "exists": False,
            "type": "missing",
            "size": 0,
            "sha256": None,
            "mtime_ns": None,
        }
    mode = path.lstat().st_mode
    if stat.S_ISREG(mode):
        size, digest = hash_file(path)
        asset_type = "file"
    elif stat.S_ISDIR(mode):
        size, digest = hash_directory(path)
        asset_type = "directory"
    else:
        raise CapsuleError(f"only regular files and directories are supported: {path}")
    return {
        "realpath": str(path.resolve(strict=True)),
        "exists": True,
        "type": asset_type,
        "size": size,
        "sha256": digest,
        "mtime_ns": path.stat().st_mtime_ns,
    }


def category_flags(category: str) -> tuple[bool, bool, bool]:
    if category == ARCHIVE_CATEGORY:
        return False, True, False
    if category == REPROVISION_CATEGORY:
        return False, False, True
    return True, False, False


def validate_flags(category: str, raw: dict[str, Any]) -> tuple[bool, bool, bool]:
    values = tuple(raw.get(key) for key in ("restorable", "archive_only", "reprovision_only"))
    if any(not isinstance(value, bool) for value in values):
        raise CapsuleError(
            f"{category} assets require explicit restorable/archive_only/reprovision_only booleans"
        )
    expected = category_flags(category)
    if values != expected:
        raise CapsuleError(f"{category} asset flags must equal {expected}")
    return values


def read_spec(spec_path: Path) -> tuple[dict[str, Any], str]:
    spec_path = clean_absolute_path(str(spec_path), "spec")
    reject_symlink_components(spec_path)
    if not spec_path.is_file():
        raise CapsuleError("spec must be an existing regular JSON file")
    try:
        raw_bytes = spec_path.read_bytes()
        spec = json.loads(raw_bytes)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CapsuleError(f"cannot read capsule spec: {exc}") from exc
    if not isinstance(spec, dict) or spec.get("schema_version") != SPEC_SCHEMA:
        raise CapsuleError("capsule spec schema mismatch")
    if set(spec).difference({"schema_version", "authority_map", "assets"}):
        raise CapsuleError("capsule spec contains unsupported top-level fields")
    if not isinstance(spec.get("authority_map"), dict):
        raise CapsuleError("authority_map must be an object")
    assets = spec.get("assets")
    if not isinstance(assets, dict) or set(assets) != set(CATEGORIES):
        raise CapsuleError("assets must contain every required category exactly once")
    return spec, "sha256:" + hashlib.sha256(raw_bytes).hexdigest()


def inventory_spec(spec: dict[str, Any], spec_digest: str) -> dict[str, Any]:
    inventory: dict[str, list[dict[str, Any]]] = {category: [] for category in CATEGORIES}
    seen_realpaths: set[str] = set()
    for category in CATEGORIES:
        raw_items = spec["assets"][category]
        if not isinstance(raw_items, list):
            raise CapsuleError(f"assets.{category} must be a list")
        target_names: set[str] = set()
        for position, raw in enumerate(raw_items):
            if not isinstance(raw, dict):
                raise CapsuleError(f"assets.{category}[{position}] must be an object")
            allowed = {
                "path",
                "name",
                "expected_sha256",
                "restorable",
                "archive_only",
                "reprovision_only",
            }
            unknown = set(raw).difference(allowed)
            if unknown:
                raise CapsuleError(f"assets.{category}[{position}] has unsupported fields: {sorted(unknown)}")
            restorable, archive_only, reprovision_only = validate_flags(category, raw)
            path = clean_absolute_path(raw.get("path"), f"assets.{category}[{position}].path")
            if path == Path.home():
                raise CapsuleError("the home directory is too broad for an explicit capsule asset")
            observed = inspect_path(path)
            realpath = observed["realpath"]
            if realpath in seen_realpaths:
                raise CapsuleError(f"asset realpaths must be unique across categories: {realpath}")
            seen_realpaths.add(realpath)
            target_name = raw.get("name", path.name)
            if not isinstance(target_name, str) or not SAFE_NAME.fullmatch(target_name):
                raise CapsuleError(f"assets.{category}[{position}].name is unsafe")
            if target_name in target_names:
                raise CapsuleError(f"duplicate target name in {category}: {target_name}")
            target_names.add(target_name)
            expected = raw.get("expected_sha256")
            if expected is not None and (not isinstance(expected, str) or not SHA256_PATTERN.fullmatch(expected)):
                raise CapsuleError(f"assets.{category}[{position}].expected_sha256 is invalid")
            if not observed["exists"]:
                freshness_status = "missing"
            elif expected is None:
                freshness_status = "observed"
            elif expected == observed["sha256"]:
                freshness_status = "match"
            else:
                freshness_status = "mismatch"
            inventory[category].append(
                {
                    **observed,
                    "name": target_name,
                    "freshness": {
                        "status": freshness_status,
                        "expected_sha256": expected,
                        "observed_mtime_ns": observed["mtime_ns"],
                    },
                    "restorable": restorable,
                    "archive_only": archive_only,
                    "reprovision_only": reprovision_only,
                }
            )
    return {
        "schema_version": INVENTORY_SCHEMA,
        "spec_digest": spec_digest,
        "categories": list(CATEGORIES),
        "assets": inventory,
    }


def capsule_layer(category: str) -> str:
    if category == ARCHIVE_CATEGORY:
        return "conversation-archive"
    if category == REPROVISION_CATEGORY:
        return "reprovision"
    return "personal-runtime"


def clean_output_path(output: Path) -> Path:
    output = clean_absolute_path(str(output), "output")
    reject_symlink_components(output)
    if output.exists() or output.is_symlink():
        raise CapsuleError("output must be a brand-new directory")
    if not output.parent.is_dir() or output.parent.is_symlink():
        raise CapsuleError("output parent must be an existing non-symlink directory")
    return output.parent.resolve(strict=True) / output.name


def plan_spec(spec: dict[str, Any], spec_digest: str, output: Path) -> dict[str, Any]:
    output = clean_output_path(output)
    inventory = inventory_spec(spec, spec_digest)
    blocked: list[str] = []
    for category in CATEGORIES:
        for item in inventory["assets"][category]:
            source = Path(item["realpath"])
            if not item["exists"]:
                blocked.append(f"missing:{category}:{source}")
            if item["freshness"]["status"] == "mismatch":
                blocked.append(f"freshness-mismatch:{category}:{source}")
            if item["type"] == "directory" and output.is_relative_to(source):
                blocked.append(f"output-overlaps-source:{category}:{source}")
    core = {
        "schema_version": PLAN_SCHEMA,
        "spec_digest": spec_digest,
        "output_realpath": str(output),
        "assets": inventory["assets"],
        "blocked_reasons": blocked,
    }
    plan_digest = digest_value(core)
    binding = {
        "schema_version": APPROVAL_SCHEMA,
        "action_class": "A4",
        "spec_digest": spec_digest,
        "plan_digest": plan_digest,
        "output_realpath": str(output),
        "data_leaves_device": False,
    }
    return {
        **core,
        "plan_digest": plan_digest,
        "required_approval_digest": digest_value(binding),
    }


def read_approval(path: Path) -> dict[str, Any]:
    path = clean_absolute_path(str(path), "approval")
    reject_symlink_components(path)
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CapsuleError(f"cannot read approval: {exc}") from exc
    if not isinstance(value, dict):
        raise CapsuleError("approval must be an object")
    allowed = {
        "schema_version",
        "approved",
        "action_class",
        "spec_digest",
        "plan_digest",
        "output_realpath",
        "data_leaves_device",
        "approval_digest",
    }
    if set(value) != allowed:
        raise CapsuleError("approval fields do not exactly match the A4 approval contract")
    return value


def validate_approval(approval: dict[str, Any], plan: dict[str, Any]) -> None:
    if approval.get("schema_version") != APPROVAL_SCHEMA:
        raise CapsuleError("approval schema mismatch")
    if approval.get("approved") is not True or approval.get("action_class") != "A4":
        raise CapsuleError("build requires explicit A4 approval")
    if approval.get("data_leaves_device") is not False:
        raise CapsuleError("this builder cannot authorize data leaving the device")
    for key in ("spec_digest", "plan_digest", "output_realpath"):
        if approval.get(key) != plan.get(key):
            raise CapsuleError(f"approval {key} mismatch")
    if approval.get("approval_digest") != plan.get("required_approval_digest"):
        raise CapsuleError("approval_digest mismatch")


def copy_file(source: Path, target: Path) -> None:
    source_flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    source_fd = os.open(source, source_flags)
    try:
        if not stat.S_ISREG(os.fstat(source_fd).st_mode):
            raise CapsuleError(f"source changed to a non-regular file: {source}")
        target_fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(os.dup(source_fd), "rb") as reader, os.fdopen(target_fd, "wb") as writer:
                shutil.copyfileobj(reader, writer, CHUNK_SIZE)
                writer.flush()
                os.fsync(writer.fileno())
        except Exception:
            try:
                os.close(target_fd)
            except OSError:
                pass
            raise
    finally:
        os.close(source_fd)


def copy_directory(source: Path, target: Path) -> None:
    os.mkdir(target, 0o700)
    for entry in sorted(os.scandir(source), key=lambda value: value.name):
        source_child = Path(entry.path)
        target_child = target / entry.name
        if entry.is_symlink():
            raise CapsuleError(f"symlink assets are forbidden: {source_child}")
        if entry.is_dir(follow_symlinks=False):
            copy_directory(source_child, target_child)
        elif entry.is_file(follow_symlinks=False):
            copy_file(source_child, target_child)
        else:
            raise CapsuleError(f"special filesystem objects are forbidden: {source_child}")


def write_new_json(path: Path, value: Any) -> None:
    payload = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def write_new_text(path: Path, value: str) -> None:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write(value)
        handle.flush()
        os.fsync(handle.fileno())


def verify_copied_asset(source: Path, target: Path, expected_digest: str) -> None:
    if source.is_file():
        _, source_digest = hash_file(source)
        _, target_digest = hash_file(target)
    else:
        _, source_digest = hash_directory(source)
        _, target_digest = hash_directory(target)
    if source_digest != expected_digest or target_digest != expected_digest:
        raise CapsuleError(f"asset changed or copied hash mismatched: {source}")


def package_checksums(root: Path) -> list[str]:
    lines: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.name == "SHA256SUMS":
            continue
        _, digest = hash_file(path, scan_secrets=False)
        lines.append(f"{digest.removeprefix('sha256:')}  {path.relative_to(root).as_posix()}")
    return lines


def restore_guide() -> str:
    return """# Restore And Reauthenticate

1. Verify every entry in `SHA256SUMS` before using the capsule.
2. Review `MANIFEST.json`, `AUTHORITY-MAP.json`, and `EXCLUSIONS.json`.
3. Restore only entries marked `restorable: true` from `personal-runtime/`.
4. Keep `conversation-archive/` owner-private; it is archive-only runtime evidence.
5. Use `reprovision/` and `REPROVISION-MANIFEST.json` to reinstall tools safely.
6. Reauthenticate Plugins, MCP servers, Apps, connectors, and providers manually.
7. Run current Portable/Live parity, registry discovery, and restore verification.

Secrets, raw sessions, browser profiles, Plugin caches, and login state are not present.
"""


def build_capsule(spec: dict[str, Any], plan: dict[str, Any], approval: dict[str, Any]) -> dict[str, Any]:
    if plan["blocked_reasons"]:
        raise CapsuleError(f"plan is blocked: {plan['blocked_reasons']}")
    validate_approval(approval, plan)
    output = clean_output_path(Path(plan["output_realpath"]))
    created = False
    try:
        os.mkdir(output, 0o700)
        created = True
        for layer in ("personal-runtime", "conversation-archive", "reprovision"):
            os.mkdir(output / layer, 0o700)

        manifest_assets: list[dict[str, Any]] = []
        for category in CATEGORIES:
            layer = capsule_layer(category)
            category_root = output / layer / category
            os.mkdir(category_root, 0o700)
            for item in plan["assets"][category]:
                source = Path(item["realpath"])
                target = category_root / item["name"]
                if item["type"] == "file":
                    copy_file(source, target)
                elif item["type"] == "directory":
                    copy_directory(source, target)
                else:
                    raise CapsuleError(f"cannot build missing asset: {source}")
                verify_copied_asset(source, target, item["sha256"])
                manifest_assets.append(
                    {
                        **item,
                        "category": category,
                        "capsule_path": target.relative_to(output).as_posix(),
                    }
                )

        manifest = {
            "schema_version": MANIFEST_SCHEMA,
            "created_at": utc_now(),
            "spec_digest": plan["spec_digest"],
            "plan_digest": plan["plan_digest"],
            "approval_digest": approval["approval_digest"],
            "profile": "personal",
            "categories": list(CATEGORIES),
            "assets": manifest_assets,
        }
        authority_map = {
            "schema_version": "paishu-ceo-agent/authority-map-v1",
            "source": spec["authority_map"],
            "capsule_layers": {
                "personal-runtime": "restorable assets only",
                "conversation-archive": "archive-only visible conversation export",
                "reprovision": "reinstall and reauthentication evidence only",
            },
        }
        exclusions = {
            "schema_version": "paishu-ceo-agent/exclusions-v1",
            "fail_closed": True,
            "excluded": list(EXCLUSION_POLICY),
        }
        reprovision = {
            "schema_version": "paishu-ceo-agent/reprovision-manifest-v1",
            "assets": [item for item in manifest_assets if item["reprovision_only"]],
            "credentials_included": False,
            "reauthentication_required": True,
        }
        write_new_json(output / "MANIFEST.json", manifest)
        write_new_json(output / "AUTHORITY-MAP.json", authority_map)
        write_new_json(output / "EXCLUSIONS.json", exclusions)
        write_new_json(output / "REPROVISION-MANIFEST.json", reprovision)
        write_new_text(output / "RESTORE-AND-REAUTH.md", restore_guide())
        checksum_lines = package_checksums(output)
        write_new_text(output / "SHA256SUMS", "\n".join(checksum_lines) + "\n")
        return {
            "ok": True,
            "output": str(output),
            "manifest": str(output / "MANIFEST.json"),
            "asset_count": len(manifest_assets),
            "plan_digest": plan["plan_digest"],
            "approval_digest": approval["approval_digest"],
        }
    except Exception:
        if created and output.exists() and not output.is_symlink():
            shutil.rmtree(output)
        raise


def inventory_command(args: argparse.Namespace) -> int:
    spec, spec_digest = read_spec(Path(args.spec))
    print(json.dumps(inventory_spec(spec, spec_digest), ensure_ascii=False, indent=2))
    return 0


def plan_command(args: argparse.Namespace) -> int:
    spec, spec_digest = read_spec(Path(args.spec))
    print(json.dumps(plan_spec(spec, spec_digest, Path(args.output)), ensure_ascii=False, indent=2))
    return 0


def build_command(args: argparse.Namespace) -> int:
    spec, spec_digest = read_spec(Path(args.spec))
    plan = plan_spec(spec, spec_digest, Path(args.output))
    approval = read_approval(Path(args.approval))
    print(json.dumps(build_capsule(spec, plan, approval), ensure_ascii=False, indent=2))
    return 0


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    inventory = commands.add_parser("inventory", help="read-only classified asset inventory")
    inventory.add_argument("--spec", required=True)
    inventory.set_defaults(func=inventory_command)
    plan = commands.add_parser("plan", help="read-only build plan and exact A4 digest")
    plan.add_argument("--spec", required=True)
    plan.add_argument("--output", required=True)
    plan.set_defaults(func=plan_command)
    build = commands.add_parser("build", help="build a new A4-approved owner capsule")
    build.add_argument("--spec", required=True)
    build.add_argument("--output", required=True)
    build.add_argument("--approval", required=True)
    build.set_defaults(func=build_command)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return int(args.func(args))
    except (CapsuleError, OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
