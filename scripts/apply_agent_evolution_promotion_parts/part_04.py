

def prepare(
    waiting_path: Path,
    waiting_ledger_path: Path,
    output_path: Path,
    *,
    context: ProjectContext | None = None,
) -> dict[str, Any]:
    """Create the unique post-WAITING Rule Governor bundle, never Portable."""
    context = context or derive_context()
    waiting_path = _canonical_file(waiting_path, "Agent waiting bundle")
    waiting_ledger_path = _canonical_file(waiting_ledger_path, "WAITING_APPROVAL ledger")
    output_path = _normalized_absolute(output_path, "outer promotion bundle")
    _canonical_output(output_path, "outer promotion bundle", may_exist=False)
    bundle = _derive_outer_bundle(waiting_path, waiting_ledger_path, context)
    transaction = Path(bundle["transaction_root"])
    if output_path.parent != transaction:
        _fail("OUTPUT_LOCATION_INVALID", "outer promotion bundle must be directly inside its transaction")
    # A second complete derivation is the final zero-output prewrite gate.
    if _derive_outer_bundle(waiting_path, waiting_ledger_path, context) != bundle:
        _fail("PREPARE_INPUT_DRIFT", "prepare inputs changed before output publication")
    payload = _canonical_json(bundle) + b"\n"
    created = _write_bytes_new_atomic(output_path, payload, mode=0o600)
    try:
        first_data, first_identity = _read_checked_state(
            output_path, "created outer promotion bundle", private=True,
        )
        if not (
            created.st_nlink == first_identity.st_nlink == 1
            and _same_identity(created, first_identity)
            and first_data == payload
        ):
            _fail("PREPARE_OUTPUT_IDENTITY_DRIFT", "published outer bundle identity changed")
        confirmed, confirmed_data = load_bundle(
            output_path, context, target_expectation="pre",
        )
        final_data, final_identity = _read_checked_state(
            output_path, "created outer promotion bundle", private=True,
        )
        if not (
            confirmed == bundle
            and confirmed_data == payload
            and final_data == payload
            and final_identity.st_nlink == 1
            and _same_identity(created, final_identity)
        ):
            _fail("PREPARE_POSTCHECK_FAILED", "published outer bundle failed exact post-check")
    except BaseException:
        # Remove only the exact inode and bytes this invocation just created.
        try:
            current_data, current = _read_checked_state(
                output_path, "created outer promotion bundle", private=True,
            )
            if current.st_nlink == 1 and _same_identity(created, current) and current_data == payload:
                output_path.unlink()
                _fsync_directory(output_path.parent)
        except BaseException:
            pass
        raise
    return {
        "ok": True,
        "operation": "prepare",
        "candidate_id": bundle["candidate_id"],
        "bundle_sha256": bundle["bundle_sha256"],
        "target_count": len(bundle["target_bindings"]),
        "target_bindings_digest": bundle["target_bindings_digest"],
        "output": str(output_path),
        "control_artifact_created": True,
        "portable_mutation_performed": False,
        "approval_created": False,
        "receipt_created": False,
    }


def inspect(bundle_path: Path, *, context: ProjectContext | None = None) -> dict[str, Any]:
    context = context or derive_context()
    bundle_path = _canonical_file(bundle_path, "promotion bundle")
    bundle, _data = load_bundle(bundle_path, context, target_expectation="pre")
    return {
        "ok": True,
        "operation": "inspect",
        "candidate_id": bundle["candidate_id"],
        "bundle_sha256": bundle["bundle_sha256"],
        "target_count": len(bundle["target_bindings"]),
        "target_bindings_digest": bundle["target_bindings_digest"],
        "portable_only": True,
        "mutation_performed": False,
        "authorization_is_identity_authentication": False,
        "platform_permission_independent": True,
    }


