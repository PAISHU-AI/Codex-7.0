
def validate_selected_profile_settlement(value,outcome):
    if not isinstance(value,dict) or set(value)!=V4_FIELDS:
        raise QueueError("v4 settlement shape invalid")
    if outcome!="SUCCEEDED" or value.get("agent_runtime_mutation") is not False or value.get("durable_memory_union_authorized") is not False or value.get("successor_required") is not False or value.get("actor_attribution")!="unknown" or value.get("settlement_status")!="current_profile_ready":
        raise QueueError("v4 authority or outcome invalid")
    before=validate_profile_snapshot(value["before"])
    after=validate_profile_snapshot(value["after"])
    if before!=after or value.get("observed_changes") is not False:
        raise QueueError("v4 within-settlement memory drift")
    if len(_str_list(value["audit_evidence_refs"],"v4 evidence refs",nonempty=True))<2:
        raise QueueError("v4 requires before and after evidence")
    profile=value["profile_binding"]
    if not isinstance(profile,dict) or set(profile)!={"contract_sha256","source_manifest_sha256","runtime_manifest_sha256","note_sha256","note_size"}:
        raise QueueError("v4 profile binding fields invalid")
    for field in ("contract_sha256","source_manifest_sha256","runtime_manifest_sha256","note_sha256"):
        if not isinstance(profile[field],str) or not SHA256.fullmatch(profile[field]):
            raise QueueError("v4 profile binding hash invalid")
    binding=value["source_selection"]
    if not isinstance(binding,dict) or set(binding)!={"path","sha256","code_sha256","selected_inventory_sha256"} or not all(isinstance(binding[k],str) and SHA256.fullmatch(binding[k]) for k in ("sha256","code_sha256","selected_inventory_sha256")):
        raise QueueError("v4 rights binding shape invalid")
    if value["profile_binding"]["contract_sha256"]!=SELECTED_CONTRACT_SHA256:
        raise QueueError("v4 contract binding invalid")
    return value

_v3_live_binding=validate_current_profile_live_binding
_v3_zip_validation=validate_current_profile_zip

def validate_current_profile_live_binding(queue,value):
    if value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V7:
        return validate_v7_profile_live_binding(queue,value)
    if value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V6:
        return validate_v6_profile_live_binding(queue,value)
    if value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V5:
        return validate_v5_profile_live_binding(queue,value)
    if value.get("schema_version")!=FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:
        return _v3_live_binding(queue,value)
    validate_selected_profile_settlement(value,"SUCCEEDED")
    if value["after"]!=current_profile_memory_snapshot(queue):raise QueueError("v4 memory snapshot drift")
    project=Path(queue["project_root"]);policy=selected_policy(project,value)
    if value["profile_binding"]!=selected_profile_binding(project,policy):raise QueueError("v4 projection input drift")

def validate_current_profile_zip(queue,value):
    if value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V7:
        return validate_v7_profile_zip(queue,value)
    if value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V6:
        return validate_v6_profile_zip(queue,value)
    if value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V5:
        return validate_v5_profile_zip(queue,value)
    if value.get("schema_version")!=FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:return _v3_zip_validation(queue,value)
    validate_current_profile_live_binding(queue,value)
    project=Path(queue["project_root"]);policy=selected_policy(project,value)
    from audit_asset_pack_freshness import source_contract_inventory
    from current_package_contract import validate_current_archive,scrub_package_brand_bytes
    inventory,missing=source_contract_inventory(project)
    if missing:raise QueueError("v4 source missing")
    archive=project/"输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
    forbidden=frozenset(row["sha256"] for side in ("portable_entries","live_entries") for row in value["after"][side] if row["kind"]=="file" and protected_memory_path(row["path"]))
    runtime=policy.projected_files()["00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"]
    validate_current_archive(archive,forbidden_payload_hashes=forbidden,expected_runtime_manifest=scrub_package_brand_bytes(runtime))
    return policy.validate_zip(archive,policy.expected(inventory))

def selected_build_arguments(value):
    if value.get("schema_version") not in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V4,FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,FRESH_MEMORY_SETTLEMENT_SCHEMA_V6,FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,FRESH_MEMORY_SETTLEMENT_SCHEMA_V8}:return []
    b=value["source_selection"]
    argv=["--source-selection",b["path"],"--source-selection-sha256",b["sha256"]]
    if value["schema_version"]==FRESH_MEMORY_SETTLEMENT_SCHEMA_V5:argv.append("--source-selection-v2")
    if value["schema_version"] in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V6,FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,FRESH_MEMORY_SETTLEMENT_SCHEMA_V8}:argv.append("--source-selection-v3")
    return argv

