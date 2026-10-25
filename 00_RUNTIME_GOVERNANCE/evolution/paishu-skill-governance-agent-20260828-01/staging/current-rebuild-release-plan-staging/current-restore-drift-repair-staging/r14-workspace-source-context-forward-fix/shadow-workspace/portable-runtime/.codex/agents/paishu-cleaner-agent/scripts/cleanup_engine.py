#!/usr/bin/env python3
"""Evidence-first cleanup scanner and fail-closed P0 cleanup engine.

``apply-p0`` validates ``--apply``, explicit mutation authority, and the exact
run/plan-bound confirmation token.  An eligible single-link regular file is
first renamed to a random same-directory recovery name, then its moved inode
and stable content fingerprint are verified before unlink.  Any mismatch is
restored when the original name is still free; a restore conflict preserves
the isolated inode and blocks the transaction.  The module uses only the
Python standard library and never follows symbolic links.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import hashlib
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence


LEGACY_REPORT_SCHEMA = "paishu-cleaner/scan-report-v1"
REPORT_SCHEMA = "paishu-cleaner/scan-report-v2"
READ_ONLY_REPORT_SCHEMAS = (LEGACY_REPORT_SCHEMA, REPORT_SCHEMA)
RECEIPT_SCHEMA = "paishu-cleaner/apply-receipt-v2"
PYCACHE_PLAN_SCHEMA = "paishu-cleaner/approved-pycache-plan-v1"
PYCACHE_APPROVAL_SCHEMA = "paishu-cleaner/approved-pycache-user-approval-v1"
PYCACHE_PERMISSION_SCHEMA = "paishu-cleaner/approved-pycache-platform-permission-v1"
PYCACHE_RECEIPT_SCHEMA = "paishu-cleaner/approved-pycache-apply-receipt-v1"
PRIORITY_SCHEMA = "paishu-cleaner/priority-matrix-v2"
ITEM_ID_SCHEMA = "paishu-cleaner/item-id-v2"
FAST_SCAN_TIER = "S1_FAST"
DEEP_SCAN_TIER = "S2_DEEP"
SCAN_TIERS = (FAST_SCAN_TIER, DEEP_SCAN_TIER)
DEFAULT_LOG_AGE_DAYS = 30
DEFAULT_OFFICE_LOCK_AGE_HOURS = 24
DEFAULT_ABNORMAL_SIZE_BYTES = 1024**3
DEFAULT_FAST_TIME_BUDGET_SECONDS = 60
DEFAULT_FAST_MAX_ENTRIES = 50_000
DEFAULT_DEEP_TIME_BUDGET_SECONDS = 300
DEFAULT_DEEP_MAX_ENTRIES = 250_000
QUICK_HASH_SAMPLE_BYTES = 64 * 1024
REFERENCE_SOURCE_MAX_BYTES = 2 * 1024 * 1024
REFERENCE_AUDIT_MAX_BYTES = 64 * 1024 * 1024
REFERENCE_AUDIT_MAX_CANDIDATES = 2_048
MAX_REPORT_BYTES = 32 * 1024 * 1024
MAX_HASH_BYTES = 16 * 1024 * 1024 * 1024
PRIORITIES = ("P0", "P1", "P2", "P3", "P4")
LEGACY_PRIORITIES = ("P0", "P1", "P2", "P3")
KEEP_MARKERS = {".paishu-keep", ".cleaner-keep", ".keep"}
RECOVERY_TRANSACTION_PREFIXES = (
    ".paishu-cleaner-txn-",
    ".paishu-cleaner-output-txn-",
)

SYSTEM_JUNK_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini", "Icon\r"}
SYSTEM_JUNK_DIR_NAMES = {"__MACOSX"}
BUILD_CACHE_DIR_NAMES = {
    "node_modules",
    "dist",
    "build",
    ".cache",
    "cache",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".next",
    ".turbo",
    "coverage",
    "target",
}
BACKUP_DIR_NAMES = {".backup", "backup", "backups", "old-backups"}
TEMP_DIR_NAMES = {"tmp", "temp", ".tmp", ".temp"}
PROTECTED_DIR_NAMES = {
    ".git",
    ".github",
    ".vscode",
    ".idea",
    ".config",
    "config",
    "configs",
    "assets",
    "asset",
    "static",
    "public",
    "media",
    "images",
    "image",
    "photos",
    "photo",
    "audio",
    "video",
    "videos",
    "fonts",
    "font",
    "models",
    "model",
    "weights",
    "checkpoints",
    "secrets",
    "credentials",
    ".ssh",
    ".gnupg",
    ".aws",
    ".azure",
    ".gcloud",
    ".kube",
    ".docker",
    ".npm",
    "keyrings",
    "auth",
    "auth-state",
    "login-state",
    "browser-state",
    "sessions",
    "cookies",
    "keychains",
}
CONFIG_EXTENSIONS = {
    ".json",
    ".jsonc",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".conf",
    ".properties",
    ".plist",
    ".xml",
}
CONFIG_NAMES = {
    ".gitignore",
    ".gitattributes",
    ".editorconfig",
    "Makefile",
    "Dockerfile",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "bun.lock",
    "bun.lockb",
    "Cargo.lock",
    "Pipfile.lock",
    "poetry.lock",
    "uv.lock",
    ".netrc",
    ".npmrc",
    ".pypirc",
    ".authinfo",
    ".authinfo.gpg",
    "credentials",
    "credentials.json",
    "cookies.sqlite",
    "Login Data",
    "Local State",
}
ASSET_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".svg",
    ".ico",
    ".heic",
    ".tif",
    ".tiff",
    ".psd",
    ".ai",
    ".mp3",
    ".wav",
    ".aac",
    ".flac",
    ".m4a",
    ".mp4",
    ".mov",
    ".mkv",
    ".avi",
    ".webm",
    ".pdf",
    ".doc",
    ".docx",
    ".ppt",
    ".pptx",
    ".xls",
    ".xlsx",
    ".md",
    ".rtf",
}
FONT_EXTENSIONS = {".ttf", ".otf", ".woff", ".woff2", ".eot"}
MODEL_EXTENSIONS = {
    ".onnx",
    ".pt",
    ".pth",
    ".ckpt",
    ".gguf",
    ".safetensors",
    ".tflite",
    ".mlmodel",
    ".pb",
}
KEY_CERT_EXTENSIONS = {
    ".pem",
    ".key",
    ".crt",
    ".cer",
    ".der",
    ".p12",
    ".pfx",
    ".jks",
    ".keystore",
    ".gpg",
    ".asc",
}
SECRET_NAME_RE = re.compile(
    r"(^|[._-])(secret|secrets|credential|credentials|token|tokens|password|passwd|vault)([._-]|$)",
    re.IGNORECASE,
)
PRIVATE_KEY_NAME_RE = re.compile(
    r"^(id_(rsa|dsa|ecdsa|ed25519)|authorized_keys|known_hosts)$", re.IGNORECASE
)
BACKUP_RE = re.compile(
    r"(?:\.bak(?:[-_.].*)?|\.backup|\.orig|\.old|\.save|\.copy)$", re.IGNORECASE
)
EDITOR_TEMP_RE = re.compile(r"(?:\.sw[opx]|\.tmp|\.temp|~)$", re.IGNORECASE)
VERSION_RE = re.compile(
    r"^(?P<prefix>.+?)(?P<marker>[-_. ](?:v|version))(?P<number>\d+)(?P<suffix>(?:\.[^.]+)?)$",
    re.IGNORECASE,
)
VERSION_MARKER_RE = re.compile(
    r"(?:^|[-_. ()])(?:v|version)\d+(?:$|[-_. ()])|旧版|deprecated|废弃",
    re.IGNORECASE,
)
REFERENCE_SOURCE_EXTENSIONS = {
    ".py",
    ".pyi",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".mjs",
    ".cjs",
    ".rs",
    ".go",
    ".java",
    ".kt",
    ".kts",
    ".swift",
    ".c",
    ".h",
    ".cc",
    ".cpp",
    ".hpp",
    ".sh",
    ".bash",
    ".zsh",
    ".fish",
    ".ps1",
    ".sql",
    ".html",
    ".css",
    ".scss",
    ".vue",
    ".svelte",
    ".md",
    ".txt",
    ".json",
    ".jsonc",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".conf",
    ".xml",
}
REFERENCE_SOURCE_NAMES = {
    ".gitignore",
    ".gitattributes",
    ".editorconfig",
    "Makefile",
    "Dockerfile",
    "Procfile",
}


class CleanupSafetyError(RuntimeError):
    """Raised when a cleanup operation cannot satisfy the safety contract."""


class ReportValidationError(CleanupSafetyError):
    """Raised when a supplied scan report is corrupt, stale, or inconsistent."""


class OutputReservationError(CleanupSafetyError):
    """Raised with a structured, non-destructive output recovery outcome."""

    def __init__(self, message: str, *, recovery: Mapping[str, Any]) -> None:
        super().__init__(message)
        self.recovery = dict(recovery)


OpenChecker = Callable[[str], Mapping[str, str] | str]
DirectoryComponentHook = Callable[[str, str], None]

# Inert seam used only by deterministic race tests; no CLI path sets it.
_BEFORE_DIRECTORY_COMPONENT_OPEN_HOOK: DirectoryComponentHook | None = None


@dataclass(frozen=True)
class RootContext:
    path: str
    realpath: str
    device: int
    inode: int
    git_root: str | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "realpath": self.realpath,
            "device": self.device,
            "inode": self.inode,
            "git_root": self.git_root,
        }


@dataclass(frozen=True)
class OpenedDirectoryPath:
    path: str
    descriptor: int
    directory_descriptors: tuple[int, ...]
    ancestor_bindings: tuple[tuple[int, str, int, int, int, int], ...]
    initial: os.stat_result


@dataclass(frozen=True)
class OutputReservation:
    path: str
    descriptor: int
    parent: OpenedDirectoryPath
    device: int
    inode: int


@dataclass(frozen=True)
class OpenedRegularPath:
    path: str
    descriptor: int
    parent_descriptor: int
    directory_descriptors: tuple[int, ...]
    ancestor_bindings: tuple[tuple[int, str, int, int, int, int], ...]
    basename: str
    initial: os.stat_result


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _stable_item_id(category: str, path: str) -> str:
    """Return a priority-independent v2 identity for one cleanup candidate."""

    payload = {"category": category, "path": path, "schema": ITEM_ID_SCHEMA}
    return "item-" + _sha256_bytes(_canonical_json(payload).encode("utf-8"))[:24]


def _legacy_v1_item_id(
    priority: str,
    category: str,
    path: str,
    fingerprint_id: Any,
) -> str:
    """Reproduce the normal scan-report-v1 candidate ID byte-for-byte.

    The v1 implementation interpolated the raw fingerprint lookup result.  A
    mapping without ``sha256`` therefore contributed the literal text ``None``;
    a non-mapping fingerprint contributed ``none``.  Keep that distinction so
    the migration map points to the ID actually emitted by v1.
    """

    return _sha256_bytes(
        f"{priority}\0{category}\0{path}\0{fingerprint_id}".encode("utf-8")
    )[:24]


def _legacy_v1_nonactionable_id(category: str, path: str) -> str:
    """Reproduce the protected/nonactionable v1 ID's shorter payload."""

    return _sha256_bytes(f"P3\0{category}\0{path}".encode("utf-8"))[:24]


def _legacy_priority_for_v2(priority: str, *, category: str) -> str:
    if priority == "P1" and category == "duplicate_content_group":
        return "P2"
    if priority == "P1" and category == "build_or_cache":
        return "P3"
    if priority == "P4":
        return "P3"
    return priority


def _bind_v2_item_identity(item: dict[str, Any]) -> None:
    category = str(item["category"])
    path = str(item["path"])
    priority = str(item["priority"])
    fingerprint_id = (
        item.get("fingerprint", {}).get("sha256")
        if isinstance(item.get("fingerprint"), Mapping)
        else "none"
    )
    item["id"] = _stable_item_id(category, path)
    item["id_schema"] = ITEM_ID_SCHEMA
    item["legacy_v1_id"] = _legacy_v1_item_id(
        _legacy_priority_for_v2(priority, category=category),
        category,
        path,
        fingerprint_id,
    )


def _required_nofollow_flag() -> int:
    if not hasattr(os, "O_NOFOLLOW"):
        raise CleanupSafetyError("platform lacks O_NOFOLLOW; operation fails closed")
    return int(os.O_NOFOLLOW)


def _open_directory_path_nofollow(path: str) -> OpenedDirectoryPath:
    """Open a directory while retaining every name-to-inode ancestor binding."""

    if not isinstance(path, str) or not path or "\x00" in path:
        raise CleanupSafetyError("directory path must be a non-empty string")
    if (
        not hasattr(os, "O_DIRECTORY")
        or os.open not in os.supports_dir_fd
        or os.stat not in os.supports_dir_fd
    ):
        raise CleanupSafetyError("platform lacks safe directory traversal")
    absolute = os.path.abspath(os.path.expanduser(path))
    parsed = Path(absolute)
    anchor = parsed.anchor
    components = parsed.parts[1:] if anchor else parsed.parts
    if not anchor or any(component in {"", ".", ".."} for component in components):
        raise CleanupSafetyError("directory path has an invalid component")
    flags = os.O_RDONLY | os.O_DIRECTORY | _required_nofollow_flag()
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    directory_descriptors: list[int] = []
    ancestor_bindings: list[tuple[int, str, int, int, int, int]] = []
    try:
        descriptor = os.open(anchor, flags)
        directory_descriptors.append(descriptor)
        for component in components:
            if _BEFORE_DIRECTORY_COMPONENT_OPEN_HOOK is not None:
                _BEFORE_DIRECTORY_COMPONENT_OPEN_HOOK(absolute, component)
            next_descriptor = os.open(component, flags, dir_fd=descriptor)
            directory_descriptors.append(next_descriptor)
            next_info = os.fstat(next_descriptor)
            named_info = os.stat(
                component,
                dir_fd=descriptor,
                follow_symlinks=False,
            )
            expected_identity = (
                int(next_info.st_dev),
                int(next_info.st_ino),
                stat.S_IFMT(next_info.st_mode),
            )
            if (
                not stat.S_ISDIR(next_info.st_mode)
                or (
                    int(named_info.st_dev),
                    int(named_info.st_ino),
                    stat.S_IFMT(named_info.st_mode),
                )
                != expected_identity
            ):
                raise CleanupSafetyError(
                    f"directory path component binding drifted: {component}"
                )
            ancestor_bindings.append(
                (
                    descriptor,
                    component,
                    next_descriptor,
                    int(next_info.st_dev),
                    int(next_info.st_ino),
                    stat.S_IFMT(next_info.st_mode),
                )
            )
            descriptor = next_descriptor
        initial = os.fstat(descriptor)
        return OpenedDirectoryPath(
            path=absolute,
            descriptor=descriptor,
            directory_descriptors=tuple(directory_descriptors),
            ancestor_bindings=tuple(ancestor_bindings),
            initial=initial,
        )
    except Exception:
        for directory_descriptor in reversed(directory_descriptors):
            try:
                os.close(directory_descriptor)
            except OSError:
                pass
        raise


def _verify_open_directory_binding(opened: OpenedDirectoryPath) -> os.stat_result:
    """Verify every retained ancestor and the final directory identity."""

    for (
        parent_descriptor,
        component,
        child_descriptor,
        expected_device,
        expected_inode,
        expected_type,
    ) in opened.ancestor_bindings:
        child_info = os.fstat(child_descriptor)
        named_component = os.stat(
            component,
            dir_fd=parent_descriptor,
            follow_symlinks=False,
        )
        expected_component = (expected_device, expected_inode, expected_type)
        if (
            (
                int(child_info.st_dev),
                int(child_info.st_ino),
                stat.S_IFMT(child_info.st_mode),
            )
            != expected_component
            or (
                int(named_component.st_dev),
                int(named_component.st_ino),
                stat.S_IFMT(named_component.st_mode),
            )
            != expected_component
        ):
            raise CleanupSafetyError(
                f"directory path ancestor binding drifted: {component}"
            )
    final = os.fstat(opened.descriptor)
    expected_final = (
        int(opened.initial.st_dev),
        int(opened.initial.st_ino),
        stat.S_IFMT(opened.initial.st_mode),
    )
    if (
        not stat.S_ISDIR(final.st_mode)
        or (
            int(final.st_dev),
            int(final.st_ino),
            stat.S_IFMT(final.st_mode),
        )
        != expected_final
    ):
        raise CleanupSafetyError("output parent directory identity drifted")
    return final


def _close_open_directory(opened: OpenedDirectoryPath) -> None:
    for descriptor in reversed(opened.directory_descriptors):
        try:
            os.close(descriptor)
        except OSError:
            pass


def _open_regular_path_nofollow(path: str) -> OpenedRegularPath:
    """Open and retain every ancestor plus the final file through no-follow dir_fds."""

    if not isinstance(path, str) or not path or "\x00" in path:
        raise CleanupSafetyError("read path must be a non-empty path string")
    if not hasattr(os, "O_DIRECTORY"):
        raise CleanupSafetyError("platform lacks O_DIRECTORY; read fails closed")
    if not hasattr(os, "O_NONBLOCK"):
        raise CleanupSafetyError("platform lacks O_NONBLOCK; read fails closed")
    if os.open not in os.supports_dir_fd or os.stat not in os.supports_dir_fd:
        raise CleanupSafetyError("platform lacks dir_fd reads; read fails closed")
    absolute = os.path.abspath(os.path.expanduser(path))
    parsed = Path(absolute)
    anchor = parsed.anchor
    components = parsed.parts[1:] if anchor else parsed.parts
    if not anchor or not components:
        raise CleanupSafetyError("read target must be a file below a filesystem root")
    if any(component in {"", ".", ".."} for component in components):
        raise CleanupSafetyError("read target has an invalid path component")

    dir_flags = os.O_RDONLY | os.O_DIRECTORY | _required_nofollow_flag()
    # O_NONBLOCK prevents a final-component swap to a writer-less FIFO from
    # hanging before the mandatory post-open fstat regular-file check.
    file_flags = os.O_RDONLY | os.O_NONBLOCK | _required_nofollow_flag()
    if hasattr(os, "O_CLOEXEC"):
        dir_flags |= os.O_CLOEXEC
        file_flags |= os.O_CLOEXEC
    directory_descriptors: list[int] = []
    ancestor_bindings: list[tuple[int, str, int, int, int, int]] = []
    descriptor: int | None = None
    try:
        anchor_descriptor = os.open(anchor, dir_flags)
        directory_descriptors.append(anchor_descriptor)
        parent_descriptor = anchor_descriptor
        for component in components[:-1]:
            if _BEFORE_DIRECTORY_COMPONENT_OPEN_HOOK is not None:
                _BEFORE_DIRECTORY_COMPONENT_OPEN_HOOK(absolute, component)
            next_descriptor = os.open(
                component,
                dir_flags,
                dir_fd=parent_descriptor,
            )
            directory_descriptors.append(next_descriptor)
            next_info = os.fstat(next_descriptor)
            named_info = os.stat(
                component,
                dir_fd=parent_descriptor,
                follow_symlinks=False,
            )
            expected_identity = (
                int(next_info.st_dev),
                int(next_info.st_ino),
                stat.S_IFMT(next_info.st_mode),
            )
            if (
                not stat.S_ISDIR(next_info.st_mode)
                or (
                    int(named_info.st_dev),
                    int(named_info.st_ino),
                    stat.S_IFMT(named_info.st_mode),
                )
                != expected_identity
            ):
                raise CleanupSafetyError(
                    f"intermediate read component binding drifted: {component}"
                )
            ancestor_bindings.append(
                (
                    parent_descriptor,
                    component,
                    next_descriptor,
                    int(next_info.st_dev),
                    int(next_info.st_ino),
                    stat.S_IFMT(next_info.st_mode),
                )
            )
            parent_descriptor = next_descriptor
        basename = components[-1]
        descriptor = os.open(
            basename,
            file_flags,
            dir_fd=parent_descriptor,
        )
        initial = os.fstat(descriptor)
        named = os.stat(
            basename,
            dir_fd=parent_descriptor,
            follow_symlinks=False,
        )
        if not stat.S_ISREG(initial.st_mode) or not stat.S_ISREG(named.st_mode):
            raise CleanupSafetyError(f"read target must be a regular file: {absolute}")
        if (int(initial.st_dev), int(initial.st_ino)) != (
            int(named.st_dev),
            int(named.st_ino),
        ):
            raise CleanupSafetyError(f"read target name/inode binding drifted: {absolute}")
        return OpenedRegularPath(
            path=absolute,
            descriptor=descriptor,
            parent_descriptor=parent_descriptor,
            directory_descriptors=tuple(directory_descriptors),
            ancestor_bindings=tuple(ancestor_bindings),
            basename=basename,
            initial=initial,
        )
    except Exception:
        if descriptor is not None:
            try:
                os.close(descriptor)
            except OSError:
                pass
        for directory_descriptor in reversed(directory_descriptors):
            try:
                os.close(directory_descriptor)
            except OSError:
                pass
        raise

