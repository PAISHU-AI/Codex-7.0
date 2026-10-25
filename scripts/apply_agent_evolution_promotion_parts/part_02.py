

def _validate_waiting_chain(
    context: ProjectContext,
    candidate_id: str,
    outer_artifacts: dict[str, Any],
    outer_payloads: dict[str, Any],
    targets: list[dict[str, Any]],
    validation_set_id: str,
    validation_set_sha256: str,
    promoter_binding: dict[str, str] | None = None,
) -> None:
    waiting = _require_fields(
        outer_payloads["waiting"], WAITING_BUNDLE_FIELDS, "Agent waiting bundle",
    )
    if waiting["schema_version"] != WAITING_BUNDLE_SCHEMA:
        _fail("WAITING_BUNDLE_SCHEMA_MISMATCH", "waiting artifact schema mismatch")
    transaction = _parse_bound_path(waiting["transaction_root_realpath"], "waiting transaction root")
    _canonical_directory(transaction, "waiting transaction root")
    if not (
        waiting["candidate_id"] == candidate_id
        and waiting["project_root_realpath"] == str(context.project_root)
        and transaction == context.evolution_root / candidate_id
        and transaction == Path(outer_artifacts["waiting"]["realpath"]).parent
        and waiting["portable_agent_root_realpath"] == str(context.portable_agent_root)
    ):
        _fail("WAITING_BUNDLE_ROOT_MISMATCH", "waiting bundle root binding mismatch")
    promoter = _require_fields(
        waiting["external_promoter"], {"realpath", "sha256"}, "external_promoter",
    )
    expected_promoter = promoter_binding or {
        "realpath": str(context.executor),
        "sha256": _sha_bytes(_read_checked(context.executor, "executor")),
    }
    executor_hash = expected_promoter["sha256"]
    if promoter != expected_promoter:
        _fail("WAITING_PROMOTER_MISMATCH", "waiting bundle external promoter mismatch")
    if not (
        waiting["portable_only"] is True
        and waiting["live_authorized"] is False
        and waiting["memory_authorized"] is False
        and waiting["current_authorized"] is False
        and waiting["cleanup_authorized"] is False
        and waiting["sensitive_data_included"] is False
        and waiting["raw_session_content_included"] is False
    ):
        _fail("WAITING_SCOPE_INVALID", "waiting bundle scope or privacy boundary is invalid")
    validation = _require_fields(
        waiting["validation_set"], {"id", "sha256"}, "waiting validation_set",
    )
    if validation != {"id": validation_set_id, "sha256": validation_set_sha256}:
        _fail("WAITING_VALIDATION_MISMATCH", "waiting validation set mismatch")

    waiting_targets = waiting["target_bindings"]
    if not isinstance(waiting_targets, list) or not waiting_targets:
        _fail("WAITING_TARGETS_INVALID", "waiting bundle target bindings are invalid")
    for index, row in enumerate(waiting_targets):
        _require_fields(row, WAITING_TARGET_FIELDS, f"waiting target binding {index}")
    expected_waiting_targets = [
        {field: row[field] for field in WAITING_TARGET_FIELDS} for row in targets
    ]
    if waiting_targets != expected_waiting_targets:
        _fail("WAITING_TARGETS_MISMATCH", "post-WAITING targets differ from the Agent waiting bundle")
    waiting_digest = _sha_bytes(_canonical_json(waiting_targets))
    if waiting["target_bindings_digest"] != waiting_digest:
        _fail("WAITING_TARGET_DIGEST_MISMATCH", "Agent waiting target digest mismatch")

    inner_artifacts = waiting["artifacts"]
    if not isinstance(inner_artifacts, dict) or set(inner_artifacts) != set(WAITING_ARTIFACT_NAMES):
        _fail("WAITING_ARTIFACT_SET_INVALID", "waiting bundle artifact set is invalid")
    inner_payloads: dict[str, Any] = {}
    inner_paths: set[Path] = set()
    for name in WAITING_ARTIFACT_NAMES:
        binding = _require_fields(inner_artifacts[name], ARTIFACT_FIELDS, f"waiting artifact {name}")
        path = _parse_bound_path(binding["realpath"], f"waiting artifact {name}")
        _canonical_file(path, f"waiting artifact {name}")
        if not _within(path, transaction) or path in inner_paths or not _is_sha(binding["sha256"]):
            _fail("WAITING_ARTIFACT_PATH_INVALID", "waiting artifacts must be unique transaction files")
        data = _read_checked(path, f"waiting artifact {name}")
        if _sha_bytes(data) != binding["sha256"]:
            _fail("WAITING_ARTIFACT_DRIFT", f"waiting artifact {name} drift")
        inner_payloads[name] = _strict_json(data, f"waiting artifact {name}")
        inner_paths.add(path)
    for inner_name, outer_name in {
        "promotion_plan": "plan",
        "candidate_manifest": "candidate",
        "evaluation_manifest": "evaluation",
    }.items():
        if inner_artifacts[inner_name] != outer_artifacts[outer_name]:
            _fail("WAITING_OUTER_ARTIFACT_MISMATCH", f"{inner_name} differs across the two phases")

    source_ledger = _validate_candidate_ledger(
        inner_payloads["source_ledger"], candidate_id, "SHADOW_PASS", "source ledger",
    )
    waiting_ledger = _validate_candidate_ledger(
        outer_payloads["waiting_ledger"], candidate_id, "WAITING_APPROVAL", "waiting ledger",
    )
    unchanged_ledger_fields = CANDIDATE_LEDGER_FIELDS - {"state", "promotion", "history"}
    if any(source_ledger[field] != waiting_ledger[field] for field in unchanged_ledger_fields):
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "waiting ledger drifted from its SHADOW_PASS source")
    if len(waiting_ledger["history"]) != len(source_ledger["history"]) + 1:
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "waiting ledger history is not one exact transition")
    if waiting_ledger["history"][:-1] != source_ledger["history"]:
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "waiting ledger history prefix drifted")
    final_history = waiting_ledger["history"][-1]
    if not (
        final_history["from"] == "SHADOW_PASS"
        and final_history["to"] == "WAITING_APPROVAL"
        and final_history["actor"] == "paishu-ceo-agent"
        and final_history["evidence_hash"] == outer_artifacts["waiting"]["sha256"]
    ):
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "waiting ledger final transition is invalid")

    evaluation_manifest = _require_fields(
        inner_payloads["evaluation_manifest"], EVALUATION_MANIFEST_FIELDS,
        "evaluation manifest",
    )
    if not (
        evaluation_manifest["schema_version"] == "paishu-ceo-agent/evolution-evaluation-manifest-v1"
        and evaluation_manifest["candidate_id"] == candidate_id
        and evaluation_manifest["evaluation_id"] == validation_set_id
        and evaluation_manifest["parent_run_id"] == source_ledger["parent_run_id"]
        and evaluation_manifest["review_round"] == "R4"
        and evaluation_manifest["mode"] == "EVOLVE_AGENT"
        and evaluation_manifest["frozen_before_staging"] is True
        and evaluation_manifest["evaluator_owner"] == "rule-governor"
        and evaluation_manifest["supersedes_validation_set_gap_round"] == "R3"
        and _is_sha(evaluation_manifest["rejection_record_sha256"])
        and evaluation_manifest["stop_condition"] == "WAITING_APPROVAL or BLOCKED"
        and evaluation_manifest["sensitive_data_included"] is False
        and evaluation_manifest["raw_session_content_included"] is False
        and all(evaluation_manifest[field] is False for field in (
            "candidate_may_apply", "candidate_may_edit_evaluator",
            "candidate_may_edit_protected_test", "candidate_may_mutate_portable",
            "candidate_may_mutate_live", "candidate_may_mutate_memory",
            "candidate_may_mutate_current", "candidate_may_mutate_catalog_or_handlers",
        ))
    ):
        _fail("WAITING_READINESS_INVALID", "evaluation manifest identity or frozen scope is invalid")
    rejection_relative = _safe_relative(evaluation_manifest["rejection_record"])
    rejection_path = _canonical_file(
        transaction / PurePosixPath(rejection_relative), "R3 rejection record",
    )
    if (
        not _within(rejection_path, transaction)
        or _sha_bytes(_read_checked(rejection_path, "R3 rejection record"))
        != evaluation_manifest["rejection_record_sha256"]
    ):
        _fail("WAITING_VALIDATION_MISMATCH", "R3 rejection record binding mismatch")

    baseline = _require_fields(
        evaluation_manifest["baseline"], EVALUATION_BASELINE_FIELDS,
        "evaluation baseline",
    )
    baseline_source_relative = _safe_relative(baseline["source"])
    baseline_report_relative = _safe_relative(baseline["report"])
    baseline_source = _canonical_directory(
        transaction / PurePosixPath(baseline_source_relative), "evaluation baseline source",
    )
    baseline_report = _canonical_file(
        transaction / PurePosixPath(baseline_report_relative), "evaluation baseline report",
    )
    if not _within(baseline_source, transaction) or not _within(baseline_report, transaction):
        _fail("WAITING_VALIDATION_MISMATCH", "evaluation baseline escapes transaction")
    if not all(_is_sha(baseline[field]) for field in (
        "report_sha256", "engine_sha256", "contract_sha256", "protected_test_sha256",
    )):
        _fail("WAITING_VALIDATION_MISMATCH", "evaluation baseline hash is invalid")
    if _sha_bytes(_read_checked(baseline_report, "evaluation baseline report")) != baseline["report_sha256"]:
        _fail("WAITING_VALIDATION_MISMATCH", "evaluation baseline report drift")
    if not (
        isinstance(baseline["passed"], int) and not isinstance(baseline["passed"], bool)
        and isinstance(baseline["total"], int) and not isinstance(baseline["total"], bool)
        and 0 <= baseline["passed"] <= baseline["total"]
        and baseline["total"] > 0
        and _finite_number(baseline["score"])
        and abs(baseline["score"] - baseline["passed"] / baseline["total"]) < 1e-12
    ):
        _fail("WAITING_VALIDATION_MISMATCH", "evaluation baseline score is invalid")

    interface = _require_fields(
        evaluation_manifest["interface_contract"], EVALUATION_INTERFACE_FIELDS,
        "evaluation interface contract",
    )
    if interface != {
        "agent_pre_waiting_schema": WAITING_BUNDLE_SCHEMA,
        "project_post_waiting_schema": BUNDLE_SCHEMA,
        "compatibility_alias_allowed": False,
        "validation_set_id_source": "evaluation_manifest.evaluation_id",
        "validation_set_sha256_source": "evaluation_manifest.frozen_cases.sha256",
        "external_promoter_project_relative_path": "scripts/apply_agent_evolution_promotion.py",
        "agent_validator_is_sufficient_authority": False,
        "platform_permission_is_separate": True,
    }:
        _fail("WAITING_VALIDATION_MISMATCH", "R4 two-phase interface contract mismatch")
    scoring = _require_fields(
        evaluation_manifest["scoring"], EVALUATION_SCORING_FIELDS,
        "evaluation scoring",
    )
    if not (
        _finite_number(scoring["required_candidate_score"])
        and _finite_number(scoring["minimum_effect"])
        and scoring["minimum_effect"] > 0
        and scoring["required_candidate_score"] - baseline["score"] > scoring["minimum_effect"]
        and scoring["critical_failure_added"] is False
        and scoring["protected_metric_regressed"] is False
        and source_ledger["evaluation"]["baseline_hash"] == baseline["report_sha256"]
        and source_ledger["evaluation"]["baseline_score"] == baseline["score"]
        and source_ledger["evaluation"]["candidate_score"] == scoring["required_candidate_score"]
        and source_ledger["evaluation"]["minimum_effect"] == scoring["minimum_effect"]
    ):
        _fail("WAITING_VALIDATION_MISMATCH", "R4 scoring chain mismatch")
    frozen_hashes: dict[str, str] = {}
    frozen_paths: set[Path] = set()
    for field, label in (("frozen_cases", "frozen cases"), ("frozen_evaluator", "frozen evaluator")):
        binding = _require_fields(evaluation_manifest[field], {"path", "sha256"}, label)
        relative = _safe_relative(binding["path"])
        path = _canonical_file(transaction / PurePosixPath(relative), label)
        if not _within(path, transaction) or path in frozen_paths or not _is_sha(binding["sha256"]):
            _fail("WAITING_VALIDATION_MISMATCH", f"{label} binding is invalid")
        if _sha_bytes(_read_checked(path, label)) != binding["sha256"]:
            _fail("WAITING_VALIDATION_MISMATCH", f"{label} raw hash drift")
        frozen_paths.add(path)
        frozen_hashes[field] = binding["sha256"]
    if frozen_hashes["frozen_cases"] != validation_set_sha256:
        _fail("WAITING_VALIDATION_MISMATCH", "validation_set sha does not match frozen cases")
    evaluation_hash = inner_artifacts["evaluation_manifest"]["sha256"]
    if source_ledger["evaluation"]["manifest_hash"] != evaluation_hash:
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "source ledger evaluation hash mismatch")
    product_targets = source_ledger["proposal"]["relative_targets"]
    integration_targets = source_ledger["proposal"]["independent_integration_targets"]
    if (
        evaluation_manifest["candidate_product_targets"] != product_targets
        or evaluation_manifest["independent_integration_targets"] != integration_targets
    ):
        _fail("WAITING_TARGETS_MISMATCH", "evaluation target set mismatch")

    manifest = _require_fields(
        inner_payloads["candidate_manifest"], CANDIDATE_MANIFEST_FIELDS,
        "candidate manifest",
    )
    candidate_root = _parse_bound_path(manifest["candidate_root_realpath"], "candidate staging root")
    integration_root = _parse_bound_path(manifest["integration_root_realpath"], "integration staging root")
    _canonical_directory(candidate_root, "candidate staging root")
    _canonical_directory(integration_root, "integration staging root")
    if (
        candidate_root != transaction / "staging/paishu-ceo-agent"
        or integration_root != transaction / "integration-staging/paishu-ceo-agent"
    ):
        _fail("SOURCE_ROOT_INVALID", "candidate manifest source roots are not the exact governed roots")
    proposal_rows = _manifest_target_rows(manifest["proposal_targets"], "manifest proposal targets")
    integration_rows = _manifest_target_rows(manifest["integration_targets"], "manifest integration targets")
    if [row["relative_target"] for row in proposal_rows] != product_targets:
        _fail("CANDIDATE_TARGET_BINDING_MISMATCH", "candidate manifest product targets mismatch")
    if [row["relative_target"] for row in integration_rows] != integration_targets:
        _fail("INTEGRATION_TARGET_BINDING_MISMATCH", "candidate manifest integration targets mismatch")
    expected_pairs = [("candidate", path) for path in product_targets] + [
        ("rule-governor-integration", path) for path in integration_targets
    ]
    actual_pairs = [(row["owner"], row["relative_target"]) for row in waiting_targets]
    if actual_pairs != expected_pairs:
        _fail("WAITING_TARGETS_MISMATCH", "target set or owner order differs from the source ledger")
    manifest_post = {
        ("candidate", row["relative_target"]): row["post_sha256"] for row in proposal_rows
    }
    manifest_post.update({
        ("rule-governor-integration", row["relative_target"]): row["post_sha256"]
        for row in integration_rows
    })
    for row in waiting_targets:
        root = candidate_root if row["owner"] == "candidate" else integration_root
        expected_source = root / PurePosixPath(row["relative_target"])
        if Path(row["candidate_source_realpath"]) != expected_source:
            _fail("SOURCE_ROOT_INVALID", "candidate source is not exact owner root plus relative_target")
        if manifest_post.get((row["owner"], row["relative_target"])) != row["post_sha256"]:
            _fail("CANDIDATE_TARGET_BINDING_MISMATCH", "candidate manifest post hash mismatch")
    data_paths = {
        Path(row["portable_realpath"]) for row in waiting_targets
    } | {
        Path(row["candidate_source_realpath"]) for row in waiting_targets
    }
    control_paths = {
        Path(binding["realpath"]) for binding in outer_artifacts.values()
    } | inner_paths | frozen_paths | {rejection_path, baseline_report}
    if data_paths.intersection(control_paths):
        _fail("CONTROL_TARGET_OVERLAP", "control or evidence file overlaps a source or Portable target")
    candidate_hash_rows = [
        {"owner": row["owner"], "relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
        for row in waiting_targets
    ]
    candidate_hash = _sha_bytes(_canonical_json(candidate_hash_rows))
    if not (
        manifest["schema_version"] == CANDIDATE_MANIFEST_SCHEMA
        and manifest["candidate_id"] == candidate_id
        and manifest["source_ledger_sha256"] == inner_artifacts["source_ledger"]["sha256"]
        and manifest["evaluation_manifest_sha256"] == evaluation_hash
        and manifest["candidate_hash"] == candidate_hash
        and manifest["target_bindings_digest"] == waiting_digest
        and manifest["sensitive_data_included"] is False
        and manifest["raw_session_content_included"] is False
        and source_ledger["evaluation"]["candidate_hash"] == candidate_hash
    ):
        _fail("CANDIDATE_TARGET_BINDING_MISMATCH", "candidate manifest digest chain mismatch")

    plan = _require_fields(inner_payloads["promotion_plan"], PROMOTION_PLAN_FIELDS, "promotion plan")
    if not (
        plan["schema_version"] == PROMOTION_PLAN_SCHEMA
        and plan["candidate_id"] == candidate_id
        and plan["source_ledger_sha256"] == inner_artifacts["source_ledger"]["sha256"]
        and plan["candidate_manifest_sha256"] == inner_artifacts["candidate_manifest"]["sha256"]
        and plan["evaluation_manifest_sha256"] == evaluation_hash
        and plan["candidate_hash"] == candidate_hash
        and plan["target_bindings_digest"] == waiting_digest
        and plan["target_bindings"] == waiting_targets
        and plan["action_class"] == "A3"
        and plan["portable_first"] is True
        and plan["external_promoter_required"] is True
        and plan["approval_granted"] is False
        and plan["mutation_authority"] is False
        and plan["live_sync_authorized"] is False
        and plan["memory_write_authorized"] is False
        and plan["current_rebuild_authorized"] is False
        and plan["cleanup_authorized"] is False
        and plan["compensation_scope"] == "exact-temporary-preimages-only"
        and plan["sensitive_data_included"] is False
        and plan["raw_session_content_included"] is False
    ):
        _fail("WAITING_READINESS_INVALID", "promotion plan binding or scope mismatch")

    packet = _require_fields(inner_payloads["waiting_packet"], WAITING_PACKET_FIELDS, "waiting packet")
    if not (
        packet["schema_version"] == WAITING_PACKET_SCHEMA
        and packet["candidate_id"] == candidate_id
        and packet["state"] == "WAITING_APPROVAL"
        and packet["source_ledger_sha256"] == inner_artifacts["source_ledger"]["sha256"]
        and packet["promotion_plan_sha256"] == inner_artifacts["promotion_plan"]["sha256"]
        and packet["candidate_manifest_sha256"] == inner_artifacts["candidate_manifest"]["sha256"]
        and packet["evaluation_manifest_sha256"] == evaluation_hash
        and packet["candidate_hash"] == candidate_hash
        and packet["target_bindings_digest"] == waiting_digest
        and packet["reviewer_required"] == "rule-governor"
        and packet["action_class"] == "A3"
        and packet["external_promoter_required"] is True
        and all(packet[field] is False for field in (
            "approval_granted", "mutation_authority", "self_promotion",
            "portable_mutated", "live_mutated", "memories_mutated",
            "current_mutated", "cleanup_authorized",
            "sensitive_data_included", "raw_session_content_included",
        ))
    ):
        _fail("WAITING_READINESS_INVALID", "waiting packet binding or scope mismatch")

    expected_promotion = {
        "bundle_schema": WAITING_BUNDLE_SCHEMA,
        "bundle_sha256": outer_artifacts["waiting"]["sha256"],
        "promotion_plan_sha256": inner_artifacts["promotion_plan"]["sha256"],
        "candidate_manifest_sha256": inner_artifacts["candidate_manifest"]["sha256"],
        "evaluation_manifest_sha256": evaluation_hash,
        "candidate_hash": candidate_hash,
        "target_bindings_digest": waiting_digest,
        "external_promoter_sha256": executor_hash,
        "approval_required": True,
        "approved": False,
        "mutation_authority": False,
        "external_promoter_required": True,
    }
    if waiting_ledger["promotion"] != expected_promotion:
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "waiting ledger does not bind exact R4 readiness")


