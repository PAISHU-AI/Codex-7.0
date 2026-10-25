#!/usr/bin/env python3
"""One-time exact73 Canonical Portable-to-Live memory mirror executor."""

from __future__ import annotations

import argparse
import ctypes
import fcntl
import hashlib
import json
import os
import stat
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable


PROJECT_ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGING_ROOT = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s5-live-memory-mirror-plan"
CONTROL_ROOT = STAGING_ROOT / "executor-staging"
PLAN_PATH = CONTROL_ROOT / "EXACT73-BINDINGS.json"
PORTABLE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
CANDIDATE_ROOT = PROJECT_ROOT / "portable-runtime/.codex/memories"
LOCK_PATH = CONTROL_ROOT / "transaction.lock"

EXPECTED_PLAN_SHA256 = "sha256:e1f88c2d23458a682e037308b06c63c7f32afeeb1afb0ac8a3c725ec2db4acad"
EXPECTED_PLAN_DIGEST = "sha256:fca3e6d664eccf8d1ab1f140650674f091b6850d2dfcc776e4b14af5577db79a"
EXPECTED_CANDIDATE_TREE_DIGEST = "sha256:d00be9c2f29e1cb8697a111156a69e97417c8bedfb7fd47bdbd7f9c03ad63d82"
EXPECTED_TARGET_BINDING_DIGEST = "sha256:8063421c198df473c9469df08c557f63ad18833f2d10ff279b55859845a752d6"
EXPECTED_MIRROR_PLAN_FILE_SHA256 = "sha256:da77e67f0b5bebcc47235a90d88d77bc13b63827bb71f7bc89a2a4ce1225b117"
EXPECTED_PORTABLE_INVENTORY_SHA256 = "sha256:c9971ff8efebd346c459cbc319c4180e70f077cd9bdeb95854ac847295024b9a"
EXPECTED_LIVE_INVENTORY_SHA256 = "sha256:e401bc1687311497d52620ce6fcfe5ccc745cceacedcfb939625242bb89f7238"
TARGET_COUNT = 73
EXISTING_COUNT = 8
ABSENT_COUNT = 65
AUTH_SCHEMA = "paishu-skill-health/live-memory-exact73-authorization-v1"
CONTRACT_SCHEMA = "paishu-skill-health/live-memory-exact73-apply-contract-v1"
RECEIPT_SCHEMA = "paishu-skill-health/live-memory-exact73-receipt-v1"
RECEIPT_STATES = {
    "PREPARED",
    "WRITE_INTENT",
    "PARTIAL",
    "COMPENSATING",
    "COMPENSATED",
    "COMPENSATION_BLOCKED",
    "COMMITTED",
    "SETTLEMENT_REQUIRED",
    "POST_COMMIT_DRIFT",
}
RECEIPT_FIELDS = {
    "schema_version",
    "transaction_id",
    "state",
    "executor_sha256",
    "apply_contract_digest",
    "authorization_sha256",
    "approval_text_path",
    "approval_text_sha256",
    "bindings_sha256",
    "mirror_plan_sha256",
    "source_set_digest",
    "portable_inventory_sha256",
    "live_inventory_sha256",
    "target_binding_digest",
    "done",
    "preimages",
    "pending_kind",
    "pending_index",
    "pending_temp",
    "pending_temp_sha256",
    "commit_point_reached",
    "mutation_count",
    "mutation_performed",
    "seal",
}
MAX_BYTES = 2 * 1024 * 1024
TEST_CONFIG: dict[str, Any] | None = None
FAULTS: dict[str, Callable[[], None]] = {}


class Exact8Error(RuntimeError):
    pass


def configure_for_test(config: dict[str, Any]) -> None:
    global TEST_CONFIG, FAULTS
    if __name__ == "__main__":
        raise Exact8Error("test configuration forbidden in CLI")
    TEST_CONFIG = config
    FAULTS = dict(config.get("faults", {}))


def reset_test_config() -> None:
    global TEST_CONFIG, FAULTS
    TEST_CONFIG = None
    FAULTS = {}


def setting(name: str, default: Any) -> Any:
    return TEST_CONFIG.get(name, default) if TEST_CONFIG is not None else default


def fault(name: str) -> None:
    callback = FAULTS.get(name)
    if callback is not None:
        callback()


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def executor_sha256() -> str:
    return sha256_file(Path(__file__))


def strict_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise Exact8Error("duplicate_json_key")
        value[key] = item
    return value