def _verify_open_regular_binding(opened: OpenedRegularPath) -> os.stat_result:
    for (
        parent_descriptor,
        component,
        child_descriptor,
        expected_device,
        expected_inode,
        expected_type,
    ) in opened.ancestor_bindings:
        child_info = os.fstat(child_descriptor)
        named_component = os.stat(
            component,
            dir_fd=parent_descriptor,
            follow_symlinks=False,
        )
        expected_component = (expected_device, expected_inode, expected_type)
        if (
            (
                int(child_info.st_dev),
                int(child_info.st_ino),
                stat.S_IFMT(child_info.st_mode),
            )
            != expected_component
            or (
                int(named_component.st_dev),
                int(named_component.st_ino),
                stat.S_IFMT(named_component.st_mode),
            )
            != expected_component
        ):
            raise CleanupSafetyError(
                f"intermediate read component binding drifted: {component}"
            )
    final = os.fstat(opened.descriptor)
    named = os.stat(
        opened.basename,
        dir_fd=opened.parent_descriptor,
        follow_symlinks=False,
    )
    expected_identity = (
        int(opened.initial.st_dev),
        int(opened.initial.st_ino),
        stat.S_IFMT(opened.initial.st_mode),
    )
    if (
        (
            int(final.st_dev),
            int(final.st_ino),
            stat.S_IFMT(final.st_mode),
        )
        != expected_identity
        or (
            int(named.st_dev),
            int(named.st_ino),
            stat.S_IFMT(named.st_mode),
        )
        != expected_identity
        or _stat_snapshot(final) != _stat_snapshot(opened.initial)
    ):
        raise CleanupSafetyError(f"read target binding or contents drifted: {opened.path}")
    return final


def _close_open_regular(opened: OpenedRegularPath) -> None:
    for descriptor in (opened.descriptor, *reversed(opened.directory_descriptors)):
        try:
            os.close(descriptor)
        except OSError:
            pass


def _read_bytes_nofollow(path: str, *, max_bytes: int) -> bytes:
    opened = _open_regular_path_nofollow(path)
    try:
        if opened.initial.st_size > max_bytes:
            raise CleanupSafetyError(f"read target exceeds safety limit: {opened.path}")
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = os.read(
                opened.descriptor,
                min(1024 * 1024, max_bytes + 1 - total),
            )
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise CleanupSafetyError(
                    f"read target grew beyond safety limit: {opened.path}"
                )
            chunks.append(chunk)
        _verify_open_regular_binding(opened)
        return b"".join(chunks)
    finally:
        _close_open_regular(opened)


def _read_text_nofollow(path: str, *, max_bytes: int) -> str:
    return _read_bytes_nofollow(path, max_bytes=max_bytes).decode(
        "utf-8", errors="replace"
    )


def _sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    opened = _open_regular_path_nofollow(path)
    try:
        total = 0
        while True:
            chunk = os.read(opened.descriptor, 1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_HASH_BYTES:
                raise CleanupSafetyError(
                    f"file exceeds hashing safety limit: {opened.path}"
                )
            digest.update(chunk)
        _verify_open_regular_binding(opened)
        return digest.hexdigest()
    finally:
        _close_open_regular(opened)


def _quick_file_fingerprint(path: str) -> str:
    """Hash file size plus bounded edge samples before an exact full hash."""

    opened = _open_regular_path_nofollow(path)
    try:
        size = int(opened.initial.st_size)
        sample = min(QUICK_HASH_SAMPLE_BYTES, size)
        if hasattr(os, "pread"):
            first = os.pread(opened.descriptor, sample, 0)
            last_offset = max(0, size - sample)
            last = os.pread(opened.descriptor, sample, last_offset)
        else:
            os.lseek(opened.descriptor, 0, os.SEEK_SET)
            first = os.read(opened.descriptor, sample)
            os.lseek(opened.descriptor, max(0, size - sample), os.SEEK_SET)
            last = os.read(opened.descriptor, sample)
        _verify_open_regular_binding(opened)
        payload = (
            str(size).encode("ascii")
            + b"\0"
            + first
            + b"\0"
            + last
        )
        return _sha256_bytes(payload)
    finally:
        _close_open_regular(opened)


def _bounded_slug(value: str, *, field: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9._-]{7,127}", value
    ):
        raise CleanupSafetyError(f"{field} must be a bounded slug/UUID")
    return value


def _reference_source_eligible(
    path: str,
    info: os.stat_result,
    protected_reason: str | None,
) -> bool:
    if not stat.S_ISREG(info.st_mode) or int(info.st_size) > REFERENCE_SOURCE_MAX_BYTES:
        return False
    name = os.path.basename(path)
    compound = _compound_base_name(name)
    lowered = compound.lower()
    if (
        _looks_like_env(name)
        or SECRET_NAME_RE.search(name)
        or PRIVATE_KEY_NAME_RE.match(name)
        or Path(compound).suffix.lower() in KEY_CERT_EXTENSIONS
    ):
        return False
    if protected_reason not in {None, "configuration_or_manifest", "source_or_media_asset"}:
        return False
    suffix = Path(lowered).suffix
    return suffix in REFERENCE_SOURCE_EXTENSIONS or compound in REFERENCE_SOURCE_NAMES


def _utc_iso(timestamp: float) -> str:
    return dt.datetime.fromtimestamp(timestamp, dt.timezone.utc).isoformat().replace(
        "+00:00", "Z"
    )


def _allocated_bytes(info: os.stat_result) -> int:
    blocks = getattr(info, "st_blocks", None)
    return int(blocks * 512) if isinstance(blocks, int) else int(info.st_size)


def _stat_snapshot(info: os.stat_result) -> dict[str, int]:
    return {
        "device": int(info.st_dev),
        "inode": int(info.st_ino),
        "mode": int(info.st_mode),
        "size": int(info.st_size),
        "mtime_ns": int(info.st_mtime_ns),
        "ctime_ns": int(info.st_ctime_ns),
        "nlink": int(info.st_nlink),
    }


def _is_within(path: str, root: str, *, allow_equal: bool = True) -> bool:
    try:
        common = os.path.commonpath((os.path.abspath(path), os.path.abspath(root)))
    except ValueError:
        return False
    if common != os.path.abspath(root):
        return False
    return allow_equal or os.path.abspath(path) != os.path.abspath(root)


