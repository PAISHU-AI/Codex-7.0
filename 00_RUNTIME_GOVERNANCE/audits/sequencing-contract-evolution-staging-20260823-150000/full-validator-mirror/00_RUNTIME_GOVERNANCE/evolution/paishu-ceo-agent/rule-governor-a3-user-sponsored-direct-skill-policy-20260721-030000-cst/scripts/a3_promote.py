#!/usr/bin/env python3
"""Apply one hash-bound, Portable-only A3 CEO Agent promotion.

This transaction-local executor is intentionally scoped to the approved v1
WAITING_APPROVAL packet. It cannot write Live, Current, Skills, or memories.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any


TRANSACTION = Path(__file__).resolve().parents[1]
WORKSPACE = Path(__file__).resolve().parents[5]
WAITING = WORKSPACE / (
    "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/"
    "user-sponsored-direct-skill-policy-evolution-20260721-012533-cst/"
    "approval/WAITING_APPROVAL.json"
)
WAITING_TRANSACTION = WAITING.parent.parent
CANDIDATE_TREE = WAITING_TRANSACTION / "candidate/staging-tree"
CANDIDATE_AGENTS = CANDIDATE_TREE / "portable-runtime/.codex/agents"
PORTABLE_AGENTS = WORKSPACE / "portable-runtime/.codex/agents"
PLAN_PATH = TRANSACTION / "A3-PROMOTION-PLAN.json"
AUTH_PATH = TRANSACTION / "A3-AUTHORIZATION.json"
PREFLIGHT_PATH = TRANSACTION / "A3-PREFLIGHT.json"
RECEIPT_PATH = TRANSACTION / "A3-RECEIPT.json"
CONTROL_ROOT = TRANSACTION / ".a3-control"

EXPECTED_WAITING_SHA = "sha256:24b612bc1fe025f4ccaa95d64dfd2a56cd49d24c03e3ba8ff779cbe7e74d56cd"
EXPECTED_PACKET_DIGEST = "sha256:f72e9085d92dec264517df8e7307c9ba19e3f3728cd8f064cfb2f4a2fe358631"
EXPECTED_CANDIDATE_TREE_SHA = "sha256:cf4e0a49d1f1add58f6dc77487e2293e8f9bd97a9c846bdfe00b5f555a0212c4"
EXPECTED_RELATIVES = (
    "paishu-ceo-agent.toml",
    "paishu-ceo-agent/AGENT_RUNTIME.md",
    "paishu-ceo-agent/contracts/single-entry-contract.md",
    "paishu-ceo-agent/contracts/skill-evolution-contract.md",
    "paishu-ceo-agent/scripts/repetition_store.py",
)


class PromotionError(RuntimeError):
    """Fail closed with a stable, user-visible error code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def fail(code: str, message: str) -> None:
    raise PromotionError(code, message)


def sha_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def packet_json(value: Any) -> bytes:
    # This matches the v1 packet builder, which uses the JSON default for ensure_ascii.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def strict_json(path: Path) -> tuple[bytes, Any]:
    try:
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        value = json.loads(
            text,
            object_pairs_hook=lambda pairs: reject_duplicate_pairs(pairs),
            parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)),
        )
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        fail("STRICT_JSON_REJECTED", f"cannot read strict JSON: {path.name}")
    return raw, value


def reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key}")
        result[key] = value
    return result


def is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
    except ValueError:
        return False
    return path != root