def _cross_validate_artifacts(
    context: ProjectContext,
    candidate_id: str,
    artifacts: dict[str, Any],
    payloads: dict[str, Any],
    targets: list[dict[str, Any]],
    validation_set_id: str,
    validation_set_sha256: str,
    promoter_binding: dict[str, str] | None = None,
) -> None:
    for name, value in payloads.items():
        if not isinstance(value, dict):
            _fail("ARTIFACT_CONTENT_INVALID", f"artifact {name} must contain a JSON object")
        if value.get("candidate_id") != candidate_id:
            _fail("ARTIFACT_CANDIDATE_MISMATCH", f"artifact {name} candidate_id mismatch")
    _validate_waiting_chain(
        context, candidate_id, artifacts, payloads, targets,
        validation_set_id, validation_set_sha256, promoter_binding,
    )


def load_bundle(
    bundle_path: Path,
    context: ProjectContext,
    *,
    target_expectation: str | None,
    historical_executor_realpath: str | None = None,
    historical_executor_sha256: str | None = None,
) -> tuple[dict[str, Any], bytes]:
    data = _read_checked(bundle_path, "promotion bundle")
    value = _require_fields(_strict_json(data, "promotion bundle"), BUNDLE_FIELDS, "promotion bundle")
    if value["schema_version"] != BUNDLE_SCHEMA:
        _fail("BUNDLE_SCHEMA_MISMATCH", "promotion bundle schema mismatch")
    candidate_id = value["candidate_id"]
    if not isinstance(candidate_id, str) or not IDENTIFIER.fullmatch(candidate_id):
        _fail("CANDIDATE_ID_INVALID", "candidate_id is invalid")
    transaction = _parse_bound_path(value["transaction_root"], "transaction root")
    _canonical_directory(transaction, "transaction root")
    if transaction != context.evolution_root / candidate_id:
        _fail("TRANSACTION_ROOT_MISMATCH", "transaction root is not the current candidate root")
    portable = _parse_bound_path(value["portable_agent_root"], "Portable Agent root")
    if portable != context.portable_agent_root:
        _fail("PORTABLE_ROOT_MISMATCH", "bundle does not bind the canonical Portable Agent root")
    if not _within(bundle_path, transaction):
        _fail("BUNDLE_LOCATION_INVALID", "bundle must be inside its transaction root")
    executor_path = (
        _parse_bound_path(historical_executor_realpath, "historical executor")
        if historical_executor_realpath is not None else context.executor
    )
    executor_hash = historical_executor_sha256 or _sha_bytes(_read_checked(context.executor, "executor"))
    if not _is_sha(executor_hash):
        _fail("EXECUTOR_HASH_MISMATCH", "historical executor hash is invalid")
    if value["executor_sha256"] != executor_hash:
        _fail("EXECUTOR_HASH_MISMATCH", "bundle executor hash mismatch")
    if not (
        value["portable_only"] is True and value["live"] is False
        and value["memory"] is False and value["current"] is False
    ):
        _fail("BUNDLE_SCOPE_INVALID", "bundle must be Portable-only and deny Live/Memory/Current")
    if not isinstance(value["validation_set_id"], str) or not IDENTIFIER.fullmatch(value["validation_set_id"]):
        _fail("VALIDATION_SET_INVALID", "validation_set_id is invalid")
    if not _is_sha(value["validation_set_sha256"]):
        _fail("VALIDATION_SET_INVALID", "validation_set_sha256 is invalid")

    targets = value["target_bindings"]
    if not isinstance(targets, list) or not targets:
        _fail("TARGET_SET_INVALID", "target_bindings must be a non-empty list")
    relative_order: list[str] = []
    target_paths: set[Path] = set()
    source_paths: set[Path] = set()
    owner_roots: dict[str, Path] = {}
    for index, raw in enumerate(targets):
        row = _require_fields(raw, TARGET_FIELDS, f"target binding {index}")
        if row["owner"] not in OWNERS:
            _fail("TARGET_OWNER_INVALID", "target binding owner is invalid")
        relative = _safe_relative(row["relative_target"])
        relative_order.append(relative)
        portable_path = _parse_bound_path(row["portable_realpath"], "Portable target")
        expected = context.portable_agent_root / PurePosixPath(relative)
        if portable_path != expected:
            _fail("TARGET_PATH_MISMATCH", "Portable target does not match relative_target")
        _canonical_file(portable_path, "Portable target")
        source = _parse_bound_path(row["candidate_source_realpath"], "candidate source")
        _canonical_file(source, "candidate source")
        if not _within(source, transaction):
            _fail("SOURCE_OUTSIDE_TRANSACTION", "candidate source must be inside the current transaction")
        folded = {part.casefold() for part in source.relative_to(transaction).parts}
        if folded & FORBIDDEN_SOURCE_PARTS or any(part.startswith("baseline-") for part in folded):
            _fail("SOURCE_AUTHORITY_FORBIDDEN", "baseline, Current, archive, or old staging cannot be a source authority")
        source_root = source
        for _part in PurePosixPath(relative).parts:
            source_root = source_root.parent
        if source != source_root / PurePosixPath(relative) or source_root.name != "paishu-ceo-agent":
            _fail("SOURCE_ROOT_INVALID", "candidate source must equal owner root plus relative_target")
        if row["owner"] == "candidate":
            if not source_root.parent.name.startswith("staging") or source_root.parent.name == "integration-staging":
                _fail("SOURCE_ROOT_INVALID", "candidate owner must use its current staging root")
        elif source_root.parent.name != "integration-staging":
            _fail("SOURCE_ROOT_INVALID", "Rule Governor integration must use integration-staging")
        previous_root = owner_roots.setdefault(row["owner"], source_root)
        if previous_root != source_root:
            _fail("SOURCE_ROOT_INVALID", "each owner must use one exact source root")
        if portable_path in target_paths or source in source_paths:
            _fail("TARGET_DUPLICATE", "target or candidate source binding is duplicated")
        target_paths.add(portable_path)
        source_paths.add(source)
        for field in ("pre_sha256", "post_sha256"):
            if not _is_sha(row[field]):
                _fail("HASH_INVALID", f"target {field} is invalid")
        for field in ("pre_size", "post_size"):
            if not isinstance(row[field], int) or isinstance(row[field], bool) or row[field] < 0:
                _fail("SIZE_INVALID", f"target {field} is invalid")
        for field in ("pre_mode", "post_mode"):
            if not isinstance(row[field], int) or isinstance(row[field], bool) or not 0 <= row[field] <= 0o777:
                _fail("MODE_INVALID", f"target {field} is invalid")
        source_state = _file_state(source, "candidate source")
        if source_state != (row["post_sha256"], row["post_size"], row["post_mode"]):
            _fail("SOURCE_DRIFT", f"candidate source drift for {relative}")
        if target_expectation == "pre":
            current = _file_state(portable_path, "Portable target")
            if current != (row["pre_sha256"], row["pre_size"], row["pre_mode"]):
                _fail("TARGET_PREHASH_DRIFT", f"Portable pre-state drift for {relative}")
    if relative_order != sorted(relative_order) or len(set(relative_order)) != len(relative_order):
        _fail("TARGET_ORDER_INVALID", "target bindings must be unique and lexicographically ordered")
    if set(owner_roots) != OWNERS or len(set(owner_roots.values())) != len(OWNERS):
        _fail("SOURCE_ROOT_INVALID", "both distinct owner source roots are required")
    expected_target_digest = _sha_bytes(_canonical_json(targets))
    if value["target_bindings_digest"] != expected_target_digest:
        _fail("TARGET_DIGEST_MISMATCH", "target_bindings_digest mismatch")

    _raw_artifacts, artifact_payloads = _artifact_payloads(value["artifacts"], transaction)
    artifact_paths = {Path(value["artifacts"][name]["realpath"]) for name in ARTIFACT_NAMES}
    if artifact_paths & (target_paths | source_paths):
        _fail("CONTROL_TARGET_OVERLAP", "artifacts, targets, and candidate sources must be distinct")
    _cross_validate_artifacts(
        context, candidate_id, value["artifacts"], artifact_payloads, targets,
        value["validation_set_id"], value["validation_set_sha256"],
        {"realpath": str(executor_path), "sha256": executor_hash},
    )

    without_hash = {key: item for key, item in value.items() if key != "bundle_sha256"}
    expected_bundle_hash = _sha_bytes(_canonical_json(without_hash))
    if value["bundle_sha256"] != expected_bundle_hash:
        _fail("BUNDLE_HASH_MISMATCH", "bundle self-hash mismatch")
    return value, data