def apply(
    bundle_path: Path,
    authorization_path: Path,
    receipt_path: Path,
    *,
    context: ProjectContext | None = None,
) -> dict[str, Any]:
    context = context or derive_context()
    bundle_path = _canonical_file(bundle_path, "promotion bundle")
    authorization_path = _canonical_file(authorization_path, "authorization", private=True)
    receipt_path = _normalized_absolute(receipt_path, "receipt")
    with _global_lock(context) as assert_lock:
        receipt_exists = receipt_path.exists() or receipt_path.is_symlink()
        bundle, _bundle_data = load_bundle(
            bundle_path, context,
            target_expectation=None if receipt_exists else "pre",
        )
        _authorization, authorization_data = load_authorization(authorization_path, bundle)
        assert_lock()
        if receipt_exists:
            receipt, _receipt_data = load_receipt(receipt_path)
            _bind_receipt(receipt, receipt_path, bundle, authorization_path, authorization_data)
            if receipt["state"] == "PORTABLE_VERIFIED_AWAITING_A4":
                verify(receipt_path, context=context, acquire_lock=False)
                return {
                    "ok": True, "operation": "apply", "status": "ALREADY_APPLIED",
                    "candidate_id": bundle["candidate_id"], "mutation_performed": False,
                    "state": receipt["state"], "receipt": str(receipt_path),
                }
            _fail("RECOVERY_REQUIRED", "existing non-success receipt requires recover")
        receipt = _prepare(
            context, bundle_path, bundle, authorization_path, authorization_data,
            receipt_path,
        )
        completed = _apply_from_receipt(
            receipt_path, receipt,
            prewrite_check=_make_prewrite_check(
                context, bundle_path, bundle, authorization_path,
                authorization_data, receipt_path, receipt, assert_lock,
            ),
            assert_lock=assert_lock,
        )
        return {
            "ok": True,
            "operation": "apply",
            "status": "APPLIED",
            "candidate_id": bundle["candidate_id"],
            "mutation_performed": True,
            "state": completed["state"],
            "receipt": str(receipt_path),
            "authorization_is_identity_authentication": False,
            "platform_permission_independent": True,
        }


def recover(
    receipt_path: Path,
    authorization_path: Path,
    *,
    context: ProjectContext | None = None,
) -> dict[str, Any]:
    context = context or derive_context()
    receipt_path = _canonical_file(receipt_path, "receipt", private=True)
    authorization_path = _canonical_file(authorization_path, "authorization", private=True)
    with _global_lock(context) as assert_lock:
        receipt, _receipt_data = load_receipt(receipt_path)
        bundle_path = _canonical_file(Path(receipt["bundle_realpath"]), "promotion bundle")
        bundle, _bundle_data = load_bundle(bundle_path, context, target_expectation=None)
        _authorization, authorization_data = load_authorization(authorization_path, bundle)
        _bind_receipt(receipt, receipt_path, bundle, authorization_path, authorization_data)
        if receipt["state"] == "PORTABLE_VERIFIED_AWAITING_A4":
            verify(receipt_path, context=context, acquire_lock=False)
            status = "ALREADY_APPLIED"
        elif receipt["state"] in ACTIVE_STATES:
            receipt = _apply_from_receipt(
                receipt_path, receipt,
                prewrite_check=_make_prewrite_check(
                    context, bundle_path, bundle, authorization_path,
                    authorization_data, receipt_path, receipt, assert_lock,
                ),
                assert_lock=assert_lock,
            )
            status = "RECOVERED"
        elif receipt["state"] == "COMPENSATED":
            verify(receipt_path, context=context, acquire_lock=False)
            status = receipt["state"]
        else:
            status = receipt["state"]
        return {
            "ok": receipt["state"] != "COMPENSATION_BLOCKED",
            "operation": "recover",
            "status": status,
            "candidate_id": receipt["candidate_id"],
            "state": receipt["state"],
            "receipt": str(receipt_path),
            "authorization_is_identity_authentication": False,
            "platform_permission_independent": True,
        }


