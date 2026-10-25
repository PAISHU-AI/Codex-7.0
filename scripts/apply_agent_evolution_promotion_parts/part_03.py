

def _discard_orphaned_prepared_controls(
    work: Path,
    bundle: dict[str, Any],
    authorization_data: bytes,
) -> None:
    """Remove only deterministic controls left before receipt publication.

    No Portable target can be changed before PREPARED is published.  Therefore
    any non-pre target blocks this recovery, as does any unexpected control
    entry, symlink, hardlink, or permission drift.
    """
    for row in bundle["target_bindings"]:
        if not _target_matches(row, "pre"):
            _fail("ORPHAN_RECOVERY_BLOCKED", "orphan controls coexist with a non-pre Portable target")
    suffix = bundle["bundle_sha256"][7:23]
    temp_paths = [
        Path(row["portable_realpath"]).parent / f".paishu-promote-{suffix}-{index:04d}.tmp"
        for index, row in enumerate(bundle["target_bindings"])
    ]
    bound_temp_paths: list[Path] = []
    for index, path in enumerate(temp_paths):
        if not path.exists() and not path.is_symlink():
            continue
        _canonical_file(path, "orphan candidate temp", private=True)
        payload, info = _read_checked_state(path, "orphan candidate temp", private=True)
        row = bundle["target_bindings"][index]
        if (
            info.st_nlink != 1
            or (_sha_bytes(payload), len(payload)) != (row["post_sha256"], row["post_size"])
        ):
            _fail("ORPHAN_RECOVERY_BLOCKED", "orphan candidate temp is not exact bound content")
        bound_temp_paths.append(path)

    work_children: list[Path] = []
    expected_names = {
        *(f"preimage-{index:04d}.bin" for index in range(len(bundle["target_bindings"]))),
        "PREPARED-MANIFEST.json",
    }
    if work.exists() or work.is_symlink():
        _canonical_directory(work, "orphan prepared workspace")
        if stat.S_IMODE(os.lstat(work).st_mode) != 0o700:
            _fail("ORPHAN_RECOVERY_BLOCKED", "orphan prepared workspace mode is not 0700")
        work_children = list(work.iterdir())
        if any(child.name not in expected_names for child in work_children):
            _fail("ORPHAN_RECOVERY_BLOCKED", "orphan prepared workspace contains an unexpected entry")
        for child in work_children:
            _canonical_file(child, "orphan prepared control", private=True)
            payload, info = _read_checked_state(child, "orphan prepared control", private=True)
            if info.st_nlink != 1:
                _fail("ORPHAN_RECOVERY_BLOCKED", "orphan prepared control has multiple links")
            if child.name.startswith("preimage-"):
                try:
                    index = int(child.name.removeprefix("preimage-").removesuffix(".bin"))
                    row = bundle["target_bindings"][index]
                except (ValueError, IndexError):
                    _fail("ORPHAN_RECOVERY_BLOCKED", "orphan preimage index is invalid")
                if (_sha_bytes(payload), len(payload)) != (row["pre_sha256"], row["pre_size"]):
                    _fail("ORPHAN_RECOVERY_BLOCKED", "orphan preimage is not exact bound content")
            else:
                expected_manifest = {
                    "schema_version": PREPARED_MANIFEST_SCHEMA,
                    "candidate_id": bundle["candidate_id"],
                    "bundle_sha256": bundle["bundle_sha256"],
                    "authorization_sha256": _sha_bytes(authorization_data),
                    "executor_sha256": bundle["executor_sha256"],
                    "target_bindings_digest": bundle["target_bindings_digest"],
                    "targets": [
                        {
                            "relative_target": row["relative_target"],
                            "portable_realpath": row["portable_realpath"],
                            "temp_realpath": str(temp_paths[index]),
                            "temp_sha256": row["post_sha256"],
                            "preimage_realpath": str(work / f"preimage-{index:04d}.bin"),
                            "preimage_sha256": row["pre_sha256"],
                        }
                        for index, row in enumerate(bundle["target_bindings"])
                    ],
                }
                if _strict_json(payload, "orphan prepared manifest") != expected_manifest:
                    _fail("ORPHAN_RECOVERY_BLOCKED", "orphan prepared manifest binding mismatch")

    # Delete only after every discovered deterministic control passed the full
    # namespace, identity, mode, and content preflight.
    for path in bound_temp_paths:
        path.unlink()
    for parent in {path.parent for path in bound_temp_paths}:
        _fsync_directory(parent)
    for child in work_children:
        child.unlink()
    if work_children or work.exists():
        _fsync_directory(work)
        work.rmdir()
        _fsync_directory(work.parent)


