#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import argparse
import importlib.util
import json
import os
import stat
from pathlib import Path

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
CATALOG = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json"
ENGINE_SHA = "65c0406fa70fa59918c01d7d337c0f0b3a5a43c049f17e6975a173d9a2f16555"
CATALOG_SHA = "fc769a2166a2aef675688eb067279c4e1bd1698cf241483ef4c45b9bb394f283"
REGISTRY = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/internal-capability-registry.json"
RUNTIME = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
PREDECESSOR = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
VALIDATOR = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/validate_ceo_run.py")
REGISTRY_SHA = "080ac175e718d3a06423fef73994d74db634d3a3b7aa4fce7089a3093859b7a3"
RUNTIME_SHA = "f18cffb592430ed6452a6868fd9ea38efa949fd3635fb710d28d250d9452243f"
MEMORY_DIGEST = "sha256:55485580acb100993791c5bef0434c6e25d9deab4ebffb79f3a676bc3c627b09"
REAL_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"
REAL_AUDIT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260824-041500"
REAL_POST_AUDIT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260824-041501"
REAL_QUEUE_ID = "queue-20260824-current-release-final-closure"
REAL_RUN_ID = "run-20260824-current-release-final-closure"
PROPOSAL = Path(__file__).resolve().with_name("CANONICAL-INIT-CREATION-PROPOSAL.json")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def engine_module():
    if sha(ENGINE) != ENGINE_SHA or sha(CATALOG) != CATALOG_SHA:
        raise RuntimeError("canonical engine or catalog drift")
    spec = importlib.util.spec_from_file_location("canonical_init_task_queue", ENGINE)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def create_queue(
    *, project_root: Path, output: Path, run_id: str, queue_id: str,
    audit_directory: Path, post_audit_directory: Path,
) -> dict:
    module = engine_module()
    if any(path.exists() or path.is_symlink() for path in (output, audit_directory, post_audit_directory)):
        raise RuntimeError("one or more exact outputs are not absent")
    queue = module.init_queue(
        CATALOG,
        project_root,
        output,
        run_id,
        "REMEDIATE",
        audit_directory,
        post_audit_directory,
        queue_id=queue_id,
    )
    loaded = module.load_queue(output)
    if loaded != queue:
        raise RuntimeError("published Queue differs from canonical init result")
    if (
        loaded["queue_id"] != queue_id
        or loaded["run_id"] != run_id
        or loaded["revision"] != 0
        or loaded["current_stage"] != "STATUS"
        or loaded["state"] != "RUNNING"
        or loaded["audit_lineage"] is not None
        or loaded["post_audit_lineage"] is not None
        or loaded["plan_digest"] is not None
        or loaded["target_bindings_digest"] is not None
        or loaded["phase_slice_bindings"] != []
        or any(record["attempts"] != 0 or record["lease"] is not None or record["result"] is not None for record in loaded["tasks"].values())
        or stat.S_IMODE(output.stat().st_mode) != 0o600
    ):
        raise RuntimeError("canonical rev0 no-carryover invariant failed")
    return loaded


def queue_summary(queue: dict, queue_path: Path, queue_state_hash: str) -> dict:
    return {
        "schema_version": "paishu-ceo-agent/control-plane-queue-summary-v1",
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "target_mode": queue["target_mode"],
        "stage_order": ["STATUS", "AUDIT", "REMEDIATE", "VERIFY", "CLOSEOUT"],
        "stage_history": [entry["stage"] for entry in queue["stage_history"]],
        "current_stage": queue["current_stage"],
        "state": queue["state"],
        "revision": queue["revision"],
        "catalog_path": queue["catalog_path"],
        "catalog_hash": "sha256:" + queue["catalog_sha256"],
        "queue_state_hash": "sha256:" + queue_state_hash,
        "queue_path": str(queue_path),
        "status_counts": queue["counts"],
        "next_tasks": [task_id for task_id, record in queue["tasks"].items() if record["status"] in {"READY", "WAITING_APPROVAL"}],
        "audit_lineage": queue["audit_lineage"],
        "finding_authorizations": [],
        "post_remediation_gates": {},
    }