def checked_regular(path: Path, label: str) -> tuple[bytes, os.stat_result]:
    try:
        before = path.lstat()
    except OSError as exc:
        fail("FILE_UNAVAILABLE", f"{label} is unavailable")
    if path.resolve(strict=False) != path or not stat.S_ISREG(before.st_mode):
        fail("FILE_NOT_CANONICAL", f"{label} must be a regular non-symlink file")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        fail("SAFE_OPEN_FAILED", f"cannot open {label}")
    try:
        opened = os.fstat(descriptor)
        if (before.st_dev, before.st_ino, before.st_mtime_ns, before.st_size) != (
            opened.st_dev,
            opened.st_ino,
            opened.st_mtime_ns,
            opened.st_size,
        ):
            fail("FILE_IDENTITY_DRIFT", f"{label} drifted before read")
        chunks: list[bytes] = []
        while True:
            chunk = os.read(descriptor, 1024 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
        after = os.fstat(descriptor)
        current = path.lstat()
        if (opened.st_dev, opened.st_ino, opened.st_mtime_ns, opened.st_size) != (
            after.st_dev,
            after.st_ino,
            after.st_mtime_ns,
            after.st_size,
        ) or (
            after.st_dev,
            after.st_ino,
            after.st_mtime_ns,
            after.st_size,
        ) != (
            current.st_dev,
            current.st_ino,
            current.st_mtime_ns,
            current.st_size,
        ):
            fail("FILE_IDENTITY_DRIFT", f"{label} drifted while read")
        return b"".join(chunks), after
    finally:
        os.close(descriptor)


def file_state(path: Path, label: str) -> dict[str, Any]:
    data, info = checked_regular(path, label)
    return {
        "sha256": sha_bytes(data),
        "size": len(data),
        "mode": stat.S_IMODE(info.st_mode),
        "bytes": data,
    }


def tree_digest(root: Path) -> str:
    if root.resolve(strict=True) != root or not root.is_dir() or root.is_symlink():
        fail("CANDIDATE_TREE_INVALID", "candidate tree is not a canonical directory")
    rows: list[dict[str, Any]] = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        mode = oct(stat.S_IMODE(path.lstat().st_mode))
        if path.is_symlink():
            rows.append({"path": rel, "type": "symlink", "mode": mode, "target": os.readlink(path)})
        elif path.is_file():
            rows.append({"path": rel, "type": "file", "mode": mode, "sha256": sha_bytes(path.read_bytes())})
        elif path.is_dir():
            rows.append({"path": rel, "type": "directory", "mode": mode})
    return sha_bytes((json.dumps(rows, sort_keys=True, separators=(",", ":")) + "\n").encode())


def expected_path(root: Path, relative: str, label: str) -> Path:
    safe = PurePosixPath(relative)
    if safe.is_absolute() or any(part in {"", ".", ".."} for part in safe.parts):
        fail("RELATIVE_PATH_INVALID", f"invalid {label} relative path")
    path = root / safe
    if not is_within(path, root):
        fail("PATH_ESCAPE", f"{label} escapes its root")
    return path


def verify_waiting() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    raw, packet = strict_json(WAITING)
    if sha_bytes(raw) != EXPECTED_WAITING_SHA:
        fail("WAITING_PACKET_DRIFT", "WAITING_APPROVAL file hash changed")
    if not isinstance(packet, dict):
        fail("WAITING_PACKET_INVALID", "WAITING_APPROVAL must be an object")
    digest = packet.pop("packet_digest", None)
    if digest != EXPECTED_PACKET_DIGEST or sha_bytes(packet_json(packet) + b"\n") != digest:
        fail("WAITING_PACKET_DIGEST_INVALID", "WAITING_APPROVAL digest does not bind this packet")
    if not (
        packet.get("schema") == "paishu-ceo-agent/evolution-waiting-approval-v1"
        and packet.get("state") == "WAITING_APPROVAL"
        and packet.get("status") == "waiting_approval"
        and packet.get("mutation_authority") is False
        and packet.get("self_approval") is False
    ):
        fail("WAITING_STATE_INVALID", "WAITING_APPROVAL state or authority is invalid")
    automatic = packet.get("automatic_skill_evolution_semantics")
    if automatic != {
        "automatic_candidates_function_unchanged": True,
        "direct_path_contributes_occurrences": False,
        "fabricated_evidence": False,
        "minimum_independent_run_ids": 2,
        "minimum_qualifying_occurrences": 3,
        "thresholds_unchanged": True,
    }:
        fail("AUTOMATIC_THRESHOLD_DRIFT", "automatic Skill evolution semantics are not exact 3/2")
    memory = packet.get("memory_union_plan")
    if not isinstance(memory, dict) or memory.get("memory_mutation_authority") is not False:
        fail("MEMORY_SCOPE_INVALID", "memory mutation is not denied by the parent packet")
    bindings = packet.get("artifact_bindings")
    if not isinstance(bindings, dict):
        fail("ARTIFACT_BINDINGS_INVALID", "missing artifact bindings")
    for name in (
        "frozen_eval",
        "shadow_report",
        "memory_diff_audit",
        "memory_union_plan",
        "deterministic_tests",
        "zero_mutation_report",
        "lineage_contamination_audit",
    ):
        binding = bindings.get(name)
        if not isinstance(binding, dict) or not isinstance(binding.get("path"), str):
            fail("ARTIFACT_BINDINGS_INVALID", f"missing artifact binding: {name}")
        path = Path(binding["path"])
        if not is_within(path, WAITING_TRANSACTION):
            fail("ARTIFACT_PATH_ESCAPE", f"artifact escapes parent transaction: {name}")
        data, _info = checked_regular(path, f"artifact {name}")
        if sha_bytes(data) != binding.get("sha256"):
            fail("ARTIFACT_DRIFT", f"artifact hash drift: {name}")
    tree_binding = bindings.get("candidate_staging_tree")
    if not isinstance(tree_binding, dict) or tree_binding.get("sha256") != EXPECTED_CANDIDATE_TREE_SHA:
        fail("CANDIDATE_TREE_BINDING_INVALID", "candidate tree binding is invalid")
    if tree_digest(CANDIDATE_TREE) != EXPECTED_CANDIDATE_TREE_SHA:
        fail("CANDIDATE_TREE_DRIFT", "candidate staging tree hash changed")

    candidate = packet.get("ceo_evolution_candidate")
    if not isinstance(candidate, dict) or candidate.get("candidate_staging_tree_sha256") != EXPECTED_CANDIDATE_TREE_SHA:
        fail("CANDIDATE_BINDING_INVALID", "candidate staging tree binding is invalid")
    raw_targets = candidate.get("exact_portable_targets")
    if not isinstance(raw_targets, list) or len(raw_targets) != len(EXPECTED_RELATIVES):
        fail("TARGET_SET_INVALID", "unexpected Portable target count")
    paths = [item.get("relative_path") for item in raw_targets if isinstance(item, dict)]
    if tuple(paths) != EXPECTED_RELATIVES:
        fail("TARGET_SET_INVALID", "Portable target set/order differs from approval")

    targets: list[dict[str, Any]] = []
    for raw_target, relative in zip(raw_targets, EXPECTED_RELATIVES, strict=True):
        portable = expected_path(PORTABLE_AGENTS, relative, "Portable")
        source = expected_path(CANDIDATE_AGENTS, relative, "candidate")
        if raw_target.get("canonical_realpath") != str(portable):
            fail("TARGET_PATH_DRIFT", f"canonical target path drift: {relative}")
        if raw_target.get("candidate_realpath") != str(source):
            fail("TARGET_PATH_DRIFT", f"candidate source path drift: {relative}")
        current = file_state(portable, f"Portable target {relative}")
        candidate_state = file_state(source, f"candidate source {relative}")
        if current["sha256"] != raw_target.get("pre_sha256"):
            fail("TARGET_PREHASH_DRIFT", f"Portable target prehash drift: {relative}")
        if candidate_state["sha256"] != raw_target.get("candidate_sha256"):
            fail("CANDIDATE_SOURCE_DRIFT", f"candidate source drift: {relative}")
        targets.append(
            {
                "relative_path": relative,
                "portable_realpath": str(portable),
                "candidate_source_realpath": str(source),
                "pre_sha256": current["sha256"],
                "pre_size": current["size"],
                "pre_mode": current["mode"],
                "post_sha256": candidate_state["sha256"],
                "post_size": candidate_state["size"],
                "post_mode": candidate_state["mode"],
            }
        )
    return packet, targets


def write_new(path: Path, payload: bytes, mode: int) -> None:
    if not is_within(path, TRANSACTION):
        fail("OUTPUT_ESCAPE", "transaction output escapes its root")
    if path.exists() or path.is_symlink():
        fail("OUTPUT_EXISTS", f"refusing to overwrite {path.name}")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0), mode)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    os.chmod(path, mode)
    fsync_directory(path.parent)


