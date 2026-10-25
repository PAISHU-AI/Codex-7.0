#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import secrets
import stat
import sys
from pathlib import Path

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT = Path(__file__).resolve().parent
PORTABLE = PROJECT / "portable-runtime/.codex/skills/print-image-reconstruction/agents/openai.yaml"
LIVE = Path("/Users/hinchamtsang/.codex/skills/print-image-reconstruction/agents/openai.yaml")
MANIFEST = PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json"
YAML_CANDIDATE = ROOT / "openai.yaml.candidate"
MANIFEST_CANDIDATE = ROOT / "skill-execution-tiers.json.candidate"
PLAN = ROOT / "THREE-TARGET-TRANSACTION-PLAN.json"
AUTH = ROOT / "THREE-TARGET-TRANSACTION-AUTHORIZATION.json"
RECEIPT = ROOT / "THREE-TARGET-TRANSACTION-RECEIPT.json"
PRE_YAML = "b879f30bcb0460e1932223f4f99ae9bfa60950f849e094dc64a7b4eeba14b795"
PRE_MANIFEST = "f9ccb63fbfa67757fdce99eafb44f00cf8db2481ff11fddb47f832c78d199587"
PRIOR_PREPARE_BLOCKER = "4be28305b57e0010b3f445b4904c86adf8c62d632705372fff8d980bec5cf2c6"


