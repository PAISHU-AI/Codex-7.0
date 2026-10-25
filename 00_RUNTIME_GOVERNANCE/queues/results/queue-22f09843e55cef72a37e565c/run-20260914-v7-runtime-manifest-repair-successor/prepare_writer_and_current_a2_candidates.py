#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
ENGINE_PATH = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
ACTIVE_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-runtime-manifest-repair-successor.json"
V5_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v5.json"
V8_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v8.json"
EXACT6_PLAN = HERE / "V7-CURRENT-EXACT6-PLAN-CANDIDATE-rev173.json"
RIGHTS = HERE / "V7-RIGHTS-SOURCE-SELECTION-POST-LIVE2-v3.json"
V8_OUTPUT = HERE / "V7-V8-NATIVE-SUPERSEDE-AUTHORIZATION-CANDIDATE-rev90.json"
V5_OUTPUT = HERE / "V7-V5-INVALID-LEDGER-TERMINAL-CANDIDATE-rev164.json"
CURRENT_OUTPUT = HERE / "V7-CURRENT-A2-2-AUTHORIZATION-CANDIDATE-rev173.json"
EXPECTED_ACTIVE = (173, "4bc6f3d171bc0d766fe802d967e54acd0166b3b835dedf7ffc5b348c5e5003a1")
EXPECTED_V5 = (164, "9dafc991cf4a875f20b65b5902796d8838b20b2fe7e11cd6bc961905e5fa07ae")
EXPECTED_V8 = (90, "476827a63f5763e6cb56e532ad6d20c6bf6ab722d00e5f5c0791228dccce7b09")
EXPECTED_PLAN = "8c0fb5d18bddf1d55beefbfe1167927c35794fca57da4e8734da419655deeb08"
EXPECTED_RIGHTS = "428518b5bf114115db191001ae6b133d32b2712a92eab3247e091db51c9bf1df"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def load_engine():
    spec = importlib.util.spec_from_file_location("writer_candidate_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_bound(path: Path, expected: tuple[int, str]) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if value["revision"] != expected[0] or sha(path) != expected[1]:
        raise RuntimeError(f"Queue drift: {path.name}")
    if any(record.get("lease") is not None for record in value["tasks"].values()):
        raise RuntimeError(f"Queue lease present: {path.name}")
    return value


def error_code(fn) -> str:
    try:
        fn()
    except Exception as exc:
        return str(exc)
    return "PASS"


def write_new(path: Path, value: object) -> None:
    if path.exists() or path.is_symlink():
        raise RuntimeError(f"output exists: {path.name}")
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    path.chmod(0o600)


def main() -> int:
    for output in (V8_OUTPUT, V5_OUTPUT, CURRENT_OUTPUT):
        if output.exists() or output.is_symlink():
            raise SystemExit(f"candidate output exists: {output.name}")
    if sha(EXACT6_PLAN) != EXPECTED_PLAN or sha(RIGHTS) != EXPECTED_RIGHTS:
        raise SystemExit("exact6 or rights binding drift")
    engine = load_engine()
    active = read_bound(ACTIVE_QUEUE, EXPECTED_ACTIVE)
    v5 = read_bound(V5_QUEUE, EXPECTED_V5)
    v8 = read_bound(V8_QUEUE, EXPECTED_V8)
    engine.load_queue(ACTIVE_QUEUE)
    engine.load_queue(V8_QUEUE)
    v8_bindings = engine.supersede_authorization_bindings(v8, V8_QUEUE)
    stamp = datetime.now(timezone.utc).isoformat()
    validation_summary = (
        "Validation-only ephemeral payload proved the canonical queue-supersede-authorization-v2 "
        "shape and all frozen v8 bindings. No approval was persisted and no Queue was mutated."
    )
    ephemeral = {
        "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
        "operation": engine.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": "validation-only",
        "rationale": "Validation-only shape check; not persisted as user authority.",
        **v8_bindings,
        "approval_evidence_summary": validation_summary,
        "approval_evidence_sha256": hashlib.sha256(validation_summary.encode("utf-8")).hexdigest(),
        "issued_at": stamp,
        "expires_on_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_supersede_authorization(ephemeral, v8, V8_QUEUE)
    v8_candidate = {
        "schema_version": "paishu-prompt-v7/native-supersede-authorization-candidate-v2",
        "operation": engine.SUPERSEDE_OPERATION,
        "status": "waiting_user_authorization",
        "target": {
            "path": str(V8_QUEUE), "revision": v8["revision"],
            "sha256": sha(V8_QUEUE), "queue_id": v8["queue_id"],
            "run_id": v8["run_id"], "state": v8["state"],
        },
        "native_authorization_schema": engine.SUPERSEDE_AUTH_SCHEMA,
        "native_bindings": v8_bindings,
        "authorization_fields_pending": [
            "decision=approved", "approver", "rationale",
            "approval_evidence_summary", "approval_evidence_sha256", "issued_at",
        ],
        "ephemeral_native_validation": {
            "passed": True,
            "persisted_approval": False,
            "validation_summary_sha256": hashlib.sha256(validation_summary.encode("utf-8")).hexdigest(),
        },
        "execution_command_after_exact_user_approval": {
            "operation": "supersede",
            "expected_revision": v8["revision"],
            "expected_queue_sha256": sha(V8_QUEUE),
        },
        "expires_on_drift": True,
        "mutation_authority": False,
        "execution_performed": False,
    }
    v8_candidate["candidate_digest"] = hashlib.sha256(canonical(v8_candidate)).hexdigest()
    write_new(V8_OUTPUT, v8_candidate)

    v5_checks = {
        "canonical_load": error_code(lambda: engine.load_queue(V5_QUEUE)),
        "generic_supersede": error_code(lambda: engine.supersede_authorization_bindings(v5, V5_QUEUE)),
        "catalog_drift_successor": error_code(lambda: engine.catalog_drift_successor_termination_bindings(v5, V5_QUEUE)),
        "invalid_expired_a3_lease": error_code(lambda: engine.invalid_lease_supersede_authorization_bindings(v5, V5_QUEUE)),
    }
    if (
        v5_checks["canonical_load"] != "REMEDIATE approval engine identity drifted"
        or v5_checks["generic_supersede"] != "Current build settlement posthash drift"
        or v5_checks["catalog_drift_successor"] != "Current build settlement posthash drift"
        or v5_checks["invalid_expired_a3_lease"] != "invalid-lease supersede requires exactly one RUNNING A3 lease"
        or v5.get("predecessor") is not None
        or v5["catalog_sha256"] != active["catalog_sha256"]
    ):
        raise RuntimeError("v5 bounded classification drift")
    current_v5 = v5["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]
    v5_candidate = {
        "schema_version": "paishu-prompt-v7/invalid-current-writer-terminal-candidate-v1",
        "status": "non_executable_requires_new_governed_terminal_surface",
        "target": {
            "path": str(V5_QUEUE), "revision": v5["revision"],
            "sha256": sha(V5_QUEUE), "queue_id": v5["queue_id"],
            "run_id": v5["run_id"], "state": v5["state"],
            "current_task_status": current_v5["status"],
            "current_task_has_result": current_v5.get("result") is not None,
            "lease_count": 0,
        },
        "bounded_validation": v5_checks,
        "path_classification": {
            "generic_supersede": "illegal because current exact-six poststates no longer match the stored successful Current receipt",
            "catalog_drift_successor": "illegal because this is an ordinary Queue with no predecessor and no catalog-hash drift",
            "invalid_expired_a3_lease": "illegal because there is no RUNNING A3 lease",
            "unique_legal_terminal_class": "new invalid-ledger specialized terminal path for a settled historical Current writer whose poststate was superseded externally",
            "implemented_in_current_engine": False,
        },
        "required_specialized_contract": {
            "must_bind": [
                "queue path, id, run id, revision, and exact prehash",
                "historical approval engine and Current settlement receipt",
                "stored exact-six posthashes and current observed exact-six hashes",
                "proof that the current mismatch is later Current replacement rather than partial corruption",
                "complete successful-result set and zero leases",
                "terminal-only cancellation with successor_required=true",
            ],
            "must_forbid": [
                "resume", "Current write", "Portable write", "Live write",
                "Host memory write", "provider", "cleanup", "deletion", "publish",
            ],
        },
        "mutation_authority": False,
        "execution_performed": False,
    }
    v5_candidate["candidate_digest"] = hashlib.sha256(canonical(v5_candidate)).hexdigest()
    write_new(V5_OUTPUT, v5_candidate)

    exact6 = json.loads(EXACT6_PLAN.read_text(encoding="utf-8"))
    rights = json.loads(RIGHTS.read_text(encoding="utf-8"))
    current_task = active["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]
    if current_task["status"] != "WAITING_APPROVAL" or current_task.get("approval") is not None:
        raise RuntimeError("active Current gate drift")
    current_targets = [row["target"] for row in exact6["targets"]]
    current_prehashes = {row["target"]: row["pre_sha256"] for row in exact6["targets"]}
    queue_approval_template = {
        "schema_version": engine.APPROVAL_SCHEMA,
        "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
        "decision": "pending_user_authorization",
        "approver": "pending",
        "rationale": "pending exact Current A2 authorization",
        "queue_id": active["queue_id"],
        "catalog_sha256": active["catalog_sha256"],
        "target_mode": active["target_mode"],
        "binding_revision": active["revision"],
        "plan_digest": active["plan_digest"],
        "target_bindings_digest": active["target_bindings_digest"],
        "issued_at": "pending",
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "target_realpaths": current_targets,
        "current_pre_hashes": current_prehashes,
        "engine_sha256": engine.engine_sha256(),
        "phase_slice_bindings_digest": active["phase_slice_bindings_digest"],
    }
    unified = {
        "schema_version": "paishu-prompt-v7/current-a2-2-authorization-candidate-v2",
        "status": "waiting_user_authorization_and_writer_terminalization",
        "active_queue": {
            "path": str(ACTIVE_QUEUE), "revision": active["revision"],
            "sha256": sha(ACTIVE_QUEUE), "queue_id": active["queue_id"],
            "run_id": active["run_id"], "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
            "task_status": current_task["status"], "approval_present": False,
            "lease_present": False,
        },
        "exact6_plan": {
            "path": str(EXACT6_PLAN), "sha256": sha(EXACT6_PLAN),
            "plan_digest": exact6["plan_digest"],
            "target_count": exact6["target_count"],
            "target_set_digest": exact6["target_set_digest"],
            "current_pre_hashes_digest": exact6["current_pre_hashes_digest"],
            "candidate_post_hashes_digest": exact6["candidate_post_hashes_digest"],
            "projection_root": exact6["projection"]["root"],
            "projection_zip_sha256": exact6["projection"]["rights_zip_validation"]["zip_sha256"],
        },
        "rights_selection": {
            "path": str(RIGHTS), "sha256": sha(RIGHTS),
            "selected_source_inventory_sha256": rights["selected_source_inventory_sha256"],
            "selected_skill_count": rights["selected_skill_count"],
            "exclusion_rights": "unknown",
        },
        "writer_terminal_candidates": [
            {
                "writer": "v8", "path": str(V8_OUTPUT), "sha256": sha(V8_OUTPUT),
                "native_path_available": True, "user_authorization_required": True,
                "terminal_execution_completed": False,
            },
            {
                "writer": "v5", "path": str(V5_OUTPUT), "sha256": sha(V5_OUTPUT),
                "native_path_available": False, "new_specialized_contract_required": True,
                "terminal_execution_completed": False,
            },
        ],
        "compensation": {
            "required": True,
            "status": "unexecuted_candidate",
            "preimages_bound": current_prehashes,
            "mechanism": "Stage and validate all six outputs; publish each through same-directory temporary files with fsync and atomic replace; on any publication or posthash failure restore every touched target from the in-process preimages in reverse order; retain no backup artifact.",
            "builder_alone_is_not_compensation": True,
        },
        "native_queue_approval_template": queue_approval_template,
        "authorization_ready": False,
        "blocking_conditions": [
            "exact user A2 authorization has not been supplied",
            "independent host/platform permission has not been supplied",
            "v8 terminal supersede has not executed",
            "v5 has no currently implemented legal terminal publisher",
        ],
        "mutation_authority": False,
        "execution_performed": False,
    }
    unified["candidate_digest"] = hashlib.sha256(canonical(unified)).hexdigest()
    write_new(CURRENT_OUTPUT, unified)
    for path, expected in ((ACTIVE_QUEUE, EXPECTED_ACTIVE), (V5_QUEUE, EXPECTED_V5), (V8_QUEUE, EXPECTED_V8)):
        if sha(path) != expected[1] or json.loads(path.read_text(encoding="utf-8"))["revision"] != expected[0]:
            raise RuntimeError(f"Queue changed during candidate preparation: {path.name}")
    print(json.dumps({
        "ok": True,
        "queue_writes": False,
        "current_writes": False,
        "v8_candidate": {"path": str(V8_OUTPUT), "sha256": sha(V8_OUTPUT)},
        "v5_candidate": {"path": str(V5_OUTPUT), "sha256": sha(V5_OUTPUT)},
        "current_a2_candidate": {"path": str(CURRENT_OUTPUT), "sha256": sha(CURRENT_OUTPUT)},
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
