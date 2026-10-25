"""Shared source and delivery contract for the PAISHU Current package."""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import unicodedata
import zipfile
from collections.abc import Mapping
from pathlib import Path

PACKAGE_NAME = "PAISHU-Codex-Current"
OUTPUT_ROOT = Path("输出")
CACHE_ROOT = Path("缓存")
ASSET_PACKAGE_ZIP_ROOT = OUTPUT_ROOT / "资产包"
ASSET_PACKAGE_WORKSPACE_ROOT = OUTPUT_ROOT / "资产包工作区"
CURRENT_DELIVERY_DIR = ASSET_PACKAGE_WORKSPACE_ROOT / "Current"
COLLEAGUE_MAC_DELIVERY_DIR = ASSET_PACKAGE_WORKSPACE_ROOT / "Mac"
COLLEAGUE_WINDOWS_DELIVERY_DIR = ASSET_PACKAGE_WORKSPACE_ROOT / "Win"
RETIRED_PACKAGE_STORAGE_DIRS = (
    ASSET_PACKAGE_WORKSPACE_ROOT / "colleague",
    ASSET_PACKAGE_WORKSPACE_ROOT / "colleague-whitelabel",
)
PACKAGE_BRAND_SCRUB_REPLACEMENTS = (
    ("\x53\x48\x45\x4e\x4c\x41\x4e", "PAIHANG"),
    ("\x73\x68\x65\x6e\x6c\x61\x6e", "PAIHANG"),
    ("\u6df1\u6f9c\u667a\u80fd", "PAIHANG"),
    ("\u6df1\u6f9c", "PAIHANG"),
)
RETIRED_PACKAGE_BRAND_TOKENS = tuple(before for before, _ in PACKAGE_BRAND_SCRUB_REPLACEMENTS)
COLLEAGUE_MAC_PACKAGE_NAME = "Codex-HONE-Colleague-Mac"
COLLEAGUE_WINDOWS_PACKAGE_NAME = "Codex-HONE-Colleague-Windows"

IGNORED_DELIVERY_SURFACE_FILES = {".DS_Store"}
DELIVERY_SURFACE_RETENTION_POLICY = (
    "Current/Mac/Win are permanent single-version delivery surfaces. "
    "A successful rebuild must publish only the newest package ZIP plus its "
    "matching installer, runtime prompt, and checksum sidecars; old packages, "
    "previous sidecars, dated copies, backups, archives, and comparison files "
    "must not remain in these folders."
)
DELIVERY_SURFACE_EXPECTED_FILES = {
    CURRENT_DELIVERY_DIR: (
        f"{PACKAGE_NAME}.zip",
        f"{PACKAGE_NAME}.SHA256.txt",
        f"{PACKAGE_NAME}.install.sh",
        f"{PACKAGE_NAME}.install.sh.SHA256.txt",
        f"{PACKAGE_NAME}.system-prompt-runtime.txt",
        f"{PACKAGE_NAME}.system-prompt-runtime.txt.SHA256.txt",
    ),
    COLLEAGUE_MAC_DELIVERY_DIR: (
        f"{COLLEAGUE_MAC_PACKAGE_NAME}.zip",
        f"{COLLEAGUE_MAC_PACKAGE_NAME}.zip.SHA256.txt",
        f"{COLLEAGUE_MAC_PACKAGE_NAME}.install.sh",
        f"{COLLEAGUE_MAC_PACKAGE_NAME}.install.sh.SHA256.txt",
        f"{COLLEAGUE_MAC_PACKAGE_NAME}.system-prompt-runtime.txt",
        f"{COLLEAGUE_MAC_PACKAGE_NAME}.system-prompt-runtime.txt.SHA256.txt",
    ),
    COLLEAGUE_WINDOWS_DELIVERY_DIR: (
        f"{COLLEAGUE_WINDOWS_PACKAGE_NAME}.zip",
        f"{COLLEAGUE_WINDOWS_PACKAGE_NAME}.zip.SHA256.txt",
        f"{COLLEAGUE_WINDOWS_PACKAGE_NAME}.install.ps1",
        f"{COLLEAGUE_WINDOWS_PACKAGE_NAME}.install.ps1.SHA256.txt",
        f"{COLLEAGUE_WINDOWS_PACKAGE_NAME}.system-prompt-runtime.txt",
        f"{COLLEAGUE_WINDOWS_PACKAGE_NAME}.system-prompt-runtime.txt.SHA256.txt",
    ),
}

