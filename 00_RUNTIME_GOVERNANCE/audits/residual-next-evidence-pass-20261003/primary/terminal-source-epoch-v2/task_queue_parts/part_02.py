

def approval_requires_persisted_plan_bundle(
    queue: dict[str, Any], definition: dict[str, Any],
) -> bool:
    """Require durable A3 plan evidence only for tasks that bind A3 write authority."""
    return (
        queue.get("approval_contract_version") == APPROVAL_CONTRACT_CURRENT
        and queue.get("target_mode") == "REMEDIATE"
        and definition.get("action_class") == "A3"
        and definition.get("kind") in {
            "approval-gate",
            "finding-remediation",
            "finding-remediation-slice",
        }
    )


def validate_persisted_plan_bundle(
    bundle_path: Path, expected_sha256: str, queue: dict[str, Any], queue_path: Path,
    *, require_current_queue_binding: bool = True,
    require_current_target_state: bool = True,
    allow_claimed_a3_target_parent_directory: bool = False,
) -> dict[str, str]:
    """Prove a mode-0600 A3 source plan is still exact before Queue mutation."""
    if not isinstance(expected_sha256, str) or not SHA256.fullmatch(expected_sha256):
        raise QueueError("approval bundle SHA-256 is invalid")
    try:
        canonical_bundle_path = bundle_path.resolve(strict=True)
    except OSError as exc:
        raise QueueError("approval bundle is unavailable") from exc
    if not bundle_path.is_absolute() or canonical_bundle_path != bundle_path:
        raise QueueError("approval bundle path must be absolute and canonical")
    value, actual_sha256 = read_private_json_with_sha(bundle_path)
    if actual_sha256 != expected_sha256:
        raise QueueError("approval bundle SHA-256 drifted")
    if not isinstance(value, dict) or set(value) != PLAN_AUTHORIZATION_BUNDLE_FIELDS:
        raise QueueError("approval bundle fields mismatch")
    if value.get("schema_version") != PLAN_AUTHORIZATION_BUNDLE_SCHEMA:
        raise QueueError("approval bundle schema mismatch")
    plan = value.get("plan")
    authorization = value.get("authorization")
    if not isinstance(plan, dict) or set(plan) != PLAN_AUTHORIZATION_PLAN_FIELDS:
        raise QueueError("approval bundle plan fields mismatch")
    if not isinstance(authorization, dict) or set(authorization) != PLAN_AUTHORIZATION_FIELDS:
        raise QueueError("approval bundle authorization fields mismatch")
    if (
        plan.get("schema_version") != PLAN_AUTHORIZATION_BUNDLE_SCHEMA
        or plan.get("action_class") != "A3"
        or not isinstance(plan.get("operation"), str)
        or not plan["operation"]
        or not isinstance(plan.get("plan_digest"), str)
        or not SHA256.fullmatch(plan["plan_digest"])
        or authorization.get("plan_digest") != plan["plan_digest"]
        or authorization.get("status") not in {"waiting_approval", "approved"}
        or authorization.get("decision") not in {None, "approved"}
        or not isinstance(authorization.get("reason"), str)
        or not isinstance(authorization.get("authorization_digest"), str)
        or not SHA256.fullmatch(authorization["authorization_digest"])
    ):
        raise QueueError("approval bundle plan or authorization is invalid")
    binding = plan.get("queue_binding")
    if not isinstance(binding, dict) or set(binding) != PLAN_AUTHORIZATION_QUEUE_BINDING_FIELDS:
        raise QueueError("approval bundle queue binding fields mismatch")
    expected_binding = {
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path),
        "queue_revision": queue["revision"],
        "queue_sha256": sha256_file(queue_path),
        "catalog_sha256": queue["catalog_sha256"],
        "queue_plan_digest": queue.get("plan_digest"),
        "queue_target_bindings_digest": queue.get("target_bindings_digest"),
        "phase_slice_bindings_digest": queue.get("phase_slice_bindings_digest"),
    }
    if require_current_queue_binding and binding != expected_binding:
        raise QueueError("approval bundle queue binding drifted")
    scope = plan.get("scope")
    if not isinstance(scope, dict) or set(scope) != PLAN_AUTHORIZATION_SCOPE_FIELDS:
        raise QueueError("approval bundle scope fields mismatch")
    if scope.get("portable_only") is not True or any(
        scope.get(field) is not False for field in PLAN_AUTHORIZATION_SCOPE_FIELDS - {"portable_only"}
    ):
        raise QueueError("approval bundle scope is not Portable-only A3")
    targets = plan.get("targets")
    if not isinstance(targets, list) or not targets:
        raise QueueError("approval bundle targets are missing")
    seen: set[str] = set()
    target_prehashes: dict[str, str] = {}
    for target in targets:
        if not isinstance(target, dict) or set(target) != PLAN_AUTHORIZATION_TARGET_FIELDS:
            raise QueueError("approval bundle target fields mismatch")
        realpath = target.get("realpath")
        target_path = Path(realpath) if isinstance(realpath, str) else None
        pre_sha256 = target.get("pre_sha256")
        missing_target = pre_sha256 == "missing"
        parent_directory = target.get("target_parent_directory")
        if missing_target:
            expected_parent = target_path.parent if target_path is not None else None
            if parent_directory is None:
                try:
                    target_canonical = expected_parent.resolve(strict=True) / target_path.name
                except OSError as exc:
                    raise QueueError("approval bundle target parent is unavailable") from exc
            else:
                parent_path = Path(parent_directory) if isinstance(parent_directory, str) else None
                parent_exists = (
                    parent_path is not None
                    and (parent_path.exists() or parent_path.is_symlink())
                )
                if (
                    parent_path is None or not parent_path.is_absolute()
                    or expected_parent is None or parent_path != expected_parent
                    or parent_path.is_symlink()
                    or not parent_path.parent.is_dir() or parent_path.parent.is_symlink()
                    or (
                        parent_exists
                        and (
                            not allow_claimed_a3_target_parent_directory
                            or not parent_path.is_dir()
                            or stat.S_IMODE(parent_path.stat().st_mode) != 0o755
                        )
                    )
                ):
                    raise QueueError("approval bundle target parent is invalid")
                target_canonical = parent_path.parent.resolve(strict=True) / parent_path.name / target_path.name
        elif require_current_target_state:
            try:
                target_canonical = (
                    target_path.resolve(strict=True)
                    if target_path is not None else None
                )
            except OSError as exc:
                raise QueueError("approval bundle target is unavailable") from exc
        else:
            target_canonical = (
                target_path.resolve(strict=False)
                if target_path is not None else None
            )
        if (
            not isinstance(realpath, str)
            or target_path is None
            or not target_path.is_absolute()
            or target_canonical != target_path
            or realpath in seen
            or (
                missing_target
                and target.get("pre_mode") is not None
            )
            or (not missing_target and parent_directory is not None)
            or (
                not missing_target
                and (
                    not isinstance(target.get("pre_mode"), int)
                    or not isinstance(pre_sha256, str)
                    or not SHA256.fullmatch(pre_sha256)
                )
            )
        ):
            raise QueueError("approval bundle target is invalid")
        if require_current_target_state:
            if missing_target:
                try:
                    target_path.lstat()
                except FileNotFoundError:
                    pass
                except OSError as exc:
                    raise QueueError("approval bundle target is unavailable") from exc
                else:
                    raise QueueError("approval bundle target pre-hash or mode drifted")
            elif (
                stat.S_IMODE(target_path.stat().st_mode) != target["pre_mode"]
                or sha256_file(target_path) != pre_sha256
            ):
                raise QueueError("approval bundle target pre-hash or mode drifted")
        seen.add(realpath)
        target_prehashes[realpath] = pre_sha256
    if not isinstance(plan.get("implementation"), list) or not isinstance(plan.get("verification"), list):
        raise QueueError("approval bundle plan narrative fields are invalid")
    return target_prehashes


