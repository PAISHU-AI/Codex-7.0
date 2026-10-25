#!/usr/bin/env python3
from __future__ import annotations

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
PROPOSAL = ROOT / "FINAL-MEMORY-RESOLUTION-PROPOSAL-V3.1.json"
AUTH = ROOT / "MEMORY-A3-APPLY-AUTHORIZATION.json"
RECEIPT = ROOT / "MEMORY-A3-PORTABLE-RECEIPT.json"
ENGINE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
PREDECESSOR = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
PORTABLE_ROOT = PROJECT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
EXPECTED_PROPOSAL = "ff35e322551d2705c85cdafcd774fdab4f1351ab54902b6a18e1f192210279e7"
EXPECTED_TARGET = "6566d3ba7ec87addde5b21762eb495d3e3c8a1af26d7d1fd9468ec5b3ae127db"
EXPECTED_APPLY = "ec2407d54223970c3cd56032dd54d8f39ca198982877eb8c60158a38f1c5faae"
EXPECTED_CLOSURE = "70900016772990513a6eec1ab532ba3e0f5386623d2c39945d4f1ca91c2ef594"
EXPECTED_PLAN = "f3e985b462bc546589cd70ece03802df5ebc06249a8f0ec5dfdedb03f416bed0"
BEFORE_PORTABLE = "sha256:4ffdb3aba512fdba768c95e21d9038acee016f4e675867b44b4abc2bc073a3bf"
BEFORE_LIVE = "sha256:a1d53d55c9374df37ee2fd4d17598d5ff1faae13ceb514b85ca61d0a727a9bcb"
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


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def private_json(path: Path) -> dict[str, Any]:
    require(not path.is_symlink() and path.is_file(), "private JSON identity drift")
    require(stat.S_IMODE(path.stat().st_mode) == 0o600, "private JSON mode drift")
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict), "private JSON root drift")
    return value


def no_overwrite_copy(source: Path, target: Path, mode: int) -> None:
    descriptor, name = tempfile.mkstemp(prefix=f".{target.name}.", dir=target.parent)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb") as handle, source.open("rb") as incoming:
            for block in iter(lambda: incoming.read(1024 * 1024), b""):
                handle.write(block)
            handle.flush()
            os.fsync(handle.fileno())
        os.link(name, target, follow_symlinks=False)
        os.unlink(name)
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