def load_authorization(
    authorization_path: Path,
    bundle: dict[str, Any],
) -> tuple[dict[str, Any], bytes]:
    data = _read_checked(authorization_path, "authorization", private=True)
    value = _require_fields(
        _strict_json(data, "authorization"), AUTHORIZATION_FIELDS, "authorization",
    )
    if value["schema_version"] != AUTHORIZATION_SCHEMA:
        _fail("AUTHORIZATION_SCHEMA_MISMATCH", "authorization schema mismatch")
    exact = (
        value["approved"] is True
        and value["action_class"] == "A3"
        and value["candidate_id"] == bundle["candidate_id"]
        and value["bundle_sha256"] == bundle["bundle_sha256"]
        and value["executor_sha256"] == bundle["executor_sha256"]
        and value["target_bindings_digest"] == bundle["target_bindings_digest"]
        and value["portable_only"] is True
        and value["live"] is False
        and value["memory"] is False
        and value["current"] is False
        and value["cleanup"] is False
        and value["approval_is_identity_authentication"] is False
        and value["platform_permission_granted_by_approval"] is False
    )
    if not exact:
        _fail("AUTHORIZATION_BINDING_MISMATCH", "authorization is not the exact Portable-only A3 grant")
    transaction = Path(bundle["transaction_root"])
    if not _within(authorization_path, transaction):
        _fail("AUTHORIZATION_LOCATION_INVALID", "authorization must be inside the transaction root")
    return value, data