def verify(
    receipt_path: Path,
    *,
    context: ProjectContext | None = None,
    acquire_lock: bool = True,
) -> dict[str, Any]:
    context = context or derive_context()

    def perform() -> dict[str, Any]:
        receipt, _receipt_data = load_receipt(receipt_path)
        bundle_path = _canonical_file(Path(receipt["bundle_realpath"]), "promotion bundle")
        bundle, _bundle_data = load_bundle(bundle_path, context, target_expectation=None)
        authorization_path = _canonical_file(Path(receipt["authorization_realpath"]), "authorization", private=True)
        _authorization, authorization_data = load_authorization(authorization_path, bundle)
        _bind_receipt(receipt, receipt_path, bundle, authorization_path, authorization_data)
        if receipt["state"] == "PORTABLE_VERIFIED_AWAITING_A4":
            expected = "post"
        elif receipt["state"] == "COMPENSATED":
            expected = "pre"
        elif receipt["state"] == "COMPENSATION_BLOCKED":
            _fail("COMPENSATION_BLOCKED", "receipt records an unresolved third-party drift")
        else:
            _fail("RECOVERY_REQUIRED", "active receipt requires recover before verify")
        if not all(_target_matches(row, expected) for row in receipt["targets"]):
            _fail("RECEIPT_TARGET_DRIFT", "receipt target state no longer matches")
        if expected == "post" and any(
            _is_noop_binding(row)
            and (Path(row["temp_realpath"]).exists() or Path(row["temp_realpath"]).is_symlink())
            for row in receipt["targets"]
        ):
            _fail("TERMINAL_NOOP_TEMP_REMAINS", "terminal receipt retains a bound no-op temp")
        return {
            "ok": True,
            "operation": "verify",
            "candidate_id": receipt["candidate_id"],
            "state": receipt["state"],
            "target_count": len(receipt["targets"]),
            "portable_only": True,
            "live_mutated": False,
            "memory_mutated": False,
            "current_mutated": False,
            "cleanup_mutated": False,
            "arbitrary_argv_executed": False,
            "authorization_is_identity_authentication": False,
            "platform_permission_independent": True,
        }

    receipt_path = _canonical_file(receipt_path, "receipt", private=True)
    if not acquire_lock:
        return perform()
    with _global_lock(context):
        return perform()


def _load_finalization_authorization(
    path: Path,
    *,
    context: ProjectContext,
    receipt: dict[str, Any],
    receipt_data: bytes,
    bundle: dict[str, Any],
    original_authorization_data: bytes,
) -> tuple[dict[str, Any], bytes]:
    data = _read_checked(path, "no-op finalization authorization", private=True)
    value = _require_fields(
        _strict_json(data, "no-op finalization authorization"),
        FINALIZATION_AUTHORIZATION_FIELDS,
        "no-op finalization authorization",
    )
    expected_noops = [
        {
            "temp_realpath": row["temp_realpath"],
            "temp_sha256": row["post_sha256"],
            "target_realpath": row["portable_realpath"],
            "target_post_sha256": row["post_sha256"],
        }
        for row in receipt["targets"] if _is_noop_binding(row)
    ]
    for index, row in enumerate(value.get("exact_noop_temps", [])):
        _require_fields(row, FINALIZATION_TEMP_FIELDS, f"finalization temp {index}")
    waiting = _strict_json(
        _read_checked(Path(bundle["artifacts"]["waiting"]["realpath"]), "historical waiting bundle"),
        "historical waiting bundle",
    )
    historical_promoter = _require_fields(
        waiting.get("external_promoter"), {"realpath", "sha256"}, "historical promoter binding",
    )
    finalizer_hash = _sha_bytes(_read_checked(context.executor, "finalizer executor"))
    exact = (
        value["schema_version"] == FINALIZATION_AUTHORIZATION_SCHEMA
        and value["approved"] is True
        and value["action_class"] == "A3"
        and value["candidate_id"] == receipt["candidate_id"] == bundle["candidate_id"]
        and value["original_bundle_sha256"] == bundle["bundle_sha256"]
        and value["original_authorization_sha256"] == _sha_bytes(original_authorization_data)
        and value["terminal_receipt_sha256"] == _sha_bytes(receipt_data)
        and {
            "realpath": value["historical_executor_realpath"],
            "sha256": value["historical_executor_sha256"],
        } == historical_promoter
        and value["historical_executor_sha256"] == receipt["executor_sha256"] == bundle["executor_sha256"]
        and value["finalizer_executor_sha256"] == finalizer_hash
        and value["exact_noop_temps"] == expected_noops
        and value["portable_only"] is True
        and value["live"] is False
        and value["memory"] is False
        and value["current"] is False
        and value["cleanup"] is False
        and value["exact_transaction_finalization"] is True
        and value["platform_permission_granted_by_approval"] is False
    )
    if not exact or not expected_noops:
        _fail("FINALIZATION_AUTHORIZATION_INVALID", "finalization authorization binding is invalid")
    transaction = Path(bundle["transaction_root"])
    output = _parse_bound_path(value["finalization_receipt_realpath"], "finalization receipt")
    if not _within(path, transaction) or not _within(output, transaction):
        _fail("FINALIZATION_AUTHORIZATION_INVALID", "finalization controls must stay in the original transaction")
    return value, data