def receipt_write(value: dict[str, Any]) -> None:
    payload = canonical(value)
    descriptor = os.open(RECEIPT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def main() -> int:
    require(sha(PROPOSAL) == EXPECTED_PROPOSAL, "proposal drift")
    proposal = json.loads(PROPOSAL.read_text(encoding="utf-8"))
    auth = private_json(AUTH)
    require(auth.get("decision") == "approved" and auth.get("action_class") == "A3", "A3 authorization drift")
    require(auth.get("proposal_sha256") == EXPECTED_PROPOSAL, "authorization proposal drift")
    require(auth.get("entry_sha256") == sha(Path(__file__).resolve()), "authorization entry drift")
    for field, expected in (
        ("target_digest", EXPECTED_TARGET), ("apply_digest", EXPECTED_APPLY),
        ("closure_digest", EXPECTED_CLOSURE), ("plan_digest", EXPECTED_PLAN),
    ):
        require(auth.get(field) == expected and proposal.get(field) == expected, f"{field} drift")
    targets = proposal["targets"]["A3"]
    parents = proposal["apply"]["required_parent_directories"]["A3"]
    require(len(targets) == 7 and len(parents) == 2, "A3 scope drift")
    require(auth.get("target_realpaths") == sorted(row["target"] for row in targets), "authorization target drift")
    require(auth.get("parent_directories") == sorted(row["path"] for row in parents), "authorization parent drift")
    require(not RECEIPT.exists() and not RECEIPT.is_symlink(), "receipt exists")

    engine = load_module("memory_a3_queue", ENGINE)
    predecessor = json.loads(PREDECESSOR.read_text(encoding="utf-8"))
    before = engine.current_fresh_memory_snapshot(predecessor)
    require(before["portable_digest"] == BEFORE_PORTABLE and before["live_digest"] == BEFORE_LIVE and before["difference_count"] == 64, "memory prestate drift")
    for parent in parents:
        path = Path(parent["path"])
        immediate = Path(parent["immediate_parent"])
        require(not path.exists() and not path.is_symlink(), "A3 parent is not absent")
        require(immediate.is_dir() and not immediate.is_symlink() and stat.S_IMODE(immediate.stat().st_mode) == 0o755, "A3 immediate parent drift")
    for row in targets:
        source = Path(row["source_candidate"])
        target = Path(row["target"])
        require(source.is_file() and not source.is_symlink() and sha(source) == row["source_candidate_sha256"] == row["post_sha256"], "A3 source drift")
        require(stat.S_IMODE(source.stat().st_mode) == int(row["mode"], 8), "A3 source mode drift")
        require(not target.exists() and not target.is_symlink(), "A3 target is not absent")
    raw = next(row for row in targets if row.get("privacy_class") == "strict_private_exact_byte_preservation")
    raw_bytes = Path(raw["source_candidate"]).read_bytes()
    require(len(SECRET.findall(raw_bytes)) == 0 and len(ACCOUNT.findall(raw_bytes)) == 10, "raw candidate privacy drift")
    require(raw.get("public_package_allowed") is False and raw.get("colleague_package_allowed") is False, "raw distribution boundary drift")

    created_files: list[Path] = []
    created_dirs: list[Path] = []
    try:
        for parent in parents:
            path = Path(parent["path"])
            os.mkdir(path, 0o755)
            os.chmod(path, 0o755)
            created_dirs.append(path)
        for row in targets:
            source = Path(row["source_candidate"])
            target = Path(row["target"])
            no_overwrite_copy(source, target, int(row["mode"], 8))
            created_files.append(target)
        for row in targets:
            target = Path(row["target"])
            require(sha(target) == row["post_sha256"] and stat.S_IMODE(target.stat().st_mode) == int(row["mode"], 8), "A3 poststate drift")
        expected_new = {Path(row["target"]) for row in targets}
        for parent in created_dirs:
            actual = {item for item in parent.iterdir() if item.is_file()}
            require(actual == {item for item in expected_new if item.parent == parent}, "A3 created-directory inventory drift")
        after = engine.current_fresh_memory_snapshot(predecessor)
        require(after["live_digest"] == before["live_digest"], "A3 changed Live memory")
        receipt = {
            "schema_version": "paishu-rule-governor/memory-preservation-a3-receipt-v1",
            "status": "APPLIED",
            "proposal_sha256": EXPECTED_PROPOSAL,
            "authorization_sha256": sha(AUTH),
            "entry_sha256": sha(Path(__file__).resolve()),
            "target_digest": EXPECTED_TARGET,
            "target_count": 7,
            "parent_directory_count": 2,
            "target_posthashes": {row["target"]: row["post_sha256"] for row in targets},
            "portable_digest_before": before["portable_digest"],
            "portable_digest_after": after["portable_digest"],
            "live_digest_unchanged": after["live_digest"],
            "difference_count_after": after["difference_count"],
            "raw_private_candidate_sha256": raw["post_sha256"],
            "public_package_allowed": False,
            "colleague_package_allowed": False,
            "rollback_used": False,
        }
        receipt_write(receipt)
        print(json.dumps(receipt, ensure_ascii=False, sort_keys=True))
        return 0
    except BaseException:
        for path in reversed(created_files):
            try:
                path.unlink()
            except FileNotFoundError:
                pass
        for path in reversed(created_dirs):
            try:
                path.rmdir()
            except FileNotFoundError:
                pass
        raise


if __name__ == "__main__":
    raise SystemExit(main())