def _prepare(
    context: ProjectContext,
    bundle_path: Path,
    bundle: dict[str, Any],
    authorization_path: Path,
    authorization_data: bytes,
    receipt_path: Path,
) -> dict[str, Any]:
    transaction = Path(bundle["transaction_root"])
    if not _within(receipt_path, transaction):
        _fail("RECEIPT_LOCATION_INVALID", "receipt must be inside the transaction root")
    _canonical_output(receipt_path, "receipt", may_exist=False)
    work, manifest_path = _work_paths(receipt_path, bundle)
    _discard_orphaned_prepared_controls(work, bundle, authorization_data)
    os.mkdir(work, 0o700)
    os.chmod(work, 0o700)
    _fsync_directory(work.parent)

    receipt_targets: list[dict[str, Any]] = []
    try:
        for index, row in enumerate(bundle["target_bindings"]):
            target = Path(row["portable_realpath"])
            source = Path(row["candidate_source_realpath"])
            preimage = work / f"preimage-{index:04d}.bin"
            temp = target.parent / f".paishu-promote-{bundle['bundle_sha256'][7:23]}-{index:04d}.tmp"
            if temp.exists() or temp.is_symlink():
                _fail("TEMP_EXISTS", "candidate temp path already exists")
            pre_payload, pre_info = _read_checked_state(target, "Portable target preimage source")
            source_payload, source_info = _read_checked_state(source, "candidate source")
            if (_sha_bytes(pre_payload), len(pre_payload), stat.S_IMODE(pre_info.st_mode)) != (
                row["pre_sha256"], row["pre_size"], row["pre_mode"],
            ):
                _fail("TARGET_PREHASH_DRIFT", f"Portable pre-state drift for {row['relative_target']}")
            if (_sha_bytes(source_payload), len(source_payload), stat.S_IMODE(source_info.st_mode)) != (
                row["post_sha256"], row["post_size"], row["post_mode"],
            ):
                _fail("SOURCE_DRIFT", f"candidate source drift for {row['relative_target']}")
            _write_bytes_new(preimage, pre_payload)
            _write_bytes_new(temp, source_payload)
            receipt_targets.append({
                **row,
                "temp_realpath": str(temp),
                "preimage_realpath": str(preimage),
                "phase": "PENDING",
            })

        manifest = {
            "schema_version": PREPARED_MANIFEST_SCHEMA,
            "candidate_id": bundle["candidate_id"],
            "bundle_sha256": bundle["bundle_sha256"],
            "authorization_sha256": _sha_bytes(authorization_data),
            "executor_sha256": bundle["executor_sha256"],
            "target_bindings_digest": bundle["target_bindings_digest"],
            "targets": [
                {
                    "relative_target": row["relative_target"],
                    "portable_realpath": row["portable_realpath"],
                    "temp_realpath": row["temp_realpath"],
                    "temp_sha256": row["post_sha256"],
                    "preimage_realpath": row["preimage_realpath"],
                    "preimage_sha256": row["pre_sha256"],
                }
                for row in receipt_targets
            ],
        }
        _write_json_new(manifest_path, manifest)
        manifest_sha = _sha_bytes(_read_checked(manifest_path, "prepared manifest", private=True))
        now = _utc_now()
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "candidate_id": bundle["candidate_id"],
            "state": "PREPARED",
            "bundle_realpath": str(bundle_path),
            "bundle_sha256": bundle["bundle_sha256"],
            "authorization_realpath": str(authorization_path),
            "authorization_sha256": _sha_bytes(authorization_data),
            "executor_sha256": bundle["executor_sha256"],
            "target_bindings_digest": bundle["target_bindings_digest"],
            "transaction_root": bundle["transaction_root"],
            "portable_agent_root": bundle["portable_agent_root"],
            "validation_set_id": bundle["validation_set_id"],
            "validation_set_sha256": bundle["validation_set_sha256"],
            "prepared_manifest_realpath": str(manifest_path),
            "prepared_manifest_sha256": manifest_sha,
            "targets": receipt_targets,
            "completed_target_count": 0,
            "created_at": now,
            "updated_at": now,
            "failure": None,
            "portable_only": True,
            "live_mutated": False,
            "memory_mutated": False,
            "current_mutated": False,
            "cleanup_mutated": False,
            "authorization_is_identity_authentication": False,
            "platform_permission_independent": True,
            "final_boundary": "PORTABLE_VERIFIED_AWAITING_A4",
            "receipt_body_sha256": "",
        }
        # Close the preparation race before the PREPARED receipt becomes durable.
        for row in receipt_targets:
            if _file_state(Path(row["portable_realpath"]), "Portable target") != (
                row["pre_sha256"], row["pre_size"], row["pre_mode"],
            ):
                _fail("TARGET_PREHASH_DRIFT", "target changed during preparation")
            if _file_state(Path(row["temp_realpath"]), "candidate temp")[:2] != (
                row["post_sha256"], row["post_size"],
            ):
                _fail("TEMP_DRIFT", "candidate temp changed during preparation")
            if stat.S_IMODE(os.lstat(row["temp_realpath"]).st_mode) != 0o600:
                _fail("TEMP_MODE_INVALID", "candidate temp must remain mode 0600")
            if _file_state(Path(row["preimage_realpath"]), "preimage")[:2] != (
                row["pre_sha256"], row["pre_size"],
            ):
                _fail("PREIMAGE_DRIFT", "preimage changed during preparation")
            if stat.S_IMODE(os.lstat(row["preimage_realpath"]).st_mode) != 0o600:
                _fail("PREIMAGE_MODE_INVALID", "preimage must remain mode 0600")
        # Revalidate every bound artifact, source, target, authorization, and
        # the executor itself at the final zero-Portable-write boundary.  The
        # PREPARED receipt freezes that successful second pass for recovery.
        fresh_bundle, _fresh_bundle_data = load_bundle(
            bundle_path, context, target_expectation="pre",
        )
        if fresh_bundle != bundle:
            _fail("BUNDLE_DRIFT", "bundle changed during preparation")
        _fresh_authorization, fresh_authorization_data = load_authorization(
            authorization_path, fresh_bundle,
        )
        if fresh_authorization_data != authorization_data:
            _fail("AUTHORIZATION_DRIFT", "authorization changed during preparation")
        _write_json_new_atomic(receipt_path, receipt)
        return receipt
    except BaseException:
        # No Portable target has been written at this point.  Best-effort
        # removal uses the same all-or-nothing proof as orphan recovery.  Any
        # unbound drift is left in place for explicit review, never unlinked.
        if not receipt_path.exists():
            with contextlib.suppress(BaseException):
                _discard_orphaned_prepared_controls(work, bundle, authorization_data)
        raise