@contextlib.contextmanager
def _global_lock(context: ProjectContext) -> Iterator[Callable[[], None]]:
    path = context.lock_path
    _canonical_output(path, "global promotion lock", may_exist=True)
    common = os.O_RDWR | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    created = False
    try:
        descriptor = os.open(path, common | os.O_CREAT | os.O_EXCL, 0o600)
        created = True
    except FileExistsError:
        before = os.lstat(path)
        if (
            stat.S_ISLNK(before.st_mode) or not stat.S_ISREG(before.st_mode)
            or stat.S_IMODE(before.st_mode) != 0o600 or before.st_nlink != 1
        ):
            _fail("LOCK_IDENTITY_INVALID", "existing promotion lock identity is invalid")
        try:
            descriptor = os.open(path, common)
        except OSError as exc:
            raise PromotionError("LOCK_OPEN_FAILED", "cannot safely open global promotion lock") from exc
    except OSError as exc:
        raise PromotionError("LOCK_OPEN_FAILED", "cannot safely open global promotion lock") from exc
    try:
        if created:
            os.fchmod(descriptor, 0o600)
        info = os.fstat(descriptor)
        current = os.lstat(path)
        if (
            not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600
            or info.st_nlink != 1 or not _same_identity(info, current)
        ):
            _fail("LOCK_IDENTITY_INVALID", "global promotion lock identity changed during open")
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise PromotionError("PROMOTION_BUSY", "another promotion holds the global lock") from exc
        locked_identity = os.fstat(descriptor)

        def assert_current() -> None:
            try:
                named = os.lstat(path)
            except OSError as exc:
                raise PromotionError("LOCK_IDENTITY_DRIFT", "global promotion lock disappeared") from exc
            opened = os.fstat(descriptor)
            if (
                opened.st_nlink != 1 or named.st_nlink != 1
                or not _same_identity(locked_identity, opened)
                or not _same_identity(opened, named)
            ):
                _fail("LOCK_IDENTITY_DRIFT", "global promotion lock was replaced while held")

        assert_current()
        yield assert_current
    finally:
        with contextlib.suppress(OSError):
            fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)