def selected_exit_fields(queue,value):
    if value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V7:
        policy=v7_selected_policy(Path(queue["project_root"]),value)
        return {"selected_source":policy.source_parity(),"source_selection_sha256":policy.digest}
    if value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V6:
        policy=v6_selected_policy(Path(queue["project_root"]),value)
        return {"selected_source":policy.source_parity(),"source_selection_sha256":policy.digest}
    if value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V5:
        policy=v5_selected_policy(Path(queue["project_root"]),value)
        return {"selected_source":policy.source_parity(),"source_selection_sha256":policy.digest}
    if value.get("schema_version")!=FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:return {}
    p=selected_policy(Path(queue["project_root"]),value)
    return {"selected_source":p.parity(),"source_selection_sha256":p.digest}


# Additive v5: v4's frozen contract and policy remain historical evidence.
FRESH_MEMORY_SETTLEMENT_SCHEMA_V5 = "paishu-ceo-agent/fresh-memory-settlement-v5"
V5_SELECTED_CONTRACT_SHA256 = "d953333cc93a717f8d570231158d6bdff3dc0d319a187ed87d6a2f2d820368fa"
V5_RIGHTS_SELECTION_CODE_SHA256 = "7abf9b1231a8aed2026887e854adbb56f94640407f408bdc7315308146dedb96"
V5_RIGHTS_SELECTION_BASE_CODE_SHA256 = "8a2cf5040d69561130c598159261cbef506c2ac33358f0211f7b6eeaeb90efda"


def v5_selected_policy(project,value):
    import importlib.util
    import sys
    contract=project/"scripts/current_package_contract.py"
    selector=project/"scripts/rights_source_selection_v2.py"
    selector_base=project/"scripts/rights_source_selection.py"
    for path,digest in ((contract,V5_SELECTED_CONTRACT_SHA256),(selector,V5_RIGHTS_SELECTION_CODE_SHA256),(selector_base,V5_RIGHTS_SELECTION_BASE_CODE_SHA256)):
        if path.resolve()!=path or path.is_symlink() or not path.is_file() or sha256_file(path)!=digest:
            raise QueueError("v5 selected-profile implementation drift")
    binding=value.get("source_selection")
    if not isinstance(binding,dict) or set(binding)!={"path","sha256","code_sha256","selected_inventory_sha256"} or binding.get("code_sha256")!=V5_RIGHTS_SELECTION_CODE_SHA256:
        raise QueueError("v5 source selection binding invalid")
    scripts=str(project/"scripts")
    if scripts not in sys.path:sys.path.insert(0,scripts)
    spec=importlib.util.spec_from_file_location("queue_rights_selection_v2",selector)
    if spec is None or spec.loader is None:raise QueueError("v5 source selection unavailable")
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    policy=module.Selection(project,Path(binding["path"]),binding["sha256"])
    if policy.policy["selected_source_inventory_sha256"]!=binding["selected_inventory_sha256"]:
        raise QueueError("v5 selected inventory binding drift")
    parity=policy.source_parity()
    if parity.get("code_source_parity") is not True or parity.get("selected_code_source_parity") is not True or parity.get("runtime_state_content_read") is not False:
        raise QueueError("v5 selected code-source parity failed")
    return policy


