#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import stat
import tempfile
from pathlib import Path
from typing import Any

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Memory-Audit-20260824-041000/preservation-review-v3"
PROPOSAL = ROOT / "MEMORY-A4-LIVE-APPLY-PROPOSAL.json"
ENGINE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
PREDECESSOR = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
EXPECTED_PROPOSAL = "8629e6a7eddfeabb97ee3aaca50581091de0eeface8c40654ec1ba928dffda7a"
EXPECTED_BINDINGS = "9f668442d30067e9de7c272ffda601a4ec6fae30df079da9a9a3925d33b3bf13"
EXPECTED_TARGET = "6566d3ba7ec87addde5b21762eb495d3e3c8a1af26d7d1fd9468ec5b3ae127db"
EXPECTED_APPLY = "ec2407d54223970c3cd56032dd54d8f39ca198982877eb8c60158a38f1c5faae"
EXPECTED_CLOSURE = "70900016772990513a6eec1ab532ba3e0f5386623d2c39945d4f1ca91c2ef594"
EXPECTED_PLAN = "f3e985b462bc546589cd70ece03802df5ebc06249a8f0ec5dfdedb03f416bed0"
EXPECTED_PORTABLE = "sha256:55485580acb100993791c5bef0434c6e25d9deab4ebffb79f3a676bc3c627b09"
EXPECTED_LIVE = "sha256:a1d53d55c9374df37ee2fd4d17598d5ff1faae13ceb514b85ca61d0a727a9bcb"
SECRET = re.compile(
    br"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?:api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*[^\s<]{8,}|\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,})\b",
    re.IGNORECASE,
)
ACCOUNT = re.compile(
    br"(?:[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}|\b1[3-9]\d{9}\b|\b(?:account|tenant|user)[_-]?id\s*[:=]\s*\S+)",
    re.IGNORECASE,
)


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def private_json(path: Path) -> dict[str, Any]:
    require(path.is_file() and not path.is_symlink() and stat.S_IMODE(path.stat().st_mode) == 0o600, "private JSON drift")
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict), "private JSON root drift")
    return value


def atomic_replace_bytes(path: Path, payload: bytes, mode: int) -> None:
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        try:
            os.unlink(name)
        except FileNotFoundError:
            pass