def _fsync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_bytes_new(path: Path, payload: bytes, *, mode: int = 0o600) -> None:
    _canonical_output(path, "new private output", may_exist=False)
    flags = os.O_RDWR | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags, 0o600)
    opened = os.fstat(descriptor)
    completed: os.stat_result | None = None
    try:
        os.fchmod(descriptor, mode)
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fsync(descriptor)
        os.lseek(descriptor, 0, os.SEEK_SET)
        if _read_all(descriptor) != payload:
            _fail("NEW_OUTPUT_DRIFT", "new private output changed while written")
        completed = os.fstat(descriptor)
        named = os.lstat(path)
        if (
            completed.st_nlink != 1
            or not _same_inode(opened, completed)
            or not _same_identity(completed, named)
            or stat.S_IMODE(completed.st_mode) != mode
        ):
            _fail("NEW_OUTPUT_IDENTITY_DRIFT", "new private output identity changed while written")
    except BaseException:
        try:
            current = os.fstat(descriptor)
            named = os.lstat(path)
            os.lseek(descriptor, 0, os.SEEK_SET)
            current_payload = _read_all(descriptor)
            if (
                current.st_nlink == 1
                and _same_inode(opened, current)
                and _same_identity(current, named)
                and stat.S_IMODE(current.st_mode) == mode
                and current_payload == payload[:len(current_payload)]
            ):
                os.unlink(path)
        except BaseException:
            pass
        raise
    finally:
        os.close(descriptor)
    try:
        _fsync_directory(path.parent)
    except BaseException:
        try:
            current_payload, current = _read_checked_state(path, "new private output")
            if (
                completed is not None
                and current.st_nlink == 1
                and stat.S_IMODE(current.st_mode) == mode
                and _same_identity(completed, current)
                and current_payload == payload
            ):
                os.unlink(path)
        except BaseException:
            pass
        with contextlib.suppress(BaseException):
            _fsync_directory(path.parent)
        raise


