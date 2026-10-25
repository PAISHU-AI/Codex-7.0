"""Scoped Root-authorized engine handover; never broadens legacy engine lists."""
import copy
import datetime as dt
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

from current_profile_v8 import read_bound, strict_json, ProfileError, SHA

SCHEMA = "paishu/root-source-profile-engine-handover-v1"
EVENT = "ROOT_SOURCE_PROFILE_ENGINE_HANDOVER"
FIELDS = {
    "schema_version", "operation", "decision", "queue_id", "run_id", "queue_path", "queue_revision",
    "queue_pre_sha256", "old_engine_sha256", "new_engine_sha256", "old_engine_bundle_sha256",
    "old_engine_entry_path", "old_queue_proof_path", "catalog_sha256", "capability_registry_sha256",
    "audit_artifact_set_sha256", "finding_snapshot_sha256", "plan_digest", "immutable_lineage_sha256",
    "source_file_bindings", "approval_evidence_sha256", "issued_at", "expires_at",
    "mutation_authority", "runtime_authority", "approval_inheritance", "single_use",
    "acceptance_receipt_path",
}
MARKER_FIELDS = FIELDS | {"authorization_path", "authorization_sha256", "acceptance_receipt_sha256"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def packed(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def need(condition, message):
    if not condition:
        raise ProfileError(message)


def private(path, expected):
    path = Path(path)
    need(path.is_absolute() and path.resolve() == path, "handover private path invalid")
    return read_bound(path.parent, path.name, expected, private=True)


def lineage(queue):
    value = copy.deepcopy(queue)
    for key in ("revision", "updated_at", "events", "engine_transitions"):
        value.pop(key, None)
    return value


def old_engine(packet):
    entry = Path(packet["old_engine_entry_path"])
    raw = read_bound(entry.parent, entry.name, packet["old_engine_sha256"])
    parts_root = entry.with_name("task_queue_parts")
    need(parts_root.is_dir() and parts_root.resolve() == parts_root and not parts_root.is_symlink(), "frozen old parts directory escapes")
    rows = [{"path":"task_queue.py", "sha256":sha(raw)}]
    for part in sorted(parts_root.glob("part_*.py")):
        need(not part.is_symlink() and part.is_file(), "unsafe frozen old engine part")
        rows.append({"path":part.relative_to(entry.parent).as_posix(), "sha256":sha(part.read_bytes())})
    need(sha(packed(rows)) == packet["old_engine_bundle_sha256"], "frozen old engine bundle drift")
    spec = importlib.util.spec_from_file_location("v8_frozen_old_engine", entry)
    need(spec and spec.loader, "frozen old engine unavailable")
    module = importlib.util.module_from_spec(spec); sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    need(module.engine_sha256() == packet["old_engine_sha256"], "old engine identity drift")
    return module


def validate_packet(runtime, packet):
    need(isinstance(packet, dict) and set(packet) == FIELDS, "handover packet fields invalid")
    need(packet["schema_version"] == SCHEMA and packet["operation"] == "source-profile-only-handover"
         and packet["decision"] == "approved" and packet["mutation_authority"] is False
         and packet["runtime_authority"] is False and packet["approval_inheritance"] is False
         and packet["single_use"] is True, "Root handover authority invalid")
    hashes = ["queue_pre_sha256", "old_engine_sha256", "new_engine_sha256", "old_engine_bundle_sha256",
              "catalog_sha256", "capability_registry_sha256", "audit_artifact_set_sha256",
              "finding_snapshot_sha256", "plan_digest", "immutable_lineage_sha256", "approval_evidence_sha256"]
    need(all(isinstance(packet[k], str) and SHA.fullmatch(packet[k]) for k in hashes), "handover hash invalid")
    need(packet["new_engine_sha256"] == runtime.engine_sha256()
         and packet["old_engine_sha256"] != packet["new_engine_sha256"], "new engine drift")
    rows = packet["source_file_bindings"]
    need(isinstance(rows, list) and rows and len({r.get("path") for r in rows}) == len(rows), "handover source binding set invalid")
    return packet


def preflight(runtime, path, authorization_path, authorization_sha256):
    # The expected SHA comes from Root's trusted CLI call, not this file or Queue.
    packet = validate_packet(runtime, strict_json(private(authorization_path, authorization_sha256)))
    queue_raw = Path(path).read_bytes(); queue = strict_json(queue_raw)
    frozen = old_engine(packet)
    frozen.validate_queue_data(queue, path=Path(path))
    need(packet["queue_path"] == str(path) and packet["queue_id"] == queue["queue_id"]
         and packet["run_id"] == queue["run_id"] and packet["queue_revision"] == queue["revision"]
         and packet["queue_pre_sha256"] == sha(queue_raw), "handover exact Queue prestate drift")
    need(queue["target_mode"] == "REMEDIATE" and queue["current_stage"] == "REMEDIATE"
         and queue["tasks"].get("REMEDIATE-TARGET-BINDINGS", {}).get("status") == "READY"
         and queue.get("target_bindings_digest") is None, "handover must precede target binding")
    need(not queue.get("engine_transitions") and all(r.get("approval") is None and r.get("lease") is None
         for r in queue["tasks"].values()), "handover cannot inherit approval/lease or repeat")
    need(queue["predecessor"]["successor_engine_sha256"] == packet["old_engine_sha256"], "successor old engine drift")
    need(sha(packed(lineage(queue))) == packet["immutable_lineage_sha256"], "handover task/result lineage drift")
    for field, actual in [("catalog_sha256",queue["catalog_sha256"]),
                          ("capability_registry_sha256",frozen.capability_registry_sha256(frozen.load_catalog(Path(queue["catalog_path"]))[0])),
                          ("audit_artifact_set_sha256",queue["audit_lineage"]["artifact_set_sha256"]),
                          ("finding_snapshot_sha256",queue["finding_snapshot_sha256"]),("plan_digest",queue["plan_digest"])]:
        need(packet[field] == actual, f"handover {field} drift")
    stamp = runtime.parse_time(runtime.now(), "now")
    need(runtime.parse_time(packet["issued_at"], "issued_at") <= stamp < runtime.parse_time(packet["expires_at"], "expires_at"), "handover authorization expired")
    need(private(packet["old_queue_proof_path"],packet["queue_pre_sha256"]) == queue_raw, "frozen Queue proof drift")
    for row in packet["source_file_bindings"]:
        need(set(row) == {"path", "sha256"}, "handover source row fields invalid")
        read_bound(Path(queue["project_root"]), row["path"], row["sha256"])
    return queue, packet


def marker_old_engine(runtime, queue, path, marker):
    need(isinstance(marker,dict) and set(marker) == MARKER_FIELDS, "handover marker fields invalid")
    packet = validate_packet(runtime, {k:marker[k] for k in FIELDS})
    need(strict_json(private(marker["authorization_path"],marker["authorization_sha256"])) == packet,
         "recorded Root authorization drift")
    receipt = strict_json(private(packet["acceptance_receipt_path"], marker["acceptance_receipt_sha256"]))
    need(set(receipt) == {"schema_version", "authorization_sha256", "old_engine_validation",
                         "queue_pre_sha256", "old_engine_sha256", "new_engine_sha256",
                         "old_engine_bundle_sha256", "old_queue_proof", "old_queue_canonical_sha256"}
         and receipt["schema_version"] == "paishu/root-scope-engine-acceptance-receipt-v1"
         and receipt["authorization_sha256"] == marker["authorization_sha256"]
         and receipt["old_engine_validation"] == "pass"
         and all(receipt[k] == packet[k] for k in ("queue_pre_sha256", "old_engine_sha256", "new_engine_sha256", "old_engine_bundle_sha256")),
         "recorded one-time acceptance proof drift")
    frozen_queue = receipt["old_queue_proof"]
    need(sha(packed(frozen_queue)) == receipt["old_queue_canonical_sha256"], "old Queue receipt proof drift")
    need(sha(packed(lineage(frozen_queue))) == packet["immutable_lineage_sha256"], "frozen Queue lineage drift")
    need(packet["queue_path"] == str(path) and packet["queue_id"] == queue["queue_id"]
         and packet["run_id"] == queue["run_id"] and packet["queue_revision"] < queue["revision"], "recorded handover identity/revision drift")
    need(queue.get("engine_transitions") == [marker], "handover single-use marker drift")
    need(all(packet[field] == queue[field] for field in ("catalog_sha256","finding_snapshot_sha256","plan_digest"))
         and packet["audit_artifact_set_sha256"] == queue["audit_lineage"]["artifact_set_sha256"]
         and queue["predecessor"] == frozen_queue["predecessor"], "recorded handover immutable lineage drift")
    matches=[e for e in queue['events'] if e.get('event') == EVENT]
    need(len(matches)==1 and matches[0].get('task_id')=='REMEDIATE-TARGET-BINDINGS'
         and matches[0].get('detail') == f"authorization_sha256={marker['authorization_sha256']}; old_engine={packet['old_engine_sha256']}; new_engine={packet['new_engine_sha256']}", "handover event proof drift")
    return packet["old_engine_sha256"]


def handover(runtime, path, authorization_path, authorization_sha256, dry_run=False):
    path = Path(path)
    need(path.is_absolute() and path.resolve() == path, "handover Queue path invalid")
    with runtime.locked(path):
        queue, packet = preflight(runtime,path,authorization_path,authorization_sha256)
        if dry_run:
            return {"preflight":"pass","queue_written":False,"runtime_authority":False}
        receipt_path = Path(packet["acceptance_receipt_path"])
        need(receipt_path.is_absolute() and receipt_path.resolve() == receipt_path
             and not receipt_path.exists() and receipt_path.parent.is_dir(), "acceptance receipt must be an absent canonical approved target")
        receipt = {"schema_version":"paishu/root-scope-engine-acceptance-receipt-v1",
            "authorization_sha256":authorization_sha256, "old_engine_validation":"pass",
            **{k:packet[k] for k in ("queue_pre_sha256","old_engine_sha256","new_engine_sha256","old_engine_bundle_sha256")},
            "old_queue_proof":copy.deepcopy(queue), "old_queue_canonical_sha256":sha(packed(queue))}
        raw_receipt = packed(receipt)
        fd = os.open(receipt_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd,"wb") as stream:
            stream.write(raw_receipt);stream.flush();os.fsync(stream.fileno())
        before = packed(lineage(queue)); marker=dict(packet)
        marker.update(authorization_path=str(authorization_path),authorization_sha256=authorization_sha256,
                      acceptance_receipt_sha256=sha(raw_receipt))
        queue['engine_transitions']=[marker]
        runtime.append_event(queue,EVENT,'REMEDIATE-TARGET-BINDINGS',f"authorization_sha256={authorization_sha256}; old_engine={packet['old_engine_sha256']}; new_engine={packet['new_engine_sha256']}")
        queue['revision']+=1;queue['updated_at']=runtime.now()
        need(packed(lineage(queue))==before,"handover changed catalog/audit/plan/tasks/results")
        runtime.validate_queue_data(queue,path=path,_successor_engine_sha256=packet['old_engine_sha256'])
        runtime.atomic_write(path,queue)
        return {"preflight":"pass","queue_written":True,"runtime_authority":False,"approval_inheritance":False}
