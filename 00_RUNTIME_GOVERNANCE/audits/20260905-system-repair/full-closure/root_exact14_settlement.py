"""One-shot Root recovery of this exact already-applied manifest transaction.

Uses unchanged native validators, settlement, lock and atomic publication.
Not a registered recovery API; it cannot run a generator or mutate a target.
Recorded stdio is a reconstructed receipt, not captured process output.
"""
from pathlib import Path
import copy
import hashlib
import importlib.util
import json
import stat
import sys

ROOT = Path.cwd().resolve()
OUT = Path(__file__).resolve().parent
QPATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260905-global-system-closure.json"
EPATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QSHA = "22ffcfa0323a3447308f6ada342957713b152948251bcc472857d5d0a6f0f872"
ESHA = "89e581e5f4b0323c3294be4e361b6abb109b6ce743165c4053309377ae2b5940"
PSHA = "d8bd57af2fa560c6c39ed7057db63bdc816c5dadfe27f9af941000393e565d39"
ASHA = "b3f04b18e76b4f08681e21fe79be0a841f8c4fcddcc412427ae37a92585ba9e2"
CSHA = "07893fc8fcac25c78d0d8f720a01a952c26ea7018b933c321cea573be5f924d5"
TASK = "REMEDIATE-REFRESH-MANIFESTS"
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(EPATH) == ESHA
spec = importlib.util.spec_from_file_location("root_exact14_native", EPATH)
native = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = native
spec.loader.exec_module(native)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def preflight(expected_qsha=QSHA):
    require(sha(EPATH) == ESHA, "engine drift")
    q, qsha = native.read_private_json_with_sha(QPATH)
    require(qsha == expected_qsha == QSHA and q["revision"] == 154, "queue drift")
    require(q["queue_id"] == "queue-869ecc313ab008ce205c5829" and q["current_stage"] == "REMEDIATE", "queue scope")
    running = [key for key, value in q["tasks"].items() if value.get("lease") is not None]
    record = q["tasks"][TASK]
    require(running == [TASK] and record["status"] == "RUNNING" and record["attempts"] == 1, "lease scope")
    require(native.parse_time(record["lease"]["expires_at"], "expiry") < native.dt.datetime.now(native.dt.timezone.utc), "lease still active")
    argv = native.handler_argv(q, TASK, QPATH)
    plan_path = Path(argv[argv.index("--plan") + 1])
    auth_path = Path(argv[argv.index("--authorization") + 1])
    plan, plan_sha = native.read_private_json_with_sha(plan_path)
    auth, auth_sha = native.read_private_json_with_sha(auth_path)
    require(plan_sha == PSHA and auth_sha == ASHA, "plan or authorization drift")
    require(auth["approved"] is True and auth["plan_sha256"] == plan_sha and auth["queue_binding"] == plan["queue_binding"], "authorization scope")
    require(sha(Path(plan["generator_path"])) == plan["generator_sha256"], "generator changed")
    require({row["relative_path"] for row in plan["targets"]} == native.MANIFEST_EXACT14_RELATIVE_TARGETS, "target scope")
    rows = []
    for row in plan["targets"]:
        path = ROOT / row["relative_path"]
        require(path.resolve() == path and not path.is_symlink() and path.is_file(), "target identity")
        require(stat.S_IMODE(path.stat().st_mode) == row["pre_mode"], "target mode")
        rows.append({"path": str(path), "pre_sha256": row["pre_sha256"], "post_sha256": sha(path), "mode": row["pre_mode"]})
    observed = json.loads((OUT / "MANIFEST-APPLIED-UNSETTLED.json").read_text())
    require(rows == observed["rows"] and observed["plan_sha256"] == plan_sha, "poststate drift")
    receipt = {"schema_version": "paishu-ceo-agent/exact14-manifest-receipt-v1", "status": "applied",
               "plan_id": plan["plan_id"], "plan_digest": plan["plan_digest"], "authorization_sha256": auth_sha,
               "queue_binding": plan["queue_binding"], "target_count": 14, "targets": rows,
               "rollback_used": False, "legacy_deleted": False, "extra_outputs": 0}
    stdout = (json.dumps(receipt, sort_keys=True) + "\n").encode()
    native.validate_exact14_manifest_receipt(q, stdout)
    cpath = OUT / "MANIFEST-SETTLEMENT-CANDIDATE.json"
    require(sha(cpath) == CSHA, "prepared candidate drift")
    candidate = json.loads(cpath.read_text())
    check_transition(q, candidate, receipt, stdout)
    return q, candidate, receipt, stdout


