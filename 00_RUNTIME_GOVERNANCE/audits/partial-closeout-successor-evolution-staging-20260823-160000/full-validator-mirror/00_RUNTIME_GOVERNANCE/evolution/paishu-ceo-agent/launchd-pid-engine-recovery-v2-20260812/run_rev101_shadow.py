#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
from pathlib import Path


TRANSACTION = Path(__file__).resolve().parent
AGENT = TRANSACTION / "staging-agent"
SOURCE = (
    TRANSACTION.parents[2]
    / "queues/queue-20260812-205758-knowledge-os-2-a2-remediate.json"
)


def load_engine():
    spec = importlib.util.spec_from_file_location("shadow_task_queue", AGENT / "scripts/task_queue.py")
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def main() -> int:
    engine = load_engine()
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    if source.get("revision") != 101:
        raise SystemExit("source-revision-drift")
    with tempfile.TemporaryDirectory(prefix="paishu-pid-recovery-shadow-") as name:
        root = Path(name).resolve()
        queue_path = root / "queue.json"
        source["engine_transitions"][0]["queue_path"] = str(queue_path)
        engine.atomic_write(queue_path, source, create=True)
        queue_sha256 = engine.sha256_file(queue_path)
        prior = source["engine_transitions"][0]
        resources = source["tasks"]["REMEDIATE-TARGET-BINDINGS"]["result"]["finding_bindings"][0]["resource_bindings"]
        by_type = {item["resource_type"]: item for item in resources}
        launchd = by_type["launchd_service"]
        postgres = by_type["postgresql_schema"]
        real_sample = engine._TYPED_RESOURCE_STATE.sample_binding
        launchd_receipt = real_sample(launchd)
        postgres_receipt = {
            "schema_version": engine._TYPED_RESOURCE_STATE.RECEIPT_SCHEMA,
            "resource_id": postgres["resource_id"],
            "resource_type": postgres["resource_type"],
            "identity_sha256": engine._typed_sha(postgres["identity"]),
            "state_hash": postgres["current_state_hash"],
            "state_summary": {},
            "sensitive_data_included": False,
            "raw_output_included": False,
        }
        authorization = {
            "schema_version": engine.PID_PREHASH_ENGINE_RECOVERY_SCHEMA,
            "operation": "recover-pid-prehash-engine",
            "decision": "approved",
            "approver": "rule-governor-shadow",
            "rationale": "Shadow-only evaluation of the exact authorized PID-prehash recovery.",
            "queue_id": source["queue_id"],
            "queue_path": str(queue_path),
            "queue_revision": source["revision"],
            "queue_pre_sha256": queue_sha256,
            "catalog_sha256": source["catalog_sha256"],
            "audit_id": source["audit_lineage"]["audit_id"],
            "finding_snapshot_sha256": source["finding_snapshot_sha256"],
            "plan_digest": source["plan_digest"],
            "target_bindings_digest": source["target_bindings_digest"],
            "phase_slice_bindings_digest": source["phase_slice_bindings_digest"],
            "old_engine_sha256": engine.stored_remediation_approval_engine_sha256(source),
            "new_engine_sha256": engine.engine_sha256(),
            "prior_transition_sha256": engine.sha256_bytes(engine.canonical_json(prior)),
            "preserved_prefix_sha256": engine.sha256_bytes(
                engine.canonical_json(engine._pid_recovery_preserved_prefix(source)),
            ),
            "failed_task_id": "REMEDIATE-PREHASH-CHECK",
            "expected_launchd_state_sha256": launchd["current_state_hash"],
            "current_launchd_state_sha256": launchd_receipt["state_hash"],
            "postgresql_state_sha256": postgres_receipt["state_hash"],
            "approval_evidence_sha256": hashlib.sha256(b"exact-user-a2-scope").hexdigest(),
            "excluded_actions": engine.ENGINE_RESUME_EXCLUSIONS,
            "issued_at": engine.now(),
            "expires_on_drift": True,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        authorization_path = root / "authorization.json"
        engine.atomic_write(authorization_path, authorization, create=True)

        def sample(binding):
            return launchd_receipt if binding["resource_type"] == "launchd_service" else postgres_receipt

        engine._TYPED_RESOURCE_STATE.sample_binding = sample
        recovered = engine.recover_pid_prehash_engine(
            queue_path, authorization_path, 101, queue_sha256,
        )
        receipt = {
            "schema_version": "paishu-ceo-agent/pid-prehash-engine-recovery-shadow-v1",
            "source_queue_sha256": engine.sha256_file(SOURCE),
            "shadow_source_sha256": queue_sha256,
            "queue_id": recovered["queue_id"],
            "revision": recovered["revision"],
            "state": recovered["state"],
            "current_stage": recovered["current_stage"],
            "transition_count": len(recovered["engine_transitions"]),
            "gate_status": recovered["tasks"]["REMEDIATE-APPROVAL-GATE"]["status"],
            "gate_approval_present": recovered["tasks"]["REMEDIATE-APPROVAL-GATE"]["approval"] is not None,
            "prehash_status": recovered["tasks"]["REMEDIATE-PREHASH-CHECK"]["status"],
            "plan_digest": recovered["plan_digest"],
            "target_bindings_digest": recovered["target_bindings_digest"],
            "phase_slice_bindings_digest": recovered["phase_slice_bindings_digest"],
            "postgresql_exact": postgres_receipt["state_hash"] == postgres["current_state_hash"],
            "launchd_pid_only": engine._TYPED_RESOURCE_STATE._launchd_pid_only_prehash_match(launchd, launchd_receipt),
            "sensitive_data_included": False,
            "raw_output_included": False,
        }
        print(json.dumps(receipt, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