def _validate_finalization_receipt(
    path: Path,
    value: dict[str, Any],
    *,
    authorization_data: bytes,
    terminal_receipt_data: bytes,
    executor_sha256: str,
    expected_paths: list[str],
) -> None:
    _require_fields(value, FINALIZATION_RECEIPT_FIELDS, "no-op finalization receipt")
    body = {key: item for key, item in value.items() if key != "receipt_body_sha256"}
    if not (
        value["schema_version"] == FINALIZATION_RECEIPT_SCHEMA
        and value["state"] == "FINALIZED"
        and value["authorization_sha256"] == _sha_bytes(authorization_data)
        and value["terminal_receipt_sha256"] == _sha_bytes(terminal_receipt_data)
        and value["finalizer_executor_sha256"] == executor_sha256
        and value["finalized_temp_realpaths"] == expected_paths
        and value["portable_mutated"] is False
        and value["live_mutated"] is False
        and value["memory_mutated"] is False
        and value["current_mutated"] is False
        and value["cleanup_mutated"] is False
        and value["arbitrary_argv_executed"] is False
        and isinstance(value["created_at"], str)
        and value["receipt_body_sha256"] == _sha_bytes(_canonical_json(body))
    ):
        _fail("FINALIZATION_RECEIPT_INVALID", "no-op finalization receipt is invalid")
    _canonical_file(path, "no-op finalization receipt", private=True)