def a3_no_overwrite_missing_targets(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
    *, require_current_target_state: bool,
    allow_claimed_a3_target_parent_directory: bool = False,
) -> tuple[str, dict[str, str]]:
    """Return the frozen missing targets for one persisted A3 approval."""
    bundle_sha256, prehashes = a3_bound_target_prehashes(
        queue, task_id, record, queue_path,
        require_current_target_state=require_current_target_state,
        allow_claimed_a3_target_parent_directory=(
            allow_claimed_a3_target_parent_directory
        ),
    )
    return bundle_sha256, {
        target: expected for target, expected in prehashes.items()
        if expected == "missing"
    }


def a3_bound_target_prehashes(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
    *, require_current_target_state: bool,
    allow_claimed_a3_target_parent_directory: bool = False,
) -> tuple[str, dict[str, str]]:
    """Return every frozen target pre-hash for one persisted A3 approval."""
    definition = record["definition"]
    if not approval_requires_persisted_plan_bundle(queue, definition):
        return "", {}
    approval = record.get("approval")
    if not isinstance(approval, dict):
        raise QueueError("A3 task lacks its persisted approval")
    bundle_path = approval.get("plan_authorization_bundle_path")
    bundle_sha256 = approval.get("plan_authorization_bundle_sha256")
    if not isinstance(bundle_path, str):
        raise QueueError("stored approval bundle path is invalid")
    prehashes = validate_persisted_plan_bundle(
        Path(bundle_path), bundle_sha256, queue, queue_path,
        require_current_queue_binding=False,
        require_current_target_state=require_current_target_state,
        allow_claimed_a3_target_parent_directory=(
            allow_claimed_a3_target_parent_directory
        ),
    )
    return bundle_sha256, prehashes