def write_replace(path: Path, payload: bytes, mode: int) -> None:
    if not is_within(path, TRANSACTION):
        fail("OUTPUT_ESCAPE", "transaction output escapes its root")
    descriptor, raw_temp = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temp = Path(raw_temp)
    try:
        os.fchmod(descriptor, mode)
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    os.replace(temp, path)
    fsync_directory(path.parent)


def fsync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def seal(value: dict[str, Any], field: str) -> dict[str, Any]:
    body = dict(value)
    body.pop(field, None)
    value[field] = sha_bytes(canonical_json(body) + b"\n")
    return value


def build_plan() -> tuple[dict[str, Any], dict[str, Any]]:
    packet, targets = verify_waiting()
    body: dict[str, Any] = {
        "schema": "paishu-rule-governor/a3-user-sponsored-direct-skill-policy-promotion-plan-v1",
        "transaction_id": "rule-governor-a3-user-sponsored-direct-skill-policy-20260721-030000-cst",
        "parent_waiting_packet": {
            "realpath": str(WAITING),
            "sha256": EXPECTED_WAITING_SHA,
            "packet_digest": EXPECTED_PACKET_DIGEST,
            "transaction_id": packet["transaction_id"],
            "run_id": packet["run_id"],
            "plan_lineage_id": packet["plan_lineage_id"],
        },
        "action_class": "A3",
        "approved_scope": {
            "portable_only": True,
            "live": False,
            "current": False,
            "skill_install": False,
            "memory": False,
            "memory_union": False,
            "cleanup": False,
        },
        "candidate_tree": {
            "realpath": str(CANDIDATE_TREE),
            "sha256": EXPECTED_CANDIDATE_TREE_SHA,
        },
        "validation_evidence": packet["artifact_bindings"],
        "targets": targets,
        "compensation_scope": {
            "preimages": "transaction-local-temporary-exact-targets-only",
            "restore_on_same-transaction-failure": True,
            "cross_stage_rollback_authority": False,
            "delete_outside_temporary_preimages": False,
        },
        "mutation_authority": True,
        "post_success_state": "PORTABLE_PROMOTED_AWAITING_A4",
    }
    plan = seal(body, "plan_digest")
    auth_body: dict[str, Any] = {
        "schema": "paishu-rule-governor/a3-user-sponsored-direct-skill-policy-authorization-v1",
        "approved": True,
        "action_class": "A3",
        "plan_digest": plan["plan_digest"],
        "parent_packet_digest": EXPECTED_PACKET_DIGEST,
        "target_bindings_digest": sha_bytes(canonical_json(targets)),
        "portable_only": True,
        "live": False,
        "current": False,
        "skill_install": False,
        "memory": False,
        "memory_union": False,
        "cleanup": False,
        "approval_is_identity_authentication": False,
        "platform_permission_granted_by_approval": False,
        "raw_user_text_retained": False,
    }
    return plan, seal(auth_body, "authorization_digest")


