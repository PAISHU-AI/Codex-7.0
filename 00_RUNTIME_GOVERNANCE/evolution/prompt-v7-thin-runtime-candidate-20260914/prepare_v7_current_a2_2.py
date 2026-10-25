#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import stat
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[3]
STAGE = Path(__file__).resolve().parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

ACTIVE_QUEUE = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-live-activation-successor.json"
V5_QUEUE = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v5.json"
V8_QUEUE = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v8.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
BUILDER_PATH = ROOT / "scripts/build_current_package.py"
RIGHTS_PATH = STAGE / "V7-RIGHTS-SOURCE-SELECTION-CANDIDATE-v2.json"
REGISTRY = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json"
LIVE_REGISTRY = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json")
ROUTING_CORE = ROOT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md"
PROJECTION = Path("/private/tmp/paishu-v7-current-projection-rev169-20260914")
REGISTRY_CANDIDATE = Path("/private/tmp/paishu-v7-progressive-routing-registry-repair-rev169.json")

EXPECTED = {
    ACTIVE_QUEUE: (169, "8d7f16729e280651e6ffdbf4c262a4586fc77d978b75e39b92481ee3ffb423e9"),
    V5_QUEUE: (164, "9dafc991cf4a875f20b65b5902796d8838b20b2fe7e11cd6bc961905e5fa07ae"),
    V8_QUEUE: (90, "476827a63f5763e6cb56e532ad6d20c6bf6ab722d00e5f5c0791228dccce7b09"),
}

OUTPUTS = {
    "v5": STAGE / "V7-V5-TERMINAL-SUPERSEDE-AUTHORIZATION-CANDIDATE-rev164.json",
    "v8": STAGE / "V7-V8-TERMINAL-SUPERSEDE-AUTHORIZATION-CANDIDATE-rev90.json",
    "active": STAGE / "V7-ACTIVE-REV169-TERMINAL-SUPERSEDE-AUTHORIZATION-CANDIDATE.json",
    "successor": STAGE / "V7-PROGRESSIVE-ROUTING-SOURCE-REPAIR-SUCCESSOR-PLAN-CANDIDATE.json",
    "current": STAGE / "V7-CURRENT-A2-2-UNIFIED-PLAN-CANDIDATE-rev169.json",
}

CURRENT_NAMES = [
    "PAISHU-Codex-Current.zip",
    "PAISHU-Codex-Current.SHA256.txt",
    "PAISHU-Codex-Current.install.sh",
    "PAISHU-Codex-Current.install.sh.SHA256.txt",
    "PAISHU-Codex-Current.system-prompt-runtime.txt",
    "PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt",
]