def a3_changed_bound_targets(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
) -> tuple[str, dict[str, str]]:
    """Return bound A3 targets whose current state differs from the frozen pre-hash."""
    bundle_sha256, prehashes = a3_bound_target_prehashes(
        queue, task_id, record, queue_path,
        require_current_target_state=False,
        allow_claimed_a3_target_parent_directory=True,
    )
    changed = {
        target: expected for target, expected in prehashes.items()
        if sha256_path(Path(target)) != expected
    }
    return bundle_sha256, changed


def a3_no_overwrite_lease_claim(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
    lease_token: str, *, require_current_target_state: bool,
) -> dict[str, Any] | None:
    """Bind a claimed A3 no-overwrite operation to its exact missing targets."""
    bundle_sha256, bound_targets = a3_bound_target_prehashes(
        queue, task_id, record, queue_path,
        require_current_target_state=require_current_target_state,
        allow_claimed_a3_target_parent_directory=True,
    )
    if not bound_targets:
        return None
    return {
        "schema_version": A3_NO_OVERWRITE_LEASE_CLAIM_SCHEMA,
        "queue_id": queue["queue_id"],
        "task_id": task_id,
        "approval_bundle_sha256": bundle_sha256,
        "prehash_digest": sha256_bytes(canonical_json(bound_targets)),
        "lease_token_sha256": sha256_bytes(lease_token.encode("utf-8")),
        "missing_target_prehashes": bound_targets,
    }


def validate_a3_no_overwrite_active_lease(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
) -> dict[str, Any] | None:
    """Allow only the claimant that consumed a missing pre-hash to proceed."""
    if record.get("status") != "RUNNING":
        return None
    lease = record.get("lease")
    if not isinstance(lease, dict) or not isinstance(lease.get("token"), str):
        return None
    expected = a3_no_overwrite_lease_claim(
        queue, task_id, record, queue_path, lease["token"],
        require_current_target_state=False,
    )
    if expected is None:
        return None
    claim = lease.get("a3_no_overwrite_claim")
    if not isinstance(claim, dict) or set(claim) != A3_NO_OVERWRITE_LEASE_CLAIM_FIELDS:
        raise QueueError("A3 no-overwrite lease claim is invalid")
    if claim != expected:
        raise QueueError("A3 no-overwrite lease claim drifted")
    return claim


def validate_a3_no_overwrite_post_hash_receipt(
    queue: dict[str, Any], task_id: str, record: dict[str, Any],
    result: dict[str, Any], queue_path: Path, *, require_active_lease: bool,
) -> bool:
    """Settle an applied missing target against the exact claim and post-hash."""
    bundle_sha256, changed = a3_changed_bound_targets(
        queue, task_id, record, queue_path,
    )
    if not changed:
        return False
    receipt = result.get("a3_no_overwrite_post_hash_receipt")
    if not isinstance(receipt, dict) or set(receipt) != A3_NO_OVERWRITE_POST_HASH_RECEIPT_FIELDS:
        raise QueueError("A3 no-overwrite completion lacks a post-hash receipt")
    expected_prehash_digest = sha256_bytes(canonical_json(changed))
    if (
        receipt.get("schema_version") != A3_NO_OVERWRITE_POST_HASH_RECEIPT_SCHEMA
        or receipt.get("queue_id") != queue["queue_id"]
        or receipt.get("task_id") != task_id
        or receipt.get("approval_bundle_sha256") != bundle_sha256
        or receipt.get("prehash_digest") != expected_prehash_digest
        or not isinstance(receipt.get("lease_token_sha256"), str)
        or not SHA256.fullmatch(receipt["lease_token_sha256"])
    ):
        raise QueueError("A3 no-overwrite post-hash receipt binding drifted")
    post_hashes = receipt.get("post_hashes")
    if (
        not isinstance(post_hashes, dict)
        or set(post_hashes) != set(changed)
        or any(not isinstance(value, str) or not SHA256.fullmatch(value) for value in post_hashes.values())
    ):
        raise QueueError("A3 no-overwrite post-hashes are invalid")
    for target, expected in post_hashes.items():
        if sha256_path(Path(target)) != expected:
            raise QueueError(f"A3 no-overwrite post-hash drift: {target}")
    if require_active_lease:
        claim = validate_a3_no_overwrite_active_lease(
            queue, task_id, record, queue_path,
        )
        if claim is None or receipt["lease_token_sha256"] != claim["lease_token_sha256"]:
            raise QueueError("A3 no-overwrite completion lease binding drifted")
    return True


