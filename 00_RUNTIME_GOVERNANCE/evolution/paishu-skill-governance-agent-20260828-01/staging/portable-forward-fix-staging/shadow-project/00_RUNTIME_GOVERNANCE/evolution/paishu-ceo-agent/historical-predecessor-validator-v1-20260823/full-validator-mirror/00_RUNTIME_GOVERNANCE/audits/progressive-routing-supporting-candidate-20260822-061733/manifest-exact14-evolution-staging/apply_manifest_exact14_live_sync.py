#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path
from typing import Any


PROPOSAL_SCHEMA = "paishu-rule-governor/manifest-exact14-live-sync-proposal-v1"
AUTH_SCHEMA = "paishu-rule-governor/manifest-exact14-live-sync-authorization-v1"
RECEIPT_SCHEMA = "paishu-rule-governor/manifest-exact14-live-sync-receipt-v1"
PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent"
LIVE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent")
RUNTIME_VERSION = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
GLOBAL_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260822-160500-progressive-routing-full-closure-successor.json"
EXPECTED = {
    "contracts/exact-manifest-transaction.md",
    "scripts/exact_manifest_transaction.py",
    "tests/test_exact_manifest_transaction.py",
    "tests/test_queue_engine_exact14.py",
    "tests/test_queue_e2e.py",
    "scripts/task_queue.py",
    "contracts/internal-capability-registry.json",
    "contracts/executable-task-catalog.json",
    "contracts/progressive-routing-registry.json",
}
REAL14 = {
    "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-live.json",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/custom-agents-live.json",
    "00_RUNTIME_GOVERNANCE/manifests/custom-agents-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
    "00_RUNTIME_GOVERNANCE/manifests/prompts-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/rules-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/memories-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
    "00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group/Engineering/README.md",
    "00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group/Content Creative/README.md",
    "00_RUNTIME_GOVERNANCE/README.md",
}


class SyncError(RuntimeError):
    pass


def reject_constant(value: str) -> None:
    raise SyncError(f"non-finite JSON constant: {value}")


