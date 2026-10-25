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
CONTROL_ROOT = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2c-runtime-manifest-plan/r3"
BASELINE = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2b-executor-candidate/r5/candidate/s2b_executor_r5.py"
BASELINE_SHA256 = "36050fd2b253845051805fa1fd57c4d092dc93266d0503680008e705df12402d"
BINDING_PATH = CONTROL_ROOT / "artifacts/target-binding.json"
BINDING_SHA256 = "4bddb268c8f1e9ccf2b4804808f3f01307f9ae76a20142ff5cf506cc570bc241"
SLICE = "S2C-R3-RUNTIME-GOVERNANCE-MANIFEST"
SOURCE = CONTROL_ROOT / "candidate/runtime-governance-manifest.json"
TARGET = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
PRE_SHA256 = "sha256:1bed23f815ae562617dbb2c11f3180c815f9aecef19e71b1a12e8a58ff2e2c83"
POST_SHA256 = "sha256:afdb44fd2a3f12ac85d5e5b037a0c57325ac749d8f613edf9b4282d2e251dbe3"
FINDING_ID = "S2C-RUNTIME-GOVERNANCE-MANIFEST-DYNAMIC-R3"
GENERATOR_SHA256 = "sha256:5e9e2ef05d065898eceecdcabee302c07d639b3b87b8c3706d57165c82851239"
CAPTURE_ADAPTER_SHA256 = "sha256:051b4ce006191a64faa6f8db18747afcb1979f0a3a01f2601acea9d46d85b60f"
CAPTURE_ADAPTER = CONTROL_ROOT / "capture_runtime_manifest.py"
NORMALIZED_CANDIDATE_DIGEST = "sha256:088718776b612e5fd00ac3f01173c4cac723d8380461e145af1762563118f72a"
TEST_BINDING_OVERRIDE = None
TEST_FRESH_PAYLOAD_OVERRIDE = None

def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

if _sha(BASELINE.read_bytes()) != BASELINE_SHA256:
    raise RuntimeError("verified R5 engine drift")
spec = importlib.util.spec_from_file_location("paishu_verified_r5_engine", BASELINE)
BASE = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(BASE)
_ORIGINAL_MAKE_PLAN = BASE.make_plan
_ORIGINAL_PREWRITE_CHECK = BASE.prewrite_check
if "sha256:" + _sha(CAPTURE_ADAPTER.read_bytes()) != CAPTURE_ADAPTER_SHA256:
    raise RuntimeError("capture adapter hash drift")
capture_spec = importlib.util.spec_from_file_location("s2c_r3_capture_adapter", CAPTURE_ADAPTER)
CAPTURE = importlib.util.module_from_spec(capture_spec)
assert capture_spec.loader
capture_spec.loader.exec_module(CAPTURE)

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
        "generator_sha256", "capture_adapter_sha256", "normalized_candidate_digest",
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
    if value["normalized_candidate_digest"] != NORMALIZED_CANDIDATE_DIGEST:
        raise BASE.Error("normalized candidate binding drift")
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

def _normalized(raw):
    try:value=json.loads(raw)
    except Exception as exc:raise BASE.Error("runtime manifest json invalid") from exc
    if not isinstance(value,dict) or "generated_at" not in value:raise BASE.Error("generated_at contract missing")
    value=dict(value);value.pop("generated_at")
    return BASE.canon(value)

def _fresh_payload():
    if TEST_FRESH_PAYLOAD_OVERRIDE is not None:return bytes(TEST_FRESH_PAYLOAD_OVERRIDE)
    if "sha256:" + _sha(CAPTURE_ADAPTER.read_bytes()) != CAPTURE_ADAPTER_SHA256:raise BASE.Blocked("capture adapter hash drift")
    raw,evidence=CAPTURE.capture_payload()
    if evidence.get("target_identity_unchanged") is not True:raise BASE.Blocked("capture target identity drift")
    return raw