def initialize() -> dict[str, Any]:
    plan, authorization = build_plan()
    write_new(PLAN_PATH, json.dumps(plan, indent=2, sort_keys=True).encode() + b"\n", 0o644)
    write_new(AUTH_PATH, json.dumps(authorization, indent=2, sort_keys=True).encode() + b"\n", 0o600)
    return {
        "status": "INITIALIZED",
        "plan_sha256": sha_bytes(PLAN_PATH.read_bytes()),
        "plan_digest": plan["plan_digest"],
        "authorization_sha256": sha_bytes(AUTH_PATH.read_bytes()),
        "target_count": len(plan["targets"]),
    }


def load_plan_and_authorization() -> tuple[dict[str, Any], dict[str, Any]]:
    plan_raw, plan = strict_json(PLAN_PATH)
    auth_raw, authorization = strict_json(AUTH_PATH)
    if not isinstance(plan, dict) or not isinstance(authorization, dict):
        fail("PROMOTION_DOCUMENT_INVALID", "plan and authorization must be objects")
    expected_plan_digest = plan.pop("plan_digest", None)
    if expected_plan_digest != sha_bytes(canonical_json(plan) + b"\n"):
        fail("PLAN_DIGEST_INVALID", "promotion plan digest drift")
    plan["plan_digest"] = expected_plan_digest
    expected_auth_digest = authorization.pop("authorization_digest", None)
    if expected_auth_digest != sha_bytes(canonical_json(authorization) + b"\n"):
        fail("AUTHORIZATION_DIGEST_INVALID", "authorization digest drift")
    authorization["authorization_digest"] = expected_auth_digest
    if not (
        plan.get("schema") == "paishu-rule-governor/a3-user-sponsored-direct-skill-policy-promotion-plan-v1"
        and plan.get("action_class") == "A3"
        and plan.get("mutation_authority") is True
        and plan.get("post_success_state") == "PORTABLE_PROMOTED_AWAITING_A4"
    ):
        fail("PLAN_SCOPE_INVALID", "promotion plan is not the approved A3 plan")
    scope = plan.get("approved_scope")
    if scope != {
        "portable_only": True,
        "live": False,
        "current": False,
        "skill_install": False,
        "memory": False,
        "memory_union": False,
        "cleanup": False,
    }:
        fail("PLAN_SCOPE_INVALID", "promotion plan scope expanded")
    if not (
        authorization.get("approved") is True
        and authorization.get("action_class") == "A3"
        and authorization.get("plan_digest") == plan["plan_digest"]
        and authorization.get("parent_packet_digest") == EXPECTED_PACKET_DIGEST
        and authorization.get("portable_only") is True
        and all(authorization.get(key) is False for key in ("live", "current", "skill_install", "memory", "memory_union", "cleanup"))
        and authorization.get("approval_is_identity_authentication") is False
        and authorization.get("platform_permission_granted_by_approval") is False
        and authorization.get("raw_user_text_retained") is False
    ):
        fail("AUTHORIZATION_SCOPE_INVALID", "authorization is not the exact A3 grant")
    if not is_within(PLAN_PATH, TRANSACTION) or not is_within(AUTH_PATH, TRANSACTION):
        fail("DOCUMENT_PATH_INVALID", "promotion documents escaped transaction")
    return plan, authorization