ROUTING_NODES = [
    "policy.ceo-scope-v1",
    "policy.cleaner-scope-v1",
    "policy.governance-master-scope-v1",
    "policy.content-design-scope-v1",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"module unavailable: {name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_new(path: Path, value: object, mode: int = 0o644) -> None:
    if path.exists() or path.is_symlink():
        raise RuntimeError(f"output exists: {path}")
    body = json.dumps(value, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        os.write(fd, body)
        os.fsync(fd)
    finally:
        os.close(fd)


def assert_queue(engine, path: Path, expected_revision: int, expected_sha: str) -> dict:
    try:
        queue = engine.load_queue(path)
    except Exception:
        queue = json.loads(path.read_text(encoding="utf-8"))
    if queue["revision"] != expected_revision or sha(path) != expected_sha:
        raise RuntimeError(f"queue drift: {path.name}")
    if any(record.get("lease") is not None for record in queue["tasks"].values()):
        raise RuntimeError(f"queue lease present: {path.name}")
    return queue


def current_rows(directory: Path) -> list[dict]:
    rows = []
    for name in CURRENT_NAMES:
        path = directory / name
        if path.is_symlink() or not path.is_file():
            raise RuntimeError(f"unsafe Current artifact: {path}")
        rows.append({
            "name": name,
            "path": str(path),
            "sha256": sha(path),
            "mode": stat.S_IMODE(path.stat().st_mode),
            "bytes": path.stat().st_size,
        })
    return rows


def build_projection(builder, selection) -> dict:
    if PROJECTION.exists() or PROJECTION.is_symlink():
        raise RuntimeError("projection output must be absent")
    current = ROOT / builder.CURRENT_DELIVERY_DIR
    before = current_rows(current)
    private_hashes = builder.current_private_payload_hashes(ROOT)
    expected_prompt = builder.RUNTIME_PROMPT.read_bytes()
    expected_manifest = builder.scrub_package_brand_bytes(
        selection.project_bytes(
            builder.CURRENT_RUNTIME_MANIFEST,
            (ROOT / builder.CURRENT_RUNTIME_MANIFEST).read_bytes(),
        )
    )
    with tempfile.TemporaryDirectory(prefix="paishu-v7-current-readonly-projection-", dir="/private/tmp") as raw:
        work = Path(raw)
        payload = work / builder.PACKAGE_NAME
        payload.mkdir()
        for relative in builder.INCLUDED_PATHS:
            source = ROOT / relative
            if not source.exists():
                raise RuntimeError(f"missing source: {relative}")
            builder.copy_item(source, payload / relative, project_root=ROOT, source_selection=selection)
        for relative, data in selection.projected_files().items():
            target = payload / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        builder.write_condensed_runtime_memory(payload)
        builder.write_packaged_system_prompts(payload)
        builder.scrub_package_brand_tree(payload)
        manifest = (payload / builder.CURRENT_RUNTIME_MANIFEST).read_bytes()
        if manifest != expected_manifest:
            raise RuntimeError("projected runtime manifest drift")
        delivery = work / "delivery"
        delivery.mkdir()
        archive = delivery / f"{builder.PACKAGE_NAME}.zip"
        builder.write_archive(payload, archive)
        (delivery / f"{builder.PACKAGE_NAME}.SHA256.txt").write_text(
            f"{sha(archive)}  {archive.name}\n", encoding="utf-8"
        )
        builder.write_external_installer(delivery)
        builder.write_external_runtime_prompt(delivery)
        archive_validation = builder.validate_staged_delivery(
            delivery,
            forbidden_payload_hashes=private_hashes,
            expected_runtime_manifest=manifest,
            expected_prompt=expected_prompt,
        )
        from audit_asset_pack_freshness import source_contract_inventory
        raw_inventory, missing = source_contract_inventory(ROOT)
        if missing:
            raise RuntimeError("rights-selected source inventory incomplete")
        selection.recheck()
        rights_parity = selection.parity()
        rights_zip = selection.validate_zip(archive, selection.expected(raw_inventory))
        if current_rows(current) != before:
            raise RuntimeError("Current changed during projection")
        if builder.current_private_payload_hashes(ROOT) != private_hashes:
            raise RuntimeError("private source changed during projection")
        PROJECTION.mkdir(mode=0o755)
        for name in CURRENT_NAMES:
            shutil.copy2(delivery / name, PROJECTION / name)
    after = current_rows(current)
    if after != before:
        raise RuntimeError("Current changed after projection")
    projected = current_rows(PROJECTION)
    builder.validate_staged_delivery(
        PROJECTION,
        forbidden_payload_hashes=private_hashes,
        expected_runtime_manifest=expected_manifest,
        expected_prompt=expected_prompt,
    )
    return {
        "current_before": before,
        "current_after": after,
        "projected": projected,
        "archive_validation": archive_validation,
        "rights_parity": rights_parity,
        "rights_zip_validation": rights_zip,
    }


def supersede_candidate(engine, queue: dict, path: Path, rationale: str, generated_at: str) -> dict:
    bindings = engine.supersede_authorization_bindings(queue, path)
    summary = (
        f"Candidate only for terminal supersede of {queue['queue_id']} / {queue['run_id']} "
        f"at revision {queue['revision']} and SHA-256 {sha(path)}. All successful result hashes "
        "are preserved by the canonical engine binding. No supersede, successor, Runtime, Live, "
        "Current, memory, provider, cleanup, deletion, or permission action is authorized."
    )
    value = {
        "schema_version": "paishu-prompt-v7/terminal-supersede-authorization-candidate-v1",
        "operation": "supersede",
        "status": "waiting_user_authorization",
        "executable_authorization": False,
        "target_queue": {
            "path": str(path), "queue_id": queue["queue_id"], "run_id": queue["run_id"],
            "revision": queue["revision"], "sha256": sha(path), "state": queue["state"],
            "current_stage": queue["current_stage"], "lease_count": 0,
        },
        "canonical_supersede_bindings": bindings,
        "required_authorization_fields": {
            "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
            "operation": engine.SUPERSEDE_OPERATION,
            "decision": "approved only after explicit user authorization",
            "approver": "pending",
            "rationale": rationale,
            "approval_evidence_summary": summary,
            "approval_evidence_sha256": hashlib.sha256(summary.encode("utf-8")).hexdigest(),
            "issued_at": "pending-authorization-time",
            "expires_on_drift": True,
            "external_side_effect": False,
            "data_leaves_device": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        },
        "binding_validation": "recomputed_by_canonical_engine",
        "generated_at": generated_at,
        "mutation_authority": False,
        "execution_performed": False,
    }
    value["candidate_digest"] = hashlib.sha256(canonical(value)).hexdigest()
    return value


def registry_repair_candidate() -> dict:
    if REGISTRY_CANDIDATE.exists() or REGISTRY_CANDIDATE.is_symlink():
        raise RuntimeError("registry candidate output must be absent")
    source_hash = sha(ROUTING_CORE)
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    changed = []
    for row in data["nodes"]:
        if row["node_id"] in ROUTING_NODES:
            changed.append({"node_id": row["node_id"], "old_source_sha256": row["source_sha256"], "new_source_sha256": source_hash})
            row["source_sha256"] = source_hash
    if [row["node_id"] for row in changed] != ROUTING_NODES:
        raise RuntimeError("routing node set drift")
    write_new(REGISTRY_CANDIDATE, data, mode=0o600)
    validator = load_module(
        "progressive_routing_candidate_validator",
        ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_progressive_routing.py",
    )
    agent_root = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent"
    validator.AGENT_ROOT = agent_root
    validator.REGISTRY = REGISTRY_CANDIDATE
    validator.CATALOG = agent_root / "contracts/executable-task-catalog.json"
    validator.CAPABILITIES = agent_root / "contracts/internal-capability-registry.json"
    validator.SCHEMAS = (
        agent_root / "contracts/schemas/progressive-routing-registry-v1.schema.json",
        agent_root / "contracts/schemas/progressive-routing-node-receipt-l1-v1.schema.json",
        agent_root / "contracts/schemas/progressive-routing-node-receipt-l2-v1.schema.json",
    )
    validation = validator.validate(ROOT)
    if not validation["ok"]:
        raise RuntimeError(f"registry candidate invalid: {validation['errors']}")
    return {
        "candidate_path": str(REGISTRY_CANDIDATE),
        "candidate_sha256": sha(REGISTRY_CANDIDATE),
        "portable_target": str(REGISTRY),
        "portable_pre_sha256": sha(REGISTRY),
        "live_target": str(LIVE_REGISTRY),
        "live_pre_sha256": sha(LIVE_REGISTRY),
        "routing_core_sha256": source_hash,
        "field_changes": changed,
        "validation": validation,
    }


def main() -> int:
    for path in [PROJECTION, REGISTRY_CANDIDATE, *OUTPUTS.values()]:
        if path.exists() or path.is_symlink():
            raise SystemExit(f"planned output already exists: {path}")
    engine = load_module("v7_current_queue_engine", ENGINE_PATH)
    active = assert_queue(engine, ACTIVE_QUEUE, *EXPECTED[ACTIVE_QUEUE])
    v5 = assert_queue(engine, V5_QUEUE, *EXPECTED[V5_QUEUE])
    v8 = assert_queue(engine, V8_QUEUE, *EXPECTED[V8_QUEUE])
    if active["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]["status"] != "WAITING_APPROVAL":
        raise RuntimeError("active Current gate drift")
    from rights_source_selection import Selection
    selection = Selection(ROOT, RIGHTS_PATH, sha(RIGHTS_PATH))
    projection = build_projection(load_module("v7_current_builder", BUILDER_PATH), selection)
    repair = registry_repair_candidate()
    stamp = datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")

    candidates = {
        "v5": supersede_candidate(engine, v5, V5_QUEUE, "Terminally retire the completed-but-still-running v5 Current writer before any new Current authorization.", stamp),
        "v8": supersede_candidate(engine, v8, V8_QUEUE, "Terminally retire the unapproved potential v8 Current writer before any new Current authorization.", stamp),
        "active": supersede_candidate(engine, active, ACTIVE_QUEUE, "Terminally retire rev169 because post-audit G06/G12 requires a Portable-first registry source repair before Current.", stamp),
    }
    for key in ("v5", "v8", "active"):
        write_new(OUTPUTS[key], candidates[key])

    successor = {
        "schema_version": "paishu-prompt-v7/progressive-routing-source-repair-successor-plan-candidate-v1",
        "status": "waiting_user_authorization",
        "source_queue": {"path": str(ACTIVE_QUEUE), "revision": 169, "sha256": EXPECTED[ACTIVE_QUEUE][1]},
        "source_supersede_candidate": {"path": str(OUTPUTS["active"]), "sha256": sha(OUTPUTS["active"])},
        "fresh_queue": {
            "queue_id": active["queue_id"],
            "run_id": "run-20260914-v7-progressive-routing-source-repair-successor",
            "path": str(ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-progressive-routing-source-repair-successor.json"),
            "audit_directory": str(ROOT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-223000"),
            "initial_target_mode": "AUDIT",
            "required_initial_stage": "STATUS",
            "must_be_absent_before_create": True,
        },
        "repair": {
            "finding_ids": ["G06-PROGRESSIVE-ROUTING-REGISTRY-HASH-DRIFT", "G12-PROGRESSIVE-ROUTING-REGRESSION"],
            "user_action_class": "A1",
            "legacy_queue_phase": "A3",
            "target_count": 1,
            "target": repair["portable_target"],
            "pre_sha256": repair["portable_pre_sha256"],
            "candidate_path": repair["candidate_path"],
            "candidate_post_sha256": repair["candidate_sha256"],
            "field_changes": repair["field_changes"],
            "validation": {"progressive_registry_ok": True, "node_count": repair["validation"]["node_count"], "edge_count": repair["validation"]["edge_count"]},
        },
        "live1_followup": {
            "user_action_class": "A2", "legacy_queue_phase": "A4", "approval_required": True,
            "target": repair["live_target"], "pre_sha256": repair["live_pre_sha256"],
            "portable_source": repair["candidate_path"], "expected_post_sha256": repair["candidate_sha256"],
            "must_follow_portable_apply_and_verification": True,
        },
        "ordered_path": [
            "explicitly authorize and execute active rev169 terminal supersede",
            "create fresh AUDIT successor from terminal Queue",
            "run STATUS and independent G01-G15 AUDIT",
            "continue the same Queue to REMEDIATE under a fresh continuation authorization",
            "approve and apply the exact-one Portable registry repair",
            "verify progressive routing and the focused regression tests",
            "obtain and execute a separate exact-one Live A2 mirror",
            "run independent post-audit, fresh discovery, and read-only v4 settlement",
            "return to a newly rebound Current A2 gate",
        ],
        "excluded": ["Current write", "Host memory write", "cleanup", "deletion", "provider", "publish"],
        "mutation_authority": False,
        "execution_performed": False,
    }
    successor["plan_digest"] = hashlib.sha256(canonical(successor)).hexdigest()
    write_new(OUTPUTS["successor"], successor)

    current_targets = []
    before_by_name = {row["name"]: row for row in projection["current_before"]}
    projected_by_name = {row["name"]: row for row in projection["projected"]}
    for name in CURRENT_NAMES:
        before = before_by_name[name]
        projected = projected_by_name[name]
        current_targets.append({
            "name": name,
            "target": before["path"],
            "pre_sha256": before["sha256"],
            "pre_mode": before["mode"],
            "candidate_path": projected["path"],
            "candidate_post_sha256": projected["sha256"],
            "post_mode": projected["mode"],
            "candidate_bytes": projected["bytes"],
        })
    unified = {
        "schema_version": "paishu-prompt-v7/current-a2-2-unified-plan-candidate-v1",
        "status": "blocked_on_source_repair_and_user_authorization",
        "active_v7_queue": {"path": str(ACTIVE_QUEUE), "queue_id": active["queue_id"], "run_id": active["run_id"], "revision": 169, "sha256": EXPECTED[ACTIVE_QUEUE][1], "current_task": "VERIFY-BUILD-CURRENT-PACKAGE", "task_status": "WAITING_APPROVAL", "lease_count": 0},
        "source_repair_successor_plan": {"path": str(OUTPUTS["successor"]), "sha256": sha(OUTPUTS["successor"]), "must_complete_before_current": True},
        "writer_supersede_candidates": [
            {"writer":"v5","path":str(OUTPUTS["v5"]),"sha256":sha(OUTPUTS["v5"])},
            {"writer":"v8","path":str(OUTPUTS["v8"]),"sha256":sha(OUTPUTS["v8"])},
            {"writer":"active-rev169","path":str(OUTPUTS["active"]),"sha256":sha(OUTPUTS["active"])},
        ],
        "unique_current_writer": {"writer":"future fresh successor Current builder", "eligible_now":False, "reason":"rev169 must be superseded and G06/G12 source repair plus Live1 must pass first"},
        "target_count": 6,
        "targets": current_targets,
        "target_set_digest": hashlib.sha256(canonical([row["target"] for row in current_targets])).hexdigest(),
        "prehash_digest": hashlib.sha256(canonical({row["target"]: row["pre_sha256"] for row in current_targets})).hexdigest(),
        "candidate_posthash_digest": hashlib.sha256(canonical({row["target"]: row["candidate_post_sha256"] for row in current_targets})).hexdigest(),
        "projection": {
            "root": str(PROJECTION), "archive_validation": projection["archive_validation"],
            "rights_parity": projection["rights_parity"], "rights_zip_validation": projection["rights_zip_validation"],
            "current_unchanged": projection["current_before"] == projection["current_after"],
        },
        "rights_selection": {
            "path": str(RIGHTS_PATH), "sha256": sha(RIGHTS_PATH),
            "code_sha256": sha(ROOT / "scripts/rights_source_selection.py"),
            "selected_inventory_sha256": json.loads(RIGHTS_PATH.read_text(encoding="utf-8"))["selected_source_inventory_sha256"],
            "selected_skill_count": 342,
        },
        "compensation": {
            "required": True,
            "status": "requires_verified_a2_publication_wrapper",
            "mechanism": "Retain all six Current preimages and modes in process memory; publish only from a fully validated six-file stage using same-directory temporary files, fsync and atomic replace; on any publication or post-hash failure restore every touched target in reverse order; retain no backup artifact.",
            "current_builder_alone_proves_compensation": False,
        },
        "verification": ["archive contract", "rights-selected342 inventory", "three checksum sidecars", "exact runtime prompt", "six candidate post-hashes", "source and Current unchanged after projection"],
        "required_before_execution": ["explicit supersede authorization for rev169, v5 and v8 as applicable", "fresh source-repair successor closure", "exact-one Live1 A2 closure", "fresh Current6 prehash rebind", "separate Current A2 approval", "platform permission", "verified compensation wrapper"],
        "excluded": ["Current write", "Live write", "Host memory write", "cleanup", "deletion", "provider", "publish"],
        "mutation_authority": False,
        "execution_performed": False,
        "generated_at": stamp,
    }
    unified["plan_digest"] = hashlib.sha256(canonical(unified)).hexdigest()
    write_new(OUTPUTS["current"], unified)

    for path, (revision, expected_sha) in EXPECTED.items():
        assert_queue(engine, path, revision, expected_sha)
    if current_rows(ROOT / "输出/资产包工作区/Current") != projection["current_before"]:
        raise RuntimeError("Current changed during candidate publication")
    print(json.dumps({
        "ok": True,
        "projection_root": str(PROJECTION),
        "projection_zip_sha256": projected_by_name["PAISHU-Codex-Current.zip"]["sha256"],
        "registry_candidate_sha256": repair["candidate_sha256"],
        "outputs": {key: {"path": str(path), "sha256": sha(path)} for key, path in OUTPUTS.items()},
        "current_unchanged": True,
        "queue_unchanged": True,
        "mutation_authority": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