def _validate_plan_file(path,allow_post=False):
    p=BASE._declared(path,BASE.CONTROL_ROOT);value,data,_=BASE.strict_json(p,0o600,BASE.CONTROL_ROOT)
    required={'schema_version','slice','bindings_file_sha256','target_binding_digest','s2b_plan_digest','executor_sha256','source','target','pre_sha256','post_sha256','target_mode','mutation_authority','approval_required','plan_id','plan_digest','normalized_candidate_digest'}
    if set(value)!=required or value.get('schema_version')!=BASE.PLAN_SCHEMA:raise BASE.Error('plan fields')
    digest=value['plan_digest'];copy=dict(value);copy.pop('plan_digest')
    if digest!='sha256:'+_sha(BASE.canon(copy)) or value['executor_sha256']!='sha256:'+executor_sha():raise BASE.Error('plan seal')
    binding=_binding();row=_row_for(value['slice']);source,target=_paths(row);sdata,_=BASE.read_file(source);tdata,_=BASE.read_file(target);current='sha256:'+_sha(tdata)
    checks=(value['bindings_file_sha256']=='sha256:'+BINDING_SHA256 and value['target_binding_digest']==BASE.TARGET_DIGEST and value['s2b_plan_digest']==BASE.S2B_PLAN_DIGEST and value['normalized_candidate_digest']==binding['normalized_candidate_digest'] and value['source']==str(source) and value['target']==str(target) and value['pre_sha256']==row['pre_sha256'] and value['post_sha256']==row['post_sha256'] and 'sha256:'+_sha(sdata)==row['post_sha256'] and (current==row['pre_sha256'] or (allow_post and current==row['post_sha256'])))
    if not checks or 'sha256:'+_sha(_normalized(sdata))!=value['normalized_candidate_digest']:raise BASE.Error('plan drift')
    return value,'sha256:'+_sha(data)

def _make_plan(slice_id):
    value = _ORIGINAL_MAKE_PLAN(slice_id)
    value["normalized_candidate_digest"] = _binding()["normalized_candidate_digest"]
    value["plan_id"] = "s2c-r3-runtime-manifest-" + _sha(BASE.canon({k:v for k,v in value.items() if k not in {"plan_id","plan_digest"}}))[:16]
    unsigned = dict(value); unsigned.pop("plan_digest", None)
    value["plan_digest"] = "sha256:" + _sha(BASE.canon(unsigned))
    return value

def _prewrite_check(*args,**kwargs):
    _ORIGINAL_PREWRITE_CHECK(*args,**kwargs)
    plan=args[3];candidate,_=BASE.read_file(Path(plan['source']));fresh=_fresh_payload()
    if 'sha256:'+_sha(_normalized(candidate))!=plan['normalized_candidate_digest']:raise BASE.Blocked('candidate semantic digest drift')
    if _normalized(fresh)!=_normalized(candidate):raise BASE.Blocked('fresh derived input drift')
    BASE.assert_lock_identity()

def install_binding() -> None:
    if _sha(BASELINE.read_bytes()) != BASELINE_SHA256:
        raise BASE.Error("verified R5 engine drift")
    BASE.CONTROL_ROOT = CONTROL_ROOT
    BASE.LOCK_PATH = CONTROL_ROOT / "transaction.lock"
    BASE.PLAN_SCHEMA = "paishu-skill-health/s2c-r3-runtime-manifest-plan-v1"
    BASE.AUTH_SCHEMA = "paishu-skill-health/s2c-r3-runtime-manifest-authorization-v1"
    BASE.RECEIPT_SCHEMA = "paishu-skill-health/s2c-r3-runtime-manifest-receipt-v1"
    BASE.BINDINGS_FILE_SHA = BINDING_SHA256
    BASE.TARGET_DIGEST = "sha256:" + _sha(BASE.canon([_binding()]))
    BASE.S2B_PLAN_DIGEST = "sha256:" + _sha(BINDING_PATH.read_bytes()) if TEST_BINDING_OVERRIDE is None else "sha256:" + _sha(BASE.canon(_binding()))
    BASE.executor_sha = executor_sha
    BASE.row_for = _row_for
    BASE.paths = _paths
    BASE.make_plan = _make_plan
    BASE.validate_plan_file = _validate_plan_file
    BASE.prewrite_check = _prewrite_check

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