def finalize_terminal_noop_temps(
    receipt_path: Path,
    original_authorization_path: Path,
    finalization_authorization_path: Path,
    *,
    context: ProjectContext | None = None,
) -> dict[str, Any]:
    """Finalize exact no-op temps from one historical terminal transaction."""
    context = context or derive_context()
    receipt_path = _canonical_file(receipt_path, "terminal promotion receipt", private=True)
    original_authorization_path = _canonical_file(
        original_authorization_path, "original promotion authorization", private=True,
    )
    finalization_authorization_path = _canonical_file(
        finalization_authorization_path, "no-op finalization authorization", private=True,
    )
    finalization_hint = _require_fields(
        _strict_json(
            _read_checked(
                finalization_authorization_path,
                "no-op finalization authorization",
                private=True,
            ),
            "no-op finalization authorization",
        ),
        FINALIZATION_AUTHORIZATION_FIELDS,
        "no-op finalization authorization",
    )

    def full_preflight() -> tuple[dict[str, Any], dict[str, Any], bytes, dict[str, Any], bytes, dict[str, Any], bytes]:
        receipt, receipt_data = load_receipt(receipt_path)
        if receipt["state"] != "PORTABLE_VERIFIED_AWAITING_A4" or receipt["failure"] is not None:
            _fail("FINALIZATION_RECEIPT_NOT_TERMINAL", "source promotion receipt is not terminal success")
        bundle_path = _canonical_file(Path(receipt["bundle_realpath"]), "historical promotion bundle")
        bundle, _bundle_data = load_bundle(
            bundle_path, context, target_expectation=None,
            historical_executor_realpath=finalization_hint["historical_executor_realpath"],
            historical_executor_sha256=receipt["executor_sha256"],
        )
        _original_authorization, original_authorization_data = load_authorization(
            original_authorization_path, bundle,
        )
        if receipt["authorization_realpath"] != str(original_authorization_path):
            _fail("FINALIZATION_ORIGINAL_AUTH_MISMATCH", "receipt does not bind the supplied original authorization")
        _bind_receipt(
            receipt, receipt_path, bundle,
            original_authorization_path, original_authorization_data,
        )
        if not all(row["phase"] == "APPLIED" and _target_matches(row, "post") for row in receipt["targets"]):
            _fail("FINALIZATION_TARGET_DRIFT", "terminal target post-state drifted")
        finalization, finalization_data = _load_finalization_authorization(
            finalization_authorization_path,
            context=context,
            receipt=receipt,
            receipt_data=receipt_data,
            bundle=bundle,
            original_authorization_data=original_authorization_data,
        )
        return receipt, bundle, receipt_data, finalization, finalization_data, _original_authorization, original_authorization_data

    with _global_lock(context) as assert_lock:
        receipt, bundle, receipt_data, finalization, finalization_data, _original, _original_data = full_preflight()
        output = Path(finalization["finalization_receipt_realpath"])
        expected_paths = [row["temp_realpath"] for row in receipt["targets"] if _is_noop_binding(row)]
        if output.exists() or output.is_symlink():
            existing = _strict_json(_read_checked(output, "no-op finalization receipt", private=True), "no-op finalization receipt")
            _validate_finalization_receipt(
                output, existing,
                authorization_data=finalization_data,
                terminal_receipt_data=receipt_data,
                executor_sha256=finalization["finalizer_executor_sha256"],
                expected_paths=expected_paths,
            )
            if any(Path(path).exists() or Path(path).is_symlink() for path in expected_paths):
                _fail("FINALIZATION_POSTCHECK_FAILED", "finalization receipt exists but a bound temp remains")
            return {
                "ok": True, "operation": "finalize-terminal-noop-temps",
                "status": "ALREADY_FINALIZED", "candidate_id": receipt["candidate_id"],
                "finalized_temp_count": len(expected_paths), "mutation_performed": False,
                "receipt": str(output),
            }

        # All-target preflight before first unlink.  Missing entries are valid
        # only for crash recovery/idempotency; present entries must be exact.
        for row in receipt["targets"]:
            if _is_noop_binding(row):
                temp = Path(row["temp_realpath"])
                if temp.exists() or temp.is_symlink():
                    _validated_candidate_temp(row)
                    if not _target_matches(row, "post"):
                        _fail("FINALIZATION_TARGET_DRIFT", "no-op target post-state drifted")
        removed = 0
        for expected_path in expected_paths:
            assert_lock()
            fresh_receipt, fresh_bundle, fresh_receipt_data, fresh_auth, fresh_auth_data, _old, _old_data = full_preflight()
            if (
                fresh_bundle != bundle or fresh_receipt != receipt
                or fresh_receipt_data != receipt_data or fresh_auth != finalization
                or fresh_auth_data != finalization_data
            ):
                _fail("FINALIZATION_CONTROL_DRIFT", "finalization controls drifted before unlink")
            row = next(item for item in fresh_receipt["targets"] if item["temp_realpath"] == expected_path)
            removed += int(_consume_bound_noop_temp(row, allow_absent=True))
        assert_lock()
        fresh_receipt, fresh_bundle, fresh_receipt_data, fresh_auth, fresh_auth_data, _old, _old_data = full_preflight()
        if (
            fresh_bundle != bundle or fresh_receipt != receipt
            or fresh_receipt_data != receipt_data or fresh_auth != finalization
            or fresh_auth_data != finalization_data
            or any(Path(path).exists() or Path(path).is_symlink() for path in expected_paths)
        ):
            _fail("FINALIZATION_POSTCHECK_FAILED", "finalization post-state is incomplete")
        result_receipt = {
            "schema_version": FINALIZATION_RECEIPT_SCHEMA,
            "candidate_id": receipt["candidate_id"],
            "state": "FINALIZED",
            "authorization_sha256": _sha_bytes(finalization_data),
            "terminal_receipt_sha256": _sha_bytes(receipt_data),
            "finalizer_executor_sha256": finalization["finalizer_executor_sha256"],
            "finalized_temp_realpaths": expected_paths,
            "portable_mutated": False,
            "live_mutated": False,
            "memory_mutated": False,
            "current_mutated": False,
            "cleanup_mutated": False,
            "arbitrary_argv_executed": False,
            "created_at": _utc_now(),
            "receipt_body_sha256": "",
        }
        _write_json_new_atomic(output, result_receipt)
        return {
            "ok": True, "operation": "finalize-terminal-noop-temps",
            "status": "FINALIZED", "candidate_id": receipt["candidate_id"],
            "finalized_temp_count": len(expected_paths),
            "removed_temp_count": removed, "mutation_performed": removed > 0,
            "receipt": str(output),
        }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare_parser = commands.add_parser(
        "prepare", help="derive the unique post-WAITING Rule Governor bundle",
    )
    prepare_parser.add_argument("--waiting", type=Path, required=True)
    prepare_parser.add_argument("--waiting-ledger", type=Path, required=True)
    prepare_parser.add_argument("--output", type=Path, required=True)
    inspect_parser = commands.add_parser("inspect", help="strict read-only bundle inspection")
    inspect_parser.add_argument("--bundle", type=Path, required=True)
    apply_parser = commands.add_parser("apply", help="apply an exact Portable-only A3 promotion")
    apply_parser.add_argument("--bundle", type=Path, required=True)
    apply_parser.add_argument("--authorization", type=Path, required=True)
    apply_parser.add_argument("--receipt", type=Path, required=True)
    recover_parser = commands.add_parser("recover", help="recover a PREPARED/APPLYING transaction")
    recover_parser.add_argument("--receipt", type=Path, required=True)
    recover_parser.add_argument("--authorization", type=Path, required=True)
    verify_parser = commands.add_parser("verify", help="verify receipt and fixed post-state invariants")
    verify_parser.add_argument("--receipt", type=Path, required=True)
    finalize_parser = commands.add_parser(
        "finalize-terminal-noop-temps",
        help="finalize exact receipt-bound no-op temps from one terminal transaction",
    )
    finalize_parser.add_argument("--receipt", type=Path, required=True)
    finalize_parser.add_argument("--original-authorization", type=Path, required=True)
    finalize_parser.add_argument("--finalization-authorization", type=Path, required=True)
    for name in ("create-inspect", "create-apply", "create-verify"):
        create_parser = commands.add_parser(name, help="independent Root create-only transaction")
        for flag in ("project-root", "bundle", "bundle-sha256"):
            create_parser.add_argument("--" + flag, required=True)
        for flag in ("authorization", "authorization-sha256", "receipt"):
            create_parser.add_argument("--" + flag, required=name != "create-inspect")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command in ("create-inspect", "create-apply", "create-verify"):
        import agent_asset_create_promotion
        forwarded = [args.command, "--project-root", args.project_root,
                     "--bundle", args.bundle, "--bundle-sha256", args.bundle_sha256]
        for flag in ("authorization", "authorization_sha256", "receipt"):
            value = getattr(args, flag)
            if value is not None:
                forwarded.extend(["--" + flag.replace("_", "-"), value])
        return agent_asset_create_promotion.main(forwarded)
    try:
        if args.command == "prepare":
            result = prepare(args.waiting, args.waiting_ledger, args.output)
        elif args.command == "inspect":
            result = inspect(args.bundle)
        elif args.command == "apply":
            result = apply(args.bundle, args.authorization, args.receipt)
        elif args.command == "recover":
            result = recover(args.receipt, args.authorization)
        elif args.command == "finalize-terminal-noop-temps":
            result = finalize_terminal_noop_temps(
                args.receipt,
                args.original_authorization,
                args.finalization_authorization,
            )
        else:
            result = verify(args.receipt)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0 if result.get("ok") else 2
    except KeyboardInterrupt:
        print(json.dumps({"ok": False, "error_code": "INTERRUPTED"}), file=sys.stderr)
        return 130
    except PromotionError as exc:
        print(json.dumps({"ok": False, "error_code": exc.code, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    except OSError:
        print(json.dumps({"ok": False, "error_code": "FILESYSTEM_ERROR"}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
