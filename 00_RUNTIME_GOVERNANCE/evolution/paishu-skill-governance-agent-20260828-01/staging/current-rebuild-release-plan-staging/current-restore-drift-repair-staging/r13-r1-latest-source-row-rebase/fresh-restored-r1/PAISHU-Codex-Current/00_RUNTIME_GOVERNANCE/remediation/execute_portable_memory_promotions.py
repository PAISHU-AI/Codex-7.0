#!/usr/bin/env python3
"""Validate a frozen memory plan or apply one Queue-claimed Portable A3 slice.

The runner handles only hashes, modes, paths and bytes required for copying. It
never decodes, emits or writes memory prose.  A3 application is additive: every
Portable target must still have the frozen ``missing`` pre-hash.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import sys
import tempfile
from pathlib import Path
from typing import Any


PLAN_SCHEMA = "paishu-governance/exact-memory-remediation-plan-v1"
RESULT_SCHEMA = "paishu-ceo-agent/task-result-v1"
RECEIPT_SCHEMA = "paishu-ceo-agent/a3-no-overwrite-post-hash-receipt-v1"


class PromotionError(RuntimeError):
    """Raised before a disallowed or stale Portable promotion."""


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_json(path: Path, label: str) -> dict[str, Any]:
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise PromotionError(f"{label} must be an absolute regular non-symlink file")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise PromotionError(f"{label} cannot be read") from exc
    if not isinstance(value, dict):
        raise PromotionError(f"{label} must be an object")
    return value


def _verify_path(binding: dict[str, Any], *, source: bool) -> None:
    path_value = binding.get("realpath")
    expected_hash = binding.get("pre_hash")
    expected_mode = binding.get("pre_mode")
    if not isinstance(path_value, str) or not Path(path_value).is_absolute():
        raise PromotionError("exact plan path is invalid")
    path = Path(path_value)
    if expected_hash == "missing":
        if expected_mode != "missing" or path.exists() or path.is_symlink():
            raise PromotionError("exact target missing prehash drifted")
        if not path.parent.exists() and (
            path.parent.is_symlink() or not path.parent.parent.is_dir() or path.parent.parent.is_symlink()
        ):
            raise PromotionError("exact target parent is unavailable")
        if path.parent.exists() and (not path.parent.is_dir() or path.parent.is_symlink()):
            raise PromotionError("exact target parent is unsafe")
        return
    if not isinstance(expected_hash, str) or not isinstance(expected_mode, str):
        raise PromotionError("exact plan prehash is invalid")
    if (
        not path.is_file()
        or path.is_symlink()
        or f"{stat.S_IMODE(path.stat().st_mode):04o}" != expected_mode
        or sha256_file(path) != expected_hash
    ):
        raise PromotionError("exact plan hash or mode drifted")


def rows(plan: dict[str, Any]) -> list[dict[str, Any]]:
    if plan.get("schema") != PLAN_SCHEMA or not isinstance(plan.get("targets"), list):
        raise PromotionError("exact memory remediation plan schema mismatch")
    result: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in plan["targets"]:
        if not isinstance(row, dict):
            raise PromotionError("exact plan target binding is invalid")
        source, target = row.get("source"), row.get("target")
        if not isinstance(source, dict) or not isinstance(target, dict):
            raise PromotionError("exact plan target binding is invalid")
        target_path = target.get("realpath")
        if not isinstance(target_path, str) or target_path in seen:
            raise PromotionError("exact plan target set is invalid")
        seen.add(target_path)
        result.append(row)
    if not result:
        raise PromotionError("exact plan has no targets")
    return result


def _write_exclusive(value: dict[str, Any], output: Path) -> str:
    if not output.is_absolute() or output.exists() or output.is_symlink():
        raise PromotionError("result output must be an absent absolute path")
    if not output.parent.is_dir() or output.parent.is_symlink():
        raise PromotionError("result output parent is unavailable")
    payload = json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return sha256_bytes(payload)


def preflight_result(plan_path: Path) -> dict[str, Any]:
    plan = load_json(plan_path, "exact remediation plan")
    checked = rows(plan)
    for row in checked:
        _verify_path(row["source"], source=True)
        _verify_path(row["target"], source=False)
    plan_hash = sha256_file(plan_path)
    return {
        "schema_version": RESULT_SCHEMA,
        "task_id": "REMEDIATE-PREHASH-CHECK",
        "outcome": "SUCCEEDED",
        "redacted_summary": f"Revalidated hash and mode preconditions for {len(checked)} frozen memory targets.",
        "evidence_refs": [f"exact-memory-plan-sha256:{plan_hash}", f"prehash-target-count:{len(checked)}"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }


def _claimed_slice(queue: dict[str, Any], task_id: str, all_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    task = (queue.get("tasks") or {}).get(task_id)
    if not isinstance(task, dict) or task.get("status") != "RUNNING":
        raise PromotionError("A3 slice is not Queue-claimed")
    definition, approval, lease = task.get("definition"), task.get("approval"), task.get("lease")
    if (
        not isinstance(definition, dict)
        or definition.get("action_class") != "A3"
        or not isinstance(approval, dict)
        or not isinstance(lease, dict)
        or not isinstance(lease.get("a3_no_overwrite_claim"), dict)
    ):
        raise PromotionError("A3 slice claim or approval is unavailable")
    slice_ = definition.get("phase_slice_binding")
    if not isinstance(slice_, dict) or slice_.get("phase") != "A3":
        raise PromotionError("A3 phase slice binding is unavailable")
    targets = slice_.get("target_realpaths")
    if not isinstance(targets, list) or targets != approval.get("target_realpaths"):
        raise PromotionError("A3 approval target set drifted")
    index = {row["target"]["realpath"]: row for row in all_rows}
    selected = [index.get(path) for path in targets]
    if (
        any(row is None for row in selected)
        or any(
            row.get("action_class") != "A3"
            or row.get("operation") != "PROMOTE_LIVE_CANDIDATE_TO_PORTABLE"
            or row["source"].get("root") != "live"
            or row["target"].get("root") != "portable"
            for row in selected
        )
    ):
        raise PromotionError("A3 slice contains an out-of-scope target")
    expected = {row["target"]["realpath"]: row["target"]["pre_hash"] for row in selected}
    if approval.get("current_pre_hashes") != expected:
        raise PromotionError("A3 approval prehash set drifted")
    return selected


def _stage_copy(source: Path, target: Path, source_mode: str, expected_hash: str) -> Path:
    if not target.parent.exists():
        # Only the direct bound parent may be created; its parent was checked
        # during preflight and must already be a canonical directory.
        os.mkdir(target.parent, 0o755)
    if not target.parent.is_dir() or target.parent.is_symlink() or stat.S_IMODE(target.parent.stat().st_mode) != 0o755:
        raise PromotionError("Portable target parent mode is unsafe")
    descriptor, temporary = tempfile.mkstemp(prefix=".paishu-a3-stage-", dir=target.parent)
    temporary_path = Path(temporary)
    try:
        with os.fdopen(descriptor, "wb") as output, source.open("rb") as input_file:
            for block in iter(lambda: input_file.read(1024 * 1024), b""):
                output.write(block)
            output.flush()
            os.fsync(output.fileno())
        os.chmod(temporary_path, int(source_mode, 8))
        if sha256_file(temporary_path) != expected_hash:
            raise PromotionError("staged Portable content hash drifted")
    except Exception:
        # The temporary artifact is deliberately retained for manual recovery;
        # this executor never deletes or overwrites user/runtime state.
        raise
    return temporary_path


def apply_slice(plan_path: Path, queue_path: Path, task_id: str, result_output: Path) -> str:
    plan = load_json(plan_path, "exact remediation plan")
    all_rows = rows(plan)
    queue = load_json(queue_path, "Queue")
    selected = _claimed_slice(queue, task_id, all_rows)
    staged: list[tuple[Path, Path, dict[str, Any]]] = []
    for row in selected:
        _verify_path(row["source"], source=True)
        _verify_path(row["target"], source=False)
        staged.append((
            _stage_copy(
                Path(row["source"]["realpath"]), Path(row["target"]["realpath"]),
                row["source"]["pre_mode"], row["source"]["pre_hash"],
            ),
            Path(row["target"]["realpath"]), row,
        ))
    post_hashes: dict[str, str] = {}
    for temporary, target, row in staged:
        if target.exists() or target.is_symlink():
            raise PromotionError("Portable target appeared during staging")
        os.replace(temporary, target)
        if sha256_file(target) != row["source"]["pre_hash"]:
            raise PromotionError("Portable post-copy hash drifted")
        post_hashes[str(target)] = row["source"]["pre_hash"]
    claim = queue["tasks"][task_id]["lease"]["a3_no_overwrite_claim"]
    result = {
        "schema_version": RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": f"Promoted {len(selected)} approved Live memory candidates into canonical Portable state without persisting memory prose.",
        "evidence_refs": [f"exact-memory-plan-sha256:{sha256_file(plan_path)}", f"promoted-target-count:{len(selected)}"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": True,
        "verification_evidence": [f"post-copy-sha256-count:{len(post_hashes)}", "portable-only-a3-slice"],
        "a3_no_overwrite_post_hash_receipt": {
            "schema_version": RECEIPT_SCHEMA,
            "queue_id": queue["queue_id"],
            "task_id": task_id,
            "approval_bundle_sha256": claim["approval_bundle_sha256"],
            "prehash_digest": claim["prehash_digest"],
            "lease_token_sha256": claim["lease_token_sha256"],
            "post_hashes": post_hashes,
        },
    }
    return _write_exclusive(result, result_output)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--queue", type=Path)
    parser.add_argument("--task-id")
    parser.add_argument("--preflight-result", type=Path)
    parser.add_argument("--apply-result", type=Path)
    args = parser.parse_args()
    try:
        plan_path = args.plan.resolve(strict=True)
        if args.preflight_result and not args.queue and not args.task_id and not args.apply_result:
            output = args.preflight_result.resolve(strict=False)
            digest = _write_exclusive(preflight_result(plan_path), output)
            summary = {"ok": True, "operation": "preflight", "result_sha256": digest, "memory_prose_output": False}
        elif args.apply_result and args.queue and args.task_id and not args.preflight_result:
            result = args.apply_result.resolve(strict=False)
            digest = apply_slice(plan_path, args.queue.resolve(strict=True), args.task_id, result)
            summary = {"ok": True, "operation": "portable-a3-promotion", "task_id": args.task_id, "result_sha256": digest, "memory_prose_output": False}
        else:
            raise PromotionError("supply one supported preflight or apply operation")
    except (OSError, ValueError, KeyError, PromotionError) as exc:
        print(json.dumps({"ok": False, "error": "memory promotion preflight or apply failed"}), file=sys.stderr)
        return 2
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