def shab(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha(path: Path) -> str:
    return shab(path.read_bytes())


def canon(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def atomic_bytes(path: Path, data: bytes, mode: int) -> None:
    tmp = path.with_name(f".{path.name}.paishu-three-{secrets.token_hex(8)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def write_json(path: Path, value: object) -> str:
    atomic_bytes(path, canon(value), 0o600)
    return sha(path)


def validate_path(path: Path, expected_sha: str) -> int:
    if path.is_symlink() or not path.is_file() or sha(path) != expected_sha:
        raise RuntimeError("target_preimage_drift")
    if path.parent.is_symlink() or path.parent.resolve(strict=True) != path.parent:
        raise RuntimeError("target_parent_invalid")
    return stat.S_IMODE(path.stat().st_mode)


def prepare() -> None:
    portable_mode = validate_path(PORTABLE, PRE_YAML)
    live_mode = validate_path(LIVE, PRE_YAML)
    manifest_mode = validate_path(MANIFEST, PRE_MANIFEST)
    source = PORTABLE.read_bytes()
    old = b"allow_implicit_invocation: true"
    new = b"allow_implicit_invocation: false"
    if source.count(old) != 1 or source.count(new) != 0:
        raise RuntimeError("yaml_field_identity")
    yaml_post = source.replace(old, new, 1)
    if len(yaml_post) != len(source) + 1 or yaml_post.replace(new, old, 1) != source:
        raise RuntimeError("yaml_diff_invalid")
    manifest_pre = MANIFEST.read_bytes()
    anchor = b'      "pdp-cro-audit",\n'
    insertion = anchor + b'      "print-image-reconstruction",\n'
    if manifest_pre.count(anchor) != 1 or b'"print-image-reconstruction"' in manifest_pre:
        raise RuntimeError("manifest_field_identity")
    manifest_post = manifest_pre.replace(anchor, insertion, 1)
    if manifest_post.replace(b'      "print-image-reconstruction",\n', b"", 1) != manifest_pre:
        raise RuntimeError("manifest_diff_invalid")
    parsed = json.loads(manifest_post)
    explicit = parsed["tiers"]["explicit-only"]
    if explicit.count("print-image-reconstruction") != 1 or explicit != sorted(explicit):
        raise RuntimeError("manifest_semantics_invalid")
    atomic_bytes(YAML_CANDIDATE, yaml_post, 0o600)
    atomic_bytes(MANIFEST_CANDIDATE, manifest_post, 0o600)
    yaml_post_sha = sha(YAML_CANDIDATE)
    manifest_post_sha = sha(MANIFEST_CANDIDATE)
    if yaml_post_sha != "69172dc6211eea714adde4b7b14e0941ae199e8ee90f850e2a2bb399af7243b4" or manifest_post_sha != "6468d10e1206d2d698216e97ee1b54d91bb726293720a7862aab6da2276686ec":
        raise RuntimeError("authorized_posthash_prefix_mismatch")
    targets = [
        {"target": str(PORTABLE), "candidate": str(YAML_CANDIDATE), "pre_sha256": PRE_YAML, "post_sha256": yaml_post_sha, "pre_mode": portable_mode, "post_mode": portable_mode, "field_diff": "allow_implicit_invocation:true->false"},
        {"target": str(LIVE), "candidate": str(YAML_CANDIDATE), "pre_sha256": PRE_YAML, "post_sha256": yaml_post_sha, "pre_mode": live_mode, "post_mode": live_mode, "field_diff": "allow_implicit_invocation:true->false"},
        {"target": str(MANIFEST), "candidate": str(MANIFEST_CANDIDATE), "pre_sha256": PRE_MANIFEST, "post_sha256": manifest_post_sha, "pre_mode": manifest_mode, "post_mode": manifest_mode, "field_diff": "explicit-only:+print-image-reconstruction"},
    ]
    plan = {
        "schema_version": "paishu/explicit-only-three-target-plan-v1",
        "status": "FROZEN", "target_count": 3, "targets": targets,
        "prior_prepare_blocker_sha256": PRIOR_PREPARE_BLOCKER,
        "executor_sha256": sha(Path(__file__)),
        "rollback": "restore_all_three_preimages_on_any_failure",
        "raw_values_included": False,
    }
    plan["target_digest"] = shab(canon(targets))
    plan["apply_digest"] = shab(canon({"target_digest": plan["target_digest"], "replace_count": 3}))
    plan["closure_digest"] = shab(canon({"portable_live_yaml_parity": yaml_post_sha, "manifest_post": manifest_post_sha, "rollback": plan["rollback"]}))
    plan["plan_digest"] = shab(canon(plan))
    plan_sha = write_json(PLAN, plan)
    auth = {
        "schema_version": "paishu/explicit-only-three-target-authorization-v1",
        "approved": True, "single_use": True, "consumed": False,
        "plan_sha256": plan_sha, "executor_sha256": plan["executor_sha256"],
        "target_digest": plan["target_digest"], "apply_digest": plan["apply_digest"],
        "closure_digest": plan["closure_digest"], "plan_digest": plan["plan_digest"],
        "target_count": 3, "rollback": plan["rollback"],
        "argv": ["/usr/bin/python3", str(Path(__file__)), "apply"],
        "cwd": str(PROJECT), "raw_values_included": False,
    }
    auth_sha = write_json(AUTH, auth)
    print(json.dumps({"ok": True, "executor_sha256": plan["executor_sha256"], "yaml_candidate_sha256": yaml_post_sha, "manifest_candidate_sha256": manifest_post_sha, "plan_sha256": plan_sha, "authorization_sha256": auth_sha, "target_digest": plan["target_digest"], "apply_digest": plan["apply_digest"], "closure_digest": plan["closure_digest"], "plan_digest": plan["plan_digest"]}, sort_keys=True))


def apply() -> None:
    plan = json.loads(PLAN.read_text())
    auth = json.loads(AUTH.read_text())
    if stat.S_IMODE(AUTH.stat().st_mode) != 0o600 or not auth["approved"] or auth["consumed"]:
        raise RuntimeError("authorization_invalid")
    if sha(Path(__file__)) != plan["executor_sha256"] or sha(PLAN) != auth["plan_sha256"]:
        raise RuntimeError("binding_drift")
    for key in ("target_digest", "apply_digest", "closure_digest", "plan_digest"):
        if plan[key] != auth[key]:
            raise RuntimeError("digest_drift")
    backups = []
    try:
        for row in plan["targets"]:
            target, candidate = Path(row["target"]), Path(row["candidate"])
            mode = validate_path(target, row["pre_sha256"])
            if mode != row["pre_mode"] or candidate.is_symlink() or not candidate.is_file() or sha(candidate) != row["post_sha256"]:
                raise RuntimeError("preflight_drift")
        for row in plan["targets"]:
            target, candidate = Path(row["target"]), Path(row["candidate"])
            backups.append((target, target.read_bytes(), row["pre_mode"]))
            atomic_bytes(target, candidate.read_bytes(), row["post_mode"])
        for row in plan["targets"]:
            target = Path(row["target"])
            if sha(target) != row["post_sha256"] or stat.S_IMODE(target.stat().st_mode) != row["post_mode"]:
                raise RuntimeError("poststate_failure")
    except BaseException:
        rollback_error = False
        for target, data, mode in reversed(backups):
            try:
                atomic_bytes(target, data, mode)
            except BaseException:
                rollback_error = True
        if rollback_error:
            raise RuntimeError("rollback_incomplete")
        raise
    auth["consumed"] = True
    auth["consumed_plan_sha256"] = sha(PLAN)
    auth_sha = write_json(AUTH, auth)
    receipt = {
        "schema_version": "paishu/explicit-only-three-target-receipt-v1",
        "status": "APPLIED", "target_count": 3,
        "post_sha256": {row["target"]: row["post_sha256"] for row in plan["targets"]},
        "authorization_sha256_after_consumption": auth_sha,
        "rollback": False, "raw_values_emitted": False,
    }
    print(json.dumps({"ok": True, "status": "APPLIED", "receipt_sha256": write_json(RECEIPT, receipt), "authorization_sha256": auth_sha, "target_count": 3, "rollback": False}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"prepare", "apply"}:
        raise SystemExit(2)
    prepare() if sys.argv[1] == "prepare" else apply()