def _validate_receipt_shape(value: Any) -> dict[str, Any]:
    receipt = _require_fields(value, RECEIPT_FIELDS, "receipt")
    if receipt["schema_version"] != RECEIPT_SCHEMA or receipt["state"] not in ACTIVE_STATES | TERMINAL_STATES:
        _fail("RECEIPT_SCHEMA_INVALID", "receipt schema or state is invalid")
    body = {key: item for key, item in receipt.items() if key != "receipt_body_sha256"}
    if not _is_sha(receipt["receipt_body_sha256"]) or receipt["receipt_body_sha256"] != _sha_bytes(_canonical_json(body)):
        _fail("RECEIPT_HASH_MISMATCH", "receipt body hash mismatch")
    targets = receipt["targets"]
    if not isinstance(targets, list) or not targets:
        _fail("RECEIPT_TARGETS_INVALID", "receipt targets are invalid")
    for row in targets:
        _require_fields(row, RECEIPT_TARGET_FIELDS, "receipt target")
        if row["phase"] not in TARGET_PHASES:
            _fail("RECEIPT_TARGETS_INVALID", "receipt target phase is invalid")
    if not isinstance(receipt["completed_target_count"], int) or isinstance(receipt["completed_target_count"], bool):
        _fail("RECEIPT_COUNT_INVALID", "completed_target_count is invalid")
    if not 0 <= receipt["completed_target_count"] <= len(targets):
        _fail("RECEIPT_COUNT_INVALID", "completed_target_count is out of range")
    if receipt["completed_target_count"] != sum(row["phase"] == "APPLIED" for row in targets):
        _fail("RECEIPT_COUNT_INVALID", "completed_target_count is stale")
    if not isinstance(receipt["created_at"], str) or not isinstance(receipt["updated_at"], str):
        _fail("RECEIPT_TIME_INVALID", "receipt timestamps are invalid")
    failure = receipt["failure"]
    if failure is not None and (
        not isinstance(failure, dict)
        or set(failure) != {"error_class", "error_code"}
        or not all(isinstance(item, str) and item for item in failure.values())
    ):
        _fail("RECEIPT_FAILURE_INVALID", "receipt failure summary is invalid")
    if receipt["state"] == "PORTABLE_VERIFIED_AWAITING_A4":
        if receipt["completed_target_count"] != len(targets) or any(row["phase"] != "APPLIED" for row in targets):
            _fail("RECEIPT_STATE_INVALID", "successful receipt is incomplete")
        if failure is not None:
            _fail("RECEIPT_STATE_INVALID", "successful receipt cannot contain a failure")
    if receipt["state"] == "COMPENSATED" and any(row["phase"] != "COMPENSATED" for row in targets):
        _fail("RECEIPT_STATE_INVALID", "compensated receipt target phases are inconsistent")
    if receipt["state"] == "COMPENSATION_BLOCKED" and not any(
        row["phase"] == "COMPENSATION_BLOCKED" for row in targets
    ):
        _fail("RECEIPT_STATE_INVALID", "blocked receipt does not identify a blocked target")
    return receipt


def load_receipt(path: Path) -> tuple[dict[str, Any], bytes]:
    data = _read_checked(path, "receipt", private=True)
    return _validate_receipt_shape(_strict_json(data, "receipt")), data