def validate_plan_against_inputs(plan: dict[str, Any]) -> list[dict[str, Any]]:
    packet, current_targets = verify_waiting()
    parent = plan.get("parent_waiting_packet")
    if parent != {
        "realpath": str(WAITING),
        "sha256": EXPECTED_WAITING_SHA,
        "packet_digest": EXPECTED_PACKET_DIGEST,
        "transaction_id": packet["transaction_id"],
        "run_id": packet["run_id"],
        "plan_lineage_id": packet["plan_lineage_id"],
    }:
        fail("PARENT_BINDING_DRIFT", "parent WAITING_APPROVAL binding changed")
    if plan.get("candidate_tree") != {"realpath": str(CANDIDATE_TREE), "sha256": EXPECTED_CANDIDATE_TREE_SHA}:
        fail("CANDIDATE_TREE_BINDING_INVALID", "candidate tree plan binding changed")
    if plan.get("targets") != current_targets:
        fail("TARGET_BINDING_DRIFT", "promotion plan targets no longer match current preflight")
    return current_targets


def preflight() -> dict[str, Any]:
    plan, authorization = load_plan_and_authorization()
    targets = validate_plan_against_inputs(plan)
    report = seal(
        {
            "schema": "paishu-rule-governor/a3-user-sponsored-direct-skill-policy-preflight-v1",
            "status": "PASS",
            "at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
            "plan_sha256": sha_bytes(PLAN_PATH.read_bytes()),
            "plan_digest": plan["plan_digest"],
            "authorization_sha256": sha_bytes(AUTH_PATH.read_bytes()),
            "authorization_digest": authorization["authorization_digest"],
            "target_count": len(targets),
            "portable_only": True,
            "live": False,
            "current": False,
            "memory": False,
            "target_bindings_digest": sha_bytes(canonical_json(targets)),
        },
        "preflight_digest",
    )
    write_new(PREFLIGHT_PATH, json.dumps(report, indent=2, sort_keys=True).encode() + b"\n", 0o644)
    return {"status": "PASS", "preflight_sha256": sha_bytes(PREFLIGHT_PATH.read_bytes()), "preflight_digest": report["preflight_digest"]}


def atomic_replace_target(target: Path, data: bytes, mode: int) -> None:
    descriptor, raw_temp = tempfile.mkstemp(prefix=f".{target.name}.a3-", dir=target.parent)
    temp = Path(raw_temp)
    try:
        os.fchmod(descriptor, mode)
        offset = 0
        while offset < len(data):
            offset += os.write(descriptor, data[offset:])
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    os.replace(temp, target)
    fsync_directory(target.parent)


def cleanup_control() -> None:
    if CONTROL_ROOT.exists():
        if CONTROL_ROOT.resolve(strict=True) != CONTROL_ROOT or CONTROL_ROOT.parent != TRANSACTION:
            fail("CONTROL_ROOT_INVALID", "temporary control root is not safe to remove")
        shutil.rmtree(CONTROL_ROOT)
        fsync_directory(TRANSACTION)