def pairs(rows: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in rows:
        if key in result:
            raise SyncError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path: Path, *, private: bool = False) -> tuple[Any, str]:
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise SyncError("JSON path must be an absolute regular non-symlink file")
    if path.resolve(strict=True) != path:
        raise SyncError("JSON path must be canonical")
    if private and stat.S_IMODE(path.stat().st_mode) != 0o600:
        raise SyncError("authorization must be mode 0600")
    data = path.read_bytes()
    try:
        value = json.loads(
            data.decode("utf-8"), object_pairs_hook=pairs,
            parse_constant=reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SyncError("invalid strict JSON") from exc
    return value, hashlib.sha256(data).hexdigest()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def canonical_root(path: Path, expected: Path) -> None:
    if path != expected or path.resolve(strict=True) != expected or path.is_symlink() or not path.is_dir():
        raise SyncError("runtime root drift")


def checked_parent(path: Path, root: Path) -> None:
    if path.parent.resolve(strict=True) != path.parent or path.parent.is_symlink() or not path.parent.is_dir():
        raise SyncError("target parent drift")
    path.parent.relative_to(root)


def inventory(root: Path) -> dict[str, list[Any]]:
    result: dict[str, list[Any]] = {}
    for base, directories, files in os.walk(root, followlinks=False):
        directories[:] = sorted(name for name in directories if name != "__pycache__")
        for name in sorted(files):
            path = Path(base) / name
            relative = path.relative_to(root).as_posix()
            if "__pycache__" in Path(relative).parts or relative.endswith(".pyc"):
                continue
            info = os.lstat(path)
            if stat.S_ISLNK(info.st_mode):
                result[relative] = ["symlink:" + os.readlink(path), stat.S_IMODE(info.st_mode)]
            elif stat.S_ISREG(info.st_mode):
                result[relative] = [sha(path), stat.S_IMODE(info.st_mode)]
            else:
                result[relative] = ["special", stat.S_IMODE(info.st_mode)]
    return result


def other_boundary_digest() -> str:
    portable = inventory(PORTABLE)
    live = inventory(LIVE)
    rows = [
        [relative, live.get(relative), portable.get(relative)]
        for relative in sorted((set(portable) | set(live)) - EXPECTED)
    ]
    return hashlib.sha256(canonical(rows)).hexdigest()


def real14_digest() -> str:
    rows = []
    for relative in sorted(REAL14):
        path = PROJECT / relative
        rows.append([relative, sha(path), stat.S_IMODE(path.stat().st_mode)])
    return hashlib.sha256(canonical(rows)).hexdigest()


def tree_digest(root: Path) -> str:
    rows = []
    for base, directories, files in os.walk(root, followlinks=False):
        directories.sort()
        files.sort()
        for name in files:
            path = Path(base) / name
            relative = path.relative_to(root).as_posix()
            info = os.lstat(path)
            value = "symlink:" + os.readlink(path) if stat.S_ISLNK(info.st_mode) else sha(path)
            rows.append([relative, value, stat.S_IMODE(info.st_mode)])
    return hashlib.sha256(canonical(rows)).hexdigest()


def preflight(proposal: dict[str, Any]) -> list[dict[str, Any]]:
    if proposal.get("schema_version") != PROPOSAL_SCHEMA or proposal.get("mutation_authority") is not False:
        raise SyncError("proposal schema or authority mismatch")
    canonical_root(PORTABLE, PORTABLE)
    canonical_root(LIVE, LIVE)
    if sha(Path(__file__).resolve()) != proposal["apply_entry"]["sha256"]:
        raise SyncError("apply entry hash drift")
    rows = proposal.get("targets")
    if not isinstance(rows, list) or len(rows) != 9 or {row.get("relative_target") for row in rows} != EXPECTED:
        raise SyncError("exact target set drift")
    for row in rows:
        if set(row) != {
            "relative_target", "portable_source", "portable_sha256",
            "portable_mode", "live_target", "live_pre_sha256",
            "live_pre_mode", "apply_semantics",
        }:
            raise SyncError("target fields drift")
        relative = row["relative_target"]
        source = PORTABLE / relative
        target = LIVE / relative
        if Path(row["portable_source"]) != source or Path(row["live_target"]) != target:
            raise SyncError("target identity drift")
        checked_parent(source, PORTABLE)
        checked_parent(target, LIVE)
        if source.is_symlink() or not source.is_file() or sha(source) != row["portable_sha256"]:
            raise SyncError("Portable source drift")
        if stat.S_IMODE(source.stat().st_mode) != row["portable_mode"]:
            raise SyncError("Portable source mode drift")
        if row["live_pre_sha256"] == "missing":
            if target.exists() or target.is_symlink() or row["live_pre_mode"] is not None or row["apply_semantics"] != "no-overwrite-create":
                raise SyncError("Live absence drift")
        else:
            if target.is_symlink() or not target.is_file() or sha(target) != row["live_pre_sha256"]:
                raise SyncError("Live prehash drift")
            if stat.S_IMODE(target.stat().st_mode) != row["live_pre_mode"] or row["apply_semantics"] != "atomic-replace-with-preimage":
                raise SyncError("Live mode or semantics drift")
    target_view = [
        {
            "live_target": row["live_target"],
            "live_pre_sha256": row["live_pre_sha256"],
            "live_pre_mode": row["live_pre_mode"],
        }
        for row in rows
    ]
    if hashlib.sha256(canonical(target_view)).hexdigest() != proposal["digests"]["target_set_digest"]:
        raise SyncError("target-set digest drift")
    if hashlib.sha256(canonical(rows)).hexdigest() != proposal["digests"]["apply_digest"]:
        raise SyncError("apply digest drift")
    for evidence in proposal["source_evidence"].values():
        evidence_path = Path(evidence["path"])
        if evidence_path.is_symlink() or not evidence_path.is_file() or sha(evidence_path) != evidence["sha256"]:
            raise SyncError("source evidence drift")
    protected = proposal["protected_state"]
    if sha(RUNTIME_VERSION) != protected["runtime_version_sha256"] or sha(GLOBAL_QUEUE) != protected["global_queue_sha256"]:
        raise SyncError("protected file drift")
    if real14_digest() != protected["real14_manifest_digest"]:
        raise SyncError("real Manifest drift")
    if tree_digest(PROJECT / "输出/资产包工作区/Current") != protected["current_tree_digest"]:
        raise SyncError("Current drift")
    if other_boundary_digest() != protected["other_live_boundary_digest"]:
        raise SyncError("other Live boundary drift")
    closure = {
        "portable_receipt_sha256": proposal["source_evidence"]["portable_receipt"]["sha256"],
        "next_boundary_sha256": proposal["source_evidence"]["next_boundary"]["sha256"],
        "apply_entry_sha256": proposal["apply_entry"]["sha256"],
        "live_preflight_digest": proposal["digests"]["live_preflight_digest"],
        "other_live_boundary_digest": protected["other_live_boundary_digest"],
        "runtime_version_sha256": protected["runtime_version_sha256"],
        "global_queue_sha256": protected["global_queue_sha256"],
        "real14_manifest_digest": protected["real14_manifest_digest"],
        "current_tree_digest": protected["current_tree_digest"],
    }
    if hashlib.sha256(canonical(closure)).hexdigest() != proposal["digests"]["closure_digest"]:
        raise SyncError("closure digest drift")
    plan = {
        "target_set_digest": proposal["digests"]["target_set_digest"],
        "apply_digest": proposal["digests"]["apply_digest"],
        "closure_digest": proposal["digests"]["closure_digest"],
        "dependency_order": proposal["dependency_order"],
        "rollback": "restore5-remove4",
        "postgates": proposal["postgates"],
        "home_platform_permission_required": True,
        "authorized": False,
    }
    if hashlib.sha256(canonical(plan)).hexdigest() != proposal["digests"]["plan_digest"]:
        raise SyncError("plan digest drift")
    return rows


def publish_create(target: Path, data: bytes, mode: int) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix="." + target.name + ".", dir=target.parent)
    try:
        os.write(descriptor, data)
        os.fchmod(descriptor, mode)
        os.fsync(descriptor)
        os.close(descriptor)
        descriptor = -1
        os.link(temporary, target, follow_symlinks=False)
        os.unlink(temporary)
        directory = os.open(target.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if descriptor >= 0:
            os.close(descriptor)
        if os.path.exists(temporary):
            os.unlink(temporary)


def publish_replace(target: Path, data: bytes, mode: int) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix="." + target.name + ".", dir=target.parent)
    try:
        os.write(descriptor, data)
        os.fchmod(descriptor, mode)
        os.fsync(descriptor)
        os.close(descriptor)
        descriptor = -1
        os.replace(temporary, target)
        directory = os.open(target.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if descriptor >= 0:
            os.close(descriptor)
        if os.path.exists(temporary):
            os.unlink(temporary)


def apply(proposal_path: Path, authorization_path: Path, receipt_path: Path) -> dict[str, Any]:
    proposal, proposal_sha = read_json(proposal_path)
    rows = preflight(proposal)
    authorization, authorization_sha = read_json(authorization_path, private=True)
    expected_authorization = {
        "schema_version": AUTH_SCHEMA,
        "approved": True,
        "action_class": "A2",
        "proposal_sha256": proposal_sha,
        "target_set_digest": proposal["digests"]["target_set_digest"],
        "apply_digest": proposal["digests"]["apply_digest"],
        "closure_digest": proposal["digests"]["closure_digest"],
        "plan_digest": proposal["digests"]["plan_digest"],
        "home_platform_permission_independent": True,
        "live_only": True,
        "receipt_realpath": str(receipt_path),
    }
    if authorization != expected_authorization:
        raise SyncError("authorization drift")
    if not receipt_path.is_absolute() or receipt_path.exists() or receipt_path.is_symlink():
        raise SyncError("receipt must be a new absolute path")
    preimages: dict[Path, tuple[bytes, int]] = {}
    posthashes = {Path(row["live_target"]): row["portable_sha256"] for row in rows}
    created: list[Path] = []
    replaced: list[Path] = []
    receipt_created = False
    try:
        for row in rows:
            source = Path(row["portable_source"])
            target = Path(row["live_target"])
            data = source.read_bytes()
            mode = row["portable_mode"]
            if row["apply_semantics"] == "no-overwrite-create":
                created.append(target)
                publish_create(target, data, mode)
            else:
                preimages[target] = (target.read_bytes(), stat.S_IMODE(target.stat().st_mode))
                replaced.append(target)
                publish_replace(target, data, mode)
        for row in rows:
            target = Path(row["live_target"])
            if target.is_symlink() or not target.is_file() or sha(target) != row["portable_sha256"]:
                raise SyncError("posthash parity failure")
        if other_boundary_digest() != proposal["protected_state"]["other_live_boundary_digest"]:
            raise SyncError("other Live boundary changed")
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "status": "LIVE_SYNC_APPLIED_AWAITING_POST_GATES",
            "proposal_sha256": proposal_sha,
            "authorization_sha256": authorization_sha,
            "target_count": 9,
            "created_count": 4,
            "replaced_count": 5,
            "rollback_used": False,
            "posthash_parity": True,
            "live_mutated": True,
            "current_mutated": False,
            "queue_mutated": False,
            "manifest_mutated": False,
            "runtime_version_mutated": False,
        }
        descriptor = os.open(receipt_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        receipt_created = True
        try:
            os.write(descriptor, json.dumps(receipt, ensure_ascii=False, indent=2).encode("utf-8") + b"\n")
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except BaseException as original:
        failures = []
        if receipt_created and receipt_path.is_file() and not receipt_path.is_symlink():
            receipt_path.unlink()
        for target in reversed(replaced):
            data, mode = preimages[target]
            try:
                prehash = hashlib.sha256(data).hexdigest()
                if target.is_file() and not target.is_symlink() and sha(target) == prehash:
                    continue
                if target.is_symlink() or not target.is_file() or sha(target) != posthashes[target]:
                    failures.append((str(target), "identity-drift"))
                    continue
                publish_replace(target, data, mode)
            except BaseException as exc:
                failures.append((str(target), type(exc).__name__))
        for target in reversed(created):
            try:
                if not target.exists() and not target.is_symlink():
                    continue
                expected = sha(PORTABLE / target.relative_to(LIVE))
                if target.is_symlink() or not target.is_file() or sha(target) != expected:
                    failures.append((str(target), "identity-drift"))
                    continue
                target.unlink()
                directory = os.open(target.parent, os.O_RDONLY)
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
            except BaseException as exc:
                failures.append((str(target), type(exc).__name__))
        if failures:
            raise SyncError("compensation blocked: " + json.dumps(failures, sort_keys=True)) from original
        raise
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("preflight")
    inspect.add_argument("--proposal", type=Path, required=True)
    execute = commands.add_parser("apply")
    execute.add_argument("--proposal", type=Path, required=True)
    execute.add_argument("--authorization", type=Path, required=True)
    execute.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "preflight":
            proposal, proposal_sha = read_json(args.proposal.resolve(strict=True))
            rows = preflight(proposal)
            result = {"status": "ready", "proposal_sha256": proposal_sha, "target_count": len(rows), "mutation_performed": False}
        else:
            result = apply(
                args.proposal.resolve(strict=True),
                args.authorization.resolve(strict=True),
                args.receipt,
            )
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "blocked", "error_class": type(exc).__name__}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