def v5_profile_binding(project,policy):
    from current_package_contract import render_condensed_runtime_memory
    source=project/"00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"
    runtime_path=project/"00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
    projected=policy.project_bytes("00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json",runtime_path.read_bytes())
    note=render_condensed_runtime_memory(json.loads(projected)).encode()
    manifest=json.loads(policy.project_bytes("00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json",source.read_bytes()))
    row={"path":"CURRENT_PACKAGE_RUNTIME.md","type":"file","mode":420,"size":len(note),"sha256":sha256_bytes(note)}
    rows_sha256=sha256_bytes(json.dumps([row],ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
    if manifest.get("rows")!=[row] or manifest.get("inventory_digest")!=rows_sha256 or manifest.get("mutation_authority") is not False:
        raise QueueError("v5 selected note source manifest drift")
    return {"contract_sha256":V5_SELECTED_CONTRACT_SHA256,"source_manifest_sha256":sha256_file(source),"runtime_manifest_sha256":sha256_file(runtime_path),"note_sha256":sha256_bytes(note),"note_size":len(note)}


def validate_v5_profile_settlement(value,outcome):
    if not isinstance(value,dict) or set(value)!=V4_FIELDS or value.get("schema_version")!=FRESH_MEMORY_SETTLEMENT_SCHEMA_V5:
        raise QueueError("v5 settlement shape invalid")
    if outcome!="SUCCEEDED" or value.get("agent_runtime_mutation") is not False or value.get("durable_memory_union_authorized") is not False or value.get("successor_required") is not False or value.get("actor_attribution")!="unknown" or value.get("settlement_status")!="current_profile_ready":
        raise QueueError("v5 authority or outcome invalid")
    before=validate_profile_snapshot(value["before"]);after=validate_profile_snapshot(value["after"])
    if before!=after or value.get("observed_changes") is not False:
        raise QueueError("v5 within-settlement memory drift")
    evidence=_str_list(value["audit_evidence_refs"],"v5 evidence refs",nonempty=True)
    if len(evidence)<2 or len(set(evidence))<2:
        raise QueueError("v5 requires independent before and after evidence")
    profile=value["profile_binding"]
    if not isinstance(profile,dict) or set(profile)!={"contract_sha256","source_manifest_sha256","runtime_manifest_sha256","note_sha256","note_size"} or profile.get("contract_sha256")!=V5_SELECTED_CONTRACT_SHA256:
        raise QueueError("v5 Current contract binding invalid")
    for field in ("contract_sha256","source_manifest_sha256","runtime_manifest_sha256","note_sha256"):
        if not isinstance(profile[field],str) or not SHA256.fullmatch(profile[field]):raise QueueError("v5 profile digest invalid")
    if type(profile["note_size"]) is not int or profile["note_size"]<0:raise QueueError("v5 note size invalid")
    binding=value["source_selection"]
    if not isinstance(binding,dict) or set(binding)!={"path","sha256","code_sha256","selected_inventory_sha256"} or binding.get("code_sha256")!=V5_RIGHTS_SELECTION_CODE_SHA256 or not all(isinstance(binding[k],str) and SHA256.fullmatch(binding[k]) for k in ("sha256","code_sha256","selected_inventory_sha256")) or not isinstance(binding["path"],str):
        raise QueueError("v5 source selection binding invalid")
    return value


def validate_v5_profile_live_binding(queue,value):
    validate_v5_profile_settlement(value,"SUCCEEDED")
    if value["after"]!=current_profile_memory_snapshot(queue):raise QueueError("v5 memory snapshot drift")
    project=Path(queue["project_root"]);policy=v5_selected_policy(project,value)
    if value["profile_binding"]!=v5_profile_binding(project,policy):raise QueueError("v5 projection input drift")


def validate_v5_profile_zip(queue,value):
    validate_v5_profile_live_binding(queue,value)
    project=Path(queue["project_root"]);policy=v5_selected_policy(project,value)
    from audit_asset_pack_freshness import source_contract_inventory
    from current_package_contract import validate_current_archive,scrub_package_brand_bytes
    inventory,missing=source_contract_inventory(project)
    if missing:raise QueueError("v5 source missing")
    archive=project/"输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
    forbidden=frozenset(row["sha256"] for side in ("portable_entries","live_entries") for row in value["after"][side] if row["kind"]=="file" and protected_memory_path(row["path"]))
    runtime=policy.projected_files()["00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"]
    validate_current_archive(archive,forbidden_payload_hashes=forbidden,expected_runtime_manifest=scrub_package_brand_bytes(runtime))
    return policy.validate_zip(archive,policy.expected(inventory))


# Additive v6: internal-only Current selection. V4/V5 historical pins stay frozen.
FRESH_MEMORY_SETTLEMENT_SCHEMA_V6 = "paishu-ceo-agent/fresh-memory-settlement-v6"
V6_FIELDS = V4_FIELDS | {"current_pre_hashes"}
V6_SELECTED_CONTRACT_SHA256 = "d953333cc93a717f8d570231158d6bdff3dc0d319a187ed87d6a2f2d820368fa"
V6_RIGHTS_SELECTION_CODE_SHA256 = "c3a4a7ff49a8e40bacf11bce448983939630a2672a77a63175f8773fb7620593"
V6_RIGHTS_SELECTION_V2_CODE_SHA256 = "9e6051aafab0a33aa1be76c5fcf518fc4a7cf542bb7110c6038d89a667f467e2"
V6_RIGHTS_SELECTION_BASE_CODE_SHA256 = "143ba85437696c9ae5dce460f9bddb00d1a02702ac5ace4a9462288a08f0af14"
V6_INTERNAL_POLICY_RELATIVE = "00_RUNTIME_GOVERNANCE/evolution/five-skill-retirement-20260925/CURRENT-INTERNAL-SOURCE-SELECTION-V8-CANDIDATE.json"
V6_INTERNAL_POLICY_SHA256 = "a5b39cf6bde34249329eb6efd6eb3c5aa77f801440e806cf6dc479a376031083"
V6_SELECTED_INVENTORY_SHA256 = "4e7e3d950bbc8a53e387161daded66ab61cd13eb3911bd25c7ce4efef0e1786f"
V6_SELECTED_SKILL_COUNT = 354
V6_SOURCE_FIELDS = {"path", "sha256", "code_sha256", "v2_code_sha256", "base_code_sha256", "selected_inventory_sha256", "selected_skill_count", "scope"}

def validate_v6_profile_settlement(value, outcome):
    if not isinstance(value, dict) or set(value) != V6_FIELDS or value.get("schema_version") != FRESH_MEMORY_SETTLEMENT_SCHEMA_V6:
        raise QueueError("v6 settlement shape invalid")
    if outcome != "SUCCEEDED" or value.get("agent_runtime_mutation") is not False or value.get("durable_memory_union_authorized") is not False or value.get("successor_required") is not False or value.get("actor_attribution") != "unknown" or value.get("settlement_status") != "current_profile_ready":
        raise QueueError("v6 authority or outcome invalid")
    before = validate_profile_snapshot(value["before"]); after = validate_profile_snapshot(value["after"])
    if before != after or value.get("observed_changes") is not False:
        raise QueueError("v6 within-settlement memory drift")
    refs = _str_list(value["audit_evidence_refs"], "v6 evidence refs", nonempty=True)
    if len(refs) < 2 or len(set(refs)) < 2:
        raise QueueError("v6 requires independent before and after evidence")
    profile = value["profile_binding"]
    if not isinstance(profile, dict) or set(profile) != {"contract_sha256", "source_manifest_sha256", "runtime_manifest_sha256", "note_sha256", "note_size"} or profile.get("contract_sha256") != V6_SELECTED_CONTRACT_SHA256:
        raise QueueError("v6 Current contract binding invalid")
    for field in ("contract_sha256", "source_manifest_sha256", "runtime_manifest_sha256", "note_sha256"):
        if not isinstance(profile[field], str) or not SHA256.fullmatch(profile[field]): raise QueueError("v6 profile digest invalid")
    if type(profile["note_size"]) is not int or profile["note_size"] < 0: raise QueueError("v6 note size invalid")
    binding = value["source_selection"]
    if not isinstance(binding, dict) or set(binding) != V6_SOURCE_FIELDS or binding.get("sha256") != V6_INTERNAL_POLICY_SHA256 or binding.get("code_sha256") != V6_RIGHTS_SELECTION_CODE_SHA256 or binding.get("v2_code_sha256") != V6_RIGHTS_SELECTION_V2_CODE_SHA256 or binding.get("base_code_sha256") != V6_RIGHTS_SELECTION_BASE_CODE_SHA256 or binding.get("selected_inventory_sha256") != V6_SELECTED_INVENTORY_SHA256 or binding.get("selected_skill_count") != V6_SELECTED_SKILL_COUNT or binding.get("scope") != "current-internal-only" or not isinstance(binding.get("path"), str):
        raise QueueError("v6 internal source binding invalid")
    prehashes = value["current_pre_hashes"]
    if not isinstance(prehashes, dict) or len(prehashes) != 6 or any(not isinstance(path, str) or not isinstance(digest, str) or not SHA256.fullmatch(digest) for path, digest in prehashes.items()):
        raise QueueError("v6 exact-six prehash binding invalid")
    return value

def v6_selected_policy(project, value):
    import importlib.util
    import sys
    for relative, expected in (("scripts/current_package_contract.py", V6_SELECTED_CONTRACT_SHA256), ("scripts/rights_source_selection_v3.py", V6_RIGHTS_SELECTION_CODE_SHA256), ("scripts/rights_source_selection_v2.py", V6_RIGHTS_SELECTION_V2_CODE_SHA256), ("scripts/rights_source_selection.py", V6_RIGHTS_SELECTION_BASE_CODE_SHA256)):
        path = project / relative
        if path.resolve() != path or path.is_symlink() or not path.is_file() or sha256_file(path) != expected:
            raise QueueError("v6 selected-profile implementation drift")
    binding = value["source_selection"]
    policy_path = project / V6_INTERNAL_POLICY_RELATIVE
    if binding["path"] != str(policy_path) or policy_path.resolve() != policy_path or policy_path.is_symlink() or not policy_path.is_file() or sha256_file(policy_path) != V6_INTERNAL_POLICY_SHA256:
        raise QueueError("v6 exact internal policy drift")
    scripts = str(project / "scripts")
    if scripts not in sys.path: sys.path.insert(0, scripts)
    spec = importlib.util.spec_from_file_location("queue_rights_selection_v3", project / "scripts/rights_source_selection_v3.py")
    if spec is None or spec.loader is None: raise QueueError("v6 selection implementation unavailable")
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    policy = module.Selection(project, policy_path, binding["sha256"])
    if policy.policy["selected_source_inventory_sha256"] != binding["selected_inventory_sha256"] or policy.selected_skill_count != V6_SELECTED_SKILL_COUNT:
        raise QueueError("v6 selected inventory binding drift")
    parity = policy.source_parity()
    if parity.get("code_source_parity") is not True or parity.get("selected_code_source_parity") is not True or parity.get("runtime_state_content_read") is not False:
        raise QueueError("v6 selected code-source parity failed")
    return policy

def v6_profile_binding(project, policy):
    return v5_profile_binding(project, policy)

def validate_v6_profile_live_binding(queue, value):
    validate_v6_profile_settlement(value, "SUCCEEDED")
    project = Path(queue["project_root"])
    if set(value["current_pre_hashes"]) != set(_current_exact_six(queue)):
        raise QueueError("v6 exact-six target set drift")
    if value["after"] != current_profile_memory_snapshot(queue): raise QueueError("v6 memory snapshot drift")
    policy = v6_selected_policy(project, value)
    if value["profile_binding"] != v6_profile_binding(project, policy): raise QueueError("v6 projection input drift")

def validate_v6_current_prestate(queue, value, approved_prehashes):
    targets = _current_exact_six(queue)
    if not isinstance(approved_prehashes, dict) or set(approved_prehashes) != set(targets) or approved_prehashes != value.get("current_pre_hashes"):
        raise QueueError("v6 Current exact-six approval drift")
    for target in targets:
        path = Path(target)
        if path.resolve() != path or path.is_symlink() or not path.is_file() or sha256_file(path) != approved_prehashes[target]:
            raise QueueError("v6 Current exact-six prestate drift")
    return dict(approved_prehashes)

def validate_v6_profile_zip(queue, value):
    validate_v6_profile_live_binding(queue, value)
    project = Path(queue["project_root"]); policy = v6_selected_policy(project, value)
    from audit_asset_pack_freshness import source_contract_inventory
    from current_package_contract import validate_current_archive, scrub_package_brand_bytes
    inventory, missing = source_contract_inventory(project)
    if missing: raise QueueError("v6 source missing")
    archive = project / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
    forbidden = frozenset(row["sha256"] for side in ("portable_entries", "live_entries") for row in value["after"][side] if row["kind"] == "file" and protected_memory_path(row["path"]))
    runtime = policy.projected_files()["00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"]
    validate_current_archive(archive, forbidden_payload_hashes=forbidden, expected_runtime_manifest=scrub_package_brand_bytes(runtime))
    return policy.validate_zip(archive, policy.expected(inventory))

def healthy_current_hashes(queue):
    targets = _current_exact_six(queue)
    hashes = {}
    for target in targets:
        path = Path(target)
        if path.resolve() != path or path.is_symlink() or not path.is_file():
            raise QueueError("healthy Current exact-six target missing or unsafe")
        hashes[target] = sha256_file(path)
    return targets, hashes


def healthy_current_checksum_bindings(queue, hashes):
    project = Path(queue["project_root"])
    triples = [
        (CURRENT_PACKAGE_TARGETS[1], CURRENT_PACKAGE_TARGETS[0]),
        (CURRENT_PACKAGE_TARGETS[3], CURRENT_PACKAGE_TARGETS[2]),
        (CURRENT_PACKAGE_TARGETS[5], CURRENT_PACKAGE_TARGETS[4]),
    ]
    result = {}
    for sidecar_rel, artifact_rel in triples:
        sidecar = str((project / sidecar_rel).resolve())
        artifact = str((project / artifact_rel).resolve())
        try:
            raw = Path(sidecar).read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise QueueError("healthy Current checksum sidecar unreadable") from exc
        expected = f"{hashes[artifact]}  {Path(artifact).name}\n"
        if raw != expected:
            raise QueueError("healthy Current checksum sidecar drift")
        result[sidecar] = {"artifact": artifact, "declared_sha256": hashes[artifact]}
    return result


def healthy_current_eligibility(queue, record):
    if _delegated_current_build_records(queue):
        raise QueueError("healthy Current acceptance cannot replace delegated rebuild")
    if any(
        (item.get("definition", {}).get("finding_binding") or {}).get("finding_id")
        == "G15-CURRENT-PACKAGE-FRESHNESS"
        for item in queue.get("tasks", {}).values()
    ) or any(
        (item.get("definition", {}).get("phase_slice_binding") or {}).get("parent_finding_id")
        == "G15-CURRENT-PACKAGE-FRESHNESS"
        for item in queue.get("tasks", {}).values()
    ):
        raise QueueError("healthy Current acceptance requires no G15 finding or slice")
    scope = validate_prebinding_finding_scope(queue)
    target = queue.get("tasks", {}).get("REMEDIATE-TARGET-BINDINGS", {})
    if (
        not isinstance(scope, dict)
        or scope.get("selected_finding_ids") != []
        or (target.get("result") or {}).get("finding_bindings") != []
        or queue.get("target_bindings_digest") != sha256_bytes(canonical_json([]))
        or queue.get("phase_slice_bindings") != []
        or queue.get("phase_slice_bindings_digest") != sha256_bytes(canonical_json([]))
    ):
        raise QueueError("healthy Current acceptance requires an empty no-mutation plan")
    for task_id in HEALTHY_CURRENT_EVIDENCE_TASKS:
        evidence = queue.get("tasks", {}).get(task_id, {})
        if evidence.get("status") != "SUCCEEDED" or (evidence.get("result") or {}).get("outcome") != "SUCCEEDED":
            raise QueueError(f"healthy Current evidence is incomplete: {task_id}")
    settlement = (queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"].get("result") or {}).get("memory_settlement")
    if not isinstance(settlement, dict) or settlement.get("schema_version") not in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V4,FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,FRESH_MEMORY_SETTLEMENT_SCHEMA_V6,FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,FRESH_MEMORY_SETTLEMENT_SCHEMA_V8}:
        raise QueueError("healthy Current acceptance requires successful selected-profile settlement")
    validate_current_profile_live_binding(queue, settlement)
    return settlement


def healthy_current_expected(queue, record, queue_path, queue_sha, revision):
    settlement = healthy_current_eligibility(queue, record)
    targets, hashes = healthy_current_hashes(queue)
    package = validate_current_profile_zip(queue, settlement)
    return {
        "schema_version": HEALTHY_CURRENT_ACCEPTANCE_SCHEMA,
        "operation": HEALTHY_CURRENT_ACCEPTANCE_OPERATION,
        "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
        "queue_id": queue["queue_id"], "run_id": queue["run_id"],
        "queue_path": str(queue_path), "queue_revision": revision,
        "queue_sha256": queue_sha, "catalog_sha256": queue["catalog_sha256"],
        "audit_id": queue["audit_lineage"]["audit_id"],
        "audit_artifact_set_sha256": queue["audit_lineage"]["artifact_set_sha256"],
        "post_audit_id": queue["post_audit_lineage"]["audit_id"],
        "post_audit_artifact_set_sha256": queue["post_audit_lineage"]["artifact_set_sha256"],
        "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
        "post_finding_snapshot_sha256": queue["post_finding_snapshot_sha256"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "target_realpaths": targets, "current_hashes": hashes,
        "current_surface_digest": sha256_bytes(canonical_json(hashes)),
        "profile_binding": json.loads(json.dumps(settlement["profile_binding"])),
        "source_selection": json.loads(json.dumps(settlement["source_selection"])),
        "package_validation": json.loads(json.dumps(package)),
        "checksum_bindings": healthy_current_checksum_bindings(queue, hashes),
        "evidence_task_ids": HEALTHY_CURRENT_EVIDENCE_TASKS,
        "expires_on_drift": True, "build_performed": False,
        "runtime_mutation": False, "mutation_authority": False,
        "sensitive_data_included": False, "raw_session_content_included": False,
    }


def validate_healthy_current_acceptance_receipt(value, queue, record):
    if not isinstance(value, dict) or set(value) != HEALTHY_CURRENT_ACCEPTANCE_FIELDS:
        raise QueueError("healthy Current acceptance fields mismatch")
    queue_path = Path(value.get("queue_path", ""))
    if not queue_path.is_absolute() or queue_path.resolve() != queue_path or queue_path.is_symlink():
        raise QueueError("healthy Current Queue path is unsafe")
    _int(value.get("queue_revision"), "healthy Current queue_revision", 0, 2**63 - 1)
    _sha_or_none(value.get("queue_sha256"), "healthy Current queue_sha256")
    parse_time(value.get("issued_at"), "healthy Current issued_at")
    expected = healthy_current_expected(
        queue, record, queue_path, value["queue_sha256"], value["queue_revision"],
    )
    expected["issued_at"] = value["issued_at"]
    if value != expected:
        raise QueueError("healthy Current acceptance binding drift")
    return value


def accept_healthy_current(path, packet_path, revision, expected_queue_sha256):
    with locked(path):
        queue, queue_sha = read_private_json_with_sha(path)
        validate_queue_data(queue, path=path)
        record = queue.get("tasks", {}).get("VERIFY-BUILD-CURRENT-PACKAGE", {})
        if (
            queue.get("revision") != revision
            or queue_sha != expected_queue_sha256
            or record.get("status") != "WAITING_APPROVAL"
            or record.get("approval") is not None
            or record.get("lease") is not None
            or record.get("result") is not None
            or record.get("attempts") != 0
        ):
            raise QueueError("healthy Current acceptance is outside its exact boundary")
        packet, _ = read_private_json_with_sha(packet_path)
        if (
            packet.get("queue_revision") != revision
            or packet.get("queue_sha256") != queue_sha
            or packet.get("queue_path") != str(path)
        ):
            raise QueueError("healthy Current acceptance predecessor binding drift")
        validate_healthy_current_acceptance_receipt(packet, queue, record)
        before = healthy_current_hashes(queue)[1]
        candidate = json.loads(json.dumps(queue))
        accepted = candidate["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]
        accepted["status"] = "SUCCEEDED"
        accepted["result"] = {
            "schema_version": RESULT_SCHEMA,
            "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
            "outcome": "SUCCEEDED",
            "redacted_summary": "Accepted an already-current exact-six package without rebuilding it.",
            "evidence_refs": ["healthy-current-acceptance-v1"],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
            "healthy_current_acceptance": packet,
        }
        append_event(candidate, "HEALTHY_CURRENT_ACCEPTED", "VERIFY-BUILD-CURRENT-PACKAGE", "build_performed=false; targets=6")
        refresh(candidate)
        candidate["revision"] += 1
        candidate["updated_at"] = now()
        if healthy_current_hashes(queue)[1] != before:
            raise QueueError("healthy Current changed during acceptance")
        validate_queue_data(candidate, path=path)
        atomic_write(path, candidate)
        return candidate


# Additive V7: the approved V10 personal Current source is a new immutable policy pin.
FRESH_MEMORY_SETTLEMENT_SCHEMA_V7 = "paishu-ceo-agent/fresh-memory-settlement-v7"
V7_FIELDS = V6_FIELDS
V7_SELECTED_CONTRACT_SHA256 = V6_SELECTED_CONTRACT_SHA256
V7_RIGHTS_SELECTION_CODE_SHA256 = V6_RIGHTS_SELECTION_CODE_SHA256
V7_RIGHTS_SELECTION_V2_CODE_SHA256 = V6_RIGHTS_SELECTION_V2_CODE_SHA256
V7_RIGHTS_SELECTION_BASE_CODE_SHA256 = V6_RIGHTS_SELECTION_BASE_CODE_SHA256
V7_INTERNAL_POLICY_RELATIVE = "00_RUNTIME_GOVERNANCE/evolution/five-skill-retirement-20260925/CURRENT-INTERNAL-SOURCE-SELECTION-V10-CANDIDATE.json"
V7_INTERNAL_POLICY_SHA256 = "197377a4f1a798bbc35aaeb64cb4eb5565595e326706b78ab0703560709caa3a"
V7_SELECTED_INVENTORY_SHA256 = "0a137ddc7673ccae1b6462ad37d289d928a16964f218e63644230ec59624b498"
V7_SELECTED_SKILL_COUNT = 354
V7_SOURCE_FIELDS = V6_SOURCE_FIELDS

def validate_v7_profile_settlement(value, outcome):
    if not isinstance(value, dict) or set(value) != V7_FIELDS or value.get("schema_version") != FRESH_MEMORY_SETTLEMENT_SCHEMA_V7:
        raise QueueError("v7 settlement shape invalid")
    if outcome != "SUCCEEDED" or value.get("agent_runtime_mutation") is not False or value.get("durable_memory_union_authorized") is not False or value.get("successor_required") is not False or value.get("actor_attribution") != "unknown" or value.get("settlement_status") != "current_profile_ready":
        raise QueueError("v7 authority or outcome invalid")
    before = validate_profile_snapshot(value["before"]); after = validate_profile_snapshot(value["after"])
    if before != after or value.get("observed_changes") is not False:
        raise QueueError("v7 within-settlement memory drift")
    refs = _str_list(value["audit_evidence_refs"], "v7 evidence refs", nonempty=True)
    if len(refs) < 2 or len(set(refs)) < 2:
        raise QueueError("v7 requires independent before and after evidence")
    profile = value["profile_binding"]
    if not isinstance(profile, dict) or set(profile) != {"contract_sha256", "source_manifest_sha256", "runtime_manifest_sha256", "note_sha256", "note_size"} or profile.get("contract_sha256") != V7_SELECTED_CONTRACT_SHA256:
        raise QueueError("v7 Current contract binding invalid")
    for field in ("contract_sha256", "source_manifest_sha256", "runtime_manifest_sha256", "note_sha256"):
        if not isinstance(profile[field], str) or not SHA256.fullmatch(profile[field]): raise QueueError("v7 profile digest invalid")
    if type(profile["note_size"]) is not int or profile["note_size"] < 0: raise QueueError("v7 note size invalid")
    binding = value["source_selection"]
    if not isinstance(binding, dict) or set(binding) != V7_SOURCE_FIELDS or binding.get("sha256") != V7_INTERNAL_POLICY_SHA256 or binding.get("code_sha256") != V7_RIGHTS_SELECTION_CODE_SHA256 or binding.get("v2_code_sha256") != V7_RIGHTS_SELECTION_V2_CODE_SHA256 or binding.get("base_code_sha256") != V7_RIGHTS_SELECTION_BASE_CODE_SHA256 or binding.get("selected_inventory_sha256") != V7_SELECTED_INVENTORY_SHA256 or binding.get("selected_skill_count") != V7_SELECTED_SKILL_COUNT or binding.get("scope") != "current-internal-only" or not isinstance(binding.get("path"), str):
        raise QueueError("v7 internal source binding invalid")
    prehashes = value["current_pre_hashes"]
    if not isinstance(prehashes, dict) or len(prehashes) != 6 or any(not isinstance(path, str) or not isinstance(digest, str) or not SHA256.fullmatch(digest) for path, digest in prehashes.items()):
        raise QueueError("v7 exact-six prehash binding invalid")
    return value

def v7_selected_policy(project, value):
    import importlib.util
    import sys
    for relative, expected in (("scripts/current_package_contract.py", V7_SELECTED_CONTRACT_SHA256), ("scripts/rights_source_selection_v3.py", V7_RIGHTS_SELECTION_CODE_SHA256), ("scripts/rights_source_selection_v2.py", V7_RIGHTS_SELECTION_V2_CODE_SHA256), ("scripts/rights_source_selection.py", V7_RIGHTS_SELECTION_BASE_CODE_SHA256)):
        path = project / relative
        if path.resolve() != path or path.is_symlink() or not path.is_file() or sha256_file(path) != expected:
            raise QueueError("v7 selected-profile implementation drift")
    binding = value["source_selection"]
    policy_path = project / V7_INTERNAL_POLICY_RELATIVE
    if binding["path"] != str(policy_path) or policy_path.resolve() != policy_path or policy_path.is_symlink() or not policy_path.is_file() or sha256_file(policy_path) != V7_INTERNAL_POLICY_SHA256:
        raise QueueError("v7 exact internal policy drift")
    scripts = str(project / "scripts")
    if scripts not in sys.path: sys.path.insert(0, scripts)
    spec = importlib.util.spec_from_file_location("queue_rights_selection_v3", project / "scripts/rights_source_selection_v3.py")
    if spec is None or spec.loader is None: raise QueueError("v7 selection implementation unavailable")
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    policy = module.Selection(project, policy_path, binding["sha256"])
    if policy.policy["selected_source_inventory_sha256"] != binding["selected_inventory_sha256"] or policy.selected_skill_count != V7_SELECTED_SKILL_COUNT:
        raise QueueError("v7 selected inventory binding drift")
    parity = policy.source_parity()
    if parity.get("code_source_parity") is not True or parity.get("selected_code_source_parity") is not True or parity.get("runtime_state_content_read") is not False:
        raise QueueError("v7 selected code-source parity failed")
    return policy

def v7_profile_binding(project, policy):
    return v5_profile_binding(project, policy)

def validate_v7_profile_live_binding(queue, value):
    validate_v7_profile_settlement(value, "SUCCEEDED")
    project = Path(queue["project_root"])
    if set(value["current_pre_hashes"]) != set(_current_exact_six(queue)):
        raise QueueError("v7 exact-six target set drift")
    if value["after"] != current_profile_memory_snapshot(queue): raise QueueError("v7 memory snapshot drift")
    policy = v7_selected_policy(project, value)
    if value["profile_binding"] != v7_profile_binding(project, policy): raise QueueError("v7 projection input drift")

def validate_v7_current_prestate(queue, value, approved_prehashes):
    targets = _current_exact_six(queue)
    if not isinstance(approved_prehashes, dict) or set(approved_prehashes) != set(targets) or approved_prehashes != value.get("current_pre_hashes"):
        raise QueueError("v7 Current exact-six approval drift")
    for target in targets:
        path = Path(target)
        if path.resolve() != path or path.is_symlink() or not path.is_file() or sha256_file(path) != approved_prehashes[target]:
            raise QueueError("v7 Current exact-six prestate drift")
    return dict(approved_prehashes)

def validate_v7_profile_zip(queue, value):
    validate_v7_profile_live_binding(queue, value)
    project = Path(queue["project_root"]); policy = v7_selected_policy(project, value)
    from audit_asset_pack_freshness import source_contract_inventory
    from current_package_contract import validate_current_archive, scrub_package_brand_bytes
    inventory, missing = source_contract_inventory(project)
    if missing: raise QueueError("v7 source missing")
    archive = project / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
    forbidden = frozenset(row["sha256"] for side in ("portable_entries", "live_entries") for row in value["after"][side] if row["kind"] == "file" and protected_memory_path(row["path"]))
    runtime = policy.projected_files()["00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"]
    validate_current_archive(archive, forbidden_payload_hashes=forbidden, expected_runtime_manifest=scrub_package_brand_bytes(runtime))
    return policy.validate_zip(archive, policy.expected(inventory))



# CLI main follows all source parts in additive part_17.py.