def apply() -> dict[str, Any]:
    if RECEIPT_PATH.exists() or CONTROL_ROOT.exists():
        fail("TRANSACTION_ALREADY_STARTED", "receipt or control state already exists")
    plan, authorization = load_plan_and_authorization()
    targets = validate_plan_against_inputs(plan)
    CONTROL_ROOT.mkdir(mode=0o700)
    os.chmod(CONTROL_ROOT, 0o700)
    receipt: dict[str, Any] = {
        "schema": "paishu-rule-governor/a3-user-sponsored-direct-skill-policy-receipt-v1",
        "state": "APPLYING",
        "created_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "plan_sha256": sha_bytes(PLAN_PATH.read_bytes()),
        "plan_digest": plan["plan_digest"],
        "authorization_sha256": sha_bytes(AUTH_PATH.read_bytes()),
        "authorization_digest": authorization["authorization_digest"],
        "targets": [],
        "portable_mutated": False,
        "live_mutated": False,
        "current_mutated": False,
        "memory_mutated": False,
        "skill_installed": False,
        "failure": None,
    }
    preimages: list[tuple[dict[str, Any], Path, bytes]] = []
    for index, target in enumerate(targets):
        path = Path(target["portable_realpath"])
        data, _info = checked_regular(path, f"Portable target {target['relative_path']}")
        preimage = CONTROL_ROOT / f"{index:02d}.preimage"
        write_new(preimage, data, 0o600)
        preimages.append((target, preimage, data))
        receipt["targets"].append(
            {
                "relative_path": target["relative_path"],
                "pre_sha256": target["pre_sha256"],
                "post_sha256": target["post_sha256"],
                "phase": "PREPARED",
            }
        )
    write_new(RECEIPT_PATH, json.dumps(seal(receipt, "receipt_digest"), indent=2, sort_keys=True).encode() + b"\n", 0o600)
    applied: list[tuple[dict[str, Any], bytes]] = []
    try:
        for index, (target, preimage, original) in enumerate(preimages):
            source_state = file_state(Path(target["candidate_source_realpath"]), f"candidate source {target['relative_path']}")
            current_state = file_state(Path(target["portable_realpath"]), f"Portable target {target['relative_path']}")
            if current_state["sha256"] != target["pre_sha256"] or source_state["sha256"] != target["post_sha256"]:
                fail("PREWRITE_DRIFT", f"target drift before apply: {target['relative_path']}")
            atomic_replace_target(Path(target["portable_realpath"]), source_state["bytes"], target["post_mode"])
            after_state = file_state(Path(target["portable_realpath"]), f"promoted target {target['relative_path']}")
            if after_state["sha256"] != target["post_sha256"] or after_state["mode"] != target["post_mode"]:
                fail("POSTWRITE_MISMATCH", f"postwrite mismatch: {target['relative_path']}")
            applied.append((target, original))
            receipt["targets"][index]["phase"] = "APPLIED"
            receipt["portable_mutated"] = True
            write_replace(RECEIPT_PATH, json.dumps(seal(receipt, "receipt_digest"), indent=2, sort_keys=True).encode() + b"\n", 0o600)
    except Exception as exc:
        compensation_failure: str | None = None
        for target, original in reversed(applied):
            try:
                atomic_replace_target(Path(target["portable_realpath"]), original, target["pre_mode"])
            except Exception as restore_exc:
                compensation_failure = type(restore_exc).__name__
        receipt["state"] = "COMPENSATION_BLOCKED" if compensation_failure else "COMPENSATED"
        receipt["failure"] = {"error_class": type(exc).__name__, "error_code": getattr(exc, "code", "APPLY_FAILED"), "compensation_failure": compensation_failure}
        receipt["portable_mutated"] = bool(applied) and compensation_failure is not None
        write_replace(RECEIPT_PATH, json.dumps(seal(receipt, "receipt_digest"), indent=2, sort_keys=True).encode() + b"\n", 0o600)
        if compensation_failure is None:
            cleanup_control()
        raise
    receipt["state"] = "PORTABLE_PROMOTED_AWAITING_A4"
    receipt["completed_at"] = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    receipt["control_preimages_disposed"] = True
    write_replace(RECEIPT_PATH, json.dumps(seal(receipt, "receipt_digest"), indent=2, sort_keys=True).encode() + b"\n", 0o600)
    cleanup_control()
    return {
        "status": receipt["state"],
        "receipt_sha256": sha_bytes(RECEIPT_PATH.read_bytes()),
        "receipt_digest": strict_json(RECEIPT_PATH)[1]["receipt_digest"],
        "target_count": len(targets),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("initialize", "preflight", "apply"))
    args = parser.parse_args()
    try:
        result = {"initialize": initialize, "preflight": preflight, "apply": apply}[args.command]()
    except PromotionError as exc:
        print(json.dumps({"ok": False, "error_code": exc.code}, sort_keys=True))
        return 2
    except Exception as exc:
        print(json.dumps({"ok": False, "error_code": type(exc).__name__}, sort_keys=True))
        return 2
    print(json.dumps({"ok": True, **result}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