def _bind_receipt(
    receipt: dict[str, Any],
    receipt_path: Path,
    bundle: dict[str, Any],
    authorization_path: Path,
    authorization_data: bytes,
) -> None:
    if not _within(receipt_path, Path(bundle["transaction_root"])):
        _fail("RECEIPT_LOCATION_INVALID", "receipt must remain inside the transaction root")
    exact = (
        receipt["candidate_id"] == bundle["candidate_id"]
        and receipt["bundle_realpath"] == str(Path(receipt["bundle_realpath"]))
        and receipt["bundle_sha256"] == bundle["bundle_sha256"]
        and receipt["authorization_realpath"] == str(authorization_path)
        and receipt["authorization_sha256"] == _sha_bytes(authorization_data)
        and receipt["executor_sha256"] == bundle["executor_sha256"]
        and receipt["target_bindings_digest"] == bundle["target_bindings_digest"]
        and receipt["transaction_root"] == bundle["transaction_root"]
        and receipt["portable_agent_root"] == bundle["portable_agent_root"]
        and receipt["validation_set_id"] == bundle["validation_set_id"]
        and receipt["validation_set_sha256"] == bundle["validation_set_sha256"]
        and receipt["portable_only"] is True
        and receipt["live_mutated"] is False
        and receipt["memory_mutated"] is False
        and receipt["current_mutated"] is False
        and receipt["cleanup_mutated"] is False
        and receipt["authorization_is_identity_authentication"] is False
        and receipt["platform_permission_independent"] is True
        and receipt["final_boundary"] == "PORTABLE_VERIFIED_AWAITING_A4"
    )
    if not exact:
        _fail("RECEIPT_BINDING_MISMATCH", "receipt binding mismatch")
    if receipt["bundle_realpath"] != str(Path(bundle["transaction_root"]) / Path(receipt["bundle_realpath"]).name):
        _fail("RECEIPT_BINDING_MISMATCH", "receipt bundle path is not transaction-local")
    if len(receipt["targets"]) != len(bundle["target_bindings"]):
        _fail("RECEIPT_TARGETS_INVALID", "receipt target count mismatch")
    for recorded, bound in zip(receipt["targets"], bundle["target_bindings"], strict=True):
        for field in TARGET_FIELDS:
            if recorded[field] != bound[field]:
                _fail("RECEIPT_TARGETS_INVALID", f"receipt target field mismatch: {field}")
        temp = _parse_bound_path(recorded["temp_realpath"], "candidate temp")
        preimage = _parse_bound_path(recorded["preimage_realpath"], "preimage")
        if temp.parent != Path(recorded["portable_realpath"]).parent:
            _fail("RECEIPT_TARGETS_INVALID", "candidate temp parent mismatch")
        work, manifest = _work_paths(receipt_path, bundle)
        if preimage.parent != work or Path(receipt["prepared_manifest_realpath"]) != manifest:
            _fail("RECEIPT_TARGETS_INVALID", "preimage or manifest path mismatch")
    manifest_path = _canonical_file(Path(receipt["prepared_manifest_realpath"]), "prepared manifest", private=True)
    manifest_data = _read_checked(manifest_path, "prepared manifest", private=True)
    if _sha_bytes(manifest_data) != receipt["prepared_manifest_sha256"]:
        _fail("PREPARED_MANIFEST_DRIFT", "prepared manifest hash drift")
    manifest = _strict_json(manifest_data, "prepared manifest")
    expected_manifest = {
        "schema_version": PREPARED_MANIFEST_SCHEMA,
        "candidate_id": bundle["candidate_id"],
        "bundle_sha256": bundle["bundle_sha256"],
        "authorization_sha256": _sha_bytes(authorization_data),
        "executor_sha256": bundle["executor_sha256"],
        "target_bindings_digest": bundle["target_bindings_digest"],
        "targets": [
            {
                "relative_target": row["relative_target"],
                "portable_realpath": row["portable_realpath"],
                "temp_realpath": row["temp_realpath"],
                "temp_sha256": row["post_sha256"],
                "preimage_realpath": row["preimage_realpath"],
                "preimage_sha256": row["pre_sha256"],
            }
            for row in receipt["targets"]
        ],
    }
    if manifest != expected_manifest:
        _fail("PREPARED_MANIFEST_BINDING_MISMATCH", "prepared manifest binding mismatch")


def _target_matches(row: dict[str, Any], which: str) -> bool:
    path = Path(row["portable_realpath"])
    try:
        current = _file_state(path, "Portable target")
    except PromotionError:
        return False
    return current == (row[f"{which}_sha256"], row[f"{which}_size"], row[f"{which}_mode"])


def _bound_target_identity(
    path: Path, expected: tuple[str, int, int], label: str,
) -> os.stat_result:
    try:
        data, opened = _read_checked_state(path, label)
    except PromotionError:
        _fail("TARGET_IDENTITY_DRIFT", f"{label} is no longer a canonical regular file")
    actual = (_sha_bytes(data), len(data), stat.S_IMODE(opened.st_mode))
    if actual != expected:
        _fail("TARGET_IDENTITY_DRIFT", f"{label} no longer matches the bound transaction state")
    current = os.lstat(path)
    if not _same_identity(opened, current):
        _fail("TARGET_IDENTITY_DRIFT", f"{label} identity changed immediately before replace")
    return current