def check_transition(q, candidate, receipt, stdout):
    require(set(q) == set(candidate), "top-level key change")
    mutable = {"tasks", "events", "state", "counts", "revision", "updated_at"}
    require(all(q[key] == candidate[key] for key in set(q) - mutable), "lineage or authority change")
    require(candidate["events"][:len(q["events"])] == q["events"], "history change")
    event = candidate["events"][-1]
    require(event["event"] == "POST_EXACT14_FINALIZATION_RECOVERED" and event["task_id"] == TASK, "event scope")
    require("original stdout unavailable" in event["detail"] and "generator_rerun=false" in event["detail"], "event provenance")
    require(candidate["revision"] == q["revision"] + 1, "revision scope")
    for key in q["tasks"]:
        require(q["tasks"][key].get("approval") == candidate["tasks"][key].get("approval"), "approval changed")
    expected = copy.deepcopy(q)
    after = candidate["tasks"][TASK]
    require(after["status"] == "SUCCEEDED" and after["lease"] is None, "completion scope")
    require("original process stdout was not retained" in after["result"]["redacted_summary"], "receipt provenance")
    evidence = after["command_evidence"]
    require(evidence["stdout_sha256"] == native.sha256_bytes(stdout) and evidence["stdout_bytes"] == len(stdout), "reconstructed receipt mismatch")
    require(evidence["argv"] == native.handler_argv(q, TASK, QPATH), "command identity changed")
    for key in set(q["tasks"][TASK]) - {"status", "lease", "result", "command_evidence"}:
        require(q["tasks"][TASK][key] == after[key], "task authority changed")
    expected["tasks"][TASK] = copy.deepcopy(after)
    native.settle_delegated_fixed_task_prerequisites(expected, receipt)
    native.refresh(expected)
    normalize_event = lambda value: {key: item for key, item in value.items() if key != "timestamp"}
    require(len(candidate["events"]) == len(expected["events"]) + 1, "unexpected event count")
    require([normalize_event(value) for value in candidate["events"][len(q["events"]):-1]] ==
            [normalize_event(value) for value in expected["events"][len(q["events"]):]], "non-native settlement event")
    require(expected["tasks"] == candidate["tasks"] and expected["counts"] == candidate["counts"] and expected["state"] == candidate["state"], "non-native state change")
    native.validate_queue_data(candidate, path=QPATH)


q, candidate, receipt, stdout = preflight()
checks = {"positive_native_validation": True}
try:
    preflight("0" * 64)
except RuntimeError:
    checks["stale_queue_rejected"] = True
else:
    raise RuntimeError("stale queue was accepted")
for name, mutate in (
    ("plan_change_rejected", lambda c: c.update(plan_digest="0" * 64)),
    ("history_change_rejected", lambda c: c["events"].pop(0)),
    ("approval_change_rejected", lambda c: c["tasks"][TASK].update(approval={"approved": True})),
    ("receipt_fabrication_rejected", lambda c: c["tasks"][TASK]["command_evidence"].update(stdout_sha256="0" * 64)),
):
    damaged = copy.deepcopy(candidate)
    mutate(damaged)
    try:
        check_transition(q, damaged, receipt, stdout)
    except (RuntimeError, native.QueueError):
        checks[name] = True
    else:
        raise RuntimeError(name + " failed")
require(sha(QPATH) == QSHA, "dry checks changed queue")
report = {"schema": "paishu-root/exact14-one-shot-settlement-v1", "checks": checks,
          "queue_before_sha256": QSHA, "engine_sha256": ESHA, "original_stdout_retained": False,
          "command_evidence_semantics": "deterministic reconstructed receipt; not captured generator stdout or stderr",
          "source_mutation": False, "generator_rerun": False, "approval_changed": False,
          "user_authorization": "我授权你执行到整个系统闭环", "root_independent_acceptance": True,
          "queue_written": False}
if sys.argv[1:] == ["--apply"]:
    with native.locked(QPATH):
        q, candidate, receipt, stdout = preflight()
        stamp = native.now()
        candidate["updated_at"] = stamp
        for event in candidate["events"][len(q["events"]):]:
            event["timestamp"] = stamp
        check_transition(q, candidate, receipt, stdout)
        require(sha(QPATH) == QSHA and sha(EPATH) == ESHA, "CAS precondition changed")
        native.atomic_write(QPATH, candidate)
        confirmed = native.load_queue(QPATH)
        require(confirmed == candidate, "postwrite mismatch")
    report.update(queue_written=True, queue_after_sha256=sha(QPATH), revision=confirmed["revision"],
                  lease_cleared=confirmed["tasks"][TASK]["lease"] is None)
elif sys.argv[1:]:
    raise RuntimeError("unsupported operation")
(OUT / ("ROOT-EXACT14-SETTLEMENT-RECEIPT.json" if report["queue_written"] else "ROOT-EXACT14-SETTLEMENT-DRYRUN.json")).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(report, ensure_ascii=False, indent=2))