def _run_git(args: Sequence[str], *, cwd: str) -> subprocess.CompletedProcess[str] | None:
    if shutil.which("git") is None:
        return None
    try:
        return subprocess.run(
            ["git", "-C", cwd, *args],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=4,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def _discover_git_root(root: str) -> str | None:
    result = _run_git(["rev-parse", "--show-toplevel"], cwd=root)
    if result is None or result.returncode != 0:
        return None
    candidate = result.stdout.strip()
    if not candidate or not os.path.isabs(candidate):
        return None
    return os.path.realpath(candidate)


def _root_protection_reason(path: str) -> str | None:
    forbidden = {name.lower() for name in PROTECTED_DIR_NAMES}
    forbidden.update(
        {
            "auth_state",
            "login_state",
            "browser_state",
            "oauth",
            "oauth-state",
            "tokens",
            "certificates",
            "private-keys",
        }
    )
    for component in Path(path).parts[1:]:
        lowered = component.lower()
        if any(lowered.startswith(prefix) for prefix in RECOVERY_TRANSACTION_PREFIXES):
            return f"recovery_transaction_root_or_ancestor:{component}"
        if lowered in forbidden:
            return f"protected_root_or_ancestor:{component}"
        if SECRET_NAME_RE.search(component):
            return f"secret_named_root_or_ancestor:{component}"

    current = path
    while current and current != os.path.dirname(current):
        for marker in KEEP_MARKERS:
            marker_path = os.path.join(current, marker)
            try:
                marker_info = os.lstat(marker_path)
            except OSError:
                continue
            if stat.S_ISREG(marker_info.st_mode) and not stat.S_ISLNK(marker_info.st_mode):
                return f"keep_marker_on_root_or_ancestor:{marker_path}"
        current = os.path.dirname(current)
    return None


def _validate_scan_root(raw: str) -> RootContext:
    if not isinstance(raw, str) or not raw or "\x00" in raw:
        raise CleanupSafetyError("scan root must be a non-empty path string")
    expanded = os.path.expanduser(raw)
    if not os.path.isabs(expanded):
        raise CleanupSafetyError("scan roots must be absolute")
    path = os.path.abspath(expanded)
    home = os.path.abspath(os.path.expanduser("~"))
    if path == Path(path).anchor or path == home or len(Path(path).parts) <= 2:
        raise CleanupSafetyError("root, drive root, HOME, and broad system roots are forbidden")
    protected_root = _root_protection_reason(path)
    if protected_root:
        raise CleanupSafetyError(f"scan root is protected: {protected_root}")
    try:
        info = os.lstat(path)
    except OSError as exc:
        raise CleanupSafetyError(f"cannot lstat scan root {path}: {exc}") from exc
    if stat.S_ISLNK(info.st_mode):
        raise CleanupSafetyError("scan root may not be a symlink")
    if not stat.S_ISDIR(info.st_mode):
        raise CleanupSafetyError("scan root must be a directory")
    realpath = os.path.realpath(path)
    if realpath != path:
        raise CleanupSafetyError("scan root contains a symlinked realpath component")
    return RootContext(
        path,
        realpath,
        int(info.st_dev),
        int(info.st_ino),
        _discover_git_root(path),
    )


def _validate_roots(roots: Sequence[str]) -> list[RootContext]:
    if not roots:
        raise CleanupSafetyError("at least one bounded scan root is required")
    if len(roots) > 8:
        raise CleanupSafetyError("at most 8 scan roots are allowed")
    contexts = [_validate_scan_root(root) for root in roots]
    normalized = [context.path for context in contexts]
    if len(normalized) != len(set(normalized)):
        raise CleanupSafetyError("duplicate scan roots are forbidden")
    for index, left in enumerate(normalized):
        for right in normalized[index + 1 :]:
            if _is_within(left, right) or _is_within(right, left):
                raise CleanupSafetyError("overlapping scan roots are forbidden")
    return contexts


def _validate_keep_roots(
    keep_roots: Sequence[str], contexts: Sequence[RootContext]
) -> tuple[str, ...]:
    result: list[str] = []
    for raw in keep_roots:
        if not os.path.isabs(os.path.expanduser(raw)):
            raise CleanupSafetyError("keep roots must be absolute")
        path = os.path.abspath(os.path.expanduser(raw))
        if not any(_is_within(path, context.path) for context in contexts):
            raise CleanupSafetyError(f"keep root is outside every scan root: {path}")
        if os.path.lexists(path):
            info = os.lstat(path)
            if stat.S_ISLNK(info.st_mode) or os.path.realpath(path) != path:
                raise CleanupSafetyError(f"keep root may not be symlinked: {path}")
        result.append(path)
    if len(result) != len(set(result)):
        raise CleanupSafetyError("keep roots must not contain duplicates")
    return tuple(result)


def _looks_like_env(name: str) -> bool:
    lowered = name.lower()
    return (
        lowered == ".env"
        or lowered.startswith(".env.")
        or lowered.endswith(".env")
        or lowered == ".envrc"
    )


def _compound_base_name(name: str) -> str:
    return re.sub(
        r"(?:\.bak(?:[-_.].*)?|\.backup|\.orig|\.old|\.save|\.copy|\.tmp|\.temp|~)$",
        "",
        name,
        flags=re.IGNORECASE,
    )


def _protected_name_reason(name: str, *, is_dir: bool) -> str | None:
    lowered = name.lower()
    if is_dir and any(
        lowered.startswith(prefix) for prefix in RECOVERY_TRANSACTION_PREFIXES
    ):
        return "recovery_transaction_hold"
    if lowered == ".git":
        return "git_metadata"
    # Office creates lock files by prefixing the original document name with
    # ``~$``. Recognize the lock as its own guarded category before the protected
    # document extension check; it still remains P3 and is never auto-deleted.
    if name.startswith("~$"):
        return None
    if lowered == ".env.example":
        return "protected_env_example"
    if _looks_like_env(name):
        return "real_environment_file"
    if SECRET_NAME_RE.search(name) or PRIVATE_KEY_NAME_RE.match(name):
        return "credential_or_secret_name"
    compound_name = _compound_base_name(name)
    suffix = Path(compound_name).suffix.lower()
    if suffix in KEY_CERT_EXTENSIONS:
        return "key_or_certificate"
    if suffix in CONFIG_EXTENSIONS or compound_name.lower() in {
        item.lower() for item in CONFIG_NAMES
    }:
        return "configuration_or_manifest"
    if suffix in ASSET_EXTENSIONS:
        return "source_or_media_asset"
    if suffix in FONT_EXTENSIONS:
        return "font_asset"
    if suffix in MODEL_EXTENSIONS:
        return "model_or_weight_asset"
    if is_dir and lowered in PROTECTED_DIR_NAMES:
        return "protected_directory_class"
    return None


def _hold_reason(path: str, context: RootContext, keep_roots: Sequence[str]) -> str | None:
    absolute = os.path.abspath(path)
    for keep in keep_roots:
        if _is_within(absolute, keep):
            return f"declared_keep_root:{keep}"
    current = absolute if os.path.isdir(absolute) else os.path.dirname(absolute)
    while _is_within(current, context.path):
        for marker in KEEP_MARKERS:
            marker_path = os.path.join(current, marker)
            try:
                marker_info = os.lstat(marker_path)
            except OSError:
                continue
            if stat.S_ISREG(marker_info.st_mode) and not stat.S_ISLNK(marker_info.st_mode):
                return f"keep_marker:{marker_path}"
        if current == context.path:
            break
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    return None


def _protected_path_reason(
    path: str,
    context: RootContext,
    keep_roots: Sequence[str],
    *,
    is_dir: bool,
) -> str | None:
    hold = _hold_reason(path, context, keep_roots)
    if hold:
        return hold
    relative_parts = Path(os.path.relpath(path, context.path)).parts
    for part in relative_parts[:-1] if relative_parts else ():
        if any(
            part.lower().startswith(prefix)
            for prefix in RECOVERY_TRANSACTION_PREFIXES
        ):
            return f"recovery_transaction_parent:{part}"
        if part.lower() in PROTECTED_DIR_NAMES:
            return f"protected_parent:{part}"
    return _protected_name_reason(os.path.basename(path), is_dir=is_dir)


def _default_open_checker(path: str) -> Mapping[str, str]:
    """Return open/closed/unknown without reading target contents."""

    executable = shutil.which("lsof")
    if executable is None:
        return {"status": "unknown", "method": "lsof_unavailable"}
    is_directory = os.path.isdir(path) and not os.path.islink(path)
    command = [executable, "-Fn", "+D", path] if is_directory else [executable, "-Fn", "--", path]
    try:
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return {"status": "unknown", "method": "lsof_error_or_timeout"}
    if result.returncode == 0 and result.stdout.strip():
        return {"status": "open", "method": "lsof"}
    if result.returncode == 1 and not result.stdout.strip():
        return {"status": "closed", "method": "lsof"}
    return {"status": "unknown", "method": "lsof_indeterminate"}


def _open_evidence(checker: OpenChecker, path: str) -> dict[str, str]:
    try:
        raw = checker(path)
    except Exception as exc:  # Safety boundary: checker failure is unknown.
        return {"status": "unknown", "method": f"checker_error:{type(exc).__name__}"}
    if isinstance(raw, str):
        result = {"status": raw, "method": "injected_checker"}
    elif isinstance(raw, Mapping):
        result = {
            "status": str(raw.get("status", "unknown")),
            "method": str(raw.get("method", "injected_checker")),
        }
    else:
        result = {"status": "unknown", "method": "invalid_checker_result"}
    if result["status"] not in {"open", "closed", "unknown", "not_checked"}:
        result = {"status": "unknown", "method": "invalid_checker_status"}
    return result


def _gitignore_pattern_matches(pattern: str, relative: str, is_dir: bool) -> bool:
    anchored = pattern.startswith("/")
    pattern = pattern.lstrip("/")
    directory_only = pattern.endswith("/")
    pattern = pattern.rstrip("/")
    if not pattern:
        return False
    relative = relative.replace(os.sep, "/")
    components = relative.split("/")
    if "/" in pattern or anchored:
        matched = fnmatch.fnmatch(relative, pattern) or relative.startswith(pattern + "/")
    else:
        matched = any(fnmatch.fnmatch(component, pattern) for component in components)
    return matched and (not directory_only or is_dir or "/" in relative)


def _gitignore_evidence(path: str, context: RootContext, *, is_dir: bool) -> dict[str, Any]:
    start = os.path.dirname(path)
    boundary = context.path
    directories: list[str] = []
    current = start
    while _is_within(current, boundary):
        directories.append(current)
        if current == boundary:
            break
        current = os.path.dirname(current)
    matched: dict[str, Any] | None = None
    for directory in reversed(directories):
        ignore_path = os.path.join(directory, ".gitignore")
        try:
            info = os.lstat(ignore_path)
            if not stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode) or info.st_size > 1024 * 1024:
                continue
            content = _read_text_nofollow(ignore_path, max_bytes=1024 * 1024)
        except (OSError, CleanupSafetyError):
            continue
        relative = os.path.relpath(path, directory)
        for line_number, raw in enumerate(content.splitlines(), start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            negated = line.startswith("!")
            pattern = line[1:] if negated else line
            if _gitignore_pattern_matches(pattern, relative, is_dir):
                matched = {
                    "ignored": not negated,
                    "source": ignore_path,
                    "line": line_number,
                    "pattern": line,
                    "method": "bounded_gitignore_parser",
                }
    if matched is not None:
        return matched

    if context.git_root and _is_within(path, context.git_root):
        result = _run_git(["check-ignore", "-v", "--", path], cwd=context.git_root)
        if result is not None and result.returncode == 0 and result.stdout.strip():
            return {
                "ignored": True,
                "source": "git check-ignore",
                "line": None,
                "pattern": result.stdout.strip().split("\t", 1)[0],
                "method": "git_check_ignore",
            }
    return {"ignored": False, "source": None, "line": None, "pattern": None, "method": "none"}


def _tracked_evidence(path: str, context: RootContext) -> dict[str, str]:
    if context.git_root is None:
        return {"status": "not_applicable", "method": "no_git_repository"}
    if not _is_within(path, context.git_root):
        return {"status": "unknown", "method": "path_outside_git_root"}
    result = _run_git(["ls-files", "--", path], cwd=context.git_root)
    if result is None:
        return {"status": "unknown", "method": "git_unavailable_or_timeout"}
    if result.returncode != 0:
        return {"status": "unknown", "method": "git_ls_files_error"}
    return {
        "status": "tracked" if result.stdout.strip() else "untracked",
        "method": "git_ls_files",
    }


def _safe_json_object(path: str) -> Mapping[str, Any] | None:
    try:
        value = json.loads(_read_text_nofollow(path, max_bytes=1024 * 1024))
    except (OSError, CleanupSafetyError, UnicodeError, json.JSONDecodeError):
        return None
    return value if isinstance(value, Mapping) else None


def _reproducibility_evidence(
    path: str, context: RootContext, gitignore: Mapping[str, Any]
) -> dict[str, Any]:
    name = os.path.basename(path)
    if not bool(gitignore.get("ignored")):
        return {"reproducible": False, "proof": [], "reason": "missing_gitignore_evidence"}
    parent = os.path.dirname(path)
    proof: list[str] = [f"ignored_by:{gitignore.get('source')}:{gitignore.get('line')}"]

    package_path = os.path.join(parent, "package.json")
    package = _safe_json_object(package_path)
    lock_names = ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb")
    lock_paths = [os.path.join(parent, item) for item in lock_names if os.path.isfile(os.path.join(parent, item))]

    if name == "node_modules":
        if package is not None and lock_paths:
            proof.extend([package_path, lock_paths[0]])
            return {"reproducible": True, "proof": proof, "reason": "package_manifest_and_lock"}
        return {"reproducible": False, "proof": proof, "reason": "package_lock_or_manifest_missing"}

    if name in {"dist", "build", ".next", ".turbo", "coverage", ".cache", "cache"}:
        if package is not None:
            scripts = package.get("scripts")
            if isinstance(scripts, Mapping) and any(
                key in scripts for key in ("build", "compile", "test", "coverage")
            ):
                proof.append(package_path)
                return {"reproducible": True, "proof": proof, "reason": "package_build_script"}
        for manifest in ("pyproject.toml", "Cargo.toml", "Makefile"):
            candidate = os.path.join(parent, manifest)
            if os.path.isfile(candidate) and not os.path.islink(candidate):
                proof.append(candidate)
                return {"reproducible": True, "proof": proof, "reason": f"manifest:{manifest}"}
        return {"reproducible": False, "proof": proof, "reason": "build_manifest_missing"}

    if name == "__pycache__":
        sources = [entry.name for entry in os.scandir(parent) if entry.is_file(follow_symlinks=False) and entry.name.endswith(".py")]
        if sources:
            proof.append(f"python_source:{sources[0]}")
            return {"reproducible": True, "proof": proof, "reason": "python_bytecode_cache"}
    if name in {".pytest_cache", ".mypy_cache", ".ruff_cache"}:
        for manifest in ("pyproject.toml", "pytest.ini", "setup.cfg", "tox.ini"):
            candidate = os.path.join(parent, manifest)
            if os.path.isfile(candidate) and not os.path.islink(candidate):
                proof.append(candidate)
                return {"reproducible": True, "proof": proof, "reason": f"tool_manifest:{manifest}"}
    if name == "target":
        cargo = os.path.join(parent, "Cargo.toml")
        if os.path.isfile(cargo) and not os.path.islink(cargo):
            proof.append(cargo)
            return {"reproducible": True, "proof": proof, "reason": "cargo_manifest"}
    return {"reproducible": False, "proof": proof, "reason": "no_matching_rebuild_proof"}


def _evidence_bindings(paths: Iterable[str]) -> list[dict[str, str]]:
    bindings: list[dict[str, str]] = []
    for path in sorted(set(paths)):
        if not os.path.isfile(path) or os.path.islink(path):
            continue
        try:
            bindings.append({"path": path, "sha256": _sha256_file(path)})
        except (OSError, CleanupSafetyError):
            continue
    return bindings


def _path_fingerprint(
    path: str,
    context: RootContext,
    keep_roots: Sequence[str],
    *,
    include_file_content: bool,
) -> dict[str, Any]:
    """Fingerprint one exact path/tree without following links."""

    records: list[dict[str, Any]] = []
    total_size = 0
    total_allocated = 0
    unsafe_reason: str | None = None

    def visit(current: str, relative: str) -> None:
        nonlocal total_size, total_allocated, unsafe_reason
        if unsafe_reason:
            return
        try:
            info = os.lstat(current)
        except OSError as exc:
            unsafe_reason = f"lstat_failed:{type(exc).__name__}"
            return
        if stat.S_ISLNK(info.st_mode):
            unsafe_reason = "symlink_in_target"
            return
        if int(info.st_dev) != context.device:
            unsafe_reason = "device_boundary_crossing"
            return
        if current != path and os.path.ismount(current):
            unsafe_reason = "mount_boundary_crossing"
            return
        is_directory = stat.S_ISDIR(info.st_mode)
        is_regular = stat.S_ISREG(info.st_mode)
        if not (is_directory or is_regular):
            unsafe_reason = "special_file_in_target"
            return
        protected = _protected_path_reason(
            current, context, keep_roots, is_dir=is_directory
        )
        if protected and current != path:
            unsafe_reason = f"protected_descendant:{protected}"
            return
        if info.st_nlink > 1 and is_regular:
            unsafe_reason = "multiple_hardlinks_in_target"
            return
        record: dict[str, Any] = {"relative": relative, **_stat_snapshot(info)}
        total_size += int(info.st_size)
        total_allocated += _allocated_bytes(info)
        if is_regular and include_file_content:
            try:
                record["content_sha256"] = _sha256_file(current)
            except (OSError, CleanupSafetyError) as exc:
                unsafe_reason = f"content_hash_failed:{type(exc).__name__}"
                return
        records.append(record)
        if is_directory:
            try:
                entries = sorted(os.scandir(current), key=lambda entry: entry.name)
            except OSError as exc:
                unsafe_reason = f"scandir_failed:{type(exc).__name__}"
                return
            for entry in entries:
                child_relative = entry.name if not relative else f"{relative}/{entry.name}"
                visit(entry.path, child_relative)

    visit(path, ".")
    digest = _sha256_bytes(_canonical_json(records).encode("utf-8")) if not unsafe_reason else None
    return {
        "safe": unsafe_reason is None,
        "unsafe_reason": unsafe_reason,
        "sha256": digest,
        "entry_count": len(records),
        "size_bytes": total_size,
        "allocated_bytes": total_allocated,
        "root_snapshot": records[0] if records else None,
        "records": records,
    }


def _fingerprint_has_operational_error(reason: Any) -> bool:
    if not isinstance(reason, str):
        return False
    return reason.startswith(
        ("lstat_failed:", "content_hash_failed:", "scandir_failed:")
    )


def _find_replacement_candidate(path: str) -> dict[str, Any] | None:
    name = os.path.basename(path)
    match = VERSION_RE.match(name)
    if not match:
        return None
    prefix = match.group("prefix")
    suffix = match.group("suffix")
    current_number = int(match.group("number"))
    directory = os.path.dirname(path)
    candidates: list[tuple[int, str]] = []
    try:
        entries = list(os.scandir(directory))
    except OSError:
        return None
    for entry in entries:
        if entry.name == name or entry.is_symlink():
            continue
        other = VERSION_RE.match(entry.name)
        if not other:
            continue
        if other.group("prefix") != prefix or other.group("suffix") != suffix:
            continue
        number = int(other.group("number"))
        if number > current_number and entry.is_dir(follow_symlinks=False) == os.path.isdir(path):
            candidates.append((number, entry.path))
    if not candidates:
        unversioned = os.path.join(directory, prefix + suffix)
        if os.path.lexists(unversioned) and not os.path.islink(unversioned):
            candidates.append((current_number + 1, unversioned))
    if not candidates:
        return None
    _, replacement = max(candidates, key=lambda pair: pair[0])
    try:
        info = os.lstat(replacement)
    except OSError:
        return None
    return {
        "path": os.path.abspath(replacement),
        "stat": _stat_snapshot(info),
        "verification_status": "candidate_only_no_reference_audit",
    }


def _looks_like_backup(name: str) -> bool:
    if BACKUP_RE.search(name):
        return True
    lowered = name.lower()
    if "副本" in name:
        return True
    if "copy" in lowered:
        return True
    return bool(re.search(r"\(\d+\)(?=(?:\.[^.]+)?$)", name))


def _looks_like_version_residue(name: str) -> bool:
    return bool(VERSION_RE.match(name) or VERSION_MARKER_RE.search(name))


def _category_for_file(
    path: str, age_days: float, log_age_days: int
) -> tuple[str, str] | None:
    name = os.path.basename(path)
    if name in SYSTEM_JUNK_NAMES or name.startswith("._"):
        return ("system_junk", "fixed operating-system metadata residue")
    if name.startswith("~$"):
        return ("office_lock", "Office lock file requires stale/open review")
    if _looks_like_backup(name):
        return (
            "overage_backup" if age_days >= log_age_days else "recent_backup",
            "backup residue requires owner review",
        )
    if name.lower().endswith(".log") and age_days >= log_age_days:
        return ("long_lived_log", "log exceeds configured age threshold")
    if EDITOR_TEMP_RE.search(name) or name.startswith(".#") or (name.startswith("#") and name.endswith("#")):
        return ("temporary_or_editor_residue", "temporary/editor residue lacks fixed-safe proof")
    if _looks_like_version_residue(name):
        return ("version_residue", "versioned residue requires replacement evidence")
    return None


def _category_for_dir(path: str) -> tuple[str, str] | None:
    name = os.path.basename(path)
    lowered = name.lower()
    if name in SYSTEM_JUNK_DIR_NAMES:
        return ("system_junk", "fixed operating-system metadata directory")
    if lowered in BUILD_CACHE_DIR_NAMES:
        return ("build_or_cache", "build/cache name requires ignore plus rebuild proof")
    if lowered in BACKUP_DIR_NAMES:
        return ("backup_directory", "backup directory requires owner review")
    if lowered in TEMP_DIR_NAMES:
        return ("temporary_or_editor_residue", "temporary directory lacks fixed-safe proof")
    if _looks_like_version_residue(name):
        return ("version_residue", "versioned directory requires replacement evidence")
    return None


def _not_checked_open() -> dict[str, str]:
    return {"status": "not_checked", "method": "nonactionable_priority"}


class _ScanBuilder:
    def __init__(
        self,
        contexts: Sequence[RootContext],
        *,
        keep_roots: Sequence[str],
        log_age_days: int,
        office_lock_age_hours: int,
        abnormal_size_bytes: int,
        duplicate_min_size: int,
        scan_tier: str,
        max_entries: int,
        time_budget_seconds: int,
        clock: Callable[[], float],
        now: dt.datetime,
        open_checker: OpenChecker,
    ) -> None:
        self.contexts = contexts
        self.keep_roots = keep_roots
        self.log_age_days = log_age_days
        self.office_lock_age_hours = office_lock_age_hours
        self.abnormal_size_bytes = abnormal_size_bytes
        self.duplicate_min_size = duplicate_min_size
        self.scan_tier = scan_tier
        self.max_entries = max_entries
        self.time_budget_seconds = time_budget_seconds
        self.clock = clock
        self.deadline = clock() + time_budget_seconds
        self.now = now
        self.open_checker = open_checker
        self.items: list[dict[str, Any]] = []
        self.duplicate_candidates: list[tuple[str, os.stat_result, RootContext]] = []
        self.duplicate_groups: list[dict[str, Any]] = []
        self.reference_sources: list[tuple[str, os.stat_result, RootContext]] = []
        self.reference_audit: dict[str, Any] = {
            "status": "disabled_fast_tier" if scan_tier == FAST_SCAN_TIER else "pending",
            "method": "s2_single_pass_bounded_text_index",
            "source_files_scanned": 0,
            "source_bytes_scanned": 0,
            "scope_blockers": [],
            "errors": [],
        }
        self.deep_scan_queue: list[dict[str, Any]] = []
        self.duplicate_scan_deferred_count = 0
        self.entries_seen = 0
        self.budget_exhausted = False
        self.budget_reason: str | None = None
        self.completed_roots: list[str] = []
        self.pending_roots: list[str] = []
        self.exclusions: dict[str, int] = {}
        self.errors: list[dict[str, str]] = []

    def exclude(self, reason: str) -> None:
        self.exclusions[reason] = self.exclusions.get(reason, 0) + 1

    def _time_available(self) -> bool:
        if self.budget_exhausted:
            return False
        if self.clock() >= self.deadline:
            self.budget_exhausted = True
            self.budget_reason = "time_budget_exhausted"
            return False
        return True

    def _consume_entry_budget(self) -> bool:
        if not self._time_available():
            return False
        if self.entries_seen >= self.max_entries:
            self.budget_exhausted = True
            self.budget_reason = "entry_budget_exhausted"
            return False
        self.entries_seen += 1
        return True

    def scan(self) -> None:
        for position, context in enumerate(self.contexts):
            complete = self._walk(context.path, context)
            if complete:
                self.completed_roots.append(context.path)
                continue
            self.pending_roots.extend(item.path for item in self.contexts[position:])
            break
        if self.scan_tier == DEEP_SCAN_TIER and not self.budget_exhausted:
            self._group_duplicates()
            if not self.budget_exhausted:
                self._audit_references()
        elif self.scan_tier == FAST_SCAN_TIER:
            self.reference_audit["status"] = "disabled_fast_tier"

    def _walk(self, directory: str, context: RootContext) -> bool:
        try:
            entries = sorted(os.scandir(directory), key=lambda entry: entry.name)
        except OSError as exc:
            self.errors.append({"path": directory, "error": f"scandir:{type(exc).__name__}"})
            return True
        for entry in entries:
            if not self._consume_entry_budget():
                return False
            path = os.path.abspath(entry.path)
            try:
                info = os.lstat(path)
            except OSError as exc:
                self.errors.append({"path": path, "error": f"lstat:{type(exc).__name__}"})
                continue

            if stat.S_ISLNK(info.st_mode):
                self._add_nonactionable(
                    path,
                    context,
                    info,
                    category="symlink_skipped",
                    reason="symlink is never followed or acted on",
                )
                continue
            if int(info.st_dev) != context.device or (stat.S_ISDIR(info.st_mode) and os.path.ismount(path)):
                self._add_nonactionable(
                    path,
                    context,
                    info,
                    category="boundary_skipped",
                    reason="device or mount boundary crossing",
                )
                continue
            if not _is_within(os.path.realpath(path), context.realpath, allow_equal=False):
                self._add_nonactionable(
                    path,
                    context,
                    info,
                    category="realpath_skipped",
                    reason="realpath leaves the bounded scan root",
                )
                continue

            is_directory = stat.S_ISDIR(info.st_mode)
            is_regular = stat.S_ISREG(info.st_mode)
            if not (is_directory or is_regular):
                self._add_nonactionable(
                    path,
                    context,
                    info,
                    category="special_file_skipped",
                    reason="device/socket/FIFO/special file is never actionable",
                )
                continue

            protected = _protected_path_reason(
                path, context, self.keep_roots, is_dir=is_directory
            )
            if (
                self.scan_tier == DEEP_SCAN_TIER
                and is_regular
                and _reference_source_eligible(path, info, protected)
            ):
                self.reference_sources.append((path, info, context))
            if protected:
                if (
                    self.scan_tier == DEEP_SCAN_TIER
                    and is_directory
                    and os.path.basename(path).lower() in {"config", "configs"}
                ):
                    self.reference_audit["scope_blockers"].append(
                        {"path": path, "reason": "protected_configuration_directory_not_descended"}
                    )
                if protected == "recovery_transaction_hold":
                    self._add_nonactionable(
                        path,
                        context,
                        info,
                        category="recovery_transaction_hold",
                        reason=(
                            "preserved recovery transaction; do not descend or auto-clean"
                        ),
                    )
                elif protected == "protected_env_example":
                    self._add_nonactionable(
                        path,
                        context,
                        info,
                        category="protected_env_example",
                        reason=".env.example is recognized but never deleted",
                    )
                else:
                    self.exclude(protected)
                continue

            age_days = max(0.0, (self.now.timestamp() - info.st_mtime) / 86400.0)
            category = (
                _category_for_dir(path)
                if is_directory
                else _category_for_file(path, age_days, self.log_age_days)
            )
            if category:
                self._add_candidate(path, context, info, category[0], category[1], age_days)
                # Candidate directories are represented as a single frozen tree so
                # nested candidates cannot be double-counted.
                if is_directory:
                    continue

            if is_directory:
                if not self._walk(path, context):
                    return False
            elif is_regular and info.st_size >= self.duplicate_min_size:
                if self.scan_tier == DEEP_SCAN_TIER:
                    self.duplicate_candidates.append((path, info, context))
                else:
                    self.duplicate_scan_deferred_count += 1
        return True

    def _base_fields(
        self,
        path: str,
        context: RootContext,
        info: os.stat_result,
        *,
        item_type: str,
        category: str,
        reason: str,
    ) -> dict[str, Any]:
        abnormal = int(info.st_size) >= self.abnormal_size_bytes
        return {
            "path": path,
            "realpath": os.path.realpath(path),
            "root_path": context.path,
            "type": item_type,
            "category": category,
            "mtime": _utc_iso(info.st_mtime),
            "mtime_ns": int(info.st_mtime_ns),
            "size_bytes": int(info.st_size),
            "allocated_bytes": _allocated_bytes(info),
            "abnormal_size": {
                "is_abnormal": abnormal,
                "threshold_bytes": self.abnormal_size_bytes,
            },
            "reference_check": {"status": "unknown", "method": "not_evaluated"},
            "git_tracking": _tracked_evidence(path, context),
            "gitignore_evidence": _gitignore_evidence(
                path, context, is_dir=stat.S_ISDIR(info.st_mode)
            ),
            "regenerable_evidence": {
                "reproducible": False,
                "proof": [],
                "reason": "not_applicable",
            },
            "evidence_bindings": [],
            "open_file": _not_checked_open(),
            "stat": _stat_snapshot(info),
            "fingerprint": None,
            "reason": reason,
            "replacement_candidate": None,
            "action_allowed": False,
        }

    def _add_nonactionable(
        self,
        path: str,
        context: RootContext,
        info: os.stat_result,
        *,
        category: str,
        reason: str,
    ) -> None:
        item = self._base_fields(
            path,
            context,
            info,
            item_type=("directory" if stat.S_ISDIR(info.st_mode) else "file"),
            category=category,
            reason=reason,
        )
        item.update(
            {
                "id": _stable_item_id(category, path),
                "id_schema": ITEM_ID_SCHEMA,
                "legacy_v1_id": _legacy_v1_nonactionable_id(category, path),
                "priority": "P4",
                "confidence": "high",
                "recommendation": "preserve; Cleaner action is prohibited",
            }
        )
        self.items.append(item)

    def _add_candidate(
        self,
        path: str,
        context: RootContext,
        info: os.stat_result,
        category: str,
        reason: str,
        age_days: float,
    ) -> None:
        is_directory = stat.S_ISDIR(info.st_mode)
        item = self._base_fields(
            path,
            context,
            info,
            item_type="directory" if is_directory else "file",
            category=category,
            reason=reason,
        )
        item["age_days"] = round(age_days, 3)
        item["scan_tier"] = self.scan_tier
        item["deep_scan_required"] = False
        item["measurement_complete"] = not is_directory

        if is_directory and self.scan_tier == DEEP_SCAN_TIER:
            raw_tree_fingerprint = _path_fingerprint(
                path,
                context,
                self.keep_roots,
                include_file_content=False,
            )
            tree_fingerprint = dict(raw_tree_fingerprint)
            tree_fingerprint.pop("records", None)
            item["fingerprint"] = tree_fingerprint
            item["size_bytes"] = int(tree_fingerprint["size_bytes"])
            item["allocated_bytes"] = int(tree_fingerprint["allocated_bytes"])
            item["abnormal_size"] = {
                "is_abnormal": max(
                    item["size_bytes"], item["allocated_bytes"]
                )
                >= self.abnormal_size_bytes,
                "threshold_bytes": self.abnormal_size_bytes,
                "basis": "complete_tree_logical_or_allocated_bytes",
                "measurement_complete": bool(tree_fingerprint["safe"]),
            }
            item["measurement_complete"] = bool(tree_fingerprint["safe"])
            if _fingerprint_has_operational_error(
                tree_fingerprint.get("unsafe_reason")
            ):
                self.errors.append(
                    {
                        "path": path,
                        "error": f"fingerprint:{tree_fingerprint['unsafe_reason']}",
                    }
                )
        elif is_directory:
            item["fingerprint"] = None
            item["size_bytes"] = 0
            item["allocated_bytes"] = 0
            item["abnormal_size"] = {
                "is_abnormal": False,
                "threshold_bytes": self.abnormal_size_bytes,
                "basis": "deferred_to_s2_deep",
                "measurement_complete": False,
            }
            item["deep_scan_required"] = True

        priority = "P3"
        confidence = "high"
        recommendation = "skip; no action"
        replacement_candidate = (
            _find_replacement_candidate(path) if category == "version_residue" else None
        )

        if category in {"overage_backup", "backup_directory", "long_lived_log"}:
            if category == "backup_directory" and age_days < self.log_age_days:
                priority = "P4"
                reason = "backup directory is not beyond the configured age threshold"
                recommendation = "preserve; age policy does not permit Cleaner action"
            elif category == "overage_backup" and age_days < self.log_age_days:
                priority = "P4"
                reason = "backup is not beyond the configured age threshold"
                recommendation = "preserve; age policy does not permit Cleaner action"
            else:
                priority = "P2"
                confidence = "medium"
                recommendation = "review item individually; never batch delete"
        elif category == "recent_backup":
            priority = "P4"
            recommendation = "preserve; recent backup is explicitly retained"
        elif category == "version_residue":
            priority = "P3"
            confidence = "low"
            reason = (
                "version/replacement keyword is only a candidate; bounded code, config, "
                "and document reference audit is not affirmative"
            )
            recommendation = "retain; obtain affirmative bounded reference audit before P1"
            item["deep_scan_required"] = True
        elif category == "office_lock":
            item["open_file"] = _open_evidence(self.open_checker, path)
            stale = age_days * 24 >= self.office_lock_age_hours
            reason = (
                "Office lock is stale and closed but remains nonactionable editor residue"
                if stale and item["open_file"]["status"] == "closed"
                else "Office lock is recent, open, or open state is unknown"
            )
            priority = "P4"
            recommendation = "preserve; open/editor state is prohibited from Cleaner action"
        elif category in {"temporary_or_editor_residue"}:
            priority = "P4"
            recommendation = "preserve; no fixed-safe Cleaner rule exists for this residue"
            if is_directory:
                item["deep_scan_required"] = True
        elif category in {"system_junk", "build_or_cache"}:
            item["open_file"] = _open_evidence(self.open_checker, path)
            item["reference_check"] = {
                "status": "not_referenced" if category == "system_junk" else "unknown",
                "method": "fixed_os_metadata_rule" if category == "system_junk" else "pending_rebuild_evidence",
            }
            if category == "build_or_cache":
                item["deep_scan_required"] = True
                item["regenerable_evidence"] = _reproducibility_evidence(
                    path, context, item["gitignore_evidence"]
                )
                if item["regenerable_evidence"]["reproducible"]:
                    item["reference_check"] = {
                        "status": "unknown",
                        "method": "rebuild proof exists but bounded code/config/document reference audit is absent",
                    }
                    proof_paths = [
                        proof
                        for proof in item["regenerable_evidence"]["proof"]
                        if isinstance(proof, str) and os.path.isabs(proof)
                    ]
                    source = item["gitignore_evidence"].get("source")
                    if isinstance(source, str) and os.path.isabs(source):
                        proof_paths.append(source)
                    item["evidence_bindings"] = _evidence_bindings(proof_paths)

            if is_directory and self.scan_tier == FAST_SCAN_TIER:
                fingerprint = {
                    "safe": False,
                    "unsafe_reason": "s1_fast_defers_directory_tree_fingerprint",
                }
            elif is_directory:
                fingerprint = item["fingerprint"]
            else:
                raw_fingerprint = _path_fingerprint(
                    path,
                    context,
                    self.keep_roots,
                    include_file_content=True,
                )
                fingerprint = dict(raw_fingerprint)
                fingerprint.pop("records", None)
                item["fingerprint"] = fingerprint
                if _fingerprint_has_operational_error(
                    fingerprint.get("unsafe_reason")
                ):
                    self.errors.append(
                        {
                            "path": path,
                            "error": f"fingerprint:{fingerprint['unsafe_reason']}",
                        }
                    )
            tracked_ok = item["git_tracking"]["status"] in {"untracked", "not_applicable"}
            p0_predicates = {
                "bounded_realpath": item["realpath"] == path
                and _is_within(path, context.path, allow_equal=False),
                "same_device_and_safe_tree": bool(fingerprint["safe"]),
                "closed": item["open_file"]["status"] == "closed",
                "untracked_or_not_applicable": tracked_ok,
                "not_abnormal": not item["abnormal_size"]["is_abnormal"],
                "single_link": is_directory or int(info.st_nlink) == 1,
                "reference_affirmative": item["reference_check"]["status"]
                in {"not_referenced", "regenerable"},
                "p0_class_supported": category == "system_junk",
            }
            item["p0_predicates"] = p0_predicates
            if all(p0_predicates.values()):
                priority = "P0"
                confidence = "high"
                recommendation = (
                    "eligible for the fixed P0 approval plan; shipped mutation is disabled"
                )
                item["action_allowed"] = True
                item["size_bytes"] = fingerprint["size_bytes"]
                item["allocated_bytes"] = fingerprint["allocated_bytes"]
            else:
                failed = sorted(key for key, value in p0_predicates.items() if not value)
                reason = f"P0 predicates failed: {', '.join(failed)}"
                incomplete = (
                    category == "build_or_cache"
                    or item["open_file"]["status"] == "unknown"
                    or fingerprint.get("unsafe_reason")
                    == "s1_fast_defers_directory_tree_fingerprint"
                    or item["reference_check"]["status"] == "unknown"
                )
                priority = "P3" if incomplete else "P4"
                recommendation = (
                    "report only; obtain complete bounded evidence in a fresh scan"
                    if incomplete
                    else "preserve; a current safety predicate prohibits Cleaner action"
                )

        if (
            is_directory
            and isinstance(item.get("fingerprint"), Mapping)
            and not bool(item["fingerprint"].get("safe"))
        ):
            unsafe_reason = str(item["fingerprint"].get("unsafe_reason"))
            priority = (
                "P3"
                if unsafe_reason == "s1_fast_defers_directory_tree_fingerprint"
                or _fingerprint_has_operational_error(unsafe_reason)
                else "P4"
            )
            item["action_allowed"] = False
            reason = f"directory fingerprint unsafe: {unsafe_reason}"
            recommendation = (
                "report only; directory evidence is incomplete"
                if priority == "P3"
                else "preserve; protected or unsafe directory tree"
            )

        item["reason"] = reason
        item["replacement_candidate"] = replacement_candidate
        item["priority"] = priority
        item["confidence"] = confidence
        item["recommendation"] = recommendation
        _bind_v2_item_identity(item)
        self.items.append(item)
        if item["deep_scan_required"]:
            self.deep_scan_queue.append(
                {
                    "id": item["id"],
                    "path": item["path"],
                    "category": item["category"],
                    "reason": (
                        "s1_fast_deferred_expensive_evidence"
                        if self.scan_tier == FAST_SCAN_TIER
                        else "bounded_reference_or_owner_evidence_required"
                    ),
                    "recommended_scan_tier": DEEP_SCAN_TIER,
                }
            )

    def _group_duplicates(self) -> None:
        by_size: dict[int, list[tuple[str, os.stat_result, RootContext]]] = {}
        for candidate in self.duplicate_candidates:
            by_size.setdefault(int(candidate[1].st_size), []).append(candidate)
        for size, members in sorted(by_size.items()):
            if len(members) < 2:
                continue
            quick_by_inode: dict[tuple[int, int], str] = {}
            quick_groups: dict[str, list[tuple[str, os.stat_result, RootContext]]] = {}
            for path, info, context in members:
                if not self._time_available():
                    return
                inode_key = (int(info.st_dev), int(info.st_ino))
                quick = quick_by_inode.get(inode_key)
                if quick is None:
                    try:
                        quick = _quick_file_fingerprint(path)
                    except (OSError, CleanupSafetyError) as exc:
                        self.errors.append(
                            {"path": path, "error": f"quick_hash:{type(exc).__name__}"}
                        )
                        continue
                    quick_by_inode[inode_key] = quick
                quick_groups.setdefault(quick, []).append((path, info, context))

            inode_hash: dict[tuple[int, int], str] = {}
            hashed: dict[str, list[tuple[str, os.stat_result, RootContext]]] = {}
            for quick_members in quick_groups.values():
                if len(quick_members) < 2:
                    continue
                for path, info, context in quick_members:
                    if not self._time_available():
                        return
                    inode_key = (int(info.st_dev), int(info.st_ino))
                    digest = inode_hash.get(inode_key)
                    if digest is None:
                        try:
                            digest = _sha256_file(path)
                        except (OSError, CleanupSafetyError) as exc:
                            self.errors.append(
                                {"path": path, "error": f"hash:{type(exc).__name__}"}
                            )
                            continue
                        inode_hash[inode_key] = digest
                    hashed.setdefault(digest, []).append((path, info, context))
            for digest, group in sorted(hashed.items()):
                if len(group) < 2:
                    continue
                paths = sorted(member[0] for member in group)
                physical: dict[tuple[int, int], list[str]] = {}
                allocated_by_inode: dict[tuple[int, int], int] = {}
                for member_path, info, _ in group:
                    key = (int(info.st_dev), int(info.st_ino))
                    physical.setdefault(key, []).append(member_path)
                    allocated_by_inode[key] = _allocated_bytes(info)
                hardlink_only = len(physical) == 1
                unique_allocated = list(allocated_by_inode.values())
                reclaimable = 0 if hardlink_only else max(0, sum(unique_allocated) - max(unique_allocated))
                priority = "P4" if hardlink_only else "P1"
                group_id = _sha256_bytes(
                    _canonical_json({"sha256": digest, "paths": paths}).encode("utf-8")
                )[:24]
                group_record = {
                    "id": group_id,
                    "content_sha256": digest,
                    "paths": paths,
                    "size_per_file_bytes": size,
                    "physical_copies": len(physical),
                    "hardlink_alias_sets": [sorted(value) for value in physical.values() if len(value) > 1],
                    "hardlink_only": hardlink_only,
                    "estimated_reclaimable_bytes": reclaimable,
                    "priority": priority,
                    "automatic_delete": False,
                }
                self.duplicate_groups.append(group_record)
                first_path, first_info, first_context = group[0]
                item = self._base_fields(
                    first_path,
                    first_context,
                    first_info,
                    item_type="duplicate_group",
                    category="hardlink_group" if hardlink_only else "duplicate_content_group",
                    reason=(
                        "hardlink aliases share one physical allocation"
                        if hardlink_only
                        else "content hashes match; no canonical original is inferred"
                    ),
                )
                item.update(
                    {
                        "id": group_id,
                        "id_schema": ITEM_ID_SCHEMA,
                        "legacy_v1_id": group_id,
                        "paths": paths,
                        "priority": priority,
                        "confidence": "high",
                        "recommendation": (
                            "preserve; hard-link aliases are one allocation"
                            if hardlink_only
                            else "grouped consolidation preview only; never auto-delete"
                        ),
                        "size_bytes": size * len(group),
                        "allocated_bytes": sum(unique_allocated),
                        "estimated_reclaimable_bytes": reclaimable,
                        "content_sha256": digest,
                        "hardlink_only": hardlink_only,
                        "action_allowed": False,
                    }
                )
                self.items.append(item)

    def _audit_references(self) -> None:
        eligible = [
            item
            for item in self.items
            if item.get("type") != "duplicate_group"
            and item.get("category") != "system_junk"
        ]
        auditable = eligible[:REFERENCE_AUDIT_MAX_CANDIDATES]
        deferred = eligible[REFERENCE_AUDIT_MAX_CANDIDATES:]
        tokens: dict[str, tuple[str, ...]] = {}
        for item in auditable:
            path = str(item["path"])
            root = str(item["root_path"])
            relative = os.path.relpath(path, root).replace(os.sep, "/")
            values = {os.path.basename(path), relative}
            tokens[str(item["id"])] = tuple(
                sorted(value for value in values if len(value) >= 3)
            )

        matches: dict[str, list[str]] = {item_id: [] for item_id in tokens}
        total_bytes = 0
        source_count = 0
        audit_errors: list[dict[str, str]] = []
        for source_path, info, _context in self.reference_sources:
            if not self._time_available():
                break
            size = int(info.st_size)
            if total_bytes + size > REFERENCE_AUDIT_MAX_BYTES:
                audit_errors.append(
                    {"path": source_path, "error": "reference_audit_byte_budget_exhausted"}
                )
                break
            try:
                content = _read_text_nofollow(
                    source_path,
                    max_bytes=REFERENCE_SOURCE_MAX_BYTES,
                ).replace(os.sep, "/")
            except (OSError, CleanupSafetyError, UnicodeError) as exc:
                audit_errors.append(
                    {"path": source_path, "error": f"reference_read:{type(exc).__name__}"}
                )
                continue
            source_count += 1
            total_bytes += size
            for item in auditable:
                if source_path == item["path"]:
                    continue
                item_id = str(item["id"])
                if any(token in content for token in tokens[item_id]):
                    if len(matches[item_id]) < 20:
                        matches[item_id].append(source_path)

        blockers = list(self.reference_audit["scope_blockers"])
        source_complete = not blockers and not audit_errors and not self.budget_exhausted
        complete = source_complete and not deferred
        promoted_ids: set[str] = set()
        self.reference_audit.update(
            {
                "status": "complete" if complete else "partial",
                "source_files_scanned": source_count,
                "source_bytes_scanned": total_bytes,
                "candidate_limit": REFERENCE_AUDIT_MAX_CANDIDATES,
                "candidate_items_total": len(eligible),
                "candidate_items_audited": len(auditable),
                "candidate_items_deferred": len(deferred),
                "errors": audit_errors,
            }
        )
        for item in auditable:
            item_id = str(item["id"])
            referenced_by = sorted(set(matches[item_id]))
            if referenced_by:
                status = "referenced"
            elif source_complete:
                status = "not_referenced"
            else:
                status = "unknown"
            item["reference_check"] = {
                "status": status,
                "method": "s2_single_pass_bounded_text_index",
                "referenced_by": referenced_by,
                "source_files_scanned": source_count,
                "source_bytes_scanned": total_bytes,
                "audit_complete": source_complete,
            }
            if item.get("category") == "build_or_cache":
                regenerable = item.get("regenerable_evidence", {}).get("reproducible") is True
                fingerprint_safe = (
                    isinstance(item.get("fingerprint"), Mapping)
                    and item["fingerprint"].get("safe") is True
                )
                grouped_preview_ready = all(
                    (
                        status == "not_referenced",
                        source_complete,
                        regenerable,
                        fingerprint_safe,
                        item.get("gitignore_evidence", {}).get("ignored") is True,
                        item.get("git_tracking", {}).get("status")
                        in {"untracked", "not_applicable"},
                        item.get("open_file", {}).get("status") == "closed",
                        item.get("abnormal_size", {}).get("is_abnormal") is False,
                    )
                )
                if grouped_preview_ready:
                    item["priority"] = "P1"
                    item["confidence"] = "high"
                    item["recommendation"] = (
                        "grouped consolidation or move preview only; no mutation authority"
                    )
                    item["action_allowed"] = False
                    item["deep_scan_required"] = False
                    _bind_v2_item_identity(item)
                    promoted_ids.add(str(item["id"]))
                else:
                    item["deep_scan_required"] = True
            elif item.get("category") == "version_residue":
                # An affirmative non-reference result does not verify the proposed
                # replacement. Version-name inference therefore stays P3.
                item["deep_scan_required"] = True
        for item in deferred:
            item["reference_check"] = {
                "status": "unknown",
                "method": "s2_candidate_budget_deferred",
                "referenced_by": [],
                "source_files_scanned": source_count,
                "source_bytes_scanned": total_bytes,
                "audit_complete": False,
            }
            item["deep_scan_required"] = True
            self.deep_scan_queue.append(
                {
                    "id": item["id"],
                    "path": item["path"],
                    "category": item["category"],
                    "reason": "s2_reference_candidate_budget_exhausted",
                    "recommended_scan_tier": DEEP_SCAN_TIER,
                }
            )
        if promoted_ids:
            self.deep_scan_queue = [
                row
                for row in self.deep_scan_queue
                if str(row.get("id")) not in promoted_ids
            ]


def _fixed_target_from_item(item: Mapping[str, Any]) -> dict[str, Any]:
    fingerprint = item.get("fingerprint")
    if not isinstance(fingerprint, Mapping) or not isinstance(fingerprint.get("sha256"), str):
        raise CleanupSafetyError(f"P0 item lacks a safe fingerprint: {item.get('path')}")
    return {
        "id": item["id"],
        "path": item["path"],
        "realpath": item["realpath"],
        "root_path": item["root_path"],
        "type": item["type"],
        "category": item["category"],
        "fingerprint_sha256": fingerprint["sha256"],
        "evidence_bindings": item.get("evidence_bindings", []),
    }


def _plan_payload(
    run_id: str,
    roots: Sequence[Mapping[str, Any]],
    targets: Sequence[Mapping[str, Any]],
    *,
    scan_tier: str,
    session_id: str,
    batch_id: str,
    zone_ids: Sequence[str],
) -> dict[str, Any]:
    normalized_roots = sorted(
        (
            {
                "path": str(root["path"]),
                "realpath": str(root["realpath"]),
                "device": int(root["device"]),
                "inode": int(root["inode"]),
            }
            for root in roots
        ),
        key=lambda row: row["path"],
    )
    normalized_targets = sorted(
        (
            {
                "id": str(target["id"]),
                "path": str(target["path"]),
                "realpath": str(target["realpath"]),
                "root_path": str(target["root_path"]),
                "type": str(target["type"]),
                "category": str(target["category"]),
                "fingerprint_sha256": str(target["fingerprint_sha256"]),
                "evidence_bindings": sorted(
                    (
                        {"path": str(binding["path"]), "sha256": str(binding["sha256"])}
                        for binding in target.get("evidence_bindings", [])
                    ),
                    key=lambda row: row["path"],
                ),
            }
            for target in targets
        ),
        key=lambda row: (row["path"], row["id"]),
    )
    return {
        "schema": "paishu-cleaner/p0-plan-v2",
        "run_id": run_id,
        "session_id": session_id,
        "batch_id": batch_id,
        "scan_tier": scan_tier,
        "zone_ids": sorted(str(zone_id) for zone_id in zone_ids),
        "roots": normalized_roots,
        "fixed_targets": normalized_targets,
    }


def _plan_sha256(payload: Mapping[str, Any]) -> str:
    return _sha256_bytes(_canonical_json(payload).encode("utf-8"))


def scan_roots(
    roots: Sequence[str],
    *,
    log_age_days: int = DEFAULT_LOG_AGE_DAYS,
    office_lock_age_hours: int = DEFAULT_OFFICE_LOCK_AGE_HOURS,
    abnormal_size_bytes: int = DEFAULT_ABNORMAL_SIZE_BYTES,
    duplicate_min_size: int = 1,
    keep_roots: Sequence[str] = (),
    open_checker: OpenChecker | None = None,
    run_id: str | None = None,
    session_id: str | None = None,
    batch_id: str | None = None,
    scan_tier: str = FAST_SCAN_TIER,
    max_entries: int | None = None,
    time_budget_seconds: int | None = None,
    clock: Callable[[], float] | None = None,
    now: dt.datetime | None = None,
) -> tuple[dict[str, Any], str]:
    """Scan bounded roots and return a JSON report object plus Markdown."""

    if log_age_days < 1:
        raise CleanupSafetyError("log_age_days must be at least 1")
    if office_lock_age_hours < 1:
        raise CleanupSafetyError("office_lock_age_hours must be at least 1")
    if abnormal_size_bytes < 1 or duplicate_min_size < 1:
        raise CleanupSafetyError("size thresholds must be positive")
    if scan_tier not in SCAN_TIERS:
        raise CleanupSafetyError(f"scan_tier must be one of {SCAN_TIERS}")
    contexts = _validate_roots(roots)
    if scan_tier == DEEP_SCAN_TIER and len(contexts) != 1:
        raise CleanupSafetyError(
            "S2_DEEP requires exactly one bounded root per independently approved batch"
        )
    actual_run_id = _bounded_slug(run_id or str(uuid.uuid4()), field="run_id")
    actual_session_id = _bounded_slug(
        session_id or f"session-{actual_run_id}", field="session_id"
    )
    actual_batch_id = _bounded_slug(
        batch_id or f"batch-{actual_run_id}", field="batch_id"
    )
    actual_max_entries = (
        DEFAULT_FAST_MAX_ENTRIES
        if scan_tier == FAST_SCAN_TIER
        else DEFAULT_DEEP_MAX_ENTRIES
    ) if max_entries is None else max_entries
    actual_time_budget = (
        DEFAULT_FAST_TIME_BUDGET_SECONDS
        if scan_tier == FAST_SCAN_TIER
        else DEFAULT_DEEP_TIME_BUDGET_SECONDS
    ) if time_budget_seconds is None else time_budget_seconds
    if actual_max_entries < 1 or actual_time_budget < 1:
        raise CleanupSafetyError("scan budgets must be positive")
    validated_keep_roots = _validate_keep_roots(keep_roots, contexts)
    current = now or dt.datetime.now(dt.timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=dt.timezone.utc)
    checker = open_checker or _default_open_checker
    builder = _ScanBuilder(
        contexts,
        keep_roots=validated_keep_roots,
        log_age_days=log_age_days,
        office_lock_age_hours=office_lock_age_hours,
        abnormal_size_bytes=abnormal_size_bytes,
        duplicate_min_size=duplicate_min_size,
        scan_tier=scan_tier,
        max_entries=actual_max_entries,
        time_budget_seconds=actual_time_budget,
        clock=clock or time.monotonic,
        now=current,
        open_checker=checker,
    )
    builder.scan()
    items = sorted(
        builder.items,
        key=lambda item: (PRIORITIES.index(item["priority"]), item.get("path", ""), item["id"]),
    )
    scan_incomplete = bool(builder.errors) or builder.budget_exhausted
    if scan_incomplete:
        for item in items:
            if item.get("priority") == "P0":
                item["priority"] = "P3"
                item["action_allowed"] = False
                item["reason"] = (
                    "scan_incomplete: budget ended before the fixed batch completed"
                    if builder.budget_exhausted
                    else "scan_incomplete: traversal/hash/permission evidence is incomplete"
                )
                item["recommendation"] = "skip; finish or restart the exact batch before approval"
        items.sort(
            key=lambda item: (
                PRIORITIES.index(item["priority"]),
                item.get("path", ""),
                item["id"],
            )
        )
    p0_items = [item for item in items if item["priority"] == "P0"]
    root_rows = [context.to_dict() for context in contexts]
    zone_rows = [
        {
            "zone_id": "zone-"
            + _sha256_bytes(
                _canonical_json(
                    {
                        "path": context.path,
                        "device": context.device,
                        "inode": context.inode,
                    }
                ).encode("utf-8")
            )[:20],
            "root_path": context.path,
            "status": "partial" if scan_incomplete else "complete",
        }
        for context in contexts
    ]
    zone_ids = [row["zone_id"] for row in zone_rows]
    fixed_targets = [_fixed_target_from_item(item) for item in p0_items]
    digest_payload = _plan_payload(
        actual_run_id,
        root_rows,
        fixed_targets,
        scan_tier=scan_tier,
        session_id=actual_session_id,
        batch_id=actual_batch_id,
        zone_ids=zone_ids,
    )
    plan_digest = _plan_sha256(digest_payload)
    counts = {priority: sum(1 for item in items if item["priority"] == priority) for priority in PRIORITIES}

    p1_preview_bytes = 0
    for item in items:
        if item["priority"] != "P1":
            continue
        p1_preview_bytes += int(
            item.get("estimated_reclaimable_bytes", item.get("allocated_bytes", 0))
        )
    p2_manual_bytes = 0
    for item in items:
        if item["priority"] != "P2":
            continue
        if item["type"] == "duplicate_group":
            p2_manual_bytes += int(item.get("estimated_reclaimable_bytes", 0))
        else:
            p2_manual_bytes += int(item.get("allocated_bytes", 0))

    report: dict[str, Any] = {
        "schema": REPORT_SCHEMA,
        "run_id": actual_run_id,
        "session_id": actual_session_id,
        "batch_id": actual_batch_id,
        "scan_tier": scan_tier,
        "created_at": current.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
        "mode": "SCAN",
        "priority_schema": PRIORITY_SCHEMA,
        "priority_is_authority": False,
        "mutation_authority": False,
        "high_risk_channel": "separate_outside_p0_p4",
        "cleanup_writes_performed": False,
        "writes_performed": False,
        "roots": root_rows,
        "zones": zone_rows,
        "settings": {
            "log_age_days": log_age_days,
            "office_lock_age_hours": office_lock_age_hours,
            "abnormal_size_bytes": abnormal_size_bytes,
            "duplicate_min_size": duplicate_min_size,
            "duplicate_scan_enabled": scan_tier == DEEP_SCAN_TIER,
            "reference_audit_enabled": scan_tier == DEEP_SCAN_TIER,
            "max_entries": actual_max_entries,
            "time_budget_seconds": actual_time_budget,
            "keep_roots": list(validated_keep_roots),
            "follow_symlinks": False,
            "cross_mounts": False,
        },
        "summary": {
            "candidate_counts": counts,
            "priority_definitions": {
                "P0": "fixed_safe_high_confidence_candidate_plan_only",
                "P1": "grouped_consolidation_or_move_preview_only",
                "P2": "per_item_owner_review_no_batch_authority",
                "P3": "deferred_unknown_incomplete_evidence_report_only",
                "P4": "protected_prohibited_preserve_never_actionable",
            },
            "total_candidates": len(items),
            "excluded_counts": dict(sorted(builder.exclusions.items())),
            "scan_error_count": len(builder.errors),
            "scan_incomplete": scan_incomplete,
            "budget": {
                "status": "partial" if builder.budget_exhausted else "complete",
                "reason": builder.budget_reason,
                "entries_seen": builder.entries_seen,
                "completed_roots": builder.completed_roots,
                "pending_roots": (
                    builder.pending_roots
                    if builder.pending_roots
                    else ([context.path for context in contexts] if builder.budget_exhausted else [])
                ),
            },
            "deep_scan_recommended": bool(builder.deep_scan_queue)
            or builder.budget_exhausted,
            "duplicate_scan_deferred_count": builder.duplicate_scan_deferred_count,
            "estimated_space": {
                "P0_fixed_plan_bytes": sum(int(item["allocated_bytes"]) for item in p0_items),
                "P1_preview_bytes": p1_preview_bytes,
                "P2_manual_review_bytes": p2_manual_bytes,
                "P3_actionable_bytes": 0,
                "P4_actionable_bytes": 0,
                "label": "estimated_before_apply",
            },
        },
        "schema_migration": {
            "from": LEGACY_REPORT_SCHEMA,
            "to": REPORT_SCHEMA,
            "legacy_read_only": True,
            "priority_schema": PRIORITY_SCHEMA,
            "item_id_schema": ITEM_ID_SCHEMA,
            "legacy_p3_split": ["P3", "P4"],
            "legacy_duplicate_p2_maps_to": "P1",
            "id_migrations": sorted(
                (
                    {
                        "legacy_v1_id": str(item["legacy_v1_id"]),
                        "v2_id": str(item["id"]),
                    }
                    for item in items
                    if isinstance(item.get("legacy_v1_id"), str)
                ),
                key=lambda row: (row["v2_id"], row["legacy_v1_id"]),
            ),
        },
        "p0_plan": {
            "schema": "paishu-cleaner/p0-plan-v2",
            "run_id": actual_run_id,
            "session_id": actual_session_id,
            "batch_id": actual_batch_id,
            "scan_tier": scan_tier,
            "zone_ids": zone_ids,
            "plan_sha256": plan_digest,
            "confirm_token": f"DELETE-P0:{actual_run_id}:{plan_digest}",
            "fixed_targets": fixed_targets,
            "approval_scope": (
                "one whole-batch approval; exact targets only; mutation disabled"
            ),
        },
        "items": items,
        "duplicate_groups": builder.duplicate_groups,
        "deep_scan_queue": builder.deep_scan_queue,
        "reference_audit": builder.reference_audit,
        "scan_errors": builder.errors,
    }
    markdown = render_markdown(report)
    return report, markdown


def _escape_markdown(value: Any) -> str:
    text = str(value).replace("\n", " ").replace("\r", " ").replace("|", "\\|")
    return text if len(text) <= 320 else text[:317] + "..."


def _human_bytes(value: int) -> str:
    number = float(value)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(number) < 1024 or unit == "TiB":
            return f"{number:.1f} {unit}"
        number /= 1024
    return f"{value} B"


def _item_evidence_summary(item: Mapping[str, Any]) -> str:
    reference = item.get("reference_check", {})
    open_file = item.get("open_file", {})
    ignored = item.get("gitignore_evidence", {}).get("ignored")
    return (
        f"{item.get('reason')}; ref={reference.get('status')}; "
        f"ignored={ignored}; open={open_file.get('status')}; "
        f"mtime={item.get('mtime')}; allocated={item.get('allocated_bytes')}"
    )


def render_markdown(report: Mapping[str, Any]) -> str:
    """Render ordered P0-P4 tables and the fixed-plan confirmation token."""

    if report.get("schema") not in READ_ONLY_REPORT_SCHEMAS:
        raise ReportValidationError("cannot render unknown report schema")
    report_schema = str(report["schema"])
    render_priorities = PRIORITIES if report_schema == REPORT_SCHEMA else LEGACY_PRIORITIES
    summary = report["summary"]
    plan = report["p0_plan"]
    lines = [
        "# PAISHU Cleaner Scan Report",
        "",
        f"- Run ID: `{_escape_markdown(report['run_id'])}`",
        f"- Session ID: `{_escape_markdown(report['session_id'])}`",
        f"- Batch ID: `{_escape_markdown(report['batch_id'])}`",
        f"- 扫描层级: `{_escape_markdown(report['scan_tier'])}`",
        f"- Plan SHA-256: `{_escape_markdown(plan['plan_sha256'])}`",
        f"- P0 whole-batch token: `{_escape_markdown(plan['confirm_token'])}`",
        f"- Report schema: `{_escape_markdown(report_schema)}`",
        "- 状态: 仅扫描；未执行清理写入（cleanup_writes_performed=false）",
        "- 边界: P0-P4 只是清理优先级，不是 A0-A4、批准、平台权限或变更授权。",
        f"- 预计 P0 可释放: {_human_bytes(summary['estimated_space']['P0_fixed_plan_bytes'])}",
        f"- 预计 P1 分组合并/移动预览: {_human_bytes(summary['estimated_space']['P1_preview_bytes'])}",
        f"- P2 人工复核空间: {_human_bytes(summary['estimated_space']['P2_manual_review_bytes'])}",
        "",
        "## P0 固定审批清单（删除能力禁用）",
        "",
    ]
    fixed = plan["fixed_targets"]
    if fixed:
        for position, target in enumerate(fixed, start=1):
            lines.append(
                f"{position}. `{_escape_markdown(target['path'])}` "
                f"(`{_escape_markdown(target['fingerprint_sha256'])}`)"
            )
    else:
        lines.append("无 P0 目标；不得执行 apply-p0。")

    items = report.get("items", [])
    if report_schema == LEGACY_REPORT_SCHEMA:
        lines.extend(
            ["", "> legacy scan-report-v1 仅可读取/预览，不可用于 apply-p0。"]
        )
    for priority in render_priorities:
        lines.extend(
            [
                "",
                f"## {priority}",
                "",
                "| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |",
                "|---|---|---|---|---|---|",
            ]
        )
        selected = [item for item in items if item.get("priority") == priority]
        if not selected:
            lines.append(f"| - | - | 无 {priority} 项 | - | {priority} | - |")
            if priority == "P1":
                lines.extend(["", "### P1 分组合并/移动预览", "", "```sh"])
                lines.extend(_p1_preview_lines(selected))
                lines.append("```")
            continue
        for item in selected:
            path_display = "<br>".join(item.get("paths", [item.get("path", "")]))
            lines.append(
                "| {path} | {kind} | {evidence} | {confidence} | {priority} | {suggestion} |".format(
                    path=_escape_markdown(path_display),
                    kind=_escape_markdown(item.get("type")),
                    evidence=_escape_markdown(_item_evidence_summary(item)),
                    confidence=_escape_markdown(item.get("confidence")),
                    priority=priority,
                    suggestion=_escape_markdown(item.get("recommendation")),
                )
            )
        if priority == "P1":
            lines.extend(["", "### P1 分组合并/移动预览", "", "```sh"])
            lines.extend(_p1_preview_lines(selected))
            lines.append("```")
    lines.extend(
        [
            "",
            "## 计数与边界",
            "",
            f"- 候选计数: `{_escape_markdown(summary['candidate_counts'])}`",
            f"- 排除计数: `{_escape_markdown(summary['excluded_counts'])}`",
            f"- 扫描异常: `{summary['scan_error_count']}`（异常不提升为可执行项）",
            f"- 预算状态: `{_escape_markdown(summary['budget'])}`",
            f"- 建议进入 S2_DEEP: `{summary['deep_scan_recommended']}`",
            f"- S1 延后重复候选数: `{summary['duplicate_scan_deferred_count']}`",
            f"- 深扫队列: `{_escape_markdown(report.get('deep_scan_queue', []))}`",
            f"- 引用审计: `{_escape_markdown(report.get('reference_audit', {}))}`",
            "- P1 仅分组合并/移动预览；P2 逐项复核；P3 延后/未知/证据不完整且仅报告；P4 保护/禁止/保留且永不处理。",
            "- 高风险治理资产保持在 P0-P4 之外，继续走独立 AUDIT_HIGH_RISK。",
            "- 空间释放结果只在执行后的独立回执中计算。",
            "",
        ]
    )
    return "\n".join(lines)


def _validate_new_output_path(path: str) -> str:
    destination = os.path.abspath(os.path.expanduser(path))
    parent = os.path.dirname(destination)
    if os.path.lexists(destination):
        raise CleanupSafetyError(f"output already exists; overwrite is forbidden: {destination}")
    if not os.path.isdir(parent) or os.path.islink(parent) or os.path.realpath(parent) != parent:
        raise CleanupSafetyError(f"output parent must be an existing non-symlink directory: {parent}")
    return destination


def _reserve_output(path: str) -> OutputReservation:
    destination = _validate_new_output_path(path)
    if not hasattr(os, "O_DIRECTORY") or not hasattr(os, "O_NOFOLLOW"):
        raise CleanupSafetyError("platform lacks safe output reservation primitives")
    if os.open not in os.supports_dir_fd:
        raise CleanupSafetyError("platform lacks dir_fd output reservation support")
    parent = os.path.dirname(destination)
    basename = os.path.basename(destination)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    opened_parent = _open_directory_path_nofollow(parent)
    keep_parent_open = False
    descriptor: int | None = None
    try:
        _verify_open_directory_binding(opened_parent)
        try:
            descriptor = os.open(
                basename,
                flags,
                0o600,
                dir_fd=opened_parent.descriptor,
            )
        except FileExistsError as exc:
            raise CleanupSafetyError(
                f"output appeared concurrently; overwrite is forbidden: {destination}"
            ) from exc
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode):
            os.close(descriptor)
            raise CleanupSafetyError("reserved output is not a regular file")
        reservation = OutputReservation(
            path=destination,
            descriptor=descriptor,
            parent=opened_parent,
            device=int(info.st_dev),
            inode=int(info.st_ino),
        )
        try:
            _verify_open_directory_binding(opened_parent)
        except (CleanupSafetyError, OSError) as exc:
            descriptor = None
            keep_parent_open = True
            recovery = _cancel_output_reservation(reservation)
            raise OutputReservationError(
                "output parent binding drifted during reservation; pathname was left untouched",
                recovery=recovery,
            ) from exc
        keep_parent_open = True
        return reservation
    except Exception:
        if descriptor is not None:
            try:
                os.close(descriptor)
            except OSError:
                pass
        raise
    finally:
        if not keep_parent_open:
            _close_open_directory(opened_parent)


