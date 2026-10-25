#!/usr/bin/env python3
"""Frozen bounded identity probe and 19-case draft. No real ledger writes.

No candidate engine identity override, historic-engine import, validator patch,
physical memory operation, source promotion or supersede is performed here.
Later behavioral cases stay not_run if authentic identity preflight rejects.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


CASE_DRAFTS = [
    "terminal validator: clone frozen PARTIAL; synthetic snapshot epoch differs; expect pass",
    "bindings: same frozen clone and epoch; verify all source/result bindings",
    "ordinary load: frozen original under synthetic epoch; real ProfileError expected",
    "active handler: VERIFY-PACKAGE-FRESHNESS without private context must reject epoch",
    "active claim/build/complete settlement: preserve strict current snapshot/live binding rejection",
    "temporary native supersede: exact temporary authorization; rev+1 CANCELLED marker must validate",
    "temporary native successor: same queue_id; new run_id; STATUS then AUDIT; no inherited authority/results",
    "clone stored command argv changed: deterministic expected argv must reject",
    "clone settlement extra/missing field: actual validate_settlement rejects",
    "clone settlement before/after differs: actual validate_settlement rejects",
    "after authorization freeze alter successful result: preserved-result/prehash binding rejects",
    "independent Root context trusted digest changed: read_bound/profile rejects",
    "clone lease non-null: no terminal replay context; original strict path rejects drift",
    "clone current_stage != CLOSEOUT: no replay context; original strict path rejects drift",
    "context path/content SHA/revision altered and exact supersede prehash/revision altered: reject",
    "clone catalog/approval/engine/audit identity changed: original validators reject",
    "inject exact-six target sha mismatch at hash observation boundary: receipt validator rejects",
    "advance actual profile clock beyond bound envelope expiry: profile rejects; Stage B deferred",
    "existing inert STATUS supersede/cancel fixtures retain behavior without V8 context",
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--identity-probe", action="store_true", required=True)
    args = parser.parse_args()
    frozen = json.loads(args.freeze.read_text())
    for row in frozen["bound_files"]:
        if sha(row["path"]) != row["sha256"]:
            raise SystemExit("frozen input drift: " + row["path"])
    project = Path(frozen["project_root"])
    queue_path = Path(frozen["queue_path"])
    raw = queue_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != frozen["queue_sha256"]:
        raise SystemExit("real source Queue drift")
    queue = json.loads(raw)
    if queue["revision"] != frozen["queue_revision"]:
        raise SystemExit("real source Queue revision drift")
    entry = Path(frozen["entrypoint"])
    sys.path[:0] = [str(entry.parent), str(project / "scripts")]
    # Exact current Root context was independently supplied in the freeze;
    # neither settlement nor historic approval supplies a trusted digest.
    context = frozen["root_context"]
    for key in (
        "PAISHU_CURRENT_PROFILE_PROJECT", "PAISHU_CURRENT_PROFILE_QUEUE_ID",
        "PAISHU_CURRENT_PROFILE_ENVELOPE", "PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256",
    ):
        os.environ.pop(key, None)
    spec = importlib.util.spec_from_file_location("terminal_stage_a_true_engine", entry)
    engine = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = engine
    spec.loader.exec_module(engine)
    if engine.engine_sha256() != sha(entry):
        raise SystemExit("candidate entrypoint identity is not authentic")
    engine.V8_ROOT_PROFILE_CONTEXT = dict(context)
    outcome = {
        "schema_version": "terminal-epoch-cto/stage-a-identity-probe-v1",
        "entrypoint": str(entry),
        "engine_sha256": engine.engine_sha256(),
        "installed_engine_sha256": frozen["installed_engine_sha256"],
        "source_queue_sha256": frozen["queue_sha256"],
        "source_queue_revision": queue["revision"],
        "candidate_execution": "actual",
        "real_queue_mutations": 0,
        "canonical_live_current_memory_writes": 0,
        "case_drafts": [
            {"case": label, "draft": draft, "status": "not_run"}
            for label, draft in zip(frozen["required_cases"], CASE_DRAFTS)
        ],
    }
    try:
        # Read-only validation at the original exact path is necessary for
        # historic transition proof. Supersede is never called by this probe.
        engine.validate_queue_termination_source(copy.deepcopy(queue), queue_path)
    except Exception as exc:
        # Capture a bounded error, never turn rejection into validation success.
        outcome.update(
            status="rejected", error_class=type(exc).__name__, error=str(exc),
            traceback=[{"file": frame.filename, "line": frame.lineno,
                        "function": frame.name}
                       for frame in traceback.extract_tb(exc.__traceback__)],
        )
    else:
        outcome.update(status="identity_preflight_passed", behavioral_tests="not_run")
    outcome["source_queue_unchanged"] = sha(queue_path) == frozen["queue_sha256"]
    outcome["bound_files_unchanged"] = all(
        sha(row["path"]) == row["sha256"] for row in frozen["bound_files"]
    )
    if not outcome["source_queue_unchanged"] or not outcome["bound_files_unchanged"]:
        outcome["status"] = "input_drift_during_probe"
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    return 2 if outcome["status"] != "identity_preflight_passed" else 0


if __name__ == "__main__":
    raise SystemExit(main())