def legacy_a3_no_overwrite_reclaim_context(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
) -> tuple[str, dict[str, str], int] | None:
    """Return the one historical no-overwrite binding that may be reclaimed."""
    if (
        queue.get("queue_id") != LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_ID
        or task_id != LEGACY_A3_NO_OVERWRITE_RECLAIM_TASK_ID
    ):
        return None
    definition = record.get("definition")
    approval = record.get("approval")
    if (
        not isinstance(definition, dict)
        or definition.get("action_class") != "A3"
        or queue.get("target_mode") != "REMEDIATE"
        or queue.get("approval_contract_version") != APPROVAL_CONTRACT_CURRENT
        or not isinstance(approval, dict)
        or approval.get("task_id") != task_id
        or approval.get("queue_id") != queue["queue_id"]
        or approval.get("phase") != "A3"
        or not isinstance(approval.get("binding_revision"), int)
    ):
        raise QueueError("legacy A3 no-overwrite reclaim binding is invalid")
    bundle_sha256, missing = a3_no_overwrite_missing_targets(
        queue, task_id, record, queue_path,
        require_current_target_state=False,
        allow_claimed_a3_target_parent_directory=True,
    )
    if not missing or approval.get("current_pre_hashes") != missing:
        raise QueueError("legacy A3 no-overwrite reclaim targets are invalid")
    bundle_path = approval.get("plan_authorization_bundle_path")
    bundle = read_json(Path(bundle_path).resolve())
    bundle_binding = bundle["plan"]["queue_binding"]
    if (
        bundle_binding.get("queue_id") != queue["queue_id"]
        or bundle_binding.get("queue_revision") != approval["binding_revision"]
        or approval.get("target_realpaths") != list(missing)
    ):
        raise QueueError("legacy A3 no-overwrite reclaim revision or task drifted")
    return bundle_sha256, missing, approval["binding_revision"]


def legacy_a3_no_overwrite_reclaim_record(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
) -> dict[str, Any] | None:
    """Create the one-shot record for the known legacy claimant without a claim."""
    context = legacy_a3_no_overwrite_reclaim_context(queue, task_id, record, queue_path)
    if context is None:
        return None
    if record.get("status") != "RUNNING" or record.get("result") is not None:
        raise QueueError("legacy A3 no-overwrite reclaim task is not uniquely RUNNING")
    lease = record.get("lease")
    if isinstance(lease, dict) and "a3_no_overwrite_claim" in lease:
        return None
    required_lease_fields = {"worker", "token", "claimed_at", "expires_at"}
    if (
        not isinstance(lease, dict)
        or set(lease) != required_lease_fields
        or not isinstance(lease.get("token"), str)
    ):
        raise QueueError("legacy A3 no-overwrite reclaim lease is invalid")
    lease_claimed_at = parse_time(lease.get("claimed_at"), "legacy reclaim lease claimed_at")
    lease_expires_at = parse_time(lease.get("expires_at"), "legacy reclaim lease expiry")
    if lease_expires_at > dt.datetime.now(dt.timezone.utc):
        raise QueueError("legacy A3 no-overwrite reclaim requires an expired lease")
    lease_token_sha256 = sha256_bytes(lease["token"].encode("utf-8"))
    if lease_token_sha256 != LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256:
        raise QueueError("legacy A3 no-overwrite reclaim lease token is not allowlisted")
    bundle_sha256, missing, binding_revision = context
    post_hashes = {target: sha256_path(Path(target)) for target in missing}
    if any(value == "missing" for value in post_hashes.values()):
        raise QueueError("legacy A3 no-overwrite reclaim target post-hash is missing")
    return {
        "schema_version": LEGACY_A3_NO_OVERWRITE_RECLAIM_SCHEMA,
        "queue_id": queue["queue_id"],
        "task_id": task_id,
        "binding_revision": binding_revision,
        "approval_bundle_sha256": bundle_sha256,
        "prehash_digest": sha256_bytes(canonical_json(missing)),
        "lease_token_sha256": lease_token_sha256,
        "lease_claimed_at": lease["claimed_at"],
        "lease_expires_at": lease["expires_at"],
        "lease_queue_revision": LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_REVISION,
        "expired_lease_recovery": True,
        "post_hashes": post_hashes,
    }


def legacy_a3_no_overwrite_reclaim_pre_mutation_allowed(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
) -> bool:
    """Admit one exact legacy claimant through pre-mutation ledger validation."""
    if (
        queue.get("queue_id") != LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_ID
        or queue.get("revision") != LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_REVISION
        or task_id != LEGACY_A3_NO_OVERWRITE_RECLAIM_TASK_ID
        or record.get("status") != "RUNNING"
        or record.get("result") is not None
    ):
        return False
    try:
        return legacy_a3_no_overwrite_reclaim_record(
            queue, task_id, record, queue_path,
        ) is not None
    except QueueError:
        return False