INCLUDED_PATHS = (
    "00_RUNTIME_GOVERNANCE",
    "AGENTS.md",
    "README.md",
    "RESTORE_ON_NEW_MAC.md",
    "START_HERE.md",
    ".ai_project.md",
    "docs",
    "knowledge-retrieval",
    "portable-runtime",
    "scripts",
    "services",
    "skill_system/codex",
)

# Foreground queue state plus its generated audit and transaction evidence are
# mutable, machine-bound execution records. They carry revision/pre-hash/
# absolute-path approvals and grow while the release queue itself is being
# verified, so they cannot be Current source assets. Keep these exact rooted
# prefixes: the Agent queue engine/catalog under portable-runtime and durable
# governance state and manifests remain included.
CURRENT_PACKAGE_EXCLUDED_SOURCE_PREFIXES = (
    ("00_RUNTIME_GOVERNANCE", "queues"),
    ("00_RUNTIME_GOVERNANCE", "audits"),
    ("00_RUNTIME_GOVERNANCE", "evolution"),
)


# Exact historical memory payloads are retained in the project, not in Current.
CURRENT_HISTORY_EXCLUDED_PREFIXES = (
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'authority-hierarchy-p0-p4-20260721', 'g08-union-preflight', 'run-20260721-085800', 'candidate-portable-memory', 'portable-memory'),
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'g10-release-successor-20260821', 'staging-memory-union', 'candidate'),
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'memory-merge-candidate-20260728-phase1', 'review', 'same-path-conflict-variants'),
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'memory-merge-candidate-20260728-phase1-corrected', 'review', 'same-path-conflict-variants'),
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'motion-kimi-final-closure-20260803', 'G08-lossless-candidate', 'portable-memory'),
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'memory-merge-candidate-20260728-phase1', 'candidate', 'live-only-to-portable'),
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'memory-merge-candidate-20260728-phase1-corrected', 'candidate', 'live-only-to-portable'),
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'memory-merge-candidate-20260728-phase3-manual-candidates', 'candidate', 'skills'),
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'memory-merge-candidate-20260728-phase5-rebased-candidates', 'candidate', 'skills'),
)
CURRENT_HISTORY_EXCLUDED_FILES = frozenset({
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'same-session-memory-fusion-review-20260822', 'MEMORY.candidate.md'),
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'same-session-memory-fusion-review-20260822', 'MEMORY.candidate-v2.md'),
    ('00_RUNTIME_GOVERNANCE', 'remediation', 'same-session-memory-fusion-review-20260822', 'FUSED-CANDIDATES.md'),
})


def is_current_source_excluded(parts: tuple[str, ...]) -> bool:
    """Return whether a project-relative path is outside the Current profile."""
    if parts in CURRENT_HISTORY_EXCLUDED_FILES or any(
        parts[:len(prefix)] == prefix for prefix in CURRENT_HISTORY_EXCLUDED_PREFIXES
    ):
        return True
    if parts[:2] == ("00_RUNTIME_GOVERNANCE", "remediation") and any(
        parts[index:index + 2] == ("candidate", "staging-tree")
        for index in range(2, len(parts) - 1)
    ):
        return True
    return any(
        len(parts) >= len(prefix) and parts[: len(prefix)] == prefix
        for prefix in CURRENT_PACKAGE_EXCLUDED_SOURCE_PREFIXES
    )