def _replace_from_private(
    source: Path,
    target: Path,
    mode: int,
    *,
    expected_current: tuple[str, int, int],
) -> None:
    payload = _read_checked(source, "private replacement source", private=True)
    temporary = target.parent / f".paishu-restore-{hashlib.sha256(os.urandom(32)).hexdigest()[:16]}.tmp"
    _write_bytes_new(temporary, payload)
    try:
        os.chmod(temporary, mode, follow_symlinks=False)
        temporary_descriptor = os.open(temporary, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        try:
            os.fsync(temporary_descriptor)
        finally:
            os.close(temporary_descriptor)
        identity = _bound_target_identity(target, expected_current, "compensation target")
        if not _same_identity(identity, os.lstat(target)):
            # This helper is used for compensation; caller already classified
            # the live target.  The check here detects a last-moment race.
            _fail("TARGET_CHANGED_DURING_COMPENSATION", "target changed before compensation replace")
        os.replace(temporary, target)
        os.chmod(target, mode, follow_symlinks=False)
        descriptor = os.open(target, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        _fsync_directory(target.parent)
    finally:
        with contextlib.suppress(FileNotFoundError):
            temporary.unlink()


def _target_matches_content_only(path: Path, expected_sha: str) -> bool:
    try:
        return _sha_bytes(_read_checked(path, "Portable target")) == expected_sha
    except PromotionError:
        return False


def _validated_candidate_temp(row: dict[str, Any]) -> tuple[Path, int]:
    temp = _canonical_file(Path(row["temp_realpath"]), "candidate temp")
    payload, info = _read_checked_state(temp, "candidate temp")
    mode = stat.S_IMODE(info.st_mode)
    if info.st_nlink != 1 or mode not in {0o600, row["post_mode"]}:
        _fail("TEMP_MODE_INVALID", "candidate temp identity or recoverable mode is invalid")
    if (_sha_bytes(payload), len(payload)) != (row["post_sha256"], row["post_size"]):
        _fail("TEMP_DRIFT", "candidate temp does not match its bound post-state")
    return temp, mode


def _is_noop_binding(row: dict[str, Any]) -> bool:
    return all(row[f"pre_{field}"] == row[f"post_{field}"] for field in ("sha256", "size", "mode"))


def _consume_bound_noop_temp(row: dict[str, Any], *, allow_absent: bool) -> bool:
    """Consume one exact no-op temp after all transaction controls were bound.

    This is transaction finalization, not a directory cleanup primitive.  It
    accepts only a receipt-bound no-op row, rejects symlinks and hardlinks, and
    rechecks source, target, temp bytes, mode, and inode immediately before the
    single unlink.
    """
    if not _is_noop_binding(row) or row.get("phase") != "APPLIED":
        _fail("NOOP_FINALIZATION_BINDING_INVALID", "temp is not an applied exact no-op binding")
    target = Path(row["portable_realpath"])
    source = Path(row["candidate_source_realpath"])
    temp = Path(row["temp_realpath"])
    if not (temp.exists() or temp.is_symlink()):
        if allow_absent and _target_matches(row, "post"):
            return False
        _fail("NOOP_TEMP_MISSING", "bound no-op temp is missing")
    if _file_state(source, "candidate source") != (
        row["post_sha256"], row["post_size"], row["post_mode"],
    ):
        _fail("SOURCE_DRIFT", "candidate source drifted before no-op finalization")
    target_identity = _bound_target_identity(
        target, (row["post_sha256"], row["post_size"], row["post_mode"]),
        "Portable no-op target",
    )
    temp_payload, temp_identity = _read_checked_state(temp, "candidate no-op temp")
    temp_mode = stat.S_IMODE(temp_identity.st_mode)
    if (
        temp_identity.st_nlink != 1
        or temp_mode not in {0o600, row["post_mode"]}
        or (_sha_bytes(temp_payload), len(temp_payload)) != (row["post_sha256"], row["post_size"])
    ):
        _fail("NOOP_TEMP_IDENTITY_DRIFT", "bound no-op temp identity or content drifted")
    current_temp = os.lstat(temp)
    current_target = os.lstat(target)
    if not _same_identity(temp_identity, current_temp) or not _same_identity(target_identity, current_target):
        _fail("NOOP_TEMP_IDENTITY_DRIFT", "bound no-op temp or target changed before finalization")
    descriptor = os.open(temp, os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0))
    try:
        opened = os.fstat(descriptor)
        if opened.st_nlink != 1 or not _same_identity(opened, temp_identity):
            _fail("NOOP_TEMP_IDENTITY_DRIFT", "bound no-op temp changed during finalization open")
        if not _same_identity(opened, os.lstat(temp)) or not _target_matches(row, "post"):
            _fail("NOOP_TEMP_IDENTITY_DRIFT", "bound no-op namespace changed before unlink")
        os.unlink(temp)
    finally:
        os.close(descriptor)
    _fsync_directory(temp.parent)
    if temp.exists() or temp.is_symlink() or not _target_matches(row, "post"):
        _fail("NOOP_FINALIZATION_POSTCHECK_FAILED", "bound no-op temp finalization postcheck failed")
    return True


def _compensation_preflight(receipt: dict[str, Any]) -> None:
    """Validate every restoration input and live target before any rollback write."""
    for row in receipt["targets"]:
        preimage = _canonical_file(Path(row["preimage_realpath"]), "preimage", private=True)
        payload, info = _read_checked_state(preimage, "preimage", private=True)
        if info.st_nlink != 1 or (_sha_bytes(payload), len(payload)) != (
            row["pre_sha256"], row["pre_size"],
        ):
            _fail("PREIMAGE_DRIFT", "preimage does not match its bound pre-state")
        if not _target_matches(row, "pre") and not _target_matches(row, "post"):
            _fail("THIRD_PARTY_TARGET_DRIFT", "compensation target has third-party drift")


def _persist_compensation_blocked(
    receipt_path: Path,
    receipt: dict[str, Any],
    *,
    error_code: str,
    safety_check: Callable[[], None],
) -> str:
    for row in receipt["targets"]:
        row["phase"] = "COMPENSATED" if _target_matches(row, "pre") else "COMPENSATION_BLOCKED"
    receipt["completed_target_count"] = 0
    receipt["state"] = (
        "COMPENSATED"
        if all(row["phase"] == "COMPENSATED" for row in receipt["targets"])
        else "COMPENSATION_BLOCKED"
    )
    receipt["failure"] = {
        "error_class": "promotion_transaction_failure",
        "error_code": error_code,
    }
    receipt["updated_at"] = _utc_now()
    safety_check()
    _write_json_replace(receipt_path, receipt)
    return receipt["state"]


def _compensate(
    receipt_path: Path,
    receipt: dict[str, Any],
    *,
    error_code: str,
    safety_check: Callable[[], None],
) -> str:
    safety_check()
    try:
        _compensation_preflight(receipt)
    except PromotionError as exc:
        if exc.code == "LOCK_IDENTITY_DRIFT":
            raise
        return _persist_compensation_blocked(
            receipt_path, receipt, error_code=exc.code, safety_check=safety_check,
        )
    blocked = False
    for row in reversed(receipt["targets"]):
        safety_check()
        target = Path(row["portable_realpath"])
        if _target_matches(row, "pre"):
            row["phase"] = "COMPENSATED"
            continue
        if _target_matches(row, "post"):
            preimage = Path(row["preimage_realpath"])
            try:
                if _file_state(preimage, "preimage")[:2] != (row["pre_sha256"], row["pre_size"]):
                    raise PromotionError("PREIMAGE_DRIFT", "preimage drift")
                _replace_from_private(
                    preimage, target, row["pre_mode"],
                    expected_current=(row["post_sha256"], row["post_size"], row["post_mode"]),
                )
                if not _target_matches(row, "pre"):
                    raise PromotionError("COMPENSATION_VERIFY_FAILED", "compensation post-check failed")
                row["phase"] = "COMPENSATED"
            except PromotionError as exc:
                if exc.code == "LOCK_IDENTITY_DRIFT":
                    raise
                row["phase"] = "COMPENSATION_BLOCKED"
                blocked = True
            except Exception:
                row["phase"] = "COMPENSATION_BLOCKED"
                blocked = True
        else:
            # Third-party drift is never overwritten.
            row["phase"] = "COMPENSATION_BLOCKED"
            blocked = True
    receipt["completed_target_count"] = sum(row["phase"] == "APPLIED" for row in receipt["targets"])
    receipt["state"] = "COMPENSATION_BLOCKED" if blocked else "COMPENSATED"
    receipt["failure"] = {
        "error_class": "promotion_transaction_failure",
        "error_code": error_code,
    }
    receipt["updated_at"] = _utc_now()
    safety_check()
    _write_json_replace(receipt_path, receipt)
    for row in receipt["targets"]:
        temp = Path(row["temp_realpath"])
        if temp.exists() and _target_matches_content_only(temp, row["post_sha256"]):
            with contextlib.suppress(OSError):
                temp.unlink()
    return receipt["state"]


def _full_controls_preflight(receipt: dict[str, Any]) -> None:
    missing_temps: list[tuple[Path, bytes]] = []
    for row in receipt["targets"]:
        preimage = _canonical_file(Path(row["preimage_realpath"]), "preimage", private=True)
        if _file_state(preimage, "preimage")[:2] != (row["pre_sha256"], row["pre_size"]):
            _fail("PREIMAGE_DRIFT", "preimage does not match its bound pre-state")
        source = _canonical_file(Path(row["candidate_source_realpath"]), "candidate source")
        source_payload, source_info = _read_checked_state(source, "candidate source")
        if (
            _sha_bytes(source_payload), len(source_payload), stat.S_IMODE(source_info.st_mode)
        ) != (row["post_sha256"], row["post_size"], row["post_mode"]):
            _fail("SOURCE_DRIFT", "candidate source drift during transaction preflight")
        target_is_pre = _target_matches(row, "pre")
        target_is_post = _target_matches(row, "post")
        if not target_is_pre and not target_is_post:
            _fail("THIRD_PARTY_TARGET_DRIFT", "target is neither the bound pre-state nor post-state")
        temp = Path(row["temp_realpath"])
        if temp.exists() or temp.is_symlink():
            _validated_candidate_temp(row)
        elif target_is_pre:
            missing_temps.append((temp, source_payload))
    # Recreate only control temps, and only after every preimage, source, and
    # target has passed the all-target pass.  No Portable target has changed.
    for temp, payload in missing_temps:
        _write_bytes_new(temp, payload)
    for row in receipt["targets"]:
        if _target_matches(row, "pre"):
            _validated_candidate_temp(row)


def _apply_from_receipt(
    receipt_path: Path,
    receipt: dict[str, Any],
    *,
    prewrite_check: Callable[[], None],
    assert_lock: Callable[[], None],
) -> dict[str, Any]:
    try:
        prewrite_check()
        _full_controls_preflight(receipt)
        receipt["state"] = "APPLYING"
        receipt["updated_at"] = _utc_now()
        _write_json_replace(receipt_path, receipt)
        for row in receipt["targets"]:
            # Re-read every external authority/artifact and the executor at
            # each write boundary.  A mid-transaction revocation compensates.
            prewrite_check()
            if _target_matches(row, "post"):
                row["phase"] = "APPLIED"
            elif _target_matches(row, "pre"):
                temp, temp_mode = _validated_candidate_temp(row)
                # Publish the final temp mode and durability before the last
                # target identity check, leaving only os.replace's documented
                # non-conditional inode race as a platform residual.
                if temp_mode != row["post_mode"]:
                    os.chmod(temp, row["post_mode"], follow_symlinks=False)
                temp_descriptor = os.open(temp, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
                try:
                    os.fsync(temp_descriptor)
                finally:
                    os.close(temp_descriptor)
                _validated_candidate_temp(row)
                identity = _bound_target_identity(
                    Path(row["portable_realpath"]),
                    (row["pre_sha256"], row["pre_size"], row["pre_mode"]),
                    "Portable target",
                )
                if not _same_identity(identity, os.lstat(row["portable_realpath"])):
                    _fail("TARGET_PREHASH_DRIFT", "target identity changed immediately before replace")
                os.replace(temp, Path(row["portable_realpath"]))
                descriptor = os.open(row["portable_realpath"], os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
                try:
                    os.fsync(descriptor)
                finally:
                    os.close(descriptor)
                _fsync_directory(Path(row["portable_realpath"]).parent)
                if not _target_matches(row, "post"):
                    _fail("TARGET_POSTHASH_MISMATCH", "target post-state mismatch")
                row["phase"] = "APPLIED"
            else:
                _fail("THIRD_PARTY_TARGET_DRIFT", "target is neither the bound pre-state nor post-state")
            receipt["completed_target_count"] = sum(item["phase"] == "APPLIED" for item in receipt["targets"])
            receipt["updated_at"] = _utc_now()
            _write_json_replace(receipt_path, receipt)
        # The terminal claim has its own full authority/artifact/executor/lock
        # gate after the last per-target receipt update.
        prewrite_check()
        if not all(_target_matches(row, "post") for row in receipt["targets"]):
            _fail("FINAL_POSTHASH_MISMATCH", "not all Portable targets match their post-state")
        # A no-op binding never consumes its prepared temp via os.replace.
        # Finalize only those exact receipt-bound temps, after the same final
        # bundle/authorization/receipt/lock gate and before terminal status.
        for row in receipt["targets"]:
            if _is_noop_binding(row):
                prewrite_check()
                assert_lock()
                _consume_bound_noop_temp(row, allow_absent=False)
        prewrite_check()
        assert_lock()
        receipt["state"] = "PORTABLE_VERIFIED_AWAITING_A4"
        receipt["failure"] = None
        receipt["completed_target_count"] = len(receipt["targets"])
        receipt["updated_at"] = _utc_now()
        _write_json_replace(receipt_path, receipt)
        return receipt
    except BaseException as exc:
        code = exc.code if isinstance(exc, PromotionError) else type(exc).__name__.upper()
        if code == "LOCK_IDENTITY_DRIFT":
            # Once the named lock identity is lost, do not perform another
            # target or receipt write.  The durable active receipt remains the
            # sole recovery point for a later invocation holding the new lock.
            raise
        try:
            _compensate(
                receipt_path, receipt, error_code=code, safety_check=assert_lock,
            )
        except BaseException as compensation_exc:
            # Never hide a failed compensation behind the original error.
            if isinstance(compensation_exc, PromotionError):
                raise
            raise PromotionError("COMPENSATION_PERSIST_FAILED", "compensation could not be durably recorded") from compensation_exc
        raise


def _make_prewrite_check(
    context: ProjectContext,
    bundle_path: Path,
    expected_bundle: dict[str, Any],
    authorization_path: Path,
    expected_authorization_data: bytes,
    receipt_path: Path,
    expected_receipt: dict[str, Any],
    assert_lock: Callable[[], None],
) -> Callable[[], None]:
    def check() -> None:
        assert_lock()
        current_bundle, _bundle_data = load_bundle(
            bundle_path, context, target_expectation=None,
        )
        if current_bundle != expected_bundle:
            _fail("BUNDLE_DRIFT", "bundle changed before a Portable write")
        _authorization, current_authorization_data = load_authorization(
            authorization_path, current_bundle,
        )
        if current_authorization_data != expected_authorization_data:
            _fail("AUTHORIZATION_DRIFT", "authorization changed before a Portable write")
        durable_receipt, _receipt_data = load_receipt(receipt_path)
        if durable_receipt != expected_receipt:
            _fail("RECEIPT_DRIFT", "durable receipt differs from the active transaction")
        _bind_receipt(
            durable_receipt, receipt_path, current_bundle,
            authorization_path, current_authorization_data,
        )

    return check


def _derive_outer_bundle(
    waiting_path: Path,
    waiting_ledger_path: Path,
    context: ProjectContext,
) -> dict[str, Any]:
    waiting_data = _read_checked(waiting_path, "Agent waiting bundle")
    waiting = _require_fields(
        _strict_json(waiting_data, "Agent waiting bundle"),
        WAITING_BUNDLE_FIELDS,
        "Agent waiting bundle",
    )
    if waiting["schema_version"] != WAITING_BUNDLE_SCHEMA:
        _fail("WAITING_BUNDLE_SCHEMA_MISMATCH", "prepare accepts only the Agent pre-WAITING schema")
    candidate_id = waiting["candidate_id"]
    if not isinstance(candidate_id, str) or not IDENTIFIER.fullmatch(candidate_id):
        _fail("CANDIDATE_ID_INVALID", "Agent waiting candidate_id is invalid")
    transaction = _parse_bound_path(waiting["transaction_root_realpath"], "waiting transaction root")
    _canonical_directory(transaction, "waiting transaction root")
    if not (
        transaction == context.evolution_root / candidate_id
        and waiting_path.parent == transaction
        and waiting["project_root_realpath"] == str(context.project_root)
        and waiting["portable_agent_root_realpath"] == str(context.portable_agent_root)
        and _within(waiting_ledger_path, transaction)
        and waiting_ledger_path != waiting_path
    ):
        _fail("WAITING_BUNDLE_ROOT_MISMATCH", "prepare input roots are not the canonical transaction")

    inner_artifacts = waiting["artifacts"]
    if not isinstance(inner_artifacts, dict) or set(inner_artifacts) != set(WAITING_ARTIFACT_NAMES):
        _fail("WAITING_ARTIFACT_SET_INVALID", "Agent waiting artifact set is invalid")
    target_bindings = waiting["target_bindings"]
    if not isinstance(target_bindings, list) or not target_bindings:
        _fail("WAITING_TARGETS_INVALID", "Agent waiting target set is empty")
    expanded_targets: list[dict[str, Any]] = []
    for index, raw in enumerate(target_bindings):
        row = _require_fields(raw, WAITING_TARGET_FIELDS, f"waiting target binding {index}")
        owner = row["owner"]
        relative = _safe_relative(row["relative_target"])
        if owner not in OWNERS or not _is_sha(row["pre_sha256"]) or not _is_sha(row["post_sha256"]):
            _fail("WAITING_TARGETS_INVALID", "Agent waiting target owner or hash is invalid")
        target = _parse_bound_path(row["portable_realpath"], "Portable target")
        if target != context.portable_agent_root / PurePosixPath(relative):
            _fail("TARGET_PATH_MISMATCH", "Agent waiting target is outside canonical Portable")
        target_payload, target_info = _read_checked_state(target, "Portable target")
        source_root = (
            transaction / "staging/paishu-ceo-agent"
            if owner == "candidate"
            else transaction / "integration-staging/paishu-ceo-agent"
        )
        source = _parse_bound_path(row["candidate_source_realpath"], "candidate source")
        if source != source_root / PurePosixPath(relative):
            _fail("SOURCE_ROOT_INVALID", "Agent waiting source is not exact formal owner root")
        source_payload, source_info = _read_checked_state(source, "candidate source")
        if _sha_bytes(target_payload) != row["pre_sha256"]:
            _fail("TARGET_PREHASH_DRIFT", "Portable target drifted before outer bundle preparation")
        if _sha_bytes(source_payload) != row["post_sha256"]:
            _fail("SOURCE_DRIFT", "candidate source drifted before outer bundle preparation")
        expanded_targets.append({
            **row,
            "pre_size": len(target_payload),
            "pre_mode": stat.S_IMODE(target_info.st_mode),
            "post_size": len(source_payload),
            "post_mode": stat.S_IMODE(source_info.st_mode),
        })

    outer_artifacts = {
        "waiting": {
            "realpath": str(waiting_path),
            "sha256": _sha_bytes(waiting_data),
        },
        "plan": dict(_require_fields(
            inner_artifacts["promotion_plan"], ARTIFACT_FIELDS,
            "waiting promotion_plan artifact",
        )),
        "candidate": dict(_require_fields(
            inner_artifacts["candidate_manifest"], ARTIFACT_FIELDS,
            "waiting candidate_manifest artifact",
        )),
        "evaluation": dict(_require_fields(
            inner_artifacts["evaluation_manifest"], ARTIFACT_FIELDS,
            "waiting evaluation_manifest artifact",
        )),
        "waiting_ledger": {
            "realpath": str(waiting_ledger_path),
            "sha256": _sha_bytes(_read_checked(waiting_ledger_path, "WAITING_APPROVAL ledger")),
        },
    }
    validation = _require_fields(
        waiting["validation_set"], {"id", "sha256"}, "waiting validation_set",
    )
    target_digest = _sha_bytes(_canonical_json(expanded_targets))
    bundle = {
        "schema_version": BUNDLE_SCHEMA,
        "candidate_id": candidate_id,
        "transaction_root": str(transaction),
        "portable_agent_root": str(context.portable_agent_root),
        "executor_sha256": _sha_bytes(_read_checked(context.executor, "executor")),
        "artifacts": outer_artifacts,
        "target_bindings": expanded_targets,
        "target_bindings_digest": target_digest,
        "validation_set_id": validation["id"],
        "validation_set_sha256": validation["sha256"],
        "portable_only": True,
        "live": False,
        "memory": False,
        "current": False,
        "bundle_sha256": "",
    }
    _raw_artifacts, payloads = _artifact_payloads(outer_artifacts, transaction)
    _cross_validate_artifacts(
        context, candidate_id, outer_artifacts, payloads, expanded_targets,
        bundle["validation_set_id"], bundle["validation_set_sha256"],
    )
    bundle["bundle_sha256"] = _sha_bytes(_canonical_json({
        key: value for key, value in bundle.items() if key != "bundle_sha256"
    }))
    return bundle