def validate_legacy_a3_no_overwrite_reclaim(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], result: dict[str, Any],
    queue_path: Path, *, require_active_lease: bool,
) -> bool:
    """Validate the narrowly allowlisted legacy settlement after claim metadata loss."""
    reclaim = result.get("legacy_a3_no_overwrite_reclaim")
    if reclaim is None:
        return False
    if not isinstance(reclaim, dict) or set(reclaim) != LEGACY_A3_NO_OVERWRITE_RECLAIM_FIELDS:
        raise QueueError("legacy A3 no-overwrite reclaim record is invalid")
    context = legacy_a3_no_overwrite_reclaim_context(queue, task_id, record, queue_path)
    if context is None:
        raise QueueError("legacy A3 no-overwrite reclaim is not allowlisted")
    bundle_sha256, missing, binding_revision = context
    if (
        reclaim.get("schema_version") != LEGACY_A3_NO_OVERWRITE_RECLAIM_SCHEMA
        or reclaim.get("queue_id") != queue["queue_id"]
        or reclaim.get("task_id") != task_id
        or reclaim.get("binding_revision") != binding_revision
        or reclaim.get("approval_bundle_sha256") != bundle_sha256
        or reclaim.get("prehash_digest") != sha256_bytes(canonical_json(missing))
        or reclaim.get("lease_token_sha256")
        != LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256
        or not isinstance(reclaim.get("lease_claimed_at"), str)
        or not isinstance(reclaim.get("lease_expires_at"), str)
        or reclaim.get("lease_queue_revision") != LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_REVISION
        or reclaim.get("expired_lease_recovery") is not True
    ):
        raise QueueError("legacy A3 no-overwrite reclaim record drifted")
    parse_time(reclaim["lease_claimed_at"], "legacy reclaim record claimed_at")
    if (
        parse_time(reclaim["lease_expires_at"], "legacy reclaim record expires_at")
        > dt.datetime.now(dt.timezone.utc)
    ):
        raise QueueError("legacy A3 no-overwrite reclaim record requires an expired lease")
    post_hashes = reclaim.get("post_hashes")
    if (
        not isinstance(post_hashes, dict)
        or set(post_hashes) != set(missing)
        or any(not isinstance(value, str) or not SHA256.fullmatch(value) for value in post_hashes.values())
    ):
        raise QueueError("legacy A3 no-overwrite reclaim post-hashes are invalid")
    for target, expected in post_hashes.items():
        if sha256_path(Path(target)) != expected:
            raise QueueError(f"legacy A3 no-overwrite reclaim post-hash drift: {target}")
    if require_active_lease:
        lease = record.get("lease")
        if (
            record.get("status") != "RUNNING"
            or not isinstance(lease, dict)
            or set(lease) != {"worker", "token", "claimed_at", "expires_at"}
            or parse_time(lease.get("expires_at"), "legacy reclaim active lease expiry")
            > dt.datetime.now(dt.timezone.utc)
            or reclaim["lease_token_sha256"] != sha256_bytes(lease["token"].encode("utf-8"))
            or reclaim["lease_claimed_at"] != lease["claimed_at"]
            or reclaim["lease_expires_at"] != lease["expires_at"]
        ):
            raise QueueError("legacy A3 no-overwrite reclaim lease binding drifted")
    return True


def canonical_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_path(path: Path) -> str:
    """Hash one exact file or directory target without following symlinks."""
    if not path.exists():
        return "missing"
    if path.is_symlink():
        raise QueueError(f"exact target may not be a symlink: {path}")
    if path.is_file():
        return sha256_file(path)
    if not path.is_dir():
        raise QueueError(f"exact target must be a file or directory: {path}")
    rows: list[list[str]] = []
    for item in sorted(path.rglob("*")):
        if item.is_symlink():
            raise QueueError(f"exact target tree may not contain symlinks: {item}")
        if item.is_file():
            rows.append([item.relative_to(path).as_posix(), sha256_file(item)])
    return sha256_bytes(canonical_json(rows))


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def parse_time(value: Any, label: str) -> dt.datetime:
    if not isinstance(value, str):
        raise QueueError(f"{label} must be an ISO timestamp")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise QueueError(f"{label} must be an ISO timestamp") from exc
    if parsed.tzinfo is None:
        raise QueueError(f"{label} must include an offset")
    return parsed


def _fixed(project: Path, *argv: str) -> list[str]:
    resolved: list[str] = []
    for item in argv:
        if item.startswith("@/"):
            resolved.append(str(project / item[2:]))
        else:
            resolved.append(item)
    return resolved


def _python(script: str, *args: str) -> Callable[[Path, dict[str, Any]], list[str]]:
    return lambda project, queue: _fixed(project, sys.executable, "-B", f"@/{script}", *args)