def load_json(path: Path, required_mode: int | None = None, root: Path | None = None) -> tuple[dict[str, Any], bytes]:
    data, _ = read_regular(path, required_mode=required_mode, root=root)
    try:
        value = json.loads(
            data.decode("utf-8"),
            object_pairs_hook=strict_object,
            parse_constant=lambda item: (_ for _ in ()).throw(Exact8Error("non_finite_json")),
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise Exact8Error("invalid_json") from exc
    if not isinstance(value, dict):
        raise Exact8Error("json_root_not_object")
    return value, data


def ensure_under(path: Path, root: Path) -> None:
    try:
        path.resolve(strict=False).relative_to(root.resolve(strict=True))
    except (OSError, ValueError) as exc:
        raise Exact8Error("path_outside_root") from exc


def verify_directory_chain(path: Path, root: Path, allow_missing_leaf: bool = False) -> None:
    if not path.is_absolute() or not root.is_absolute():
        raise Exact8Error("path_must_be_absolute")
    root_real = root.resolve(strict=True)
    root_stat = os.lstat(root_real)
    if not stat.S_ISDIR(root_stat.st_mode) or stat.S_ISLNK(root_stat.st_mode):
        raise Exact8Error("unsafe_root")
    ensure_under(path, root_real)
    relative = path.relative_to(root_real)
    current = root_real
    for index, part in enumerate(relative.parts):
        current = current / part
        if allow_missing_leaf and index == len(relative.parts) - 1 and not current.exists() and not current.is_symlink():
            return
        info = os.lstat(current)
        if stat.S_ISLNK(info.st_mode):
            raise Exact8Error("symlink_component")
        if index < len(relative.parts) - 1 and not stat.S_ISDIR(info.st_mode):
            raise Exact8Error("non_directory_component")


def read_regular(path: Path, required_mode: int | None = None, root: Path | None = None) -> tuple[bytes, os.stat_result]:
    if root is not None:
        verify_directory_chain(path, root)
    info = os.lstat(path)
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise Exact8Error("unsafe_regular_file")
    if required_mode is not None and stat.S_IMODE(info.st_mode) != required_mode:
        raise Exact8Error("file_mode_mismatch")
    if info.st_size > MAX_BYTES:
        raise Exact8Error("file_size_limit")
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    try:
        opened = os.fstat(descriptor)
        if (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_nlink) != (
            opened.st_dev,
            opened.st_ino,
            opened.st_size,
            opened.st_mtime_ns,
            opened.st_nlink,
        ):
            raise Exact8Error("file_identity_race")
        chunks: list[bytes] = []
        remaining = MAX_BYTES + 1
        while remaining:
            chunk = os.read(descriptor, min(1024 * 1024, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        data = b"".join(chunks)
        after = os.fstat(descriptor)
    finally:
        os.close(descriptor)
    if len(data) > MAX_BYTES:
        raise Exact8Error("file_size_limit")
    if (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns, opened.st_nlink) != (
        after.st_dev,
        after.st_ino,
        after.st_size,
        after.st_mtime_ns,
        after.st_nlink,
    ):
        raise Exact8Error("file_changed_during_read")
    return data, opened


def fsync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def write_exclusive(path: Path, data: bytes, mode: int, root: Path) -> None:
    verify_directory_chain(path.parent, root)
    if path.exists() or path.is_symlink():
        raise Exact8Error("exclusive_output_exists")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), mode)
    try:
        offset = 0
        while offset < len(data):
            written = os.write(descriptor, data[offset:])
            if written <= 0:
                raise Exact8Error("short_write")
            offset += written
        os.fchmod(descriptor, mode)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    fsync_directory(path.parent)


def atomic_control_write(path: Path, value: dict[str, Any], control_root: Path) -> None:
    verify_directory_chain(path.parent, control_root)
    payload = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
    temp = path.with_name("." + path.name + ".tmp")
    if temp.exists() or temp.is_symlink():
        raise Exact8Error("control_temp_exists")
    write_exclusive(temp, payload, 0o600, control_root)
    if path.exists() or path.is_symlink():
        _, current = read_regular(path, required_mode=0o600, root=control_root)
        if current.st_nlink != 1:
            raise Exact8Error("control_target_link_count")
    os.replace(temp, path)
    os.chmod(path, 0o600, follow_symlinks=False)
    fsync_directory(path.parent)


@contextmanager
def transaction_lock():
    control_root = Path(setting("control_root", CONTROL_ROOT))
    lock_path = Path(setting("lock_path", LOCK_PATH))
    verify_directory_chain(control_root, control_root)
    descriptor = os.open(lock_path, os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        opened = os.fstat(descriptor)
        named = os.lstat(lock_path)
        if stat.S_ISLNK(named.st_mode) or (opened.st_dev, opened.st_ino) != (named.st_dev, named.st_ino):
            raise Exact8Error("lock_identity_mismatch")
        yield
    except BlockingIOError as exc:
        raise Exact8Error("transaction_locked") from exc
    finally:
        try:
            fcntl.flock(descriptor, fcntl.LOCK_UN)
        finally:
            os.close(descriptor)


def target_state(path: Path, portable_root: Path) -> dict[str, Any]:
    verify_directory_chain(path.parent, portable_root)
    if not path.exists() and not path.is_symlink():
        return {"kind": "absent"}
    data, info = read_regular(path, root=portable_root)
    return {"kind": "file", "sha256": sha256_bytes(data), "mode": stat.S_IMODE(info.st_mode)}


def expected_state(row: dict[str, Any], post: bool) -> dict[str, Any]:
    return dict(row["target_postcondition"] if post else row["target_precondition"])


def assert_state(row: dict[str, Any], post: bool, portable_root: Path) -> None:
    if target_state(Path(row["target_path"]), portable_root) != expected_state(row, post):
        raise Exact8Error("target_state_drift")


def candidate_manifest(rows: list[dict[str, Any]], candidate_root: Path) -> tuple[list[dict[str, Any]], str]:
    manifest = []
    for row in rows:
        candidate_path = Path(row["source_path"])
        ensure_under(candidate_path, candidate_root)
        data, info = read_regular(candidate_path, required_mode=row["source_mode"], root=candidate_root)
        digest = sha256_bytes(data)
        if digest != row["source_sha256"] or digest != row["target_postcondition"]["sha256"]:
            raise Exact8Error("candidate_hash_drift")
        if stat.S_IMODE(info.st_mode) != row["source_mode"] or len(data) != row["source_size"]:
            raise Exact8Error("candidate_mode_drift")
        manifest.append({"relative_path": row["relative_path"], "sha256": digest, "size": len(data), "mode": stat.S_IMODE(info.st_mode)})
    return manifest, sha256_bytes(canonical_json(manifest))


def compute_target_binding(rows: list[dict[str, Any]]) -> str:
    return sha256_bytes(canonical_json(rows))


def load_plan() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    plan_path = Path(setting("plan_path", PLAN_PATH))
    expected_plan_sha = setting("expected_plan_sha256", EXPECTED_PLAN_SHA256)
    expected_plan_digest = setting("expected_plan_digest", EXPECTED_PLAN_DIGEST)
    expected_tree = setting("expected_candidate_tree_digest", EXPECTED_CANDIDATE_TREE_DIGEST)
    expected_binding = setting("expected_target_binding_digest", EXPECTED_TARGET_BINDING_DIGEST)
    plan, plan_bytes = load_json(plan_path, required_mode=0o600, root=Path(setting("control_root", CONTROL_ROOT)))
    if sha256_bytes(plan_bytes) != expected_plan_sha or plan.get("mirror_plan_sha256") != expected_plan_digest:
        raise Exact8Error("plan_binding_mismatch")
    if plan.get("schema_version") != "paishu-skill-health/live-memory-exact73-bindings-v1":
        raise Exact8Error("bindings_schema_mismatch")
    if plan.get("source_set_digest") != expected_tree:
        raise Exact8Error("candidate_tree_binding_mismatch")
    if plan.get("target_binding_digest") != expected_binding:
        raise Exact8Error("target_binding_declaration_mismatch")
    if plan.get("mirror_plan_file_sha256") != setting("expected_mirror_plan_file_sha256", EXPECTED_MIRROR_PLAN_FILE_SHA256):
        raise Exact8Error("mirror_plan_file_binding_mismatch")
    if plan.get("portable_inventory_sha256") != setting("expected_portable_inventory_sha256", EXPECTED_PORTABLE_INVENTORY_SHA256):
        raise Exact8Error("portable_inventory_binding_mismatch")
    if plan.get("live_inventory_sha256") != setting("expected_live_inventory_sha256", EXPECTED_LIVE_INVENTORY_SHA256):
        raise Exact8Error("live_inventory_binding_mismatch")
    rows = plan.get("targets")
    if not isinstance(rows, list) or len(rows) != TARGET_COUNT or compute_target_binding(rows) != expected_binding:
        raise Exact8Error("target_binding_recompute_mismatch")
    portable_root = Path(setting("portable_root", PORTABLE_ROOT)).resolve(strict=True)
    candidate_root = Path(setting("candidate_root", CANDIDATE_ROOT)).resolve(strict=True)
    seen_targets: set[str] = set()
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or set(row) != {
            "relative_path",
            "source_path",
            "source_sha256",
            "source_mode",
            "source_size",
            "target_path",
            "target_precondition",
            "target_postcondition",
        }:
            raise Exact8Error("target_row_shape")
        target = Path(row["target_path"])
        candidate = Path(row["source_path"])
        ensure_under(target, portable_root)
        ensure_under(candidate, candidate_root)
        verify_directory_chain(target.parent, portable_root)
        if str(target) in seen_targets:
            raise Exact8Error("duplicate_target")
        seen_targets.add(str(target))
        if row["target_postcondition"] != {"kind": "file", "sha256": row["source_sha256"], "mode": row["source_mode"]}:
            raise Exact8Error("postcondition_contract")
        if index < EXISTING_COUNT and row["target_precondition"].get("kind") != "file":
            raise Exact8Error("existing_target_contract")
        if index >= EXISTING_COUNT and row["target_precondition"] != {"kind": "absent"}:
            raise Exact8Error("absent_target_contract")
    if plan.get("existing_target_count") != EXISTING_COUNT or plan.get("absent_target_count") != ABSENT_COUNT or plan.get("terminal_target_index") != TARGET_COUNT - 1:
        raise Exact8Error("count_or_terminal_contract")
    _, tree_digest = candidate_manifest(rows, candidate_root)
    if tree_digest != expected_tree:
        raise Exact8Error("candidate_tree_recompute_mismatch")
    return plan, rows


def validate_contract(path: Path) -> tuple[dict[str, Any], str]:
    control_root = Path(setting("control_root", CONTROL_ROOT))
    contract, payload = load_json(path, required_mode=0o600, root=control_root)
    contract_digest = contract.pop("contract_digest", None)
    if contract_digest != sha256_bytes(canonical_json(contract)):
        raise Exact8Error("contract_digest_mismatch")
    required = {
        "schema_version": CONTRACT_SCHEMA,
        "executor_sha256": executor_sha256(),
        "bindings_sha256": setting("expected_plan_sha256", EXPECTED_PLAN_SHA256),
        "mirror_plan_file_sha256": setting("expected_mirror_plan_file_sha256", EXPECTED_MIRROR_PLAN_FILE_SHA256),
        "mirror_plan_sha256": setting("expected_plan_digest", EXPECTED_PLAN_DIGEST),
        "source_set_digest": setting("expected_candidate_tree_digest", EXPECTED_CANDIDATE_TREE_DIGEST),
        "target_binding_digest": setting("expected_target_binding_digest", EXPECTED_TARGET_BINDING_DIGEST),
        "portable_inventory_sha256": setting("expected_portable_inventory_sha256", EXPECTED_PORTABLE_INVENTORY_SHA256),
        "live_inventory_sha256": setting("expected_live_inventory_sha256", EXPECTED_LIVE_INVENTORY_SHA256),
        "target_count": TARGET_COUNT,
        "existing_target_count": EXISTING_COUNT,
        "absent_target_count": ABSENT_COUNT,
        "terminal_absent_target_index": TARGET_COUNT - 1,
        "precommit_compensation_required": True,
        "post_terminal_commit_rollback_allowed": False,
        "real_target_scope": "live-memory-mirror-exact73",
        "precommit_absent_compensation_removal_required": True,
        "approval_text_binding_required": True,
        "approval_text_mode": "0600",
        "approval_text_contains_frozen_bindings": True,
    }
    if contract != required:
        raise Exact8Error("contract_fields_mismatch")
    contract["contract_digest"] = contract_digest
    return contract, sha256_bytes(payload)


def validate_authorization(path: Path, contract: dict[str, Any], contract_sha: str, rows: list[dict[str, Any]]) -> dict[str, str]:
    control_root = Path(setting("control_root", CONTROL_ROOT))
    authorization, payload = load_json(path, required_mode=0o600, root=control_root)
    if set(authorization) != {
        "schema_version",
        "approved",
        "platform_permission_verified",
        "approval_is_identity_authentication",
        "executor_sha256",
        "apply_contract_sha256",
        "apply_contract_digest",
        "bindings_sha256",
        "mirror_plan_file_sha256",
        "mirror_plan_sha256",
        "source_set_digest",
        "target_binding_digest",
        "portable_inventory_sha256",
        "live_inventory_sha256",
        "targets",
        "approval_text_path",
        "approval_text_sha256",
    }:
        raise Exact8Error("authorization_field_set")
    approval_text_path_value = authorization.get("approval_text_path")
    approval_text_sha = authorization.get("approval_text_sha256")
    if not isinstance(approval_text_path_value, str) or not Path(approval_text_path_value).is_absolute():
        raise Exact8Error("approval_text_path_must_be_absolute")
    if not isinstance(approval_text_sha, str) or not approval_text_sha.startswith("sha256:") or len(approval_text_sha) != 71:
        raise Exact8Error("approval_text_sha256_shape")
    approval_text_path = Path(approval_text_path_value)
    approval_bytes, approval_info = read_regular(approval_text_path, required_mode=0o600, root=control_root)
    if approval_info.st_nlink != 1 or sha256_bytes(approval_bytes) != approval_text_sha:
        raise Exact8Error("approval_text_binding_mismatch")
    try:
        approval_text = approval_bytes.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise Exact8Error("approval_text_not_utf8") from exc
    required_literals = [
        executor_sha256(),
        contract_sha,
        contract["contract_digest"],
        setting("expected_plan_sha256", EXPECTED_PLAN_SHA256),
        setting("expected_plan_digest", EXPECTED_PLAN_DIGEST),
        setting("expected_candidate_tree_digest", EXPECTED_CANDIDATE_TREE_DIGEST),
        setting("expected_target_binding_digest", EXPECTED_TARGET_BINDING_DIGEST),
        setting("expected_mirror_plan_file_sha256", EXPECTED_MIRROR_PLAN_FILE_SHA256),
        setting("expected_portable_inventory_sha256", EXPECTED_PORTABLE_INVENTORY_SHA256),
        setting("expected_live_inventory_sha256", EXPECTED_LIVE_INVENTORY_SHA256),
        "Canonical Portable",
        "Live",
        "Current",
    ]
    if any(literal not in approval_text for literal in required_literals):
        raise Exact8Error("approval_text_missing_frozen_binding")
    expected = {
        "schema_version": AUTH_SCHEMA,
        "approved": True,
        "platform_permission_verified": True,
        "approval_is_identity_authentication": False,
        "executor_sha256": executor_sha256(),
        "apply_contract_sha256": contract_sha,
        "apply_contract_digest": contract["contract_digest"],
        "bindings_sha256": setting("expected_plan_sha256", EXPECTED_PLAN_SHA256),
        "mirror_plan_file_sha256": setting("expected_mirror_plan_file_sha256", EXPECTED_MIRROR_PLAN_FILE_SHA256),
        "mirror_plan_sha256": setting("expected_plan_digest", EXPECTED_PLAN_DIGEST),
        "source_set_digest": setting("expected_candidate_tree_digest", EXPECTED_CANDIDATE_TREE_DIGEST),
        "target_binding_digest": setting("expected_target_binding_digest", EXPECTED_TARGET_BINDING_DIGEST),
        "portable_inventory_sha256": setting("expected_portable_inventory_sha256", EXPECTED_PORTABLE_INVENTORY_SHA256),
        "live_inventory_sha256": setting("expected_live_inventory_sha256", EXPECTED_LIVE_INVENTORY_SHA256),
        "targets": [row["target_path"] for row in rows],
        "approval_text_path": str(approval_text_path),
        "approval_text_sha256": approval_text_sha,
    }
    if authorization != expected:
        raise Exact8Error("authorization_binding_mismatch")
    return {
        "authorization_sha256": sha256_bytes(payload),
        "approval_text_path": str(approval_text_path),
        "approval_text_sha256": approval_text_sha,
    }


def seal_receipt(value: dict[str, Any]) -> dict[str, Any]:
    sealed = dict(value)
    sealed.pop("seal", None)
    sealed["seal"] = sha256_bytes(canonical_json(sealed))
    return sealed


def publish_receipt(path: Path, value: dict[str, Any]) -> None:
    control_root = Path(setting("control_root", CONTROL_ROOT))
    fault("before_receipt_publish")
    atomic_control_write(path, seal_receipt(value), control_root)
    fault("after_receipt_publish")


def load_receipt(path: Path) -> dict[str, Any]:
    control_root = Path(setting("control_root", CONTROL_ROOT))
    receipt, _ = load_json(path, required_mode=0o600, root=control_root)
    seal = receipt.pop("seal", None)
    if seal != sha256_bytes(canonical_json(receipt)):
        raise Exact8Error("receipt_seal_mismatch")
    if set(receipt) | {"seal"} != RECEIPT_FIELDS:
        raise Exact8Error("receipt_field_set")
    if receipt.get("schema_version") != RECEIPT_SCHEMA or receipt.get("state") not in RECEIPT_STATES:
        raise Exact8Error("receipt_schema_or_state")
    transaction_id = receipt.get("transaction_id")
    if not isinstance(transaction_id, str) or len(transaction_id) != 32 or any(char not in "0123456789abcdef" for char in transaction_id):
        raise Exact8Error("receipt_transaction_id")
    done = receipt.get("done")
    if not isinstance(done, list) or done != list(range(len(done))) or len(done) > TARGET_COUNT:
        raise Exact8Error("receipt_done_structure")
    pending_kind = receipt.get("pending_kind")
    pending_index = receipt.get("pending_index")
    if pending_kind not in {None, "write", "restore", "remove"}:
        raise Exact8Error("receipt_pending_kind")
    if pending_kind == "write" and pending_index != len(done):
        raise Exact8Error("receipt_pending_structure")
    if pending_kind == "restore" and (not done or pending_index != done[-1]):
        raise Exact8Error("receipt_restore_pending_structure")
    if pending_kind == "remove" and (not done or pending_index != done[-1]):
        raise Exact8Error("receipt_remove_pending_structure")
    if pending_kind is None and any(receipt.get(key) is not None for key in ("pending_index", "pending_temp", "pending_temp_sha256")):
        raise Exact8Error("receipt_unexpected_pending_fields")
    if pending_kind is not None and (not isinstance(receipt.get("pending_temp"), str) or not isinstance(receipt.get("pending_temp_sha256"), str)):
        raise Exact8Error("receipt_missing_pending_fields")
    if not isinstance(receipt.get("mutation_count"), int) or receipt["mutation_count"] < 0:
        raise Exact8Error("receipt_mutation_count")
    if receipt.get("mutation_performed") is not (receipt["mutation_count"] > 0):
        raise Exact8Error("receipt_mutation_truth")
    if receipt["state"] == "COMMITTED" and (done != list(range(TARGET_COUNT)) or receipt.get("commit_point_reached") is not True):
        raise Exact8Error("receipt_commit_structure")
    receipt["seal"] = seal
    return receipt


def clear_pending(receipt: dict[str, Any]) -> None:
    receipt["pending_kind"] = None
    receipt["pending_index"] = None
    receipt["pending_temp"] = None
    receipt["pending_temp_sha256"] = None


def preimage_path(receipt: dict[str, Any], index: int) -> Path:
    control_root = Path(setting("control_root", CONTROL_ROOT))
    return control_root / "preimages" / receipt["transaction_id"] / f"{index}.preimage"


def create_preimages(rows: list[dict[str, Any]], receipt: dict[str, Any], portable_root: Path) -> None:
    root = preimage_path(receipt, 0).parent
    root.mkdir(parents=True, exist_ok=False, mode=0o700)
    os.chmod(root, 0o700)
    for index, row in enumerate(rows[:EXISTING_COUNT]):
        assert_state(row, False, portable_root)
        data, _ = read_regular(Path(row["target_path"]), root=portable_root)
        path = preimage_path(receipt, index)
        write_exclusive(path, data, 0o600, Path(setting("control_root", CONTROL_ROOT)))
        receipt["preimages"][str(index)] = {
            "path": str(path),
            "sha256": sha256_bytes(data),
            "mode": row["target_precondition"]["mode"],
        }


def validate_preimages(rows: list[dict[str, Any]], receipt: dict[str, Any]) -> None:
    control_root = Path(setting("control_root", CONTROL_ROOT))
    if set(receipt.get("preimages", {})) != {str(index) for index in range(EXISTING_COUNT)}:
        raise Exact8Error("preimage_set_mismatch")
    for index, row in enumerate(rows[:EXISTING_COUNT]):
        entry = receipt["preimages"][str(index)]
        path = preimage_path(receipt, index)
        if entry.get("path") != str(path) or entry.get("sha256") != row["target_precondition"]["sha256"]:
            raise Exact8Error("preimage_binding_mismatch")
        data, info = read_regular(path, required_mode=0o600, root=control_root)
        if sha256_bytes(data) != entry["sha256"] or info.st_nlink != 1:
            raise Exact8Error("preimage_drift")


def temp_path(row: dict[str, Any], receipt: dict[str, Any], index: int, restore: bool = False) -> Path:
    target = Path(row["target_path"])
    label = "restore" if restore else "exact73"
    return target.with_name(f".{target.name}.{label}-{receipt['transaction_id']}-{index}")


def write_target_temp(row: dict[str, Any], receipt: dict[str, Any], index: int, data: bytes, restore: bool = False) -> Path:
    portable_root = Path(setting("portable_root", PORTABLE_ROOT))
    path = temp_path(row, receipt, index, restore=restore)
    mode = row["target_precondition"]["mode"] if restore else row["target_postcondition"]["mode"]
    write_exclusive(path, data, mode, portable_root)
    payload, info = read_regular(path, required_mode=mode, root=portable_root)
    expected = row["target_precondition"]["sha256"] if restore else row["target_postcondition"]["sha256"]
    if sha256_bytes(payload) != expected or info.st_nlink != 1:
        raise Exact8Error("target_temp_drift")
    return path


def no_clobber_rename(source: Path, target: Path) -> None:
    if sys.platform == "darwin":
        libc = ctypes.CDLL(None, use_errno=True)
        if not hasattr(libc, "renamex_np"):
            raise Exact8Error("no_clobber_unavailable")
        if libc.renamex_np(os.fsencode(source), os.fsencode(target), 0x4) != 0:
            raise OSError(ctypes.get_errno(), "renamex_np_no_clobber")
    else:
        os.link(source, target, follow_symlinks=False)
        os.unlink(source)
    fsync_directory(target.parent)


def reconcile_pending(rows: list[dict[str, Any]], receipt: dict[str, Any], portable_root: Path) -> None:
    kind = receipt.get("pending_kind")
    index = receipt.get("pending_index")
    if kind is None:
        return
    if not isinstance(index, int) or index < 0 or index >= TARGET_COUNT:
        raise Exact8Error("pending_index_invalid")
    row = rows[index]
    state = target_state(Path(row["target_path"]), portable_root)
    pending_temp = Path(receipt["pending_temp"])
    if kind == "remove" and (pending_temp != Path(row["target_path"]) or receipt["pending_temp_sha256"] != row["target_postcondition"]["sha256"]):
        raise Exact8Error("pending_remove_binding_drift")
    if kind == "write" and state == expected_state(row, True):
        if pending_temp.exists() or pending_temp.is_symlink():
            raise Exact8Error("consumed_write_temp_still_exists")
        if index not in receipt["done"]:
            receipt["done"].append(index)
            receipt["done"].sort()
            receipt["mutation_count"] += 1
            receipt["mutation_performed"] = True
        clear_pending(receipt)
        return
    if kind == "write" and state == expected_state(row, False):
        if pending_temp.exists() or pending_temp.is_symlink():
            data, info = read_regular(pending_temp, required_mode=row["target_postcondition"]["mode"], root=portable_root)
            if sha256_bytes(data) != receipt["pending_temp_sha256"] or info.st_nlink != 1:
                raise Exact8Error("pending_write_temp_drift")
            os.unlink(pending_temp)
            fsync_directory(pending_temp.parent)
        clear_pending(receipt)
        return
    if kind == "restore" and state == expected_state(row, False):
        if pending_temp.exists() or pending_temp.is_symlink():
            raise Exact8Error("consumed_restore_temp_still_exists")
        if not receipt["done"] or receipt["done"][-1] != index:
            raise Exact8Error("restore_done_order")
        receipt["done"].pop()
        receipt["mutation_count"] += 1
        receipt["mutation_performed"] = True
        clear_pending(receipt)
        return
    if kind == "restore" and state == expected_state(row, True):
        if pending_temp.exists() or pending_temp.is_symlink():
            data, info = read_regular(pending_temp, required_mode=row["target_precondition"]["mode"], root=portable_root)
            if sha256_bytes(data) != receipt["pending_temp_sha256"] or info.st_nlink != 1:
                raise Exact8Error("pending_restore_temp_drift")
        clear_pending(receipt)
        return
    if kind == "remove" and state == expected_state(row, False):
        if not receipt["done"] or receipt["done"][-1] != index:
            raise Exact8Error("remove_done_order")
        receipt["done"].pop()
        receipt["mutation_count"] += 1
        receipt["mutation_performed"] = True
        clear_pending(receipt)
        return
    if kind == "remove" and state == expected_state(row, True):
        clear_pending(receipt)
        return
    raise Exact8Error("pending_target_ambiguous")


def compensate(rows: list[dict[str, Any]], receipt_path: Path, receipt: dict[str, Any]) -> dict[str, Any]:
    portable_root = Path(setting("portable_root", PORTABLE_ROOT))
    try:
        reconcile_pending(rows, receipt, portable_root)
        receipt["state"] = "COMPENSATING"
        publish_receipt(receipt_path, receipt)
        for index in sorted(receipt["done"], reverse=True):
            if index == TARGET_COUNT - 1:
                raise Exact8Error("terminal_commit_cannot_compensate")
            row = rows[index]
            assert_state(row, True, portable_root)
            if row["target_precondition"]["kind"] == "absent":
                receipt["pending_kind"] = "remove"
                receipt["pending_index"] = index
                receipt["pending_temp"] = row["target_path"]
                receipt["pending_temp_sha256"] = row["target_postcondition"]["sha256"]
                publish_receipt(receipt_path, receipt)
                fault(f"before_remove_{index}")
                assert_state(row, True, portable_root)
                os.unlink(row["target_path"])
                fsync_directory(Path(row["target_path"]).parent)
                fault(f"after_remove_{index}")
                assert_state(row, False, portable_root)
                receipt["done"].remove(index)
                receipt["mutation_count"] += 1
                receipt["mutation_performed"] = True
                clear_pending(receipt)
                publish_receipt(receipt_path, receipt)
            else:
                entry = receipt["preimages"][str(index)]
                data, _ = read_regular(Path(entry["path"]), required_mode=0o600, root=Path(setting("control_root", CONTROL_ROOT)))
                restore_temp = temp_path(row, receipt, index, restore=True)
                receipt["pending_kind"] = "restore"
                receipt["pending_index"] = index
                receipt["pending_temp"] = str(restore_temp)
                receipt["pending_temp_sha256"] = row["target_precondition"]["sha256"]
                publish_receipt(receipt_path, receipt)
                if not restore_temp.exists() and not restore_temp.is_symlink():
                    write_target_temp(row, receipt, index, data, restore=True)
                fault(f"before_restore_{index}")
                os.replace(restore_temp, row["target_path"])
                fsync_directory(Path(row["target_path"]).parent)
                assert_state(row, False, portable_root)
                receipt["done"].remove(index)
                receipt["mutation_count"] += 1
                receipt["mutation_performed"] = True
                clear_pending(receipt)
                publish_receipt(receipt_path, receipt)
        receipt["state"] = "COMPENSATED"
        receipt["mutation_performed"] = receipt["mutation_count"] > 0
        publish_receipt(receipt_path, receipt)
        return receipt
    except Exception as exc:
        receipt["state"] = "COMPENSATION_BLOCKED"
        try:
            publish_receipt(receipt_path, receipt)
        except Exception:
            pass
        raise Exact8Error("compensation_failed") from exc


def all_post(rows: list[dict[str, Any]], portable_root: Path) -> bool:
    return all(target_state(Path(row["target_path"]), portable_root) == expected_state(row, True) for row in rows)


def apply(contract_path: Path, authorization_path: Path, receipt_path: Path) -> dict[str, Any]:
    portable_root = Path(setting("portable_root", PORTABLE_ROOT)).resolve(strict=True)
    candidate_root = Path(setting("candidate_root", CANDIDATE_ROOT)).resolve(strict=True)
    with transaction_lock():
        _, rows = load_plan()
        contract, contract_sha = validate_contract(contract_path)
        auth_binding = validate_authorization(authorization_path, contract, contract_sha, rows)
        if receipt_path.exists() or receipt_path.is_symlink():
            return recover(contract_path, authorization_path, receipt_path, lock=False)
        candidate_manifest(rows, candidate_root)
        for row in rows:
            assert_state(row, False, portable_root)
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "transaction_id": os.urandom(16).hex(),
            "state": "PREPARED",
            "executor_sha256": executor_sha256(),
            "apply_contract_digest": contract["contract_digest"],
            "authorization_sha256": auth_binding["authorization_sha256"],
            "approval_text_path": auth_binding["approval_text_path"],
            "approval_text_sha256": auth_binding["approval_text_sha256"],
            "bindings_sha256": setting("expected_plan_sha256", EXPECTED_PLAN_SHA256),
            "mirror_plan_sha256": setting("expected_plan_digest", EXPECTED_PLAN_DIGEST),
            "source_set_digest": setting("expected_candidate_tree_digest", EXPECTED_CANDIDATE_TREE_DIGEST),
            "portable_inventory_sha256": setting("expected_portable_inventory_sha256", EXPECTED_PORTABLE_INVENTORY_SHA256),
            "live_inventory_sha256": setting("expected_live_inventory_sha256", EXPECTED_LIVE_INVENTORY_SHA256),
            "target_binding_digest": setting("expected_target_binding_digest", EXPECTED_TARGET_BINDING_DIGEST),
            "done": [],
            "preimages": {},
            "pending_kind": None,
            "pending_index": None,
            "pending_temp": None,
            "pending_temp_sha256": None,
            "commit_point_reached": False,
            "mutation_count": 0,
            "mutation_performed": False,
            "seal": "",
        }
        create_preimages(rows, receipt, portable_root)
        publish_receipt(receipt_path, receipt)
        try:
            for index, row in enumerate(rows):
                candidate_manifest(rows, candidate_root)
                for check_index, check_row in enumerate(rows):
                    assert_state(check_row, check_index in receipt["done"], portable_root)
                data, _ = read_regular(Path(row["source_path"]), required_mode=row["source_mode"], root=candidate_root)
                target_temp = temp_path(row, receipt, index)
                receipt["state"] = "WRITE_INTENT"
                receipt["pending_kind"] = "write"
                receipt["pending_index"] = index
                receipt["pending_temp"] = str(target_temp)
                receipt["pending_temp_sha256"] = row["source_sha256"]
                publish_receipt(receipt_path, receipt)
                fault(f"after_intent_{index}")
                assert_state(row, False, portable_root)
                if not target_temp.exists() and not target_temp.is_symlink():
                    write_target_temp(row, receipt, index, data)
                read_regular(target_temp, required_mode=row["target_postcondition"]["mode"], root=portable_root)
                fault(f"before_replace_{index}")
                if row["target_precondition"]["kind"] == "absent":
                    no_clobber_rename(target_temp, Path(row["target_path"]))
                    if index == TARGET_COUNT - 1:
                        receipt["commit_point_reached"] = True
                else:
                    os.replace(target_temp, row["target_path"])
                    fsync_directory(Path(row["target_path"]).parent)
                receipt["mutation_count"] += 1
                receipt["mutation_performed"] = True
                fault(f"after_replace_{index}")
                assert_state(row, True, portable_root)
                receipt["done"].append(index)
                clear_pending(receipt)
                receipt["state"] = "COMMITTED" if receipt["commit_point_reached"] else "PARTIAL"
                publish_receipt(receipt_path, receipt)
            if not all_post(rows, portable_root):
                raise Exact8Error("poststate_not_exact")
            return {"ok": True, "state": "COMMITTED", "mutation_performed": True, "mutation_count": TARGET_COUNT}
        except Exception:
            durable = load_receipt(receipt_path)
            validate_preimages(rows, durable)
            try:
                reconcile_pending(rows, durable, portable_root)
            except Exception:
                durable["state"] = "COMPENSATION_BLOCKED"
                try:
                    publish_receipt(receipt_path, durable)
                except Exception:
                    pass
                raise
            if durable.get("commit_point_reached") or (len(durable["done"]) == TARGET_COUNT and all_post(rows, portable_root)):
                durable["commit_point_reached"] = True
                durable["state"] = "SETTLEMENT_REQUIRED"
                durable["mutation_performed"] = True
                try:
                    publish_receipt(receipt_path, durable)
                except Exception:
                    pass
                raise Exact8Error("post_commit_settlement_required")
            compensate(rows, receipt_path, durable)
            raise Exact8Error("precommit_failure_compensated")


def recover(contract_path: Path, authorization_path: Path, receipt_path: Path, lock: bool = True) -> dict[str, Any]:
    def operation() -> dict[str, Any]:
        portable_root = Path(setting("portable_root", PORTABLE_ROOT)).resolve(strict=True)
        _, rows = load_plan()
        contract, contract_sha = validate_contract(contract_path)
        auth_binding = validate_authorization(authorization_path, contract, contract_sha, rows)
        receipt = load_receipt(receipt_path)
        if (
            receipt.get("authorization_sha256") != auth_binding["authorization_sha256"]
            or receipt.get("approval_text_path") != auth_binding["approval_text_path"]
            or receipt.get("approval_text_sha256") != auth_binding["approval_text_sha256"]
            or receipt.get("executor_sha256") != executor_sha256()
        ):
            raise Exact8Error("receipt_binding_mismatch")
        validate_preimages(rows, receipt)
        if all_post(rows, portable_root):
            receipt["done"] = list(range(TARGET_COUNT))
            clear_pending(receipt)
            receipt["commit_point_reached"] = True
            receipt["state"] = "COMMITTED"
            publish_receipt(receipt_path, receipt)
            return {"ok": True, "state": "COMMITTED", "mutation_performed": receipt["mutation_performed"]}
        if receipt["state"] == "COMPENSATED":
            for row in rows:
                assert_state(row, False, portable_root)
            return {"ok": True, "state": "COMPENSATED", "mutation_performed": receipt["mutation_performed"]}
        if receipt.get("commit_point_reached"):
            receipt["state"] = "POST_COMMIT_DRIFT"
            publish_receipt(receipt_path, receipt)
            raise Exact8Error("post_commit_drift")
        compensated = compensate(rows, receipt_path, receipt)
        return {"ok": True, "state": compensated["state"], "mutation_performed": compensated["mutation_performed"]}

    if lock:
        with transaction_lock():
            return operation()
    return operation()


def verify(contract_path: Path, authorization_path: Path, receipt_path: Path) -> dict[str, Any]:
    with transaction_lock():
        portable_root = Path(setting("portable_root", PORTABLE_ROOT)).resolve(strict=True)
        candidate_root = Path(setting("candidate_root", CANDIDATE_ROOT)).resolve(strict=True)
        _, rows = load_plan()
        contract, contract_sha = validate_contract(contract_path)
        auth_binding = validate_authorization(authorization_path, contract, contract_sha, rows)
        receipt = load_receipt(receipt_path)
        if (
            receipt.get("authorization_sha256") != auth_binding["authorization_sha256"]
            or receipt.get("approval_text_path") != auth_binding["approval_text_path"]
            or receipt.get("approval_text_sha256") != auth_binding["approval_text_sha256"]
        ):
            raise Exact8Error("receipt_authorization_drift")
        candidate_manifest(rows, candidate_root)
        if not all_post(rows, portable_root):
            receipt["state"] = "POST_COMMIT_DRIFT" if receipt.get("commit_point_reached") else "COMPENSATION_BLOCKED"
            publish_receipt(receipt_path, receipt)
            raise Exact8Error("verified_poststate_drift")
        receipt["done"] = list(range(TARGET_COUNT))
        receipt["commit_point_reached"] = True
        receipt["state"] = "COMMITTED"
        clear_pending(receipt)
        publish_receipt(receipt_path, receipt)
        return {"ok": True, "state": "COMMITTED", "source_set_digest": contract["source_set_digest"]}


def inspect() -> dict[str, Any]:
    portable_root = Path(setting("portable_root", PORTABLE_ROOT)).resolve(strict=True)
    candidate_root = Path(setting("candidate_root", CANDIDATE_ROOT)).resolve(strict=True)
    _, rows = load_plan()
    _, tree_digest = candidate_manifest(rows, candidate_root)
    states = [target_state(Path(row["target_path"]), portable_root)["kind"] for row in rows]
    return {
        "ok": True,
        "mutation_performed": False,
        "executor_sha256": executor_sha256(),
        "bindings_sha256": setting("expected_plan_sha256", EXPECTED_PLAN_SHA256),
        "mirror_plan_file_sha256": setting("expected_mirror_plan_file_sha256", EXPECTED_MIRROR_PLAN_FILE_SHA256),
        "mirror_plan_sha256": setting("expected_plan_digest", EXPECTED_PLAN_DIGEST),
        "source_set_digest": tree_digest,
        "target_binding_digest": setting("expected_target_binding_digest", EXPECTED_TARGET_BINDING_DIGEST),
        "portable_inventory_sha256": setting("expected_portable_inventory_sha256", EXPECTED_PORTABLE_INVENTORY_SHA256),
        "live_inventory_sha256": setting("expected_live_inventory_sha256", EXPECTED_LIVE_INVENTORY_SHA256),
        "target_count": len(rows),
        "target_state_kinds": states,
    }


def main() -> None:
    if TEST_CONFIG is not None:
        raise Exact8Error("test configuration forbidden in CLI")
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("inspect")
    for name in ("apply", "recover", "verify"):
        child = subparsers.add_parser(name)
        child.add_argument("--contract", required=True, type=Path)
        child.add_argument("--authorization", required=True, type=Path)
        child.add_argument("--receipt", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "inspect":
        result = inspect()
    elif args.command == "apply":
        result = apply(args.contract, args.authorization, args.receipt)
    elif args.command == "recover":
        result = recover(args.contract, args.authorization, args.receipt)
    else:
        result = verify(args.contract, args.authorization, args.receipt)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
