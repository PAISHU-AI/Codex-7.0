

def validate_catalog_data(
    catalog: Any, *, expected_version: str = CURRENT_CATALOG_VERSION,
    validate_release_ordering: bool = True,
) -> dict[str, Any]:
    if not isinstance(catalog, dict) or catalog.get("schema_version") != CATALOG_SCHEMA:
        raise QueueError("catalog schema_version mismatch")
    if (
        set(HANDLER_PREFLIGHTS) != set(HANDLER_BUILDERS)
        or any(
            profile not in HANDLER_PREFLIGHT_PROFILES
            for profile in HANDLER_PREFLIGHTS.values()
        )
    ):
        raise QueueError("handler preflight registry does not exactly cover builders")
    _string(catalog.get("catalog_version"), "catalog_version", pattern=re.compile(r"^\d+\.\d+\.\d+$"))
    if catalog.get("stage_order") != list(STAGES) or catalog.get("target_modes") != list(TARGETS):
        raise QueueError("catalog stage_order or target_modes mismatch")
    capability_registry = catalog.get("capability_registry")
    if (
        not isinstance(capability_registry, dict)
        or capability_registry.get("path") != "contracts/internal-capability-registry.json"
        or not isinstance(capability_registry.get("sha256"), str)
        or re.fullmatch(r"sha256:[0-9a-f]{64}", capability_registry["sha256"]) is None
    ):
        raise QueueError("catalog capability registry binding is invalid")
    policy = catalog.get("default_task_policy")
    if not isinstance(policy, dict):
        raise QueueError("default_task_policy must be an object")
    _bool(policy.get("required"), "default_task_policy.required")
    _int(policy.get("timeout_seconds"), "default timeout", 1, 86400)
    _int(policy.get("max_attempts"), "default max_attempts", 1, 20)
    if policy.get("failure_policy") not in FAILURE_POLICIES or policy.get("output_contract") != "redacted-evidence-v1":
        raise QueueError("unsafe default task policy")
    raw_tasks = catalog.get("tasks")
    if not isinstance(raw_tasks, list) or not raw_tasks:
        raise QueueError("catalog tasks must be a non-empty array")
    tasks: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(raw_tasks):
        if not isinstance(raw, dict):
            raise QueueError(f"tasks[{index}] must be an object")
        task = effective_task(raw, policy)
        task_id = _string(task.get("id"), f"tasks[{index}].id", pattern=SLUG)
        if task_id in tasks:
            raise QueueError(f"duplicate task id: {task_id}")
        _string(task.get("title"), f"{task_id}.title")
        if task.get("stage") not in STAGES or task.get("kind") not in KINDS or task.get("action_class") not in ACTIONS:
            raise QueueError(f"{task_id} has invalid stage, kind, or action_class")
        applies = _str_list(task.get("applies_to"), f"{task_id}.applies_to", nonempty=True)
        if any(mode not in TARGETS for mode in applies):
            raise QueueError(f"{task_id} has invalid applies_to")
        _string(task.get("owner"), f"{task_id}.owner", pattern=SLUG)
        _str_list(task.get("depends_on"), f"{task_id}.depends_on")
        domains = _str_list(task.get("domains"), f"{task_id}.domains")
        if any(domain not in DOMAINS for domain in domains):
            raise QueueError(f"{task_id} has invalid domains")
        _bool(task.get("required"), f"{task_id}.required")
        _int(task.get("timeout_seconds"), f"{task_id}.timeout_seconds", 1, 86400)
        _int(task.get("max_attempts"), f"{task_id}.max_attempts", 1, 20)
        if task.get("failure_policy") not in FAILURE_POLICIES or task.get("output_contract") != "redacted-evidence-v1":
            raise QueueError(f"{task_id} has invalid execution policy")
        handler = task.get("handler")
        if task["kind"] == "command":
            if handler not in HANDLER_BUILDERS:
                raise QueueError(f"{task_id} uses unknown handler: {handler}")
            if task["action_class"] in {"A3", "A4"}:
                raise QueueError(f"{task_id} cannot auto-execute an A3/A4 command")
            semantics = task.get("command_semantics")
            codes = task.get("accepted_exit_codes")
            if semantics not in {"collector", "gate"} or not isinstance(codes, list) or not codes or any(isinstance(code, bool) or not isinstance(code, int) for code in codes) or len(codes) != len(set(codes)):
                raise QueueError(f"{task_id} has invalid command semantics")
            if semantics == "gate" and codes != [0]:
                raise QueueError(f"{task_id} gate must accept only Exit Code 0")
            if semantics == "collector" and codes not in ([0], [0, 1]):
                raise QueueError(f"{task_id} collector may accept only [0] or [0,1]")
        elif handler is not None:
            raise QueueError(f"{task_id} non-command task cannot declare a handler")
        tasks[task_id] = task
    required_tasks = (
        REQUIRED_TASKS
        if expected_version == CURRENT_CATALOG_VERSION
        else REQUIRED_TASKS - {"VERIFY-POST-FRESH-MEMORY-SETTLEMENT"}
    )
    missing = required_tasks - tasks.keys()
    if missing:
        raise QueueError(f"catalog missing required tasks: {sorted(missing)}")
    legacy_counts = {
        profile["catalog_version"]: profile["task_count"]
        for profile in LEGACY_COMPLETE_CATALOGS.values()
    }
    expected_task_count = (
        CURRENT_FIXED_TASK_COUNT
        if expected_version == CURRENT_CATALOG_VERSION
        else legacy_counts.get(expected_version)
    )
    if (
        expected_task_count is None
        or catalog.get("catalog_version") != expected_version
        or len(tasks) != expected_task_count
    ):
        raise QueueError(
            f"canonical queue catalog must be version {expected_version} "
            f"with exactly {expected_task_count} fixed tasks"
        )
    for task in tasks.values():
        if task["kind"] == "command" and task["stage"] in {"STATUS", "AUDIT"}:
            strict_validator = task["id"] == "AUDIT-VALIDATE-ARTIFACTS"
            expected = ("gate", [0]) if strict_validator else ("collector", [0, 1])
            if (task.get("command_semantics"), task.get("accepted_exit_codes")) != expected:
                raise QueueError(f"{task['id']} has invalid STATUS/AUDIT collector semantics")
    capability_surfaces = tasks["STATUS-CAPABILITY-SURFACES"]
    if expected_version == CURRENT_CATALOG_VERSION and (
        capability_surfaces.get("kind") != "agent-inspection"
        or capability_surfaces.get("domains") != ["G11", "G12"]
        or capability_surfaces.get("inspection_protocol") != CAPABILITY_MATRIX_PROTOCOL
    ):
        raise QueueError("STATUS-CAPABILITY-SURFACES inspection protocol is invalid")
    if tasks["AUDIT-PRIVACY"].get("handler") == "audit-commercial-content" or tasks["AUDIT-COMMERCIAL-CONTENT"].get("handler") != "audit-commercial-content":
        raise QueueError("G13 privacy and G15 commercial-content evidence handlers must remain separate")
    if tasks["REMEDIATE-APPROVAL-GATE"]["depends_on"] != ["REMEDIATE-TARGET-BINDINGS"]:
        raise QueueError("remediation approval must follow exact target binding")
    post_domains = {task["domains"][0] for task in tasks.values() if task["id"].startswith("VERIFY-POST-AUDIT-G") and task["id"][-2:].isdigit() and len(task["domains"]) == 1}
    if post_domains != DOMAINS or tasks["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"].get("handler") != "validate-post-audit-artifacts":
        raise QueueError("post-remediation audit must contain G01-G15 and the distinct strict validator")
    build = tasks["VERIFY-BUILD-CURRENT-PACKAGE"]
    settlement = tasks.get("VERIFY-POST-FRESH-MEMORY-SETTLEMENT")
    common_build_invalid = (
        build.get("action_class") != "A4"
        or build.get("kind") == "command"
        or build.get("handler") is not None
        or build.get("exact_project_targets") != CURRENT_PACKAGE_TARGETS
        or tasks["VERIFY-PACKAGE-FRESHNESS"]["depends_on"] != [build["id"]]
    )
    current_order_invalid = expected_version == CURRENT_CATALOG_VERSION and (
        not isinstance(settlement, dict)
        or settlement.get("kind") != "agent-inspection"
        or settlement.get("action_class") != "A1"
        or settlement.get("handler") is not None
        or settlement.get("required") is not True
        or settlement.get("depends_on") != ["VERIFY-REGISTRY-DISCOVERY"]
        or not {"G08", "G11", "G14", "G15"}.issubset(set(settlement.get("domains", [])))
        or build.get("depends_on") != ["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
        or tasks["VERIFY-RUNTIME-PARITY"]["depends_on"] != [build["id"]]
        or tasks["VERIFY-RESTORE"]["depends_on"] != [build["id"]]
    )
    previous_order_invalid = expected_version == PREVIOUS_COMPLETE_CATALOG_VERSION and (
        settlement is not None
        or build.get("depends_on") != ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
        or tasks["VERIFY-RUNTIME-PARITY"]["depends_on"] != [build["id"]]
        or tasks["VERIFY-RESTORE"]["depends_on"] != [build["id"]]
    )
    legacy_order_invalid = expected_version == LEGACY_COMPLETE_CATALOG_VERSION and (
        settlement is not None
        or
        build.get("depends_on") != [
            "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS",
            "VERIFY-RUNTIME-PARITY", "VERIFY-RESTORE",
        ]
        or tasks["VERIFY-RUNTIME-PARITY"]["depends_on"]
        != ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
        or tasks["VERIFY-RESTORE"]["depends_on"]
        != ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
    )
    if validate_release_ordering and (
        common_build_invalid
        or current_order_invalid
        or previous_order_invalid
        or legacy_order_invalid
    ):
        raise QueueError(
            "fresh discovery must precede fail-closed memory settlement, and "
            "Current build must follow settlement before parity, restore, and freshness"
        )
    for mode in TARGETS:
        prefix = f"{mode}-CLOSEOUT"
        chain = [f"{prefix}-FINGERPRINT", f"{prefix}-REPETITION-RECORD", f"{prefix}-REPETITION-QUERY", f"{prefix}-ITERATION-ROUTE", f"{prefix}-CANDIDATE-HANDOFF", prefix]
        if any(task_id not in tasks for task_id in chain):
            raise QueueError(f"{mode} closeout iteration chain is incomplete")
        for previous, current in zip(chain, chain[1:]):
            if tasks[current]["depends_on"] != [previous]:
                raise QueueError(f"{mode} closeout iteration dependency is invalid: {current}")
        handoff = tasks[f"{prefix}-CANDIDATE-HANDOFF"]
        if handoff.get("required") is not False or handoff.get("action_class") != "A2":
            raise QueueError(f"{mode} candidate handoff must be optional isolated A2 work")
    owners = {domain: [] for domain in DOMAINS}
    for task in tasks.values():
        if task.get("domain_owner") is True:
            if len(task["domains"]) != 1:
                raise QueueError(f"{task['id']} domain owner must own exactly one domain")
            owners[task["domains"][0]].append(task["id"])
        for dependency in task["depends_on"]:
            if dependency not in tasks:
                raise QueueError(f"{task['id']} depends on missing task {dependency}")
            if STAGES.index(tasks[dependency]["stage"]) > STAGES.index(task["stage"]):
                raise QueueError(f"{task['id']} has forward dependency {dependency}")
        for mode in task["applies_to"]:
            for dependency in task["depends_on"]:
                if mode not in tasks[dependency]["applies_to"]:
                    raise QueueError(f"{task['id']} has target-mode dependency gap on {dependency} for {mode}")
    bad_owners = {domain: ids for domain, ids in owners.items() if len(ids) != 1}
    if bad_owners:
        raise QueueError(f"each G01-G15 domain needs exactly one owner task: {bad_owners}")
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(task_id: str) -> None:
        if task_id in visiting:
            raise QueueError(f"catalog dependency cycle at {task_id}")
        if task_id in visited:
            return
        visiting.add(task_id)
        for dependency in tasks[task_id]["depends_on"]:
            visit(dependency)
        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in tasks:
        visit(task_id)
    return {"task_count": len(tasks), "domain_owner_count": sum(map(len, owners.values())), "tasks": tasks}


def load_catalog(path: Path) -> tuple[dict[str, Any], str, dict[str, Any]]:
    path = path.resolve()
    data = read_json(path)
    summary = validate_catalog_data(data)
    binding = data["capability_registry"]
    registry_path = path.parents[1] / binding["path"]
    if not registry_path.is_file():
        raise QueueError("bound internal capability registry is missing")
    if binding["sha256"] != "sha256:" + sha256_file(registry_path):
        raise QueueError("bound internal capability registry hash mismatch")
    return data, sha256_file(path), summary


def _sealed_value_hash(value: Any) -> str:
    return sha256_bytes(
        json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        ).encode("utf-8")
    )