def _write_bytes_new_atomic(
    path: Path, payload: bytes, *, mode: int = 0o600,
) -> os.stat_result:
    """Publish a fully written private inode at a previously absent path.

    The temporary inode is created in the destination directory, written and
    fsynced before a hard link publishes the final name.  ``os.link`` gives us
    new-only publication without the check-then-replace window of ``rename``.
    If publication durability fails, cleanup removes only the exact inode and
    bytes created by this invocation; a swapped or modified file is preserved.
    """
    _canonical_output(path, "new private output", may_exist=False)
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    opened = os.fstat(descriptor)
    published: os.stat_result | None = None
    try:
        os.fchmod(descriptor, mode)
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fsync(descriptor)
        os.lseek(descriptor, 0, os.SEEK_SET)
        if _read_all(descriptor) != payload:
            _fail("ATOMIC_TEMP_DRIFT", "atomic publication temp changed while written")
        frozen = os.fstat(descriptor)
        named_temp = os.lstat(temporary)
        if (
            frozen.st_nlink != 1
            or not _same_inode(opened, frozen)
            or not _same_identity(frozen, named_temp)
            or stat.S_IMODE(frozen.st_mode) != mode
        ):
            _fail("ATOMIC_TEMP_IDENTITY_DRIFT", "atomic publication temp identity changed")
        try:
            os.link(temporary, path, follow_symlinks=False)
        except FileExistsError as exc:
            raise PromotionError("OUTPUT_EXISTS", "new private output already exists") from exc
        linked = os.lstat(path)
        current_temp = os.lstat(temporary)
        current_fd = os.fstat(descriptor)
        if not (
            current_fd.st_nlink == linked.st_nlink == current_temp.st_nlink == 2
            and _same_identity(current_fd, linked)
            and _same_identity(current_fd, current_temp)
            and _same_inode(opened, current_fd)
        ):
            _fail("ATOMIC_LINK_IDENTITY_DRIFT", "atomic publication linked an unbound inode")
        published = linked
        # macOS/Python exposes no inode-conditional unlink.  Rechecking the
        # bound name immediately before unlink minimizes, but cannot eliminate,
        # a hostile same-user replacement race; a drift is preserved on doubt.
        if not _same_identity(os.fstat(descriptor), os.lstat(temporary)):
            _fail("ATOMIC_TEMP_IDENTITY_DRIFT", "atomic publication temp changed before unlink")
        os.unlink(temporary)
        final_fd = os.fstat(descriptor)
        final_name = os.lstat(path)
        os.lseek(descriptor, 0, os.SEEK_SET)
        if not (
            final_fd.st_nlink == final_name.st_nlink == 1
            and _same_identity(final_fd, final_name)
            and _same_inode(opened, final_fd)
            and stat.S_IMODE(final_fd.st_mode) == mode
            and _read_all(descriptor) == payload
        ):
            _fail("ATOMIC_FINAL_IDENTITY_DRIFT", "atomic publication final identity changed")
        published = final_name
        _fsync_directory(path.parent)
        return published
    except BaseException:
        if published is not None:
            try:
                current_temp = os.lstat(temporary)
                current_name = os.lstat(path)
                current_fd = os.fstat(descriptor)
                os.lseek(descriptor, 0, os.SEEK_SET)
                current_data = _read_all(descriptor)
                if (
                    current_fd.st_nlink == current_temp.st_nlink == current_name.st_nlink == 2
                    and _same_inode(opened, current_fd)
                    and _same_identity(current_fd, current_temp)
                    and _same_identity(current_fd, current_name)
                    and stat.S_IMODE(current_fd.st_mode) == mode
                    and current_data == payload
                    and _same_identity(os.fstat(descriptor), os.lstat(temporary))
                    and _same_identity(os.fstat(descriptor), os.lstat(path))
                ):
                    # Collapse only the exact two-link alias set established
                    # above.  The final name is then eligible for the separate
                    # descriptor-backed cleanup below.
                    os.unlink(temporary)
            except BaseException:
                pass
        try:
            current_temp = os.lstat(temporary)
            current_fd = os.fstat(descriptor)
            os.lseek(descriptor, 0, os.SEEK_SET)
            current_data = _read_all(descriptor)
            if (
                current_fd.st_nlink == current_temp.st_nlink == 1
                and _same_inode(opened, current_fd)
                and _same_identity(current_fd, current_temp)
                and stat.S_IMODE(current_fd.st_mode) == mode
                and current_data == payload[:len(current_data)]
            ):
                os.unlink(temporary)
        except BaseException:
            pass
        if published is not None:
            try:
                current_data, current = _read_checked_state(
                    path, "published private output", private=mode == 0o600,
                )
                descriptor_state = os.fstat(descriptor)
                os.lseek(descriptor, 0, os.SEEK_SET)
                descriptor_data = _read_all(descriptor)
                if (
                    current.st_nlink == 1
                    and stat.S_IMODE(current.st_mode) == mode
                    and _same_inode(opened, descriptor_state)
                    and _same_identity(descriptor_state, current)
                    and descriptor_data == payload
                    and current_data == payload
                ):
                    path.unlink()
                    _fsync_directory(path.parent)
            except BaseException:
                pass
        raise
    finally:
        try:
            current_fd = os.fstat(descriptor)
            current_temp = os.lstat(temporary)
            os.lseek(descriptor, 0, os.SEEK_SET)
            current_data = _read_all(descriptor)
            if (
                current_fd.st_nlink == current_temp.st_nlink == 1
                and _same_inode(opened, current_fd)
                and _same_identity(current_fd, current_temp)
                and stat.S_IMODE(current_fd.st_mode) == mode
                and current_data == payload[:len(current_data)]
            ):
                os.unlink(temporary)
        except BaseException:
            pass
        if descriptor >= 0:
            os.close(descriptor)


