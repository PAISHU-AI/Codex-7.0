#!/usr/bin/env python3
"""One-time, exact-target S2C runtime manifest executor candidate.

The mutation engine is the already frozen R5 exact single-file transaction.
This adapter verifies that engine byte-for-byte, removes its four-target binding,
and replaces it with one immutable source/target binding.  No CLI argument can
select a source, target, command, or arbitrary argv.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
import sys
from pathlib import Path

PROJECT_ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
CONTROL_ROOT = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2c-runtime-manifest-plan/r2"
BASELINE = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2b-executor-candidate/r5/candidate/s2b_executor_r5.py"
BASELINE_SHA256 = "36050fd2b253845051805fa1fd57c4d092dc93266d0503680008e705df12402d"
BINDING_PATH = CONTROL_ROOT / "artifacts/target-binding.json"
BINDING_SHA256 = "9c7d3241efd3b6f4b61042ad37891e708ec9cf2375f454e184431943fa6c5f91"
SLICE = "S2C-R2-RUNTIME-GOVERNANCE-MANIFEST"
SOURCE = CONTROL_ROOT / "candidate/runtime-governance-manifest.json"
TARGET = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
PRE_SHA256 = "sha256:1bed23f815ae562617dbb2c11f3180c815f9aecef19e71b1a12e8a58ff2e2c83"
POST_SHA256 = "sha256:afdb44fd2a3f12ac85d5e5b037a0c57325ac749d8f613edf9b4282d2e251dbe3"
FINDING_ID = "S2C-RUNTIME-GOVERNANCE-MANIFEST-DYNAMIC-R2"
GENERATOR_SHA256 = "sha256:5e9e2ef05d065898eceecdcabee302c07d639b3b87b8c3706d57165c82851239"
CAPTURE_ADAPTER_SHA256 = "sha256:a7f11b1d8e995991aa2c88d0962f3a97b2535440df3d972ddbff6df80cdf557f"
TEST_BINDING_OVERRIDE = None

def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

if _sha(BASELINE.read_bytes()) != BASELINE_SHA256:
    raise RuntimeError("verified R5 engine drift")
spec = importlib.util.spec_from_file_location("paishu_verified_r5_engine", BASELINE)
BASE = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(BASE)
_ORIGINAL_VALIDATE_PLAN_FILE = BASE.validate_plan_file
_ORIGINAL_MAKE_PLAN = BASE.make_plan

def executor_sha() -> str:
    return _sha(Path(__file__).read_bytes())

def _binding() -> dict:
    if TEST_BINDING_OVERRIDE is not None:
        return dict(TEST_BINDING_OVERRIDE)
    raw = BINDING_PATH.read_bytes()
    if _sha(raw) != BINDING_SHA256:
        raise BASE.Error("binding drift")
    value = json.loads(raw)
    expected = {
        "schema_version", "finding_id", "slice", "source", "target",
        "pre_sha256", "post_sha256", "target_mode",
        "generator_sha256", "capture_adapter_sha256",
        "mutation_authority", "approval_required"
    }
    if set(value) != expected or value["finding_id"] != FINDING_ID:
        raise BASE.Error("binding fields")
    if value["slice"] != SLICE or value["source"] != str(SOURCE) or value["target"] != str(TARGET):
        raise BASE.Error("binding target drift")
    if value["pre_sha256"] != PRE_SHA256 or value["post_sha256"] != POST_SHA256:
        raise BASE.Error("binding hash drift")
    if value["generator_sha256"] != GENERATOR_SHA256:
        raise BASE.Error("generator binding drift")
    if value["capture_adapter_sha256"] != CAPTURE_ADAPTER_SHA256:
        raise BASE.Error("capture adapter binding drift")
    if value["target_mode"] != 0o644 or value["mutation_authority"] is not False or value["approval_required"] is not True:
        raise BASE.Error("binding policy drift")
    return value

def _row_for(slice_id: str) -> dict:
    row = _binding()
    if slice_id != row["slice"]:
        raise BASE.Error("nonallowlisted slice")
    return {
        "slice": row["slice"], "path": row["target"],
        "pre_sha256": row["pre_sha256"], "post_sha256": row["post_sha256"],
        "candidate_source": row["source"]
    }

def _paths(row: dict):
    source = BASE._declared(row["candidate_source"])
    target = BASE._declared(row["path"])
    return source, target

def _validate_plan_file(path, allow_post=False):
    value, file_sha = _ORIGINAL_VALIDATE_PLAN_FILE(path, allow_post=allow_post)
    if value["bindings_file_sha256"] != "sha256:" + BASE.BINDINGS_FILE_SHA:
        raise BASE.Error("plan binding file drift")
    if value["target_binding_digest"] != BASE.TARGET_DIGEST:
        raise BASE.Error("plan target digest drift")
    if value["s2b_plan_digest"] != BASE.S2B_PLAN_DIGEST:
        raise BASE.Error("plan lineage digest drift")
    return value, file_sha

def _make_plan(slice_id):
    value = _ORIGINAL_MAKE_PLAN(slice_id)
    value["plan_id"] = "s2c-r2-runtime-manifest-" + _sha(BASE.canon({k:v for k,v in value.items() if k not in {"plan_id","plan_digest"}}))[:16]
    unsigned = dict(value); unsigned.pop("plan_digest", None)
    value["plan_digest"] = "sha256:" + _sha(BASE.canon(unsigned))
    return value

def install_binding() -> None:
    if _sha(BASELINE.read_bytes()) != BASELINE_SHA256:
        raise BASE.Error("verified R5 engine drift")
    BASE.CONTROL_ROOT = CONTROL_ROOT
    BASE.LOCK_PATH = CONTROL_ROOT / "transaction.lock"
    BASE.PLAN_SCHEMA = "paishu-skill-health/s2c-r2-runtime-manifest-plan-v1"
    BASE.AUTH_SCHEMA = "paishu-skill-health/s2c-r2-runtime-manifest-authorization-v1"
    BASE.RECEIPT_SCHEMA = "paishu-skill-health/s2c-r2-runtime-manifest-receipt-v1"
    BASE.BINDINGS_FILE_SHA = BINDING_SHA256
    BASE.TARGET_DIGEST = "sha256:" + _sha(BASE.canon([_binding()]))
    BASE.S2B_PLAN_DIGEST = "sha256:" + _sha(BINDING_PATH.read_bytes()) if TEST_BINDING_OVERRIDE is None else "sha256:" + _sha(BASE.canon(_binding()))
    BASE.executor_sha = executor_sha
    BASE.row_for = _row_for
    BASE.paths = _paths
    BASE.make_plan = _make_plan
    BASE.validate_plan_file = _validate_plan_file

def _control(path: Path) -> Path:
    return BASE._declared(path, CONTROL_ROOT)

def main() -> int:
    install_binding()
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare"); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("inspect"); p.add_argument("--plan", type=Path, required=True)
    for name in ("apply", "recover", "verify"):
        p = sub.add_parser(name); p.add_argument("--plan", type=Path, required=True)
        p.add_argument("--authorization", type=Path, required=True)
        p.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        with BASE.locked():
            plan = BASE.make_plan(SLICE)
            BASE.write_new(_control(args.output), json.dumps(plan, sort_keys=True, indent=2).encode() + b"\n", 0o600)
        result = {"ok": True, "plan_digest": plan["plan_digest"], "mutation_performed": False}
    elif args.command == "inspect":
        with BASE.locked():
            plan, _ = BASE.validate_plan_file(_control(args.plan))
        result = {"ok": True, "plan_digest": plan["plan_digest"], "mutation_performed": False}
    elif args.command == "apply":
        result = BASE.apply(_control(args.plan), _control(args.authorization), _control(args.receipt))
    elif args.command == "recover":
        result = BASE.recover(_control(args.plan), _control(args.authorization), _control(args.receipt))
    else:
        result = BASE.verify(_control(args.plan), _control(args.authorization), _control(args.receipt))
    print(json.dumps(result, sort_keys=True))
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({"ok": False, "error": type(exc).__name__}), file=sys.stderr)
        raise SystemExit(2)