def _bound_agent_root(queue: dict[str, Any]) -> Path:
    """Resolve the Agent root that owns the Queue-bound catalog."""
    catalog_path = Path(queue["catalog_path"])
    return catalog_path.parent.parent


def _bound_agent_script(queue: dict[str, Any], script: str) -> str:
    """Resolve an Agent-owned handler from the Queue-bound catalog authority.

    This keeps persisted argv evidence stable when the candidate engine audits a
    ledger created by the canonical Portable Agent, while new candidate queues
    still execute only their own staged Agent script.
    """
    return str(_bound_agent_root(queue) / "scripts" / script)


def _exact14_manifest_paths(project: Path, queue: dict[str, Any]) -> tuple[Path, Path]:
    root = project / "00_RUNTIME_GOVERNANCE/queues/authorizations"
    stem = f"{queue['queue_id']}-REMEDIATE-REFRESH-MANIFESTS"
    return root / f"{stem}-plan.json", root / f"{stem}-authorization.json"


def _exact14_manifest_argv(project: Path, queue: dict[str, Any]) -> list[str]:
    plan, authorization = _exact14_manifest_paths(project, queue)
    return [
        sys.executable, "-B", _bound_agent_script(queue, "exact_manifest_transaction.py"),
        "apply", "--plan", str(plan), "--authorization", str(authorization),
    ]


HANDLER_BUILDERS: dict[str, Callable[[Path, dict[str, Any]], list[str]]] = {
    "validate-ceo-agent": _python("scripts/validate_paishu_ceo_agent.py"),
    "audit-runtime-version": _python("scripts/audit_runtime_version_contract.py"),
    "audit-portable-runtime": _python("scripts/audit_portable_runtime.py"),
    "audit-role-activation": _python("scripts/audit_role_activation_contract.py"),
    "audit-skill-lifecycle": _python("scripts/audit_skill_lifecycle.py"),
    "audit-project-memory-evidence": _python("scripts/audit_project_memory_evidence.py"),
    "audit-project-agents": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-agents.mjs"),
    "audit-project-memory": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-memory.mjs"),
    "audit-memory-system": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs"),
    "audit-skill-execution-tiers": _python("scripts/audit_skill_execution_tiers.py"),
    "audit-skill-frontmatter": _python("scripts/audit_skill_frontmatter_yaml.py"),
    "verify-skill-routes": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs"),
    "check-skill-source-review": _python("scripts/generate_skill_source_review.py", "--check"),
    "audit-knowledge-governance": lambda p, q: [
        sys.executable,
        "-B",
        _bound_agent_script(q, "knowledge_governance.py"),
        "audit",
        "--project-root",
        str(p),
        "--service-mode",
        "auto",
    ],
    "audit-commercial-content": _python("scripts/audit_commercial_pack_content.py"),
    "restore-dry-run": lambda p, q: _fixed(p, "bash", "@/scripts/restore_on_new_mac.sh", "--dry-run"),
    "verify-restored-runtime": lambda p, q: _fixed(
        p, "bash", "@/scripts/verify_restored_runtime.sh",
    ),
    "audit-current-package-freshness": _python("scripts/audit_asset_pack_freshness.py", "--package", "PAISHU-Codex-Current"),
    "generate-runtime-governance-manifests": _exact14_manifest_argv,
    "validate-audit-artifacts": lambda p, q: _fixed(
        p,
        sys.executable,
        "-B",
        "@/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        "--directory",
        q["audit_directory"],
    ),
    "validate-post-audit-artifacts": lambda p, q: _fixed(
        p,
        sys.executable,
        "-B",
        "@/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        "--directory",
        q["post_audit_directory"],
    ),
    "verify-current-checksum": lambda p, q: _fixed(p, "bash", "@/scripts/verify_colleague_pack_checksum.sh", "PAISHU-Codex-Current.SHA256.txt"),
    "final-release-check": lambda p, q: _fixed(p, "bash", "@/scripts/final_release_check.sh", "--package", "PAISHU-Codex-Current"),
}


HANDLER_PREFLIGHTS: dict[str, str] = {
    "validate-ceo-agent": "project-readonly",
    "audit-runtime-version": "project-readonly",
    "audit-portable-runtime": "project-readonly",
    "audit-role-activation": "project-readonly",
    "audit-skill-lifecycle": "project-readonly",
    "audit-project-memory-evidence": "project-readonly",
    "audit-project-agents": "project-readonly",
    "audit-project-memory": "project-readonly",
    "audit-memory-system": "project-readonly",
    "audit-skill-execution-tiers": "project-readonly",
    "audit-skill-frontmatter": "project-readonly",
    "verify-skill-routes": "project-readonly",
    "check-skill-source-review": "project-readonly",
    "audit-knowledge-governance": "agent-readonly",
    "audit-commercial-content": "project-readonly",
    "restore-dry-run": "project-readonly",
    "verify-restored-runtime": "project-readonly",
    "audit-current-package-freshness": "project-readonly",
    "generate-runtime-governance-manifests": "project-writer-manifests",
    "validate-audit-artifacts": "project-readonly",
    "validate-post-audit-artifacts": "project-readonly",
    "verify-current-checksum": "project-readonly",
    "final-release-check": "project-readonly",
}
HANDLER_PREFLIGHT_PROFILES = {
    "project-readonly", "agent-readonly", "project-writer-manifests",
}