def validator_module():
    spec = importlib.util.spec_from_file_location("canonical_init_live_packet_validator", VALIDATOR)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def packet_for(queue: dict, queue_path: Path) -> dict:
    module = validator_module()
    return {
        "schema_version": module.SCHEMA_VERSION,
        "agent_name": module.AGENT_NAME,
        "run_id": queue["run_id"],
        "mode": "REMEDIATE",
        "phase": "PLAN",
        "phase_history": ["EVIDENCE_ONLY", "PLAN"],
        "status": "partial",
        "active_route": "PAISHU Source Route",
        "read_only_default": True,
        "background_execution": False,
        "runtime_mutation_performed": False,
        "authority_map": {},
        "trigger": {"route_contract": "CEO_SCOPE_V1", "source": "host-semantic-gate", "match_reason": "cross_layer_runtime_governance_requires_ceo", "scope": "GLOBAL_CONTROL_PLANE", "auto_triggered": True},
        "authorization": {"action_class": "A1", "approved": True, "plan_digest": "", "pre_hash": "", "target_realpaths": [], "external_side_effect": False, "data_leaves_device": False},
        "domain_matrix": {f"G{i:02d}": {"status": "manual_check", "reason": "fresh audit pending", "evidence": "rev0 no-carryover"} for i in range(1, 16)},
        "findings": [],
        "capsule": {}, "skill_candidates": [], "validation_results": [],
        "outputs": [], "residual_risks": [],
        "task_queue": queue_summary(queue, queue_path, hashlib.sha256(queue_path.read_bytes()).hexdigest()),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--authorization", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.apply:
        raise RuntimeError("--apply required")
    authorization = json.loads(args.authorization.read_text(encoding="utf-8"))
    if args.authorization.is_symlink() or stat.S_IMODE(args.authorization.stat().st_mode) != 0o600:
        raise RuntimeError("authorization identity drift")
    if (
        authorization.get("decision") != "approved"
        or authorization.get("entry_sha256") != sha(Path(__file__).resolve())
        or authorization.get("proposal_sha256") != sha(PROPOSAL)
    ):
        raise RuntimeError("authorization binding drift")
    if authorization.get("fixed_argv") != [
        "python3", str(Path(__file__).resolve()), "--authorization", str(args.authorization),
        "--receipt", str(args.receipt), "--apply",
    ]:
        raise RuntimeError("fixed argv drift")
    if any(path.exists() or path.is_symlink() for path in (REAL_QUEUE, REAL_AUDIT, REAL_POST_AUDIT, args.receipt)):
        raise RuntimeError("real output drift")
    if sha(REGISTRY) != REGISTRY_SHA or sha(RUNTIME) != RUNTIME_SHA:
        raise RuntimeError("registry or runtime drift")
    module = engine_module()
    predecessor = module.load_queue(PREDECESSOR)
    memory = module.current_fresh_memory_snapshot(predecessor)
    if memory["portable_digest"] != MEMORY_DIGEST or memory["live_digest"] != MEMORY_DIGEST or memory["difference_count"] != 0:
        raise RuntimeError("memory parity drift")
    created = False
    try:
        queue = create_queue(
            project_root=PROJECT,
            output=REAL_QUEUE,
            run_id=REAL_RUN_ID,
            queue_id=REAL_QUEUE_ID,
            audit_directory=REAL_AUDIT,
            post_audit_directory=REAL_POST_AUDIT,
        )
        created = True
        errors = validator_module().validate_packet(packet_for(queue, REAL_QUEUE))
        if errors:
            raise RuntimeError("fresh packet validator failed: " + "; ".join(errors))
        receipt = {
            "schema_version": "paishu-rule-governor/current-release-canonical-init-receipt-v1",
            "status": "APPLIED",
            "entry_sha256": sha(Path(__file__).resolve()),
            "authorization_sha256": sha(args.authorization),
            "queue_path": str(REAL_QUEUE),
            "queue_sha256": sha(REAL_QUEUE),
            "queue_id": REAL_QUEUE_ID,
            "run_id": REAL_RUN_ID,
            "revision": 0,
            "stage": "STATUS",
            "state": "RUNNING",
            "mode": "0600",
            "audit_path_absent": not REAL_AUDIT.exists(),
            "post_audit_path_absent": not REAL_POST_AUDIT.exists(),
            "raw_validator": True,
            "packet_validator": True,
            "memory_digest": MEMORY_DIGEST,
            "memory_difference_count": 0,
            "rollback_used": False,
        }
        descriptor = os.open(args.receipt, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        try:
            os.fchmod(descriptor, 0o600)
            os.write(descriptor, (json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode())
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        print(json.dumps(receipt, sort_keys=True))
        return 0
    except BaseException:
        if created:
            REAL_QUEUE.unlink()
        raise


if __name__ == "__main__":
    raise SystemExit(main())