def remove_delivery_surface_contents(
    directory: Path, *, expected_files: tuple[str, ...] | None = None,
) -> None:
    """Delete the previous retained package files before publishing the next one."""
    if expected_files is not None:
        snapshot_current_delivery_surface(directory, expected_files=expected_files)
        for name in expected_files:
            target = directory / name
            if target.exists():
                target.unlink()
        return
    directory.mkdir(parents=True, exist_ok=True)
    for child in directory.iterdir():
        if child.name in IGNORED_DELIVERY_SURFACE_FILES:
            continue
        if child.is_dir() and not child.is_symlink():
            import shutil

            shutil.rmtree(child)
        else:
            child.unlink()


def scrub_package_brand_text(text: str) -> str:
    """Replace retired package-facing brand tokens with the white-label token."""
    for before, after in PACKAGE_BRAND_SCRUB_REPLACEMENTS:
        text = text.replace(before, after)
    return text


def scrub_package_brand_bytes(data: bytes) -> bytes:
    """Return scrubbed UTF-8 bytes, leaving non-text payload bytes unchanged."""
    if b"\0" in data:
        return data
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    scrubbed = scrub_package_brand_text(text)
    if scrubbed == text:
        return data
    return scrubbed.encode("utf-8")


def sha256_package_brand_scrubbed_file(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(scrub_package_brand_bytes(path.read_bytes()))
    return digest.hexdigest()


def scrub_package_brand_file(path: Path) -> bool:
    original = path.read_bytes()
    scrubbed = scrub_package_brand_bytes(original)
    if scrubbed == original:
        return False
    path.write_bytes(scrubbed)
    return True


def scrub_package_brand_tree(root: Path) -> list[str]:
    """Scrub retired brand tokens from text files in a package payload tree."""
    changed: list[str] = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink() and scrub_package_brand_file(path):
            changed.append(path.relative_to(root).as_posix())
    return changed


def bind_restore_source_manifest_hash(
    restore_script: bytes, source_manifest: bytes,
) -> bytes:
    """Bind the packaged restore script to the exact packaged source manifest.

    Rights projections can change the manifest bytes even when the underlying
    source row is unchanged.  The binding therefore belongs to the derived
    package build, after all projections and text scrubbing have completed.
    """
    pattern = re.compile(
        rb'(if \[\[ -f "\$PROJECT_ROOT/Current\.system-prompt-runtime\.md" \]\]; then\n'
        rb'  PAISHU_DEFAULT_PACKAGE_SOURCE_SHA256=")[0-9a-f]{64}("\nelse)'
    )
    if len(pattern.findall(restore_script)) != 1:
        raise ValueError("restore_source_manifest_binding_marker")
    digest = hashlib.sha256(source_manifest).hexdigest().encode("ascii")
    return pattern.sub(rb'\g<1>' + digest + rb'\g<2>', restore_script, count=1)


def validate_delivery_package_brand_residue(project: Path) -> list[str]:
    """Return errors for retired brand tokens inside current package ZIPs."""
    errors: list[str] = []
    zip_paths = (
        CURRENT_DELIVERY_DIR / f"{PACKAGE_NAME}.zip",
        COLLEAGUE_MAC_DELIVERY_DIR / f"{COLLEAGUE_MAC_PACKAGE_NAME}.zip",
        COLLEAGUE_WINDOWS_DELIVERY_DIR / f"{COLLEAGUE_WINDOWS_PACKAGE_NAME}.zip",
    )
    for relative_zip in zip_paths:
        zip_path = project / relative_zip
        if not zip_path.is_file():
            continue
        with zipfile.ZipFile(zip_path) as bundle:
            for info in bundle.infolist():
                name_hits = [token for token in RETIRED_PACKAGE_BRAND_TOKENS if token in info.filename]
                if name_hits:
                    errors.append(
                        f"{relative_zip.as_posix()} member name has retired brand token {name_hits}: {info.filename}"
                    )
                if info.is_dir():
                    continue
                data = bundle.read(info.filename)
                if b"\0" in data:
                    continue
                try:
                    text = data.decode("utf-8")
                except UnicodeDecodeError:
                    continue
                content_hits = [token for token in RETIRED_PACKAGE_BRAND_TOKENS if token in text]
                if content_hits:
                    errors.append(
                        f"{relative_zip.as_posix()} member content has retired brand token {content_hits}: {info.filename}"
                    )
    return errors


def validate_delivery_surfaces(project: Path) -> list[str]:
    """Return human-readable errors for non-unique Current/Mac/Win deliverables."""
    errors: list[str] = []
    for relative_dir in RETIRED_PACKAGE_STORAGE_DIRS:
        if (project / relative_dir).exists():
            errors.append(f"retired package storage path must be absent: {relative_dir.as_posix()}")
    for relative_dir, expected_files in DELIVERY_SURFACE_EXPECTED_FILES.items():
        directory = project / relative_dir
        if not directory.is_dir():
            errors.append(f"missing delivery surface: {relative_dir.as_posix()}")
            continue
        actual_files = sorted(
            path.name
            for path in directory.iterdir()
            if path.name not in IGNORED_DELIVERY_SURFACE_FILES
        )
        expected = sorted(expected_files)
        if actual_files != expected:
            missing = sorted(set(expected) - set(actual_files))
            extra = sorted(set(actual_files) - set(expected))
            if missing:
                errors.append(f"{relative_dir.as_posix()} missing files: {missing}")
            if extra:
                errors.append(f"{relative_dir.as_posix()} extra files: {extra}")
        zip_files = sorted(name for name in actual_files if name.endswith(".zip"))
        if zip_files != [next(name for name in expected_files if name.endswith(".zip"))]:
            errors.append(f"{relative_dir.as_posix()} must contain exactly one current ZIP: {zip_files}")
    return errors


EXCLUDED_NAMES = {".DS_Store", "__pycache__", ".pytest_cache", ".git"}

# Current carries one build-derived runtime note. Full platform-memory history
# belongs to the personal migration profile and is intentionally excluded from
# freshness comparisons.
CONDENSED_MEMORY_PREFIX = ("portable-runtime", ".codex", "memories")
CONDENSED_MEMORY_RELATIVE_PATH = "/".join((*CONDENSED_MEMORY_PREFIX, "CURRENT_PACKAGE_RUNTIME.md"))

GENERATED_PACKAGE_FILES = {
    "Current.system-prompt-runtime.md": "skill_system/codex/codex-prompt-v7.0-runtime.md",
    "Current.system-prompt-full.md": "skill_system/codex/codex-prompt-v7.0-full.md",
}


def render_condensed_runtime_memory(runtime: Mapping[str, object]) -> str:
    """Render the one deterministic, package-scoped runtime memory note."""
    raw_counts = runtime.get("counts", {})
    counts = raw_counts if isinstance(raw_counts, Mapping) else {}
    return (
        "# PAISHU Codex Current Runtime Memory\n\n"
        "Read When: After restoring the condensed Current administrator package.\n"
        "Owner: PAISHU runtime governance.\n"
        "Update Trigger: Rebuilt automatically from the current runtime manifest.\n"
        "Validation: Run `bash scripts/verify_restored_runtime.sh` and the full release gate.\n\n"
        "This package-scoped note is generated at build time. It is not the owner's "
        "full platform-memory history; use the personal profile for that history.\n\n"
        f"- User-managed Codex Skills: {counts.get('portable_codex_skills', 'dynamic')}\n"
        f"- Personal custom Agents: {counts.get('portable_custom_agents', 'dynamic')}\n"
        f"- Agent-Skill adapters: {counts.get('portable_agent_skills', 'dynamic')}\n"
        "- Active route: `PAISHU Source Route` (Skills only; custom Agents are not routes).\n"
        "- Secrets, login state, raw sessions, and plugin caches are excluded.\n"
    )


CURRENT_RUNTIME_MANIFEST = "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"


def _regular_tree_files(root: Path):
    """Walk one explicitly selected project subtree without following symlinks."""
    if root.is_symlink():
        raise ValueError("current_history_symlink")
    if not root.exists():
        return
    if root.is_file():
        yield root
        return
    for entry in sorted(os.scandir(root), key=lambda entry: entry.name):
        if entry.name == ".git":
            continue
        child = Path(entry.path)
        if entry.is_symlink():
            raise ValueError("current_history_symlink")
        if entry.is_dir(follow_symlinks=False):
            yield from _regular_tree_files(child)
        elif entry.is_file(follow_symlinks=False):
            yield child
        else:
            raise ValueError("current_history_nonregular")


def current_private_payload_hashes(project: Path) -> frozenset[str]:
    """Hash denied project-held bytes, never the Host memory directory."""
    fingerprints: set[str] = set()
    roots = [project.joinpath(*prefix) for prefix in CURRENT_HISTORY_EXCLUDED_PREFIXES]
    roots += [project.joinpath(*parts) for parts in sorted(CURRENT_HISTORY_EXCLUDED_FILES)]
    roots += [project.joinpath(*CONDENSED_MEMORY_PREFIX)]
    for root in roots:
        for parent in (root, *root.parents):
            if parent == project:
                break
            if parent.is_symlink():
                raise ValueError("current_history_parent_symlink")
        for path in _regular_tree_files(root):
            # This is a generated note, not a private source payload.
            if path == project / CONDENSED_MEMORY_RELATIVE_PATH:
                continue
            data = path.read_bytes()
            fingerprints.add(hashlib.sha256(data).hexdigest())
            fingerprints.add(hashlib.sha256(scrub_package_brand_bytes(data)).hexdigest())
    return frozenset(fingerprints)


# Reviewed runtime policy documents, bound to exact post-scrub package bytes.
# This exception applies only to the memory-like basename check.
CURRENT_POLICY_DOCUMENT_SHA256 = {
    'docs/operations/memory-freshness-resolver.md': 'de13a71f7101ea20a2ae24c6fbc1eaa46e86c6cb828bd879164d4f7bceb27a26',
    'portable-runtime/.codex/skills/yonghu-preferences/user-skills/memory-reliability-style.md': '4ce16acbdd6956abc553d9a9d583a4caf2098a2ef39fdee0bb7817ce43be1372',
    'portable-runtime/.codex/skills/yonghu-preferences/user-skills/memory-stack-style.md': 'df9598425344767f6adf39fe6aca6be71bc9058db2e305f46cadcc00dabd3143',
    'portable-runtime/.codex/skills/yonghu-preferences/user-skills/memory-evidence-style.md': 'ab0d30101d4bff305adfa6f33b3ac10d339e3f444daa6e91b120fc41e4a291f0',
}


def validate_current_archive(
    archive: Path, *, forbidden_payload_hashes: frozenset[str],
    expected_runtime_manifest: bytes, expected_runtime_prompt: bytes | None = None,
) -> dict[str, int]:
    """Read the actual staged ZIP before any Current surface mutation."""
    if archive.is_symlink() or not archive.is_file():
        raise ValueError("current_archive_not_regular")
    try:
        runtime = json.loads(expected_runtime_manifest)
    except (ValueError, UnicodeError) as exc:
        raise ValueError("current_manifest_invalid") from exc
    if not isinstance(runtime, dict):
        raise ValueError("current_manifest_not_object")
    expected_note = scrub_package_brand_bytes(render_condensed_runtime_memory(runtime).encode())
    seen: set[str] = set()
    actual_note = None
    actual_manifest = None
    actual_prompt = None
    count = 0
    with zipfile.ZipFile(archive) as bundle:
        for info in bundle.infolist():
            name = info.filename
            parts = tuple(name.split("/"))
            identity = unicodedata.normalize("NFC", name).casefold()
            mode = info.external_attr >> 16
            if (
                name != info.orig_filename or name != unicodedata.normalize("NFC", name)
                or "\\" in name or ":" in name or "\x00" in name
                or any(ord(char) < 32 for char in name)
                or any(part in {"", ".", ".."} for part in parts)
                or parts[0] != PACKAGE_NAME or len(parts) < 2
                or identity in seen or info.is_dir() or info.flag_bits & 1
                or stat.S_IFMT(mode) not in {0, stat.S_IFREG}
            ):
                raise ValueError("current_archive_member_invalid")
            seen.add(identity)
            rel_parts = parts[1:]
            rel = "/".join(rel_parts)
            lower = tuple(part.casefold() for part in rel_parts)
            if any(part in EXCLUDED_NAMES for part in rel_parts):
                raise ValueError("current_archive_ignored_artifact")
            if is_current_source_excluded(rel_parts):
                raise ValueError("current_archive_excluded_source")
            data = bundle.read(info)
            data_sha256 = hashlib.sha256(data).hexdigest()
            if data_sha256 in forbidden_payload_hashes:
                raise ValueError("current_archive_relocated_private_payload")
            text = data.decode("utf-8", errors="replace")
            if all(re.search(r"(?m)^" + key + r":", text) for key in ("thread_id", "updated_at", "cwd", "rollout_path")):
                raise ValueError("current_archive_embedded_history")
            reviewed_policy = CURRENT_POLICY_DOCUMENT_SHA256.get(rel) == data_sha256
            if (
                any(part in {"rollout_summaries", "sessions", "archived_sessions"} for part in lower)
                or (re.fullmatch(r"(?:memory|memory_summary|raw_memories)(?:[._-].*)?\.(?:md|jsonl)", lower[-1])
                    and not reviewed_policy)
                or any(lower[i:i + 2] == (".codex", "memories") for i in range(len(lower) - 1))
                and rel != CONDENSED_MEMORY_RELATIVE_PATH
                or rel_parts[:len(CONDENSED_MEMORY_PREFIX)] == CONDENSED_MEMORY_PREFIX
                and rel != CONDENSED_MEMORY_RELATIVE_PATH
            ):
                raise ValueError("current_archive_host_history")
            if rel == CONDENSED_MEMORY_RELATIVE_PATH:
                actual_note = data
            if rel == CURRENT_RUNTIME_MANIFEST:
                actual_manifest = data
            if rel == "Current.system-prompt-runtime.md":
                actual_prompt = data
            count += 1
    if actual_manifest != expected_runtime_manifest:
        raise ValueError("current_archive_manifest_mismatch")
    if actual_note != expected_note:
        raise ValueError("current_archive_condensed_note_mismatch")
    if expected_runtime_prompt is not None and actual_prompt != scrub_package_brand_bytes(expected_runtime_prompt):
        raise ValueError("current_archive_runtime_prompt_mismatch")
    return {"validated_file_members": count, "condensed_notes": 1}


def snapshot_current_delivery_surface(
    directory: Path, *, expected_files: tuple[str, ...] | None = None,
) -> dict[str, tuple[int, int, int, str]]:
    """Unknown entries and symlinks fail closed; old package contents may be stale."""
    expected = set(expected_files or DELIVERY_SURFACE_EXPECTED_FILES[CURRENT_DELIVERY_DIR])
    for parent in (directory, *directory.parents):
        if parent.is_symlink():
            raise ValueError("current_surface_parent_symlink")
    if not directory.exists():
        return {}
    if not directory.is_dir():
        raise ValueError("current_surface_not_directory")
    result = {}
    for child in directory.iterdir():
        if child.is_symlink() or not child.is_file():
            raise ValueError("current_surface_nonregular")
        if child.name not in expected | IGNORED_DELIVERY_SURFACE_FILES:
            raise ValueError("current_surface_unknown_entry")
        info = child.stat()
        result[child.name] = (
            info.st_dev, info.st_ino, info.st_size,
            hashlib.sha256(child.read_bytes()).hexdigest(),
        )
    return result