VALIDATOR_HANDLERS = {
    name
    for name in HANDLER_BUILDERS
    if name.startswith(("audit-", "validate-", "verify-", "check-", "final-"))
}


def _fixed_script_preflight(path: Path, allowed_root: Path) -> None:
    """Require a readable fixed script whose resolved identity stays in scope."""
    try:
        metadata = os.lstat(path)
    except FileNotFoundError as exc:
        raise QueueError(
            "fixed handler input is unavailable",
            error_class="dependency",
            error_code="HANDLER_INPUT_NOT_FOUND",
        ) from exc
    except PermissionError as exc:
        raise QueueError(
            "fixed handler input cannot be inspected",
            error_class="permission",
            error_code="HANDLER_INPUT_NOT_READABLE",
        ) from exc
    if stat.S_ISLNK(metadata.st_mode):
        raise QueueError(
            "fixed handler input cannot be a symlink",
            error_class="permission",
            error_code="HANDLER_INPUT_SYMLINK",
        )
    if not stat.S_ISREG(metadata.st_mode):
        raise QueueError(
            "fixed handler input must be a regular file",
            error_class="dependency",
            error_code="HANDLER_INPUT_NOT_REGULAR",
        )
    try:
        resolved = path.resolve(strict=True)
        resolved.relative_to(allowed_root.resolve(strict=True))
    except (FileNotFoundError, ValueError) as exc:
        raise QueueError(
            "fixed handler input resolves outside its allowlisted root",
            error_class="permission",
            error_code="HANDLER_INPUT_OUTSIDE_ROOT",
        ) from exc
    if not os.access(resolved, os.R_OK):
        raise QueueError(
            "fixed handler input is not readable",
            error_class="permission",
            error_code="HANDLER_INPUT_NOT_READABLE",
        )


def _manifest_writer_preflight(project: Path) -> None:
    """Validate the exact manifest write root without creating any path."""
    governance = project / "00_RUNTIME_GOVERNANCE"
    manifest_root = governance / "manifests"
    for candidate, missing_code in (
        (project, "PROJECT_ROOT_NOT_FOUND"),
        (governance, "MANIFEST_WRITE_PARENT_NOT_FOUND"),
    ):
        try:
            metadata = os.lstat(candidate)
        except FileNotFoundError as exc:
            raise QueueError(
                "manifest write parent is unavailable",
                error_class="dependency",
                error_code=missing_code,
            ) from exc
        if stat.S_ISLNK(metadata.st_mode):
            raise QueueError(
                "manifest write parent cannot be a symlink",
                error_class="permission",
                error_code="MANIFEST_WRITE_PARENT_SYMLINK",
            )
        if not stat.S_ISDIR(metadata.st_mode):
            raise QueueError(
                "manifest write parent must be a directory",
                error_class="dependency",
                error_code="MANIFEST_WRITE_PARENT_NOT_DIRECTORY",
            )
        if not os.access(candidate, os.W_OK | os.X_OK):
            raise QueueError(
                "manifest write parent is not writable",
                error_class="permission",
                error_code="MANIFEST_WRITE_PARENT_NOT_WRITABLE",
            )
    if manifest_root.exists() or manifest_root.is_symlink():
        metadata = os.lstat(manifest_root)
        if stat.S_ISLNK(metadata.st_mode):
            raise QueueError(
                "manifest write root cannot be a symlink",
                error_class="permission",
                error_code="MANIFEST_WRITE_ROOT_SYMLINK",
            )
        if not stat.S_ISDIR(metadata.st_mode):
            raise QueueError(
                "manifest write root must be a directory",
                error_class="dependency",
                error_code="MANIFEST_WRITE_ROOT_NOT_DIRECTORY",
            )
        if not os.access(manifest_root, os.W_OK | os.X_OK):
            raise QueueError(
                "manifest write root is not writable",
                error_class="permission",
                error_code="MANIFEST_WRITE_ROOT_NOT_WRITABLE",
            )