def _write_json_new(path: Path, value: Any) -> None:
    _write_bytes_new(path, _canonical_json(value) + b"\n")


def _seal_receipt(value: Any) -> None:
    if isinstance(value, dict) and value.get("schema_version") in {
        RECEIPT_SCHEMA, FINALIZATION_RECEIPT_SCHEMA,
    }:
        body = {key: item for key, item in value.items() if key != "receipt_body_sha256"}
        value["receipt_body_sha256"] = _sha_bytes(_canonical_json(body))


def _write_json_new_atomic(path: Path, value: Any) -> None:
    """Atomically publish a new mode-0600 JSON control file.

    A fully written and fsynced temporary inode is hard-linked into place, so
    a crash cannot expose a partially written PREPARED receipt and an existing
    receipt can never be overwritten by a competing creator.
    """
    _seal_receipt(value)
    payload = _canonical_json(value) + b"\n"
    _write_bytes_new_atomic(path, payload)


def _write_json_replace(path: Path, value: Any) -> None:
    _canonical_output(path, "private receipt", may_exist=True)
    _seal_receipt(value)
    payload = _canonical_json(value) + b"\n"
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(descriptor, 0o600)
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fsync(descriptor)
        os.close(descriptor)
        descriptor = -1
        os.replace(temporary, path)
        os.chmod(path, 0o600, follow_symlinks=False)
        _fsync_directory(path.parent)
    finally:
        if descriptor >= 0:
            os.close(descriptor)
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)


def _work_paths(receipt: Path, bundle: dict[str, Any]) -> tuple[Path, Path]:
    suffix = bundle["bundle_sha256"].removeprefix("sha256:")[:16]
    work = receipt.parent / f".{receipt.name}.work-{suffix}"
    return work, work / "PREPARED-MANIFEST.json"
