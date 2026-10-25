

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