def _close_reservation_descriptor(reservation: OutputReservation) -> None:
    try:
        os.close(reservation.descriptor)
    except OSError:
        pass
    _close_open_directory(reservation.parent)


def _inspect_output_binding(reservation: OutputReservation) -> dict[str, Any]:
    """Describe whether the requested path still names the reserved inode."""

    parent_chain_bound = True
    binding_error: str | None = None
    try:
        _verify_open_directory_binding(reservation.parent)
    except (CleanupSafetyError, OSError) as exc:
        parent_chain_bound = False
        binding_error = type(exc).__name__

    name_still_bound: bool | None
    try:
        descriptor_info = os.fstat(reservation.descriptor)
        named_info = os.stat(
            os.path.basename(reservation.path),
            dir_fd=reservation.parent.descriptor,
            follow_symlinks=False,
        )
    except FileNotFoundError:
        name_still_bound = False
    except OSError as exc:
        name_still_bound = None
        if binding_error is None:
            binding_error = type(exc).__name__
    else:
        expected_identity = (reservation.device, reservation.inode)
        name_still_bound = (
            stat.S_ISREG(descriptor_info.st_mode)
            and stat.S_ISREG(named_info.st_mode)
            and (int(descriptor_info.st_dev), int(descriptor_info.st_ino))
            == expected_identity
            and (int(named_info.st_dev), int(named_info.st_ino))
            == expected_identity
        )

    if not parent_chain_bound:
        status = "parent_ancestor_binding_changed"
    elif name_still_bound is True:
        status = "reserved_inode_still_named"
    elif name_still_bound is False:
        status = "name_binding_changed"
    else:
        status = "name_binding_unknown"

    outcome: dict[str, Any] = {
        "status": status,
        "binding_status": status,
        "parent_chain_bound": parent_chain_bound,
        "name_still_bound_in_open_parent": name_still_bound,
        "requested_path_reliable": parent_chain_bound,
        "recovery_path": (
            reservation.path if status == "reserved_inode_still_named" else None
        ),
    }
    if binding_error is not None:
        outcome["binding_error"] = binding_error
    return outcome


