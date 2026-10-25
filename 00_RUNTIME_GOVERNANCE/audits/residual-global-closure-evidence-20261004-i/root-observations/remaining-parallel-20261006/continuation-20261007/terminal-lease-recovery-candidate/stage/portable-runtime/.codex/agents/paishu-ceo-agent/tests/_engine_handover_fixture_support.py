"""Pure, exact task handover preflight candidate. It never changes a Queue.

This is not compatible_resume_engine and cannot broaden its predecessor table.
Root Rule Governor must independently bind the packet hash and frozen old
engine bundle. A future narrowly scoped loader integration is a separate gate.
"""
from __future__ import annotations
import copy
import hashlib
import json
from current_profile_v8 import strict_json, SHA

FIELDS = {
    "schema_version", "operation", "queue_id", "queue_path", "queue_revision",
    "queue_pre_sha256", "old_engine_sha256", "new_engine_sha256",
    "old_engine_bundle_sha256", "immutable_lineage_sha256", "approval_evidence_sha256",
    "mutation_authority", "runtime_authority", "approval_inheritance", "single_use",
}


def packed(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def sha(value):
    return hashlib.sha256(value).hexdigest()


def immutable_lineage(queue):
    # Capture complete catalog/audit/plan/results/task definitions and original
    # successor linkage, excluding only accounting for this one future event.
    result = copy.deepcopy(queue)
    for key in ("revision", "updated_at", "events", "engine_transitions"):
        result.pop(key, None)
    return result


def check_handover(queue, queue_raw, queue_path, packet_raw, trusted_packet_sha256,
                   frozen_old_engine_sha256, frozen_old_bundle_sha256,
                   installed_new_engine_sha256, frozen_old_validate):
    def require(condition, reason):
        if not condition:
            raise ValueError(reason)
    require(trusted_packet_sha256 and sha(packet_raw) == trusted_packet_sha256,
            "Root packet hash not independently bound")
    packet = strict_json(packet_raw)
    require(set(packet) == FIELDS, "handover packet fields invalid")
    require(strict_json(queue_raw) == queue and queue_path.is_absolute()
            and queue_path.resolve() == queue_path, "Queue bytes/path do not match validated state")
    require(all(isinstance(packet[key], str) and SHA.fullmatch(packet[key]) for key in
                ("queue_pre_sha256", "old_engine_sha256", "new_engine_sha256",
                 "old_engine_bundle_sha256", "immutable_lineage_sha256", "approval_evidence_sha256")),
            "handover digest invalid")
    require(packet["schema_version"] == "paishu/root-source-profile-engine-handover-v1"
            and packet["operation"] == "source-profile-only-handover"
            and packet["mutation_authority"] is False and packet["runtime_authority"] is False
            and packet["approval_inheritance"] is False and packet["single_use"] is True,
            "handover cannot grant runtime/approval authority")
    require(packet["queue_id"] == queue["queue_id"] and packet["queue_path"] == str(queue_path)
            and packet["queue_revision"] == queue["revision"]
            and packet["queue_pre_sha256"] == sha(queue_raw), "exact Queue prestate drift")
    require(packet["old_engine_sha256"] == frozen_old_engine_sha256
            and packet["old_engine_bundle_sha256"] == frozen_old_bundle_sha256
            and packet["new_engine_sha256"] == installed_new_engine_sha256
            and frozen_old_engine_sha256 != installed_new_engine_sha256, "exact engine bundle drift")
    require(packet["immutable_lineage_sha256"] == sha(packed(immutable_lineage(queue))), "catalog/audit/plan/results lineage drift")
    require(queue.get("target_mode") == "REMEDIATE" and queue.get("current_stage") == "REMEDIATE",
            "handover is not an AUDIT-to-REMEDIATE transition")
    require(queue.get("target_bindings_digest") is None and queue.get("engine_transitions") in (None, []),
            "handover must precede target binding and be single-use")
    require(queue.get("tasks", {}).get("REMEDIATE-TARGET-BINDINGS", {}).get("status") == "READY",
            "target binding task not ready")
    require(all(record.get("lease") is None and record.get("approval") is None
                for record in queue["tasks"].values()), "lease or old approval cannot cross handover")
    require(queue.get("predecessor", {}).get("successor_engine_sha256") == frozen_old_engine_sha256,
            "immutable successor engine lineage drift")
    frozen_old_validate(copy.deepcopy(queue))
    return {"status": "review_ready", "queue_mutated": False,
            "runtime_authority": False, "approval_inheritance": False,
            "loader_integration_complete": False,
            "required_next_gate": "Root independently approves exact new loader/event support; no new engine load fallback exists yet."}