def _exact14_manifest_preflight(
    project: Path, queue: dict[str, Any], queue_path: Path,
) -> None:
    _manifest_writer_preflight(project)
    plan_path, authorization_path = _exact14_manifest_paths(project, queue)
    plan, plan_sha = read_private_json_with_sha(plan_path.resolve())
    authorization, _ = read_private_json_with_sha(authorization_path.resolve())
    binding = plan.get("queue_binding") if isinstance(plan, dict) else None
    expected = {
        "queue_id": queue["queue_id"], "queue_path": str(queue_path),
        "binding_revision": queue["revision"], "queue_sha256": sha256_file(queue_path),
        "catalog_sha256": queue["catalog_sha256"], "engine_sha256": engine_sha256(),
        "audit_id": queue["audit_lineage"]["audit_id"],
        "artifact_set_sha256": queue["audit_lineage"]["artifact_set_sha256"],
        "task_id": "REMEDIATE-REFRESH-MANIFESTS",
        "target_set_digest": sha256_bytes(canonical_json(plan.get("targets"))),
    }
    if binding != expected:
        raise QueueError("exact14 Queue binding drift", error_class="validation", error_code="MANIFEST14_QUEUE_BINDING_DRIFT")
    expected_authorization = {
        "schema_version": "paishu-ceo-agent/exact14-manifest-authorization-v1",
        "approved": True, "plan_id": plan.get("plan_id"),
        "plan_sha256": plan_sha, "queue_binding": binding,
        "target_realpaths": [str(project / row["relative_path"]) for row in plan.get("targets", [])],
    }
    if authorization != expected_authorization:
        raise QueueError("exact14 authorization drift", error_class="validation", error_code="MANIFEST14_AUTHORIZATION_DRIFT")
    wrapper_path = _bound_agent_root(queue) / "scripts/exact_manifest_transaction.py"
    spec = importlib.util.spec_from_file_location("exact14_manifest_preflight", wrapper_path)
    if spec is None or spec.loader is None:
        raise QueueError("exact14 wrapper unavailable", error_class="dependency", error_code="MANIFEST14_WRAPPER_UNAVAILABLE")
    wrapper = importlib.util.module_from_spec(spec); spec.loader.exec_module(wrapper)
    if wrapper.validate_plan(plan) != "ready":
        raise QueueError("exact14 plan drift", error_class="validation", error_code="MANIFEST14_PLAN_DRIFT")


def preflight_handler_argv(
    queue: dict[str, Any], task_id: str, argv: list[str], queue_path: Path | None = None,
) -> None:
    """Fail before claiming when execution authority is unavailable.

    The preflight records no filesystem contents.  It distinguishes a missing
    dependency from a denied executable or unreadable fixed input so a failed
    launch cannot strand a durable Queue lease.
    """
    project = Path(queue["project_root"])
    if not project.is_dir():
        raise QueueError(
            "project root is unavailable",
            error_class="dependency",
            error_code="PROJECT_ROOT_NOT_FOUND",
        )
    if not os.access(project, os.R_OK | os.X_OK):
        raise QueueError(
            "project root is not readable",
            error_class="permission",
            error_code="PROJECT_ROOT_NOT_READABLE",
        )
    executable = Path(argv[0]) if Path(argv[0]).is_absolute() else None
    resolved = str(executable) if executable is not None else shutil.which(argv[0])
    if resolved is None or not Path(resolved).is_file():
        raise QueueError(
            "allowlisted executable is unavailable",
            error_class="dependency",
            error_code="EXECUTABLE_NOT_FOUND",
        )
    if not os.access(resolved, os.X_OK):
        raise QueueError(
            "allowlisted executable is not executable",
            error_class="permission",
            error_code="EXECUTABLE_NOT_ALLOWED",
        )
    record = queue["tasks"][task_id]
    handler = record["definition"].get("handler")
    profile = HANDLER_PREFLIGHTS.get(handler)
    if profile not in HANDLER_PREFLIGHT_PROFILES:
        raise QueueError(
            "allowlisted handler has no fixed preflight profile",
            error_class="dependency",
            error_code="HANDLER_PREFLIGHT_PROFILE_MISSING",
        )
    exact14_handler = handler == "generate-runtime-governance-manifests"
    allowed_script_root = (
        _bound_agent_root(queue)
        if profile == "agent-readonly" or exact14_handler
        else project.resolve(strict=True)
    )
    for item in argv[1:]:
        candidate = Path(item)
        if not candidate.is_absolute():
            continue
        if candidate.suffix in {".py", ".sh", ".mjs"}:
            _fixed_script_preflight(candidate, allowed_script_root)
    if profile == "project-writer-manifests" and not exact14_handler:
        _manifest_writer_preflight(project)
    if exact14_handler:
        if queue_path is None:
            raise QueueError("exact14 Queue path unavailable", error_class="validation", error_code="MANIFEST14_QUEUE_PATH_MISSING")
        _exact14_manifest_preflight(project, queue, queue_path.resolve())