def _reservation_name_matches(reservation: OutputReservation) -> bool:
    return _inspect_output_binding(reservation)["status"] == "reserved_inode_still_named"


def _cancel_output_reservation(reservation: OutputReservation) -> dict[str, Any]:
    """Close descriptors and deliberately leave every pathname untouched."""

    binding = _inspect_output_binding(reservation)
    outcome: dict[str, Any] = {
        "schema": "paishu-cleaner/output-recovery-v1",
        "status": binding["status"],
        "binding_status": binding["binding_status"],
        "path": reservation.path,
        "requested_path": reservation.path,
        "requested_path_reliable": binding["requested_path_reliable"],
        "path_touched": False,
        "cleanup_performed": False,
        "recovery_path": binding["recovery_path"],
        "parent_chain_bound": binding["parent_chain_bound"],
        "name_still_bound_in_open_parent": binding[
            "name_still_bound_in_open_parent"
        ],
        "reserved_device": reservation.device,
        "reserved_inode": reservation.inode,
    }
    if "binding_error" in binding:
        outcome["binding_error"] = binding["binding_error"]
    _close_reservation_descriptor(reservation)
    return outcome


def _write_reserved_output(reservation: OutputReservation, content: str) -> None:
    try:
        if not _reservation_name_matches(reservation):
            raise CleanupSafetyError(
                "reserved output ancestor/name binding drifted before write"
            )
        writer_descriptor = os.dup(reservation.descriptor)
        with os.fdopen(writer_descriptor, "w", encoding="utf-8", closefd=True) as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        if not _reservation_name_matches(reservation):
            raise CleanupSafetyError(
                "reserved output ancestor/name binding drifted after write"
            )
    except Exception as exc:
        recovery = _cancel_output_reservation(reservation)
        raise OutputReservationError(
            "output write failed; pathname was left untouched",
            recovery=recovery,
        ) from exc
    _close_reservation_descriptor(reservation)