def _sealed_value_type(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, list):
        return "array"
    return "object"


def _sealed_pointer_part(value: Any) -> str:
    return str(value).replace("~", "~0").replace("/", "~1")


def _sealed_recursive_delta(
    old: Any, new: Any, old_pointer: str, new_pointer: str,
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    if type(old) is not type(new):
        return [{
            "old_pointer": old_pointer,
            "new_pointer": new_pointer,
            "change_class": "type_changed",
            "old_type": _sealed_value_type(old),
            "new_type": _sealed_value_type(new),
            "old_sha256": _sealed_value_hash(old),
            "new_sha256": _sealed_value_hash(new),
        }]
    if isinstance(old, dict):
        for key in sorted(set(old) | set(new)):
            old_child = old_pointer + "/" + _sealed_pointer_part(key)
            new_child = new_pointer + "/" + _sealed_pointer_part(key)
            if key not in old:
                result.append({
                    "old_pointer": None,
                    "new_pointer": new_child,
                    "change_class": "added",
                    "old_type": "absent",
                    "new_type": _sealed_value_type(new[key]),
                    "old_sha256": None,
                    "new_sha256": _sealed_value_hash(new[key]),
                })
            elif key not in new:
                result.append({
                    "old_pointer": old_child,
                    "new_pointer": None,
                    "change_class": "removed",
                    "old_type": _sealed_value_type(old[key]),
                    "new_type": "absent",
                    "old_sha256": _sealed_value_hash(old[key]),
                    "new_sha256": None,
                })
            else:
                result.extend(
                    _sealed_recursive_delta(
                        old[key], new[key], old_child, new_child,
                    )
                )
    elif isinstance(old, list) and old != new:
        result.append({
            "old_pointer": old_pointer,
            "new_pointer": new_pointer,
            "change_class": "array_changed",
            "old_type": "array",
            "new_type": "array",
            "old_sha256": _sealed_value_hash(old),
            "new_sha256": _sealed_value_hash(new),
            "old_count": len(old),
            "new_count": len(new),
            "order_preserved": old == new,
        })
    elif old != new:
        result.append({
            "old_pointer": old_pointer,
            "new_pointer": new_pointer,
            "change_class": "value_changed",
            "old_type": _sealed_value_type(old),
            "new_type": _sealed_value_type(new),
            "old_sha256": _sealed_value_hash(old),
            "new_sha256": _sealed_value_hash(new),
        })
    return result


def _sealed_catalog_delta(
    old: dict[str, Any], current: dict[str, Any],
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for key in sorted((set(old) - {"tasks"}) | (set(current) - {"tasks"})):
        old_pointer = "/" + _sealed_pointer_part(key)
        current_pointer = "/" + _sealed_pointer_part(key)
        if key not in old:
            result.append({
                "old_pointer": None,
                "new_pointer": current_pointer,
                "change_class": "added",
                "old_type": "absent",
                "new_type": _sealed_value_type(current[key]),
                "old_sha256": None,
                "new_sha256": _sealed_value_hash(current[key]),
            })
        elif key not in current:
            result.append({
                "old_pointer": old_pointer,
                "new_pointer": None,
                "change_class": "removed",
                "old_type": _sealed_value_type(old[key]),
                "new_type": "absent",
                "old_sha256": _sealed_value_hash(old[key]),
                "new_sha256": None,
            })
        else:
            result.extend(
                _sealed_recursive_delta(
                    old[key], current[key], old_pointer, current_pointer,
                )
            )
    old_tasks = old["tasks"]
    current_tasks = current["tasks"]
    old_index = {
        item["id"]: (index, item) for index, item in enumerate(old_tasks)
    }
    current_index = {
        item["id"]: (index, item) for index, item in enumerate(current_tasks)
    }
    result.append({
        "old_pointer": "/tasks",
        "new_pointer": "/tasks",
        "change_class": "ordered_set_changed",
        "old_type": "array",
        "new_type": "array",
        "old_sha256": _sealed_value_hash([item["id"] for item in old_tasks]),
        "new_sha256": _sealed_value_hash(
            [item["id"] for item in current_tasks]
        ),
        "old_count": len(old_tasks),
        "new_count": len(current_tasks),
        "common_order_preserved": (
            [item["id"] for item in old_tasks if item["id"] in current_index]
            == [item["id"] for item in current_tasks if item["id"] in old_index]
        ),
    })
    for task_id in sorted(set(old_index) | set(current_index)):
        if task_id not in old_index:
            index, item = current_index[task_id]
            result.append({
                "old_pointer": None,
                "new_pointer": f"/tasks/{index}",
                "change_class": "task_added",
                "old_type": "absent",
                "new_type": "object",
                "old_sha256": None,
                "new_sha256": _sealed_value_hash(item),
            })
        elif task_id not in current_index:
            index, item = old_index[task_id]
            result.append({
                "old_pointer": f"/tasks/{index}",
                "new_pointer": None,
                "change_class": "task_removed",
                "old_type": "object",
                "new_type": "absent",
                "old_sha256": _sealed_value_hash(item),
                "new_sha256": None,
            })
        else:
            old_position, old_item = old_index[task_id]
            current_position, current_item = current_index[task_id]
            result.extend(
                _sealed_recursive_delta(
                    old_item,
                    current_item,
                    f"/tasks/{old_position}",
                    f"/tasks/{current_position}",
                )
            )
    return sorted(
        result,
        key=lambda row: (
            row.get("old_pointer") or "~",
            row.get("new_pointer") or "~",
            row["change_class"],
        ),
    )


def _sealed_task_spans(text: str) -> dict[str, tuple[int, int, str]]:
    marker = '"tasks": ['
    start = text.find(marker)
    if start < 0 or text.find(marker, start + 1) >= 0:
        raise QueueError("sealed catalog tasks array is ambiguous")
    cursor = start + len(marker)
    decoder = json.JSONDecoder()
    spans: dict[str, tuple[int, int, str]] = {}
    while True:
        while cursor < len(text) and text[cursor] in " \t\r\n,":
            cursor += 1
        if cursor >= len(text) or text[cursor] == "]":
            break
        try:
            item, end = decoder.raw_decode(text, cursor)
        except json.JSONDecodeError as exc:
            raise QueueError("sealed catalog task JSON is invalid") from exc
        task_id = item.get("id") if isinstance(item, dict) else None
        if not isinstance(task_id, str) or task_id in spans:
            raise QueueError("sealed catalog task identity is invalid")
        spans[task_id] = (cursor, end, text[cursor:end])
        cursor = end
    return spans


def _decode_sealed_task(
    task_id: str, encoded: str, expected_hash: str,
) -> str:
    try:
        raw = zlib.decompress(base64.b85decode(encoded.encode("ascii")))
        text = raw.decode("utf-8")
        item = strict_json_text(text, f"sealed-task:{task_id}")
    except (ValueError, UnicodeDecodeError, zlib.error) as exc:
        raise QueueError("sealed catalog task payload is invalid") from exc
    if not isinstance(item, dict) or item.get("id") != task_id:
        raise QueueError("sealed catalog task identity mismatch")
    if _sealed_value_hash(item) != expected_hash:
        raise QueueError("sealed catalog task payload hash mismatch")
    return text


def _reconstruct_sealed_catalog_bytes(
    current_payload: bytes, expected_sha256: str,
) -> tuple[bytes, list[dict[str, Any]]]:
    if sha256_bytes(current_payload) != SEALED_RECONSTRUCTION_CURRENT_SHA256:
        raise QueueError("sealed reconstruction current catalog hash mismatch")
    profile = SEALED_RECONSTRUCTION_PROFILES.get(expected_sha256)
    if profile is None:
        raise QueueError("sealed catalog digest is not allowlisted")
    try:
        text = current_payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise QueueError("current catalog is not UTF-8") from exc
    current = strict_json_text(text, "sealed-current-catalog")
    version_current = '"catalog_version": "1.4.0"'
    version_old = (
        f'"catalog_version": "{profile["catalog_version"]}"'
    )
    registry_current = (
        '"sha256": "sha256:080ac175e718d3a06423fef73994d74db634d3a3b7aa4fce7089a3093859b7a3"'
    )
    registry_old = f'"sha256": "{SEALED_RECONSTRUCTION_REGISTRY_SHA256}"'
    if text.count(version_current) != 1 or text.count(registry_current) != 1:
        raise QueueError("sealed catalog top-level delta is unavailable")
    text = text.replace(version_current, version_old, 1)
    text = text.replace(registry_current, registry_old, 1)
    for task_id, task_binding in profile["task_overrides"].items():
        current_hash, old_hash, encoded = task_binding
        spans = _sealed_task_spans(text)
        if task_id not in spans:
            raise QueueError("sealed catalog task is missing")
        start, end, raw_current = spans[task_id]
        current_item = strict_json_text(
            raw_current, f"current-task:{task_id}",
        )
        if _sealed_value_hash(current_item) != current_hash:
            raise QueueError("sealed catalog current task hash mismatch")
        raw_old = _decode_sealed_task(task_id, encoded, old_hash)
        text = text[:start] + raw_old + text[end:]
    spans = _sealed_task_spans(text)
    settlement_id = "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"
    if settlement_id not in spans:
        raise QueueError("sealed catalog settlement task is missing")
    start, end, raw_settlement = spans[settlement_id]
    settlement = strict_json_text(raw_settlement, "sealed-current-settlement")
    if _sealed_value_hash(settlement) != (
        "55c2911728c67c08c5c882e602ce59ed222abe8e562551a0d6c966b2739285f0"
    ):
        raise QueueError("sealed catalog settlement task hash mismatch")
    line_start = text.rfind("\n", 0, start) + 1
    if text[end:end + 2] != ",\n":
        raise QueueError("sealed catalog settlement delimiter mismatch")
    text = text[:line_start] + text[end + 2:]
    reconstructed_payload = text.encode("utf-8")
    if sha256_bytes(reconstructed_payload) != expected_sha256:
        raise QueueError("sealed catalog exact-byte hash mismatch")
    reconstructed = strict_json_text(text, f"sealed:{expected_sha256}")
    delta = _sealed_catalog_delta(reconstructed, current)
    if len(delta) != profile["delta_entry_count"]:
        raise QueueError("sealed catalog delta entry count mismatch")
    if _sealed_value_hash(delta) != profile["delta_digest"]:
        raise QueueError("sealed catalog field delta digest mismatch")
    return reconstructed_payload, delta


def load_queue_bound_catalog(
    path: Path, expected_sha256: str, *, allow_complete_legacy: bool,
) -> tuple[dict[str, Any], str, dict[str, Any]]:
    """Load current catalog or reconstruct one sealed terminal legacy catalog.

    The canonical path remains single-authority.  Exact byte reconstruction
    keeps frozen 1.3.0 and 1.2.0 terminal ledgers readable without allowing an
    active old queue to execute a superseded ordering or handler.
    """
    path = path.resolve()
    raw_digest = sha256_file(path)
    if raw_digest == expected_sha256:
        data = read_json(path)
        profile = LEGACY_COMPLETE_CATALOGS.get(raw_digest) if allow_complete_legacy else None
        version = profile["catalog_version"] if profile else CURRENT_CATALOG_VERSION
        summary = validate_catalog_data(data, expected_version=version)
        binding = data["capability_registry"]
        registry_path = path.parents[1] / binding["path"]
        if (
            not registry_path.is_file()
            or binding["sha256"] != "sha256:" + sha256_file(registry_path)
        ):
            raise QueueError("bound internal capability registry hash mismatch")
        return data, raw_digest, summary
    load_catalog(path)
    profile = LEGACY_COMPLETE_CATALOGS.get(expected_sha256)
    if not allow_complete_legacy or profile is None:
        raise QueueError("catalog hash drift")
    legacy_payload, _ = _reconstruct_sealed_catalog_bytes(
        path.read_bytes(), expected_sha256,
    )
    try:
        legacy_text = legacy_payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise QueueError("legacy completed-catalog is not UTF-8") from exc
    legacy = strict_json_text(legacy_text, f"legacy:{path}")
    legacy_summary = validate_catalog_data(
        legacy,
        expected_version=profile["catalog_version"],
        validate_release_ordering=False,
    )
    return legacy, expected_sha256, legacy_summary


def catalog_task_ids(catalog: dict[str, Any], mode: str) -> list[str]:
    """Return fixed task IDs for one catalog target in canonical order."""
    return [task["id"] for task in catalog["tasks"] if mode in task["applies_to"]]


def queue_prefix_hashes(queue: dict[str, Any]) -> dict[str, str]:
    """Hash the immutable pre-continuation ledger and its three prefixes."""
    return {
        "queue_prefix_sha256": sha256_bytes(canonical_json(queue)),
        "task_prefix_sha256": sha256_bytes(canonical_json(queue["tasks"])),
        "event_prefix_sha256": sha256_bytes(canonical_json(queue["events"])),
        "stage_prefix_sha256": sha256_bytes(canonical_json(queue["stage_history"])),
    }


def engine_sha256() -> str:
    return sha256_file(Path(__file__).resolve())


def bound_catalog_engine_sha256(catalog_sha256: str) -> str:
    profile = LEGACY_COMPLETE_CATALOGS.get(catalog_sha256)
    return profile["engine_sha256"] if profile else engine_sha256()


def validate_remediation_approval_engine_binding(
    approval: dict[str, Any], queue: dict[str, Any],
    expected_engine_sha256: str | None = None,
) -> None:
    """Fail closed if a v2 REMEDIATE approval predates this engine or slice ledger."""
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) != APPROVAL_CONTRACT_CURRENT:
        return
    if queue.get("target_mode") != "REMEDIATE":
        return
    if approval.get("engine_sha256") != (expected_engine_sha256 or engine_sha256()):
        raise QueueError("REMEDIATE approval engine identity drifted")
    if approval.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest"):
        raise QueueError("REMEDIATE approval phase-slice binding digest drifted")


def validate_partial_remediation_scope(value: Any, queue: dict[str, Any]) -> dict[str, Any]:
    """Validate a gate approval scoped to exact Finding IDs or phase-slice tasks."""
    if not isinstance(value, dict) or set(value) != PARTIAL_REMEDIATION_SCOPE_FIELDS:
        raise QueueError("partial remediation scope fields mismatch")
    if value.get("schema_version") != PARTIAL_REMEDIATION_SCOPE_SCHEMA:
        raise QueueError("partial remediation scope schema mismatch")
    finding_ids = _str_list(value.get("finding_ids"), "partial scope finding_ids")
    phase_task_ids = _str_list(value.get("phase_slice_task_ids"), "partial scope phase_slice_task_ids")
    if not finding_ids and not phase_task_ids:
        raise QueueError("partial remediation scope cannot be empty")
    if len(finding_ids) != len(set(finding_ids)) or len(phase_task_ids) != len(set(phase_task_ids)):
        raise QueueError("partial remediation scope contains duplicates")
    for finding_id in finding_ids:
        _string(finding_id, "partial scope finding_id", pattern=FINDING_ID)
    for task_id in phase_task_ids:
        _string(task_id, "partial scope phase_slice_task_id", pattern=SLUG)

    bindings_by_finding: dict[str, list[dict[str, Any]]] = {}
    task_ids_by_finding: dict[str, set[str]] = {}
    for binding in queue.get("phase_slice_bindings", []):
        if not isinstance(binding, dict):
            raise QueueError("partial remediation scope requires valid phase-slice bindings")
        finding_id = _string(
            binding.get("parent_finding_id"),
            "phase-slice parent_finding_id",
            pattern=FINDING_ID,
        )
        task_id = phase_slice_task_id(finding_id, binding["slice_id"])
        bindings_by_finding.setdefault(finding_id, []).append(binding)
        task_ids_by_finding.setdefault(finding_id, set()).add(task_id)

    scoped_findings = set(finding_ids)
    scoped_tasks = set(phase_task_ids)
    for task_id in scoped_tasks:
        record = queue["tasks"].get(task_id)
        binding = (
            record.get("definition", {}).get("phase_slice_binding")
            if isinstance(record, dict) else None
        )
        if not isinstance(binding, dict):
            raise QueueError(f"partial scope phase-slice task is invalid: {task_id}")
        scoped_findings.add(binding["parent_finding_id"])
    if not scoped_findings:
        raise QueueError("partial remediation scope has no derived Finding IDs")

    for finding_id in scoped_findings:
        parent_task_id = f"REMEDIATE-FINDING-{finding_id}"
        parent = queue["tasks"].get(parent_task_id)
        if (
            not isinstance(parent, dict)
            or parent.get("definition", {}).get("finding_binding", {}).get("finding_action")
            != "approval_required"
            or not bindings_by_finding.get(finding_id)
        ):
            raise QueueError(f"partial scope Finding has no phase-slice binding: {finding_id}")
        if scoped_tasks and finding_id in finding_ids:
            expected_tasks = task_ids_by_finding[finding_id]
            if not expected_tasks.issubset(scoped_tasks):
                raise QueueError(f"partial scope omits phase-slice tasks for Finding: {finding_id}")

    if scoped_tasks:
        valid_tasks = set().union(*task_ids_by_finding.values()) if task_ids_by_finding else set()
        if not scoped_tasks.issubset(valid_tasks):
            raise QueueError("partial scope references unknown phase-slice tasks")
    return {
        "schema_version": PARTIAL_REMEDIATION_SCOPE_SCHEMA,
        "finding_ids": sorted(scoped_findings),
        "phase_slice_task_ids": sorted(
            scoped_tasks or set().union(
                *(task_ids_by_finding[finding_id] for finding_id in scoped_findings)
            )
        ),
    }


def capability_registry_sha256(catalog: dict[str, Any]) -> str:
    binding = catalog["capability_registry"]["sha256"]
    return binding.removeprefix("sha256:")


def validate_new_post_audit_directory(
    post_audit: Path,
    *,
    queue_path: Path,
    audit_directory: Path,
) -> Path:
    """Validate an absent canonical post-audit path without creating it."""
    if not post_audit.is_absolute() or not AUDIT_DIR.fullmatch(post_audit.name):
        raise QueueError("post-audit directory must be an absolute canonical audit path")
    if post_audit.exists() or post_audit.is_symlink():
        raise QueueError("post-audit directory must be absent at continuation time")
    if not post_audit.parent.is_dir() or post_audit.parent.is_symlink():
        raise QueueError("post-audit parent must be an existing non-symlink directory")
    resolved = post_audit.resolve(strict=False)
    if resolved != post_audit:
        raise QueueError("post-audit directory must be a normalized non-symlink path")
    if resolved in {queue_path.resolve(), audit_directory.resolve()}:
        raise QueueError("post-audit directory must be distinct from source Queue and audit")
    return resolved


def continuation_authorization_bindings(
    queue: dict[str, Any], post_audit: Path, queue_path: Path,
) -> dict[str, Any]:
    """Return immutable bindings; this helper never grants approval."""
    if not queue_path.is_absolute() or queue_path.resolve() != queue_path:
        raise QueueError("continuation Queue path binding must be absolute and canonical")
    if queue.get("continuation") is not None:
        raise QueueError("queue already has a continuation marker")
    catalog, digest, _ = load_catalog(Path(queue["catalog_path"]))
    if digest != queue["catalog_sha256"]:
        raise QueueError("catalog hash drift")
    validate_current_lineage(queue)
    lineage = queue["audit_lineage"]
    prefixes = queue_prefix_hashes(queue)
    bindings: dict[str, Any] = {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "source_target_mode": "AUDIT",
        "target_mode": "REMEDIATE",
        "binding_revision": queue["revision"],
        "catalog_sha256": queue["catalog_sha256"],
        "capability_registry_sha256": capability_registry_sha256(catalog),
        "audit_id": lineage["audit_id"],
        "audit_artifact_hashes": lineage["artifact_hashes"],
        "audit_artifact_set_sha256": lineage["artifact_set_sha256"],
        "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
        **prefixes,
        "post_audit_directory": str(post_audit),
        "post_audit_pre_hash": "missing",
        "engine_sha256": engine_sha256(),
    }
    bindings["idempotency_key"] = sha256_bytes(canonical_json({
        "operation": CONTINUATION_OPERATION,
        "queue_id": bindings["queue_id"],
        "run_id": bindings["run_id"],
        "queue_path": bindings["queue_path"],
        "binding_revision": bindings["binding_revision"],
        "catalog_sha256": bindings["catalog_sha256"],
        "queue_prefix_sha256": bindings["queue_prefix_sha256"],
        "post_audit_directory": bindings["post_audit_directory"],
        "engine_sha256": bindings["engine_sha256"],
    }))
    return bindings


def validate_continuation_authorization(
    value: Any, queue: dict[str, Any], post_audit: Path, queue_path: Path,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != CONTINUATION_AUTH_FIELDS:
        raise QueueError("continuation authorization fields mismatch")
    if value.get("schema_version") != CONTINUATION_AUTH_SCHEMA:
        raise QueueError("continuation authorization schema mismatch")
    if value.get("operation") != CONTINUATION_OPERATION or value.get("decision") != "approved":
        raise QueueError("continuation authorization decision is invalid")
    _string(value.get("approver"), "continuation approver", pattern=SLUG)
    _string(value.get("rationale"), "continuation rationale")
    parse_time(value.get("issued_at"), "continuation issued_at")
    expected_false = (
        "remediation_authority", "external_side_effect", "data_leaves_device",
        "sensitive_data_included", "raw_session_content_included",
    )
    if any(value.get(field) is not False for field in expected_false):
        raise QueueError("continuation authorization cannot grant mutation or export authority")
    if value.get("expires_on_drift") is not True:
        raise QueueError("continuation authorization must expire on drift")
    if value.get("plan_digest") is not None or value.get("target_bindings_digest") is not None:
        raise QueueError("continuation authorization cannot carry a remediation plan or targets")
    expected = continuation_authorization_bindings(queue, post_audit, queue_path)
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(f"continuation authorization binding mismatch: {field}")
    return value


def continuation_event_detail(marker: dict[str, Any], added: int) -> str:
    return (
        f"authorization_sha256={marker['authorization_sha256']}; "
        f"remediation_authority=false; added_fixed_tasks={added}"
    )


def _sha_or_none(value: Any, label: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not SHA256.fullmatch(value):
        raise QueueError(f"{label} must be SHA-256 or null")
    return value


def successful_result_hashes(queue: dict[str, Any]) -> list[dict[str, str]]:
    """Return stable hashes for successful stored results without raw evidence."""
    rows = []
    for task_id, record in sorted(queue["tasks"].items()):
        if record.get("status") != "SUCCEEDED" or record.get("result") is None:
            continue
        rows.append({
            "task_id": task_id,
            "result_sha256": sha256_bytes(canonical_json(record["result"])),
        })
    return rows


def _validate_successful_result_hashes(
    value: Any, queue: dict[str, Any], *, legacy: bool = False,
) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise QueueError("preserved successful result hashes must be a list")
    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for index, item in enumerate(value):
        if not isinstance(item, dict) or set(item) != {"task_id", "result_sha256"}:
            raise QueueError(f"invalid preserved successful result row {index}")
        task_id = _string(item.get("task_id"), f"preserved result task {index}", pattern=SLUG)
        digest = _sha_or_none(item.get("result_sha256"), f"preserved result hash {index}")
        if task_id in seen or digest is None:
            raise QueueError("duplicate or null preserved successful result hash")
        record = queue["tasks"].get(task_id)
        if not record or record.get("status") != "SUCCEEDED" or record.get("result") is None:
            raise QueueError(f"preserved result is not a successful task: {task_id}")
        if digest != sha256_bytes(canonical_json(record["result"])):
            raise QueueError(f"preserved successful result hash drifted: {task_id}")
        seen.add(task_id)
        rows.append({"task_id": task_id, "result_sha256": digest})
    if not legacy and rows != successful_result_hashes(queue):
        raise QueueError("preserved successful result set is incomplete")
    return rows


def _queue_audit_bindings(queue: dict[str, Any]) -> dict[str, Any]:
    lineage = queue.get("audit_lineage") or {}
    return {
        "audit_id": lineage.get("audit_id"),
        "audit_artifact_set_sha256": lineage.get("artifact_set_sha256"),
        "finding_snapshot_sha256": queue.get("finding_snapshot_sha256"),
        "plan_digest": queue.get("plan_digest"),
        "target_bindings_digest": queue.get("target_bindings_digest"),
        "phase_slice_bindings_digest": queue.get("phase_slice_bindings_digest"),
    }


def stored_remediation_approval_engine_sha256(queue: dict[str, Any]) -> str | None:
    """Return the predecessor identity when a compatible Queue spans one engine update."""
    if (
        queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY)
        != APPROVAL_CONTRACT_CURRENT
        or queue.get("target_mode") != "REMEDIATE"
    ):
        return None
    engines: set[str] = set()
    for record in queue.get("tasks", {}).values():
        if not isinstance(record, dict):
            continue
        approval = record.get("approval")
        definition = record.get("definition") or {}
        if approval is None or definition.get("action_class") not in {"A3", "A4"}:
            continue
        engine = _sha_or_none(approval.get("engine_sha256"), "stored approval engine_sha256")
        if engine is not None:
            engines.add(engine)
    if len(engines) > 1:
        allowed = COMPATIBLE_ENGINE_PREDECESSORS | {engine_sha256()}
        if not engines.issubset(allowed):
            raise QueueError("stored REMEDIATE approval engine identities drifted")
        return (
            "a5bda84596b762ea33f24d5f0e9802fef2b03b7250fe807544399c823c74995a"
            if "a5bda84596b762ea33f24d5f0e9802fef2b03b7250fe807544399c823c74995a"
            in engines
            else sorted(engines)[0]
        )
    return next(iter(engines), None)