def atomic_copy(source: Path, target: Path, mode: int, create: bool) -> None:
    descriptor, name = tempfile.mkstemp(prefix=f".{target.name}.", dir=target.parent)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb") as handle, source.open("rb") as incoming:
            for block in iter(lambda: incoming.read(1024 * 1024), b""):
                handle.write(block)
            handle.flush()
            os.fsync(handle.fileno())
        if create:
            os.link(name, target, follow_symlinks=False)
            os.unlink(name)
        else:
            os.replace(name, target)
        directory = os.open(target.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        try:
            os.unlink(name)
        except FileNotFoundError:
            pass


def write_receipt(path: Path, value: dict[str, Any]) -> None:
    payload = canonical(value)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--authorization", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    require(args.apply, "--apply required")
    require(args.receipt == ROOT / "MEMORY-A4-LIVE-RECEIPT.json", "receipt path drift")
    require(not args.receipt.exists() and not args.receipt.is_symlink(), "receipt exists")
    require(sha(PROPOSAL) == EXPECTED_PROPOSAL, "A4 proposal drift")
    proposal = json.loads(PROPOSAL.read_text(encoding="utf-8"))
    auth = private_json(args.authorization)
    require(auth.get("decision") == "approved" and auth.get("action_class") == "A4", "A4 authorization drift")
    require(auth.get("proposal_sha256") == EXPECTED_PROPOSAL and auth.get("entry_sha256") == sha(Path(__file__).resolve()), "A4 entry binding drift")
    for field, expected in (
        ("target_binding_digest", EXPECTED_BINDINGS), ("target_digest", EXPECTED_TARGET),
        ("apply_digest", EXPECTED_APPLY), ("closure_digest", EXPECTED_CLOSURE),
        ("plan_digest", EXPECTED_PLAN),
    ):
        require(auth.get(field) == expected and proposal.get(field) == expected, f"{field} drift")
    rows = proposal["target_bindings"]
    parents = proposal["parent_directories"]
    require(len(rows) == 67 and len(parents) == 2, "A4 scope drift")
    target_realpaths_digest = hashlib.sha256(
        canonical([row["target"] for row in rows])
    ).hexdigest()
    require(
        auth.get("target_realpaths_digest") == target_realpaths_digest,
        "A4 authorization target drift",
    )
    require(auth.get("parent_directories") == sorted(row["path"] for row in parents), "A4 authorization parent drift")

    engine = load_module("memory_a4_queue", ENGINE)
    predecessor = json.loads(PREDECESSOR.read_text(encoding="utf-8"))
    before = engine.current_fresh_memory_snapshot(predecessor)
    require(before["portable_digest"] == EXPECTED_PORTABLE and before["live_digest"] == EXPECTED_LIVE and before["difference_count"] == 67, "A4 memory prestate drift")
    for parent in parents:
        path = Path(parent["path"])
        immediate = Path(parent["immediate_parent"])
        require(not path.exists() and not path.is_symlink(), "A4 parent is not absent")
        require(immediate.is_dir() and not immediate.is_symlink() and stat.S_IMODE(immediate.stat().st_mode) == 0o755, "A4 immediate parent drift")
    preimages: dict[str, tuple[bytes, int]] = {}
    for row in rows:
        source = Path(row["source"])
        target = Path(row["target"])
        require(source.is_file() and not source.is_symlink() and sha(source) == row["source_sha256"] == row["post_sha256"], "A4 source drift")
        require(stat.S_IMODE(source.stat().st_mode) == int(row["source_mode"], 8) == int(row["post_mode"], 8), "A4 source mode drift")
        if row["precondition"] == "absent":
            require(not target.exists() and not target.is_symlink() and row["pre_sha256"] is None and row["pre_mode"] is None, "A4 create precondition drift")
        else:
            require(target.is_file() and not target.is_symlink() and sha(target) == row["pre_sha256"], "A4 replacement prehash drift")
            require(f"{stat.S_IMODE(target.stat().st_mode):04o}" == row["pre_mode"], "A4 replacement pre-mode drift")
            preimages[row["target"]] = (target.read_bytes(), stat.S_IMODE(target.stat().st_mode))
    private_rows = [row for row in rows if row.get("privacy_class") == "strict_private_exact_byte_preservation"]
    require(len(private_rows) == 1, "A4 private target scope drift")
    private_bytes = Path(private_rows[0]["source"]).read_bytes()
    require(len(SECRET.findall(private_bytes)) == 0 and len(ACCOUNT.findall(private_bytes)) == 10, "A4 private candidate privacy drift")
    require(private_rows[0]["public_package_allowed"] is False and private_rows[0]["colleague_package_allowed"] is False, "A4 distribution boundary drift")

    created_files: list[Path] = []
    replaced_files: list[Path] = []
    created_dirs: list[Path] = []
    try:
        for parent in parents:
            path = Path(parent["path"])
            os.mkdir(path, 0o755)
            os.chmod(path, 0o755)
            created_dirs.append(path)
        for row in rows:
            source = Path(row["source"])
            target = Path(row["target"])
            create = row["precondition"] == "absent"
            atomic_copy(source, target, int(row["post_mode"], 8), create)
            (created_files if create else replaced_files).append(target)
        for row in rows:
            target = Path(row["target"])
            require(sha(target) == row["post_sha256"] and stat.S_IMODE(target.stat().st_mode) == int(row["post_mode"], 8), "A4 poststate drift")
        expected_new = {Path(row["target"]) for row in rows if row["precondition"] == "absent"}
        for parent in created_dirs:
            actual = {item for item in parent.iterdir() if item.is_file()}
            require(actual == {item for item in expected_new if item.parent == parent}, "A4 created-directory inventory drift")
        after = engine.current_fresh_memory_snapshot(predecessor)
        require(after["portable_digest"] == after["live_digest"] and after["difference_count"] == 0, "A4 final memory parity failed")
        receipt = {
            "schema_version": "paishu-rule-governor/memory-preservation-a4-receipt-v1",
            "status": "APPLIED",
            "proposal_sha256": EXPECTED_PROPOSAL,
            "authorization_sha256": sha(args.authorization),
            "entry_sha256": sha(Path(__file__).resolve()),
            "target_digest": EXPECTED_TARGET,
            "target_binding_digest": EXPECTED_BINDINGS,
            "target_count": 67,
            "create_count": 59,
            "replacement_count": 8,
            "parent_directory_count": 2,
            "portable_digest": after["portable_digest"],
            "live_digest": after["live_digest"],
            "difference_count": after["difference_count"],
            "raw_private_candidate_sha256": private_rows[0]["post_sha256"],
            "public_package_allowed": False,
            "colleague_package_allowed": False,
            "rollback_used": False,
        }
        write_receipt(args.receipt, receipt)
        print(json.dumps(receipt, ensure_ascii=False, sort_keys=True))
        return 0
    except BaseException:
        for path in reversed(created_files):
            try:
                path.unlink()
            except FileNotFoundError:
                pass
        for path in reversed(replaced_files):
            payload, mode = preimages[str(path)]
            atomic_replace_bytes(path, payload, mode)
        for path in reversed(created_dirs):
            try:
                path.rmdir()
            except FileNotFoundError:
                pass
        raise


if __name__ == "__main__":
    raise SystemExit(main())