def _write_output(path: str, content: str) -> None:
    reservation = _reserve_output(path)
    _write_reserved_output(reservation, content)


def _load_report(path: str) -> dict[str, Any]:
    try:
        info = os.lstat(path)
    except OSError as exc:
        raise ReportValidationError(f"cannot lstat report: {exc}") from exc
    if not stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode):
        raise ReportValidationError("report must be a regular non-symlink file")
    if info.st_size > MAX_REPORT_BYTES:
        raise ReportValidationError("report exceeds maximum allowed size")
    try:
        value = json.loads(_read_text_nofollow(path, max_bytes=MAX_REPORT_BYTES))
    except (OSError, CleanupSafetyError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReportValidationError(f"cannot parse report: {exc}") from exc
    if not isinstance(value, dict):
        raise ReportValidationError("report root must be an object")
    return value


def _validate_report(
    report: Mapping[str, Any],
    *,
    allow_legacy_readonly: bool = False,
) -> tuple[dict[str, Any], dict[str, Mapping[str, Any]]]:
    report_schema = report.get("schema")
    if report_schema not in READ_ONLY_REPORT_SCHEMAS:
        raise ReportValidationError(
            f"report schema must be one of {READ_ONLY_REPORT_SCHEMAS}"
        )
    if report_schema == LEGACY_REPORT_SCHEMA and not allow_legacy_readonly:
        raise ReportValidationError(
            "legacy scan-report-v1 is read-only; a fresh scan-report-v2 is required"
        )
    scan_errors = report.get("scan_errors")
    if not isinstance(scan_errors, list) or scan_errors:
        raise ReportValidationError("scan_errors must be an empty list before apply/preview")
    summary = report.get("summary")
    if not isinstance(summary, Mapping) or bool(summary.get("scan_incomplete")):
        raise ReportValidationError("incomplete or budget-limited scan cannot be applied")
    run_id = report.get("run_id")
    if not isinstance(run_id, str):
        raise ReportValidationError("report run_id is missing")
    roots = report.get("roots")
    items = report.get("items")
    plan = report.get("p0_plan")
    if not isinstance(roots, list) or not isinstance(items, list) or not isinstance(plan, Mapping):
        raise ReportValidationError("report roots/items/p0_plan are invalid")
    fixed = plan.get("fixed_targets")
    if not isinstance(fixed, list):
        raise ReportValidationError("fixed_targets must be a list")
    if plan.get("run_id") != run_id:
        raise ReportValidationError("P0 plan Run ID mismatch")
    scan_tier = report.get("scan_tier")
    session_id = report.get("session_id")
    batch_id = report.get("batch_id")
    zones = report.get("zones")
    if (
        scan_tier not in SCAN_TIERS
        or not isinstance(session_id, str)
        or not isinstance(batch_id, str)
        or not isinstance(zones, list)
    ):
        raise ReportValidationError("scan tier/session/batch/zones are invalid")
    zone_ids = [
        zone.get("zone_id")
        for zone in zones
        if isinstance(zone, Mapping) and isinstance(zone.get("zone_id"), str)
    ]
    if len(zone_ids) != len(zones):
        raise ReportValidationError("zone identifiers are invalid")
    if (
        plan.get("schema") != "paishu-cleaner/p0-plan-v2"
        or plan.get("session_id") != session_id
        or plan.get("batch_id") != batch_id
        or plan.get("scan_tier") != scan_tier
        or sorted(plan.get("zone_ids", [])) != sorted(zone_ids)
    ):
        raise ReportValidationError("P0 plan tier/session/batch/zone binding mismatch")
    try:
        payload = _plan_payload(
            run_id,
            roots,
            fixed,
            scan_tier=scan_tier,
            session_id=session_id,
            batch_id=batch_id,
            zone_ids=zone_ids,
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ReportValidationError(f"invalid P0 plan fields: {exc}") from exc
    digest = _plan_sha256(payload)
    if plan.get("plan_sha256") != digest:
        raise ReportValidationError("P0 plan SHA-256 mismatch")
    expected_token = f"DELETE-P0:{run_id}:{digest}"
    if plan.get("confirm_token") != expected_token:
        raise ReportValidationError("P0 confirmation token field mismatch")

    item_by_id: dict[str, Mapping[str, Any]] = {}
    allowed_priorities = PRIORITIES if report_schema == REPORT_SCHEMA else LEGACY_PRIORITIES
    for item in items:
        if not isinstance(item, Mapping) or not isinstance(item.get("id"), str):
            raise ReportValidationError("report contains an invalid item")
        if item.get("priority") not in allowed_priorities:
            raise ReportValidationError("report contains an invalid priority")
        if item.get("priority") != "P0" and bool(item.get("action_allowed")):
            raise ReportValidationError("only P0 may be planner-eligible")
        if item["id"] in item_by_id:
            raise ReportValidationError("report contains duplicate item IDs")
        item_by_id[item["id"]] = item
    if report_schema == REPORT_SCHEMA:
        if (
            report.get("priority_schema") != PRIORITY_SCHEMA
            or report.get("priority_is_authority") is not False
            or report.get("mutation_authority") is not False
            or report.get("high_risk_channel") != "separate_outside_p0_p4"
        ):
            raise ReportValidationError("v2 priority/authority boundary is invalid")
        expected_counts = {
            priority: sum(1 for item in items if item.get("priority") == priority)
            for priority in PRIORITIES
        }
        if summary.get("candidate_counts") != expected_counts:
            raise ReportValidationError("v2 candidate_counts do not match P0-P4 items")
        migration = report.get("schema_migration")
        if not isinstance(migration, Mapping) or any(
            (
                migration.get("from") != LEGACY_REPORT_SCHEMA,
                migration.get("to") != REPORT_SCHEMA,
                migration.get("legacy_read_only") is not True,
                migration.get("priority_schema") != PRIORITY_SCHEMA,
                migration.get("item_id_schema") != ITEM_ID_SCHEMA,
            )
        ):
            raise ReportValidationError("v2 schema migration metadata is invalid")
        expected_migrations: list[dict[str, str]] = []
        for item in items:
            if item.get("id_schema") != ITEM_ID_SCHEMA:
                raise ReportValidationError("v2 item ID schema is invalid")
            if item.get("type") == "duplicate_group":
                expected_id = _sha256_bytes(
                    _canonical_json(
                        {
                            "sha256": item.get("content_sha256"),
                            "paths": sorted(item.get("paths", [])),
                        }
                    ).encode("utf-8")
                )[:24]
            else:
                expected_id = _stable_item_id(str(item["category"]), str(item["path"]))
            if item["id"] != expected_id:
                raise ReportValidationError("v2 item ID is not stable")
            if not isinstance(item.get("legacy_v1_id"), str):
                raise ReportValidationError("v2 item lacks legacy ID mapping")
            expected_migrations.append(
                {
                    "legacy_v1_id": str(item["legacy_v1_id"]),
                    "v2_id": str(item["id"]),
                }
            )
        expected_migrations.sort(
            key=lambda row: (row["v2_id"], row["legacy_v1_id"])
        )
        if migration.get("id_migrations") != expected_migrations:
            raise ReportValidationError("v2 ID migration map does not match items")
    p0_ids = {item["id"] for item in items if item.get("priority") == "P0"}
    fixed_ids = {target.get("id") for target in fixed if isinstance(target, Mapping)}
    if len(fixed_ids) != len(fixed) or p0_ids != fixed_ids:
        raise ReportValidationError("fixed P0 target set must equal every and only P0 item")
    for target in fixed:
        item = item_by_id[str(target["id"])]
        if not bool(item.get("action_allowed")):
            raise ReportValidationError("P0 item is not marked action_allowed")
        expected = _fixed_target_from_item(item)
        if _canonical_json(expected) != _canonical_json(target):
            raise ReportValidationError("fixed target differs from its P0 item")
    return dict(plan), item_by_id


def _verify_evidence_bindings(bindings: Any) -> str | None:
    if not isinstance(bindings, list):
        return "invalid_evidence_bindings"
    for binding in bindings:
        if not isinstance(binding, Mapping):
            return "invalid_evidence_binding"
        path = binding.get("path")
        expected = binding.get("sha256")
        if not isinstance(path, str) or not isinstance(expected, str):
            return "invalid_evidence_binding_fields"
        if not os.path.isfile(path) or os.path.islink(path):
            return f"evidence_missing_or_linked:{path}"
        try:
            current = _sha256_file(path)
        except (OSError, CleanupSafetyError):
            return f"evidence_unreadable:{path}"
        if current != expected:
            return f"evidence_drift:{path}"
    return None


def _preflight_target(
    target: Mapping[str, Any],
    item: Mapping[str, Any],
    context: RootContext,
    keep_roots: Sequence[str],
    checker: OpenChecker,
) -> dict[str, Any]:
    path = str(target["path"])
    result: dict[str, Any] = {"id": target["id"], "path": path, "status": "skipped"}
    if target.get("root_path") != context.path:
        result["reason"] = "root_binding_mismatch"
        return result
    if not _is_within(path, context.path, allow_equal=False):
        result["reason"] = "path_outside_or_equal_to_root"
        return result
    if not os.path.lexists(path):
        result["reason"] = "missing"
        return result
    try:
        info = os.lstat(path)
    except OSError:
        result["reason"] = "lstat_failed"
        return result
    if stat.S_ISLNK(info.st_mode):
        result["reason"] = "symlink"
        return result
    if int(info.st_dev) != context.device or (stat.S_ISDIR(info.st_mode) and os.path.ismount(path)):
        result["reason"] = "device_or_mount_drift"
        return result
    current_realpath = os.path.realpath(path)
    if current_realpath != target.get("realpath") or not _is_within(
        current_realpath, context.realpath, allow_equal=False
    ):
        result["reason"] = "realpath_drift"
        return result
    is_directory = stat.S_ISDIR(info.st_mode)
    if not (is_directory or stat.S_ISREG(info.st_mode)):
        result["reason"] = "special_file"
        return result
    protected = _protected_path_reason(
        path, context, keep_roots, is_dir=is_directory
    )
    if protected:
        result["reason"] = f"protected_or_held:{protected}"
        return result
    open_state = _open_evidence(checker, path)
    if open_state["status"] != "closed":
        result["reason"] = f"open_state:{open_state['status']}"
        return result
    fingerprint = _path_fingerprint(
        path,
        context,
        keep_roots,
        include_file_content=not is_directory,
    )
    if not fingerprint["safe"]:
        result["reason"] = f"unsafe_tree:{fingerprint['unsafe_reason']}"
        return result
    if fingerprint["sha256"] != target.get("fingerprint_sha256"):
        result["reason"] = "fingerprint_drift"
        return result
    binding_error = _verify_evidence_bindings(target.get("evidence_bindings", []))
    if binding_error:
        result["reason"] = binding_error
        return result

    tracked = _tracked_evidence(path, context)
    if tracked["status"] not in {"untracked", "not_applicable"}:
        result["reason"] = f"git_tracking_drift:{tracked['status']}"
        return result
    category = item.get("category")
    if category == "system_junk":
        name = os.path.basename(path)
        if name not in SYSTEM_JUNK_NAMES and name not in SYSTEM_JUNK_DIR_NAMES and not name.startswith("._"):
            result["reason"] = "system_junk_rule_drift"
            return result
    elif category == "build_or_cache":
        result["reason"] = "build_cache_p0_not_supported_without_bounded_reference_audit"
        return result
    else:
        result["reason"] = "category_not_allowed_for_p0"
        return result
    if fingerprint["root_snapshot"] and int(fingerprint["root_snapshot"]["nlink"]) > 1 and not is_directory:
        result["reason"] = "hardlink_count_drift"
        return result
    result.update(
        {
            "status": "valid",
            "reason": "all_p0_predicates_current",
            "allocated_bytes": int(fingerprint["allocated_bytes"]),
            "manifest": fingerprint["records"],
        }
    )
    return result


def _delete_manifest(
    path: str,
    records: Sequence[Mapping[str, Any]],
    context: RootContext,
    *,
    direct_pycache_action: str | None = None,
    approved_parent_fd: int | None = None,
) -> dict[str, Any]:
    """Delete one exact regular file through a same-directory recovery rename.

    The recovery name is intentionally in the source directory, so rename is
    same-device and atomic.  The moved name is opened without following links,
    and both the descriptor and name binding must match the frozen manifest
    before unlink.  The function never handles directories or multi-entry
    manifests.
    """

    if direct_pycache_action is not None:
        if direct_pycache_action not in {"unlink", "rmdir"} or approved_parent_fd is None:
            raise CleanupSafetyError("invalid direct pycache mutation request")
        basename = os.path.basename(path)
        if direct_pycache_action == "unlink":
            os.unlink(basename, dir_fd=approved_parent_fd)
        else:
            os.rmdir(basename, dir_fd=approved_parent_fd)
        return {
            "schema": "paishu-cleaner/approved-pycache-mutation-outcome-v1",
            "path": path,
            "status": "deleted" if direct_pycache_action == "unlink" else "removed",
            "action": direct_pycache_action,
            "writes_performed": True,
        }

    base = {
        "schema": "paishu-cleaner/mutation-outcome-v2",
        "path": path,
        "root_path": context.path,
        "writes_performed": False,
        "manifest_entry_count": len(records),
        "deleted_inodes": [],
        "partial_child_deletions": [],
        "actual_released_allocated_bytes": 0,
        "transaction_state": "not_started",
        "path_recreated": False,
        "quarantine_path": None,
    }
    if len(records) != 1 or records[0].get("relative") != ".":
        return {**base, "status": "blocked", "reason": "file_only_manifest_required"}

    expected = records[0]
    expected_identity = (int(expected["device"]), int(expected["inode"]))
    if int(expected.get("nlink", 0)) != 1 or not stat.S_ISREG(int(expected["mode"])):
        return {**base, "status": "blocked", "reason": "single_link_regular_file_required"}

    parent_path = os.path.dirname(path)
    original_name = os.path.basename(path)
    quarantine_name = f".paishu-cleaner-txn-{uuid.uuid4().hex}"
    quarantine_path = os.path.join(parent_path, quarantine_name)
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_CLOEXEC", 0)
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    parent_fd = os.open(parent_path, flags)

    def named_stat(name: str) -> os.stat_result | None:
        try:
            return os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        except FileNotFoundError:
            return None

    def stable_snapshot_matches(info: os.stat_result) -> bool:
        return all(
            (
                stat.S_ISREG(info.st_mode),
                (int(info.st_dev), int(info.st_ino)) == expected_identity,
                int(info.st_nlink) == 1,
                int(info.st_mode) == int(expected["mode"]),
                int(info.st_size) == int(expected["size"]),
                int(info.st_mtime_ns) == int(expected["mtime_ns"]),
            )
        )

    def named_content_matches(name: str) -> tuple[bool, os.stat_result | None]:
        open_flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NONBLOCK", 0)
        if hasattr(os, "O_NOFOLLOW"):
            open_flags |= os.O_NOFOLLOW
        try:
            descriptor = os.open(name, open_flags, dir_fd=parent_fd)
        except OSError:
            return False, None
        try:
            before = os.fstat(descriptor)
            digest = hashlib.sha256()
            while True:
                block = os.read(descriptor, 1024 * 1024)
                if not block:
                    break
                digest.update(block)
            after = os.fstat(descriptor)
            expected_content = expected.get("content_sha256")
            return (
                stable_snapshot_matches(before)
                and stable_snapshot_matches(after)
                and (int(before.st_dev), int(before.st_ino), int(before.st_size), int(before.st_mtime_ns))
                == (int(after.st_dev), int(after.st_ino), int(after.st_size), int(after.st_mtime_ns))
                and isinstance(expected_content, str)
                and digest.hexdigest() == expected_content,
                after,
            )
        finally:
            os.close(descriptor)

    def restore(reason: str) -> dict[str, Any]:
        isolated = named_stat(quarantine_name)
        if isolated is None or (int(isolated.st_dev), int(isolated.st_ino)) != expected_identity:
            return {
                **base,
                "status": "blocked",
                "reason": f"{reason}:isolated_identity_mismatch",
                "writes_performed": True,
                "transaction_state": "isolated_preserved",
                "quarantine_path": quarantine_path if isolated is not None else None,
            }
        original = named_stat(original_name)
        if original is not None:
            return {
                **base,
                "status": "blocked",
                "reason": f"{reason}:restore_conflict",
                "writes_performed": True,
                "transaction_state": "isolated_preserved",
                "path_recreated": True,
                "quarantine_path": quarantine_path,
            }
        try:
            os.rename(quarantine_name, original_name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
        except OSError as exc:
            return {
                **base,
                "status": "blocked",
                "reason": f"{reason}:restore_failed:{type(exc).__name__}",
                "writes_performed": True,
                "transaction_state": "isolated_preserved",
                "quarantine_path": quarantine_path,
            }
        restored = named_stat(original_name)
        if restored is None or (int(restored.st_dev), int(restored.st_ino)) != expected_identity:
            return {
                **base,
                "status": "blocked",
                "reason": f"{reason}:restore_identity_mismatch",
                "writes_performed": True,
                "transaction_state": "restore_unverified",
                "quarantine_path": quarantine_path if named_stat(quarantine_name) else None,
            }
        return {
            **base,
            "status": "blocked",
            "reason": f"{reason}:restored",
            "writes_performed": True,
            "transaction_state": "restored",
            "quarantine_path": None,
        }

    try:
        parent_info = os.fstat(parent_fd)
        if not stat.S_ISDIR(parent_info.st_mode) or int(parent_info.st_dev) != context.device:
            return {**base, "status": "blocked", "reason": "parent_binding_drift"}
        source = named_stat(original_name)
        if source is None:
            return {**base, "status": "missing", "reason": "missing_idempotent"}
        if not stable_snapshot_matches(source):
            return {**base, "status": "blocked", "reason": "pre_rename_identity_drift"}
        if named_stat(quarantine_name) is not None:
            return {**base, "status": "blocked", "reason": "quarantine_name_collision"}

        os.rename(original_name, quarantine_name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
        if named_stat(original_name) is not None:
            return restore("original_name_recreated_after_rename")
        matches, moved = named_content_matches(quarantine_name)
        named = named_stat(quarantine_name)
        if (
            not matches
            or moved is None
            or named is None
            or (int(named.st_dev), int(named.st_ino)) != expected_identity
            or (int(moved.st_dev), int(moved.st_ino)) != expected_identity
        ):
            return restore("moved_inode_or_fingerprint_mismatch")

        # Recheck the name-to-inode binding immediately before unlink.  The
        # unpredictable recovery name and retained parent descriptor minimize
        # the remaining name race without broadening the deletion surface.
        final_named = named_stat(quarantine_name)
        if final_named is None or (int(final_named.st_dev), int(final_named.st_ino)) != expected_identity:
            return restore("pre_unlink_name_binding_mismatch")
        os.unlink(quarantine_name, dir_fd=parent_fd)
        if named_stat(quarantine_name) is not None:
            return {
                **base,
                "status": "blocked",
                "reason": "post_unlink_name_still_present",
                "writes_performed": True,
                "transaction_state": "unlink_unverified",
                "quarantine_path": quarantine_path,
            }
        return {
            **base,
            "status": "deleted",
            "reason": "same_directory_quarantine_verified_then_unlinked",
            "writes_performed": True,
            "deleted_inodes": [{"device": expected_identity[0], "inode": expected_identity[1]}],
            "actual_released_allocated_bytes": _allocated_bytes(source),
            "transaction_state": "committed",
        }
    except OSError as exc:
        if named_stat(quarantine_name) is not None:
            return restore(f"transaction_error:{type(exc).__name__}")
        return {**base, "status": "blocked", "reason": f"transaction_error:{type(exc).__name__}"}
    finally:
        os.close(parent_fd)


def apply_p0(
    report_or_path: Mapping[str, Any] | str,
    *,
    confirm_token: str,
    apply: bool,
    mutation_authority: bool = False,
    open_checker: OpenChecker | None = None,
) -> dict[str, Any]:
    """Apply only the fixed P0 subset after token and full-batch preflight."""

    if not apply:
        raise CleanupSafetyError("apply-p0 requires --apply")
    report = _load_report(report_or_path) if isinstance(report_or_path, str) else dict(report_or_path)
    plan, item_by_id = _validate_report(report)
    if confirm_token != plan["confirm_token"]:
        raise CleanupSafetyError("confirmation token mismatch")
    if not plan["fixed_targets"]:
        raise CleanupSafetyError("P0 plan is empty; nothing is authorized")

    current_contexts = _validate_roots([str(root["path"]) for root in report["roots"]])
    context_map = {context.path: context for context in current_contexts}
    for root in report["roots"]:
        context = context_map.get(str(root["path"]))
        if (
            context is None
            or context.realpath != root.get("realpath")
            or context.device != int(root.get("device"))
            or context.inode != int(root.get("inode"))
        ):
            raise CleanupSafetyError("scan root realpath/device/inode drift cancels the apply")
    settings = report.get("settings", {})
    keep_roots = _validate_keep_roots(settings.get("keep_roots", []), current_contexts)
    checker = open_checker or _default_open_checker

    if not mutation_authority:
        return {
            "schema": RECEIPT_SCHEMA,
            "run_id": report["run_id"],
            "plan_sha256": plan["plan_sha256"],
            "priority_schema": PRIORITY_SCHEMA,
            "priority_is_authority": False,
            "mutation_authority": False,
            "status": "blocked",
            "writes_performed": False,
            "deleted": [],
            "skipped": [
                {"id": row["id"], "path": row["path"], "status": "blocked", "reason": "mutation_authority_required"}
                for row in plan["fixed_targets"]
            ],
            "mutation_outcomes": [],
            "mutation_capability": {"enabled": False, "reason": "mutation_authority_required", "platform_policy": "fail_closed"},
            "actual_released_allocated_bytes": 0,
            "actual_release_method": "no deletion performed; mutation authority absent",
            "plan_expanded": False,
        }

    preflight: list[dict[str, Any]] = []
    for target in plan["fixed_targets"]:
        context = context_map[str(target["root_path"])]
        item = item_by_id[str(target["id"])]
        preflight.append(_preflight_target(target, item, context, keep_roots, checker))

    mutation_outcomes: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    deleted: list[dict[str, Any]] = []
    for target, first_check in zip(plan["fixed_targets"], preflight):
        if first_check["status"] != "valid":
            outcome = {
                "schema": "paishu-cleaner/mutation-outcome-v1",
                "path": target["path"],
                "root_path": target["root_path"],
                "status": "skipped",
                "reason": first_check["reason"],
                "writes_performed": False,
                "deleted_inodes": [],
                "partial_child_deletions": [],
                "actual_released_allocated_bytes": 0,
                "transaction_state": "not_started",
                "path_recreated": "not_applicable",
            }
            mutation_outcomes.append(outcome)
            skipped.append(
                {
                    "id": target["id"],
                    "path": target["path"],
                    "status": "missing" if first_check["reason"] == "missing" else "blocked",
                    "reason": first_check["reason"],
                }
            )
            continue
        context = context_map[str(target["root_path"])]
        outcome = _delete_manifest(
            str(target["path"]),
            first_check["manifest"],
            context,
        )
        mutation_outcomes.append(outcome)
        if outcome["status"] == "deleted":
            deleted.append(
                {
                    "id": target["id"],
                    "path": target["path"],
                    "status": "deleted",
                    "reason": outcome["reason"],
                    "deleted_inodes": outcome["deleted_inodes"],
                    "actual_released_allocated_bytes": outcome["actual_released_allocated_bytes"],
                }
            )
        elif outcome["status"] == "missing":
            skipped.append({"id": target["id"], "path": target["path"], "status": "missing", "reason": "missing_idempotent"})
        else:
            skipped.append({"id": target["id"], "path": target["path"], "status": "blocked", "reason": outcome["reason"]})

    blocking = [row for row in skipped if row["status"] == "blocked"]
    if blocking and deleted:
        receipt_status = "partial"
    elif blocking:
        receipt_status = "blocked"
    else:
        receipt_status = "complete"
    released = sum(int(row["actual_released_allocated_bytes"]) for row in deleted)

    return {
        "schema": RECEIPT_SCHEMA,
        "run_id": report["run_id"],
        "plan_sha256": plan["plan_sha256"],
        "priority_schema": PRIORITY_SCHEMA,
        "priority_is_authority": False,
        "mutation_authority": True,
        "status": receipt_status,
        "writes_performed": any(bool(row["writes_performed"]) for row in mutation_outcomes),
        "deleted": deleted,
        "skipped": skipped,
        "mutation_outcomes": mutation_outcomes,
        "mutation_capability": {
            "enabled": True,
            "reason": "same_directory_quarantine_inode_fingerprint_verification",
            "platform_policy": "fail_closed",
        },
        "actual_released_allocated_bytes": released,
        "actual_release_method": "sum of frozen allocated bytes for verified unlinked inodes",
        "plan_expanded": False,
    }


def _literal_absolute_path(value: Any, *, field: str) -> str:
    """Accept one already-resolved absolute path and reject shell-like syntax."""

    if not isinstance(value, str) or not value or "\x00" in value:
        raise CleanupSafetyError(f"{field} must be a non-empty path string")
    if any(character in value for character in ("~", "$", "*", "?", "[", "]", "{", "}")):
        raise CleanupSafetyError(f"{field} may not contain expansion or glob syntax")
    if not os.path.isabs(value) or os.path.normpath(value) != value:
        raise CleanupSafetyError(f"{field} must be an absolute normalized literal path")
    return value


def _pycache_stat_record(info: os.stat_result) -> dict[str, int]:
    return {
        "device": int(info.st_dev),
        "inode": int(info.st_ino),
        "mode": int(info.st_mode),
        "size": int(info.st_size),
        "nlink": int(info.st_nlink),
    }


def _pycache_plan_digest(plan: Mapping[str, Any]) -> str:
    body = dict(plan)
    body.pop("plan_sha256", None)
    return _sha256_bytes(_canonical_json(body).encode("utf-8"))


def _validate_pycache_source_report(report: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, Mapping[str, Any]]]:
    if report.get("schema") != REPORT_SCHEMA:
        raise ReportValidationError("approved pycache apply requires current scan-report-v2")
    plan, items = _validate_report(report)
    summary = report.get("summary", {})
    if summary.get("scan_incomplete") is not False or report.get("scan_errors"):
        raise ReportValidationError("incomplete scan report cannot bind approved pycache apply")
    if report.get("mutation_authority") is not False:
        raise ReportValidationError("source scan report must remain mutation_authority=false")
    return plan, items


def freeze_approved_pycache_plan(
    report_or_path: Mapping[str, Any] | str,
    *,
    approved_roots: Sequence[str],
    file_paths: Sequence[str],
    directory_paths: Sequence[str],
    open_checker: OpenChecker | None = None,
) -> dict[str, Any]:
    """Freeze a narrow exact-target plan without granting mutation authority."""

    report = _load_report(report_or_path) if isinstance(report_or_path, str) else dict(report_or_path)
    source_plan, _ = _validate_pycache_source_report(report)
    if not approved_roots or not file_paths or not directory_paths:
        raise CleanupSafetyError("approved roots, .pyc files, and __pycache__ directories are required")
    roots = [_literal_absolute_path(path, field="approved_root") for path in approved_roots]
    files = [_literal_absolute_path(path, field="file_path") for path in file_paths]
    directories = [_literal_absolute_path(path, field="directory_path") for path in directory_paths]
    if len(roots) != len(set(roots)):
        raise CleanupSafetyError("duplicate approved root")
    if len(files) != len(set(files)) or len(directories) != len(set(directories)):
        raise CleanupSafetyError("duplicate pycache target")
    if set(files) & set(directories):
        raise CleanupSafetyError("a path cannot be both a file and directory target")
    if files != sorted(files) or directories != sorted(directories):
        raise CleanupSafetyError("targets must be supplied in canonical sorted order")

    report_roots = {str(row["path"]): row for row in report.get("roots", [])}
    if any(root not in report_roots for root in roots):
        raise CleanupSafetyError("unapproved root is absent from the current scan report")
    contexts = _validate_roots(roots)
    context_by_path = {context.path: context for context in contexts}
    for root in roots:
        row = report_roots[root]
        context = context_by_path[root]
        if any(
            (
                row.get("realpath") != context.realpath,
                int(row.get("device", -1)) != context.device,
                int(row.get("inode", -1)) != context.inode,
            )
        ):
            raise CleanupSafetyError("approved root binding drifted from the scan report")

    def owning_context(path: str) -> RootContext:
        matches = [context for context in contexts if _is_within(path, context.path, allow_equal=False)]
        if len(matches) != 1:
            raise CleanupSafetyError("target must be inside exactly one approved root")
        return matches[0]

    checker = open_checker or _default_open_checker
    directory_rows: list[dict[str, Any]] = []
    for path in directories:
        if os.path.basename(path) != "__pycache__":
            raise CleanupSafetyError("only directories named __pycache__ are supported")
        context = owning_context(path)
        info = os.lstat(path)
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
            raise CleanupSafetyError("pycache directory must be a non-symlink directory")
        if int(info.st_dev) != context.device or os.path.ismount(path) or os.path.realpath(path) != path:
            raise CleanupSafetyError("pycache directory device, mount, or realpath is unsafe")
        protected = _protected_path_reason(path, context, (), is_dir=True)
        if protected:
            raise CleanupSafetyError(f"pycache directory is protected: {protected}")
        if _open_evidence(checker, path)["status"] != "closed":
            raise CleanupSafetyError("pycache directory has an open or unknown handle state")
        directory_rows.append({"path": path, "root_path": context.path, **_pycache_stat_record(info)})

    directory_set = set(directories)
    file_rows: list[dict[str, Any]] = []
    for path in files:
        if Path(path).suffix != ".pyc" or os.path.basename(os.path.dirname(path)) != "__pycache__":
            raise CleanupSafetyError("only .pyc files directly inside __pycache__ are supported")
        if os.path.dirname(path) not in directory_set:
            raise CleanupSafetyError("every .pyc parent directory must be explicitly approved")
        context = owning_context(path)
        info = os.lstat(path)
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode) or int(info.st_nlink) != 1:
            raise CleanupSafetyError("pycache file must be a single-link non-symlink regular file")
        if int(info.st_dev) != context.device or os.path.realpath(path) != path:
            raise CleanupSafetyError("pycache file device or realpath is unsafe")
        protected = _protected_path_reason(path, context, (), is_dir=False)
        if protected:
            raise CleanupSafetyError(f"pycache file is protected: {protected}")
        if _open_evidence(checker, path)["status"] != "closed":
            raise CleanupSafetyError("pycache file has an open or unknown handle state")
        file_rows.append(
            {
                "path": path,
                "root_path": context.path,
                "content_sha256": _sha256_file(path),
                **_pycache_stat_record(info),
            }
        )

    expected_children: dict[str, set[str]] = {path: set() for path in directories}
    for path in files:
        expected_children[os.path.dirname(path)].add(os.path.basename(path))
    for path in directories:
        if set(os.listdir(path)) != expected_children[path]:
            raise CleanupSafetyError("pycache directory contains an unapproved extra entry")

    target_order = files + directories
    root_rows = [
        {
            "path": context.path,
            "realpath": context.realpath,
            "device": context.device,
            "inode": context.inode,
        }
        for context in contexts
    ]
    frozen: dict[str, Any] = {
        "schema": PYCACHE_PLAN_SCHEMA,
        "run_id": str(report["run_id"]),
        "session_id": str(report["session_id"]),
        "batch_id": str(report["batch_id"]),
        "source_report_sha256": _sha256_bytes(_canonical_json(report).encode("utf-8")),
        "source_p0_plan_sha256": str(source_plan["plan_sha256"]),
        "approved_roots": root_rows,
        "files": file_rows,
        "directories": directory_rows,
        "target_order": target_order,
        "action": "apply-approved-pycache-v1",
        "approved": False,
        "mutation_authority": False,
        "platform_permission": False,
    }
    frozen["plan_sha256"] = _pycache_plan_digest(frozen)
    return frozen


def _validate_pycache_plan(
    report: Mapping[str, Any],
    plan: Mapping[str, Any],
    approval: Mapping[str, Any],
    platform_permission: Mapping[str, Any],
) -> None:
    source_plan, _ = _validate_pycache_source_report(report)
    if plan.get("schema") != PYCACHE_PLAN_SCHEMA or plan.get("action") != "apply-approved-pycache-v1":
        raise CleanupSafetyError("unsupported approved pycache plan")
    if plan.get("plan_sha256") != _pycache_plan_digest(plan):
        raise CleanupSafetyError("approved pycache plan SHA-256 mismatch")
    if plan.get("approved") is not False or plan.get("mutation_authority") is not False:
        raise CleanupSafetyError("frozen plan must not manufacture approval or mutation authority")
    if plan.get("platform_permission") is not False:
        raise CleanupSafetyError("frozen plan must not manufacture platform permission")
    expected_report_hash = _sha256_bytes(_canonical_json(report).encode("utf-8"))
    if any(
        (
            plan.get("run_id") != report.get("run_id"),
            plan.get("session_id") != report.get("session_id"),
            plan.get("batch_id") != report.get("batch_id"),
            plan.get("source_report_sha256") != expected_report_hash,
            plan.get("source_p0_plan_sha256") != source_plan.get("plan_sha256"),
        )
    ):
        raise CleanupSafetyError("scan report, run, batch, or plan binding drift")
    files = plan.get("files")
    directories = plan.get("directories")
    roots = plan.get("approved_roots")
    if not isinstance(files, list) or not isinstance(directories, list) or not isinstance(roots, list):
        raise CleanupSafetyError("approved pycache target lists are invalid")
    file_paths = [row.get("path") for row in files if isinstance(row, Mapping)]
    directory_paths = [row.get("path") for row in directories if isinstance(row, Mapping)]
    root_paths = [row.get("path") for row in roots if isinstance(row, Mapping)]
    if len(file_paths) != len(files) or len(directory_paths) != len(directories) or len(root_paths) != len(roots):
        raise CleanupSafetyError("approved pycache plan contains malformed target rows")
    if any(len(values) != len(set(values)) for values in (file_paths, directory_paths, root_paths)):
        raise CleanupSafetyError("approved pycache plan contains duplicate targets")
    if file_paths != sorted(file_paths) or directory_paths != sorted(directory_paths):
        raise CleanupSafetyError("approved pycache target order is non-canonical")
    if plan.get("target_order") != file_paths + directory_paths:
        raise CleanupSafetyError("approved pycache target order drift")
    for path in root_paths + file_paths + directory_paths:
        _literal_absolute_path(path, field="frozen_target")
    if any(Path(path).suffix != ".pyc" or os.path.basename(os.path.dirname(path)) != "__pycache__" for path in file_paths):
        raise CleanupSafetyError("approved pycache plan contains a wrong file extension or parent")
    if any(os.path.basename(path) != "__pycache__" for path in directory_paths):
        raise CleanupSafetyError("approved pycache plan contains a wrong directory name")
    for document, schema, label in (
        (approval, PYCACHE_APPROVAL_SCHEMA, "user approval"),
        (platform_permission, PYCACHE_PERMISSION_SCHEMA, "platform permission"),
    ):
        if document.get("schema") != schema or document.get("approved") is not True:
            raise CleanupSafetyError(f"{label} is absent or invalid")
        if any(
            (
                document.get("run_id") != plan.get("run_id"),
                document.get("batch_id") != plan.get("batch_id"),
                document.get("plan_sha256") != plan.get("plan_sha256"),
                document.get("target_order") != plan.get("target_order"),
                document.get("approved_roots") != root_paths,
            )
        ):
            raise CleanupSafetyError(f"{label} binding drift")


def _verify_pycache_file_opened(opened: OpenedRegularPath, frozen: Mapping[str, Any]) -> None:
    before = _verify_open_regular_binding(opened)
    digest = hashlib.sha256()
    os.lseek(opened.descriptor, 0, os.SEEK_SET)
    while True:
        block = os.read(opened.descriptor, 1024 * 1024)
        if not block:
            break
        digest.update(block)
    after = _verify_open_regular_binding(opened)
    expected = (
        int(frozen["device"]), int(frozen["inode"]), int(frozen["mode"]),
        int(frozen["size"]), int(frozen["nlink"]), str(frozen["content_sha256"]),
    )
    observed_before = (
        int(before.st_dev), int(before.st_ino), int(before.st_mode),
        int(before.st_size), int(before.st_nlink), digest.hexdigest(),
    )
    observed_after = (
        int(after.st_dev), int(after.st_ino), int(after.st_mode),
        int(after.st_size), int(after.st_nlink), digest.hexdigest(),
    )
    if observed_before != expected or observed_after != expected or int(after.st_nlink) != 1:
        raise CleanupSafetyError("pycache file device/inode/mode/size/hash/link drift")


def _validate_prior_pycache_receipt(prior: Mapping[str, Any] | None, plan: Mapping[str, Any]) -> set[str]:
    if prior is None:
        return set()
    if prior.get("schema") != PYCACHE_RECEIPT_SCHEMA or prior.get("plan_sha256") != plan.get("plan_sha256"):
        raise CleanupSafetyError("prior pycache receipt does not bind the frozen plan")
    completed = prior.get("completed_targets")
    if not isinstance(completed, list) or any(path not in plan["target_order"] for path in completed):
        raise CleanupSafetyError("prior pycache receipt completed-target set is invalid")
    if completed != plan["target_order"][: len(completed)] or len(completed) != len(set(completed)):
        raise CleanupSafetyError("prior pycache receipt does not preserve exact target order")
    return set(completed)


def apply_approved_pycache_v1(
    report_or_path: Mapping[str, Any] | str,
    plan_or_path: Mapping[str, Any] | str,
    approval_or_path: Mapping[str, Any] | str,
    permission_or_path: Mapping[str, Any] | str,
    *,
    prior_receipt: Mapping[str, Any] | None = None,
    open_checker: OpenChecker | None = None,
    failure_injector: Callable[[str, int], None] | None = None,
) -> dict[str, Any]:
    """Apply only exact approved .pyc files, then their exact empty directories."""

    def load(value: Mapping[str, Any] | str) -> dict[str, Any]:
        if isinstance(value, str):
            return json.loads(_read_text_nofollow(value, max_bytes=MAX_REPORT_BYTES))
        return dict(value)

    report, plan, approval, permission = map(load, (report_or_path, plan_or_path, approval_or_path, permission_or_path))
    _validate_pycache_plan(report, plan, approval, permission)
    completed = _validate_prior_pycache_receipt(prior_receipt, plan)
    checker = open_checker or _default_open_checker
    target_order = list(plan["target_order"])
    completed_order = [path for path in target_order if path in completed]
    if len(completed_order) == len(target_order):
        return {
            "schema": PYCACHE_RECEIPT_SCHEMA, "status": "already_applied",
            "run_id": plan["run_id"], "batch_id": plan["batch_id"],
            "plan_sha256": plan["plan_sha256"], "writes_performed": False,
            "completed_targets": completed_order, "deleted_files": [], "removed_directories": [],
            "remaining_targets": [], "compensation_state": "not_required",
            "approved": True, "platform_permission": True, "plan_expanded": False,
        }

    root_contexts = _validate_roots([str(row["path"]) for row in plan["approved_roots"]])
    contexts = {context.path: context for context in root_contexts}
    keep_roots = _validate_keep_roots(
        report.get("settings", {}).get("keep_roots", []),
        root_contexts,
    )
    for row in plan["approved_roots"]:
        context = contexts[str(row["path"])]
        if any((row.get("realpath") != context.realpath, int(row.get("device", -1)) != context.device, int(row.get("inode", -1)) != context.inode)):
            raise CleanupSafetyError("approved root pre-state drift")

    file_rows = {str(row["path"]): row for row in plan["files"]}
    directory_rows = {str(row["path"]): row for row in plan["directories"]}
    opened_files: dict[str, OpenedRegularPath] = {}
    opened_directories: dict[str, OpenedDirectoryPath] = {}
    try:
        # Phase A: check the complete plan for external open handles before this
        # process retains any target or ancestor descriptor.  In particular,
        # lsof +D on a later __pycache__ directory must not observe descriptors
        # that this same apply call opened while checking earlier .pyc files.
        for path in target_order:
            frozen = file_rows.get(path) or directory_rows.get(path)
            assert frozen is not None
            context = contexts[str(frozen["root_path"])]
            if not _is_within(path, context.path, allow_equal=False) or os.path.realpath(path) != path:
                if path in completed and not os.path.lexists(path):
                    continue
                raise CleanupSafetyError("approved pycache target escaped its root or realpath drifted")
            if path in completed:
                if os.path.lexists(path):
                    raise CleanupSafetyError("prior receipt target was recreated")
                continue
            if not os.path.lexists(path):
                raise CleanupSafetyError("approved pycache target is missing without a prior receipt")
            protected = _protected_path_reason(
                path,
                context,
                keep_roots,
                is_dir=path in directory_rows,
            )
            if protected:
                raise CleanupSafetyError(f"approved pycache target became protected: {protected}")
            if _open_evidence(checker, path)["status"] != "closed":
                raise CleanupSafetyError("approved pycache target is open or open-state is unknown")

        # Phase B: only after every open-state check is conclusively closed,
        # retain no-follow descriptors and revalidate every frozen identity and
        # exact directory membership.  There are deliberately no open-checker
        # calls in this phase: self-held descriptors are binding evidence, not
        # permission to ignore external handles detected by Phase A.
        for path in target_order:
            frozen = file_rows.get(path) or directory_rows.get(path)
            assert frozen is not None
            context = contexts[str(frozen["root_path"])]
            if path in completed:
                continue
            if path in file_rows:
                opened = _open_regular_path_nofollow(path)
                _verify_pycache_file_opened(opened, frozen)
                if int(opened.initial.st_dev) != context.device:
                    raise CleanupSafetyError("approved pycache file crossed a mount")
                opened_files[path] = opened
            else:
                opened = _open_directory_path_nofollow(path)
                info = _verify_open_directory_binding(opened)
                expected = (int(frozen["device"]), int(frozen["inode"]), int(frozen["mode"]))
                observed = (int(info.st_dev), int(info.st_ino), int(info.st_mode))
                if observed != expected or int(info.st_dev) != context.device or os.path.ismount(path):
                    raise CleanupSafetyError("approved pycache directory device/inode/mode/size drift")
                opened_directories[path] = opened

        expected_children: dict[str, set[str]] = {path: set() for path in directory_rows if path not in completed}
        for path in file_rows:
            parent = os.path.dirname(path)
            if parent in expected_children and path not in completed:
                expected_children[parent].add(os.path.basename(path))
        for path, expected in expected_children.items():
            if set(os.listdir(opened_directories[path].descriptor)) != expected:
                raise CleanupSafetyError("approved pycache directory has an extra or missing entry")

        deleted_files: list[dict[str, Any]] = []
        removed_directories: list[dict[str, Any]] = []
        operation_index = len(completed_order)

        def partial_receipt(reason: str) -> dict[str, Any]:
            remaining = target_order[len(completed_order):]
            return {
                "schema": PYCACHE_RECEIPT_SCHEMA, "status": "partial_failure",
                "reason": reason, "run_id": plan["run_id"], "batch_id": plan["batch_id"],
                "plan_sha256": plan["plan_sha256"], "writes_performed": bool(completed_order),
                "completed_targets": list(completed_order), "deleted_files": deleted_files,
                "removed_directories": removed_directories, "remaining_targets": remaining,
                "compensation_state": "irreversible_exact_deletions_recorded_resume_requires_this_receipt",
                "approved": True, "platform_permission": True, "plan_expanded": False,
            }

        for path in target_order:
            if path in completed:
                continue
            try:
                if failure_injector is not None:
                    failure_injector(path, operation_index)
                if path in file_rows:
                    opened = opened_files[path]
                    _verify_pycache_file_opened(opened, file_rows[path])
                    _delete_manifest(
                        path,
                        (),
                        contexts[str(file_rows[path]["root_path"])],
                        direct_pycache_action="unlink",
                        approved_parent_fd=opened.parent_descriptor,
                    )
                    try:
                        os.stat(opened.basename, dir_fd=opened.parent_descriptor, follow_symlinks=False)
                    except FileNotFoundError:
                        pass
                    else:
                        raise CleanupSafetyError("post-unlink name still exists")
                    deleted_files.append({"path": path, "device": int(opened.initial.st_dev), "inode": int(opened.initial.st_ino)})
                else:
                    opened = opened_directories[path]
                    _verify_open_directory_binding(opened)
                    if os.listdir(opened.descriptor):
                        raise CleanupSafetyError("approved pycache directory is not empty after file deletion")
                    parent = _open_directory_path_nofollow(os.path.dirname(path))
                    try:
                        named = os.stat(os.path.basename(path), dir_fd=parent.descriptor, follow_symlinks=False)
                        frozen = directory_rows[path]
                        if (int(named.st_dev), int(named.st_ino), int(named.st_mode)) != (
                            int(frozen["device"]), int(frozen["inode"]), int(frozen["mode"])
                        ):
                            raise CleanupSafetyError("pre-rmdir directory binding drift")
                        _delete_manifest(
                            path,
                            (),
                            contexts[str(directory_rows[path]["root_path"])],
                            direct_pycache_action="rmdir",
                            approved_parent_fd=parent.descriptor,
                        )
                    finally:
                        _close_open_directory(parent)
                    removed_directories.append({"path": path, "device": int(frozen["device"]), "inode": int(frozen["inode"])})
                completed.add(path)
                completed_order.append(path)
                operation_index += 1
            except Exception as exc:
                return partial_receipt(f"{type(exc).__name__}:{exc}")

        return {
            "schema": PYCACHE_RECEIPT_SCHEMA, "status": "complete",
            "run_id": plan["run_id"], "batch_id": plan["batch_id"],
            "plan_sha256": plan["plan_sha256"], "writes_performed": True,
            "completed_targets": completed_order, "deleted_files": deleted_files,
            "removed_directories": removed_directories, "remaining_targets": [],
            "compensation_state": "not_required", "approved": True,
            "platform_permission": True, "plan_expanded": False,
        }
    finally:
        for opened in opened_files.values():
            _close_open_regular(opened)
        for opened in opened_directories.values():
            _close_open_directory(opened)


def _p1_preview_lines(items: Sequence[Mapping[str, Any]]) -> list[str]:
    lines = [
        "# CLEANUP_PENDING: P1 grouped consolidation/move preview only.",
        "# No shipped P1 apply/move path exists; current approval cannot activate one.",
        "# P1 is a cleanup priority only, never approval, permission, or mutation authority.",
    ]
    if not items:
        lines.append("# no P1 items")
    for item in items:
        if item.get("type") == "duplicate_group":
            lines.append(
                f"# grouped-consolidation-preview -- {shlex.quote(str(item['id']))}"
            )
            for member in item.get("paths", []):
                lines.append(f"# member -- {shlex.quote(str(member))}")
            continue
        candidate = item.get("replacement_candidate")
        replacement = candidate.get("path") if isinstance(candidate, Mapping) else None
        lines.append(
            f"# move-preview -- {shlex.quote(str(item['path']))}"
            + (
                f"  # replacement candidate only: {shlex.quote(str(replacement))}"
                if replacement
                else ""
            )
        )
    return lines


def preview_p1(report_or_path: Mapping[str, Any] | str) -> str:
    """Return shell-quoted comments only; this function never mutates anything."""

    report = _load_report(report_or_path) if isinstance(report_or_path, str) else dict(report_or_path)
    _validate_report(report, allow_legacy_readonly=True)
    p1 = [item for item in report["items"] if item.get("priority") == "P1"]
    return "\n".join(_p1_preview_lines(p1)) + "\n"


def _positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("value must be positive")
    return parsed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    scan_parser = commands.add_parser("scan", help="read-only bounded S1/S2 scan")
    scan_parser.add_argument("--root", action="append", required=True, help="bounded absolute directory; repeatable")
    scan_parser.add_argument("--keep", action="append", default=[], help="absolute keep root; repeatable")
    scan_parser.add_argument(
        "--scan-tier",
        choices=SCAN_TIERS,
        default=FAST_SCAN_TIER,
        help="S1_FAST is the passive default; S2_DEEP is one-root-per-batch",
    )
    scan_parser.add_argument("--session-id", help="stable parent session for zoned S2 batches")
    scan_parser.add_argument("--batch-id", help="exact independently approved scan batch")
    scan_parser.add_argument("--max-entries", type=_positive_int)
    scan_parser.add_argument("--time-budget-seconds", type=_positive_int)
    scan_parser.add_argument("--log-age-days", type=_positive_int, default=DEFAULT_LOG_AGE_DAYS)
    scan_parser.add_argument(
        "--office-lock-age-hours", type=_positive_int, default=DEFAULT_OFFICE_LOCK_AGE_HOURS
    )
    scan_parser.add_argument(
        "--abnormal-size-bytes", type=_positive_int, default=DEFAULT_ABNORMAL_SIZE_BYTES
    )
    scan_parser.add_argument("--duplicate-min-size", type=_positive_int, default=1)
    scan_parser.add_argument("--json-report", help="optional JSON report output")
    scan_parser.add_argument("--markdown-report", help="optional Markdown report output")

    apply_parser = commands.add_parser(
        "apply-p0",
        help="verify an exact frozen P0 approval; mutation is disabled",
    )
    apply_parser.add_argument("--report", required=True, help="scan JSON report")
    apply_parser.add_argument("--apply", action="store_true", help="mandatory mutation switch")
    apply_parser.add_argument("--confirm-token", required=True)
    apply_parser.add_argument("--receipt", help="optional JSON receipt output")

    preview_parser = commands.add_parser("preview-p1", help="non-executable shell-quoted P1 preview")
    preview_parser.add_argument("--report", required=True)

    args = parser.parse_args(argv)
    report_files_created: list[str] = []
    try:
        if args.command == "scan":
            output_paths = [path for path in (args.json_report, args.markdown_report) if path]
            normalized_outputs = [_validate_new_output_path(path) for path in output_paths]
            if len(normalized_outputs) != len(set(normalized_outputs)):
                raise CleanupSafetyError("JSON and Markdown outputs must be distinct new paths")
            report, markdown = scan_roots(
                args.root,
                keep_roots=args.keep,
                log_age_days=args.log_age_days,
                office_lock_age_hours=args.office_lock_age_hours,
                abnormal_size_bytes=args.abnormal_size_bytes,
                duplicate_min_size=args.duplicate_min_size,
                scan_tier=args.scan_tier,
                session_id=args.session_id,
                batch_id=args.batch_id,
                max_entries=args.max_entries,
                time_budget_seconds=args.time_budget_seconds,
            )
            json_text = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
            if args.json_report:
                json_destination = _validate_new_output_path(args.json_report)
                _write_output(json_destination, json_text)
                report_files_created.append(json_destination)
            if args.markdown_report:
                markdown_destination = _validate_new_output_path(args.markdown_report)
                _write_output(markdown_destination, markdown)
                report_files_created.append(markdown_destination)
            if not args.json_report and not args.markdown_report:
                print(json_text, end="")
                print(markdown, file=sys.stderr, end="")
            else:
                print(
                    json.dumps(
                        {
                            "ok": True,
                            "run_id": report["run_id"],
                            "session_id": report["session_id"],
                            "batch_id": report["batch_id"],
                            "scan_tier": report["scan_tier"],
                            "plan_sha256": report["p0_plan"]["plan_sha256"],
                            "json_report": args.json_report,
                            "markdown_report": args.markdown_report,
                            "cleanup_writes_performed": False,
                            "report_files_created": report_files_created,
                            # Retained for scan-summary schema compatibility. The
                            # two fields above carry the unambiguous semantics.
                            "writes_performed": False,
                        },
                        ensure_ascii=False,
                    )
                )
            return 0
        if args.command == "apply-p0":
            reserved: OutputReservation | None = None
            if args.receipt:
                reserved = _reserve_output(args.receipt)
            try:
                receipt = apply_p0(
                    args.report,
                    confirm_token=args.confirm_token,
                    apply=args.apply,
                )
            except Exception as exc:
                if reserved is not None:
                    recovery = _cancel_output_reservation(reserved)
                    raise OutputReservationError(
                        "receipt generation failed; reserved pathname was left untouched",
                        recovery=recovery,
                    ) from exc
                raise
            text = json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
            if reserved is not None:
                _write_reserved_output(reserved, text)
            print(text, end="")
            return 0 if receipt["status"] in {"complete", "partial"} else 1
        if args.command == "preview-p1":
            print(preview_p1(args.report), end="")
            return 0
    except OutputReservationError as exc:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": str(exc),
                    "cleanup_writes_performed": False,
                    "report_files_created": report_files_created,
                    "writes_performed": False,
                    "output_recovery": exc.recovery,
                },
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 2
    except (CleanupSafetyError, OSError, ValueError) as exc:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": str(exc),
                    "cleanup_writes_performed": False,
                    "report_files_created": report_files_created,
                    "writes_performed": False,
                },
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
