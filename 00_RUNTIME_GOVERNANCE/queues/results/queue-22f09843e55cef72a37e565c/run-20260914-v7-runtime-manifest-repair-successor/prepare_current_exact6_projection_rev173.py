#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
ACTIVE_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-runtime-manifest-repair-successor.json"
V5_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v5.json"
V8_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v8.json"
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
BUILDER = PROJECT / "scripts/build_current_package.py"
LEGACY_PREPARER = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/prepare_v7_current_a2_2.py"
POLICY = HERE / "V7-RIGHTS-SOURCE-SELECTION-POST-LIVE2-v3.json"
PROJECTION = Path("/private/tmp/paishu-v7-current-projection-rev173-20260915")
PLAN_OUTPUT = HERE / "V7-CURRENT-EXACT6-PLAN-CANDIDATE-rev173.json"
WRITER_OUTPUT = HERE / "V7-CURRENT-COMPETING-WRITER-AUDIT-rev173.json"
EXPECTED_REVISION = 173
EXPECTED_SHA256 = "4bc6f3d171bc0d766fe802d967e54acd0166b3b835dedf7ffc5b348c5e5003a1"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"module unavailable: {name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def writer_row(engine, path: Path, label: str) -> dict:
    raw = json.loads(path.read_text(encoding="utf-8"))
    try:
        engine.load_queue(path)
        validation = "pass"
    except Exception:
        validation = "failed"
    current = raw["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]
    lease_count = sum(record.get("lease") is not None for record in raw["tasks"].values())
    current_active = current["status"] in {"READY", "RUNNING", "WAITING_APPROVAL"}
    return {
        "writer": label,
        "path": str(path),
        "sha256": sha(path),
        "queue_id": raw["queue_id"],
        "run_id": raw["run_id"],
        "revision": raw["revision"],
        "state": raw["state"],
        "current_stage": raw["current_stage"],
        "canonical_validation": validation,
        "lease_count": lease_count,
        "current_task_status": current["status"],
        "current_task_attempts": current["attempts"],
        "current_task_has_approval": current.get("approval") is not None,
        "current_task_has_result": current.get("result") is not None,
        "current_write_active": current_active,
    }


def main() -> int:
    if PROJECTION.exists() or PROJECTION.is_symlink():
        raise SystemExit("projection output already exists")
    for path in (PLAN_OUTPUT, WRITER_OUTPUT):
        if path.exists() or path.is_symlink():
            raise SystemExit(f"candidate output already exists: {path.name}")
    engine = load("v7_current_queue_engine_rev173", ENGINE)
    active = engine.load_queue(ACTIVE_QUEUE)
    if active["revision"] != EXPECTED_REVISION or sha(ACTIVE_QUEUE) != EXPECTED_SHA256:
        raise SystemExit("active Queue drift")
    current_task = active["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]
    if current_task["status"] != "WAITING_APPROVAL" or current_task["approval"] is not None:
        raise SystemExit("Current A2 gate is not cleanly waiting")
    legacy = load("v7_legacy_projection_helper", LEGACY_PREPARER)
    legacy.PROJECTION = PROJECTION
    builder = load("v7_current_builder_rev173", BUILDER)
    rights_module = load("v7_rights_selection_rev173", PROJECT / "scripts/rights_source_selection.py")
    selection = rights_module.Selection(PROJECT, POLICY, sha(POLICY))
    projection = legacy.build_projection(builder, selection)
    before = {row["name"]: row for row in projection["current_before"]}
    projected = {row["name"]: row for row in projection["projected"]}
    targets = []
    for name in legacy.CURRENT_NAMES:
        old = before[name]
        new = projected[name]
        targets.append({
            "name": name,
            "target": old["path"],
            "pre_sha256": old["sha256"],
            "pre_mode": old["mode"],
            "candidate_path": new["path"],
            "candidate_post_sha256": new["sha256"],
            "candidate_mode": new["mode"],
            "candidate_bytes": new["bytes"],
        })
    settlement = active["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"]["memory_settlement"]
    stamp = datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    writers = [
        writer_row(engine, V5_QUEUE, "v5"),
        writer_row(engine, V8_QUEUE, "v8"),
    ]
    writer_audit = {
        "schema_version": "paishu-prompt-v7/current-competing-writer-audit-v2",
        "generated_at": stamp,
        "active_queue": {
            "path": str(ACTIVE_QUEUE),
            "sha256": sha(ACTIVE_QUEUE),
            "revision": active["revision"],
            "current_task_status": current_task["status"],
            "current_task_has_approval": False,
            "current_write_active": True,
        },
        "reviewed_writers": writers,
        "assessment": {
            "v5": "historical Current writer; its Current task is terminal SUCCEEDED but the Queue fails current canonical validation and must not be resumed as authority",
            "v8": "valid potential competing writer; no Current approval or lease exists, but its RUNNING Queue can progress toward a later Current gate",
            "exclusive_writer_required": True,
            "required_before_active_current_approval": "Root must resolve or terminally retire competing v5/v8 lineages under separate exact authority; this audit grants none.",
        },
        "mutation_authority": False,
        "execution_performed": False,
    }
    writer_audit["audit_digest"] = hashlib.sha256(canonical(writer_audit)).hexdigest()
    legacy.write_new(WRITER_OUTPUT, writer_audit)
    plan = {
        "schema_version": "paishu-prompt-v7/current-a2-exact6-plan-candidate-v3",
        "status": "waiting_user_authorization_and_competing_writer_resolution",
        "generated_at": stamp,
        "queue_binding": {
            "path": str(ACTIVE_QUEUE),
            "queue_id": active["queue_id"],
            "run_id": active["run_id"],
            "revision": active["revision"],
            "sha256": sha(ACTIVE_QUEUE),
            "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
            "task_status": current_task["status"],
            "task_has_approval": False,
            "task_has_lease": False,
        },
        "post_audit_binding": {
            "audit_id": active["post_audit_lineage"]["audit_id"],
            "artifact_set_sha256": active["post_audit_lineage"]["artifact_set_sha256"],
        },
        "memory_settlement_binding": {
            "schema_version": settlement["schema_version"],
            "result_sha256": hashlib.sha256(canonical(active["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"])).hexdigest(),
            "raw_memory_parity": settlement["after"]["raw_memory_parity"],
            "raw_difference_count": settlement["after"]["raw_difference_count"],
            "raw_diff_sha256": settlement["after"]["raw_diff_sha256"],
            "source_selection": settlement["source_selection"],
            "profile_binding": settlement["profile_binding"],
        },
        "target_count": 6,
        "targets": targets,
        "target_set_digest": hashlib.sha256(canonical([row["target"] for row in targets])).hexdigest(),
        "current_pre_hashes_digest": hashlib.sha256(canonical({row["target"]: row["pre_sha256"] for row in targets})).hexdigest(),
        "candidate_post_hashes_digest": hashlib.sha256(canonical({row["target"]: row["candidate_post_sha256"] for row in targets})).hexdigest(),
        "projection": {
            "root": str(PROJECTION),
            "archive_validation": projection["archive_validation"],
            "rights_parity": projection["rights_parity"],
            "rights_zip_validation": projection["rights_zip_validation"],
            "current_unchanged": projection["current_before"] == projection["current_after"],
        },
        "competing_writer_audit": {
            "path": str(WRITER_OUTPUT),
            "sha256": sha(WRITER_OUTPUT),
            "exclusive_writer_ready": False,
        },
        "required_before_execution": [
            "explicit exact-six Current A2 approval bound to this Queue revision and current pre-hashes",
            "independent host/platform permission",
            "exclusive Current writer resolution for v5 and v8",
            "fresh preflight recheck of Queue, settlement, rights policy, Current6 pre-hashes, and candidate bytes",
            "atomic six-target publication with verified compensation",
        ],
        "excluded": [
            "Current write", "Host memory write", "Portable write", "Live write",
            "provider action", "install", "cleanup", "deletion", "publish",
        ],
        "mutation_authority": False,
        "execution_performed": False,
    }
    plan["plan_digest"] = hashlib.sha256(canonical(plan)).hexdigest()
    legacy.write_new(PLAN_OUTPUT, plan)
    if sha(ACTIVE_QUEUE) != EXPECTED_SHA256 or engine.load_queue(ACTIVE_QUEUE)["revision"] != EXPECTED_REVISION:
        raise SystemExit("active Queue changed during projection")
    if legacy.current_rows(PROJECT / builder.CURRENT_DELIVERY_DIR) != projection["current_before"]:
        raise SystemExit("Current changed during projection")
    print(json.dumps({
        "ok": True,
        "active_queue_unchanged": True,
        "current_unchanged": True,
        "projection_root": str(PROJECTION),
        "projected_zip_sha256": projected["PAISHU-Codex-Current.zip"]["sha256"],
        "plan": {"path": str(PLAN_OUTPUT), "sha256": sha(PLAN_OUTPUT)},
        "writer_audit": {"path": str(WRITER_OUTPUT), "sha256": sha(WRITER_OUTPUT)},
        "mutation_authority": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
