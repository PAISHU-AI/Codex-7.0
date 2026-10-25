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
