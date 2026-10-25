#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import tempfile
from pathlib import Path


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict:
    if not path.is_absolute() or not path.is_file() or path.is_symlink():
        raise RuntimeError("input must be an absolute regular non-symlink file")
    return json.loads(path.read_text(encoding="utf-8"))


def current(path: Path) -> dict:
    if not path.exists():
        return {"kind": "absent"}
    if not path.is_file() or path.is_symlink():
        raise RuntimeError("target is not a regular file")
    return {"kind": "file", "sha256": sha(path), "mode": stat.S_IMODE(path.stat().st_mode), "size": path.stat().st_size}


def normalized_pre(value: dict) -> dict:
    return {key: value[key] for key in ("kind", "sha256", "mode", "size") if key in value}


def entries_for(phase: str, combined: dict) -> list[dict]:
    if phase == "p1":
        return [
            {"source": row["source_realpath"], "target": row["target_realpath"], "source_sha256": row["source_sha256"], "source_mode": row["source_mode"], "target_precondition": row["target_precondition"]}
            for row in combined["memory_actions"]["P1_promote_live_only_2"]["entries"]
        ]
    if phase == "p3":
        return [
            {"source": row["candidate_source_realpath"], "target": row["portable_target_realpath"], "source_sha256": row["candidate_post_sha256"], "source_mode": row["candidate_mode"], "target_precondition": {"kind": "file", "sha256": row["portable_pre_sha256"]}}
            for row in combined["memory_actions"]["P3_promote_candidate_3"]["entries"]
        ]
    if phase == "p2":
        return [
            {"source": row["source_realpath"], "target": row["target_realpath"], "source_sha256": row["expected_source_sha256"], "source_mode": None, "target_precondition": row["target_precondition"]}
            for row in combined["memory_actions"]["mirror_portable_to_live_49"]["entries"]
        ]
    raise RuntimeError("unknown phase")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("p1", "p3", "p2"), required=True)
    parser.add_argument("--combined", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    args = parser.parse_args()
    combined = load(args.combined)
    queue = load(args.queue)
    record = queue.get("tasks", {}).get(args.task_id)
    if queue.get("revision") != args.expected_revision or not isinstance(record, dict) or record.get("status") != "RUNNING":
        raise RuntimeError("Queue claim or revision drift")
    binding = record.get("definition", {}).get("phase_slice_binding") or {}
    rows = entries_for(args.phase, combined)
    if sorted(row["target"] for row in rows) != sorted(binding.get("target_realpaths", [])):
        raise RuntimeError("Queue slice target set drift")
    staged: list[tuple[Path, Path, int]] = []
    preimages: dict[Path, tuple[bytes, int] | None] = {}
    try:
        for row in rows:
            source = Path(row["source"])
            target = Path(row["target"])
            if not source.is_file() or source.is_symlink() or sha(source) != row["source_sha256"]:
                raise RuntimeError("source hash drift")
            observed = current(target)
            expected = normalized_pre(row["target_precondition"])
            if any(observed.get(key) != value for key, value in expected.items()):
                raise RuntimeError("target precondition drift")
            preimages[target] = None if observed["kind"] == "absent" else (target.read_bytes(), observed["mode"])
            fd, temp_name = tempfile.mkstemp(prefix=".paishu-memory-", dir=target.parent)
            os.close(fd)
            temp = Path(temp_name)
            shutil.copyfile(source, temp)
            mode = row["source_mode"] if isinstance(row["source_mode"], int) else stat.S_IMODE(source.stat().st_mode)
            os.chmod(temp, mode)
            if sha(temp) != row["source_sha256"]:
                raise RuntimeError("staged source drift")
            staged.append((temp, target, mode))
        for temp, target, _ in staged:
            os.replace(temp, target)
        post = {str(target): sha(target) for _, target, _ in staged}
    except Exception:
        for temp, _, _ in staged:
            if temp.exists():
                temp.unlink()
        for target, preimage in preimages.items():
            if preimage is None:
                if target.exists() and target.is_file() and not target.is_symlink():
                    target.unlink()
            else:
                payload, mode = preimage
                fd, temp_name = tempfile.mkstemp(prefix=".paishu-rollback-", dir=target.parent)
                with os.fdopen(fd, "wb") as handle:
                    handle.write(payload)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.chmod(temp_name, mode)
                os.replace(temp_name, target)
        raise
    print(json.dumps({"ok": True, "phase": args.phase, "queue_id": queue["queue_id"], "task_id": args.task_id, "revision": queue["revision"], "write_count": len(rows), "post_hashes": post, "rollback_performed": False, "delete_performed": False, "provider_called": False}, sort_keys=True))


if __name__ == "__main__":
    main()
