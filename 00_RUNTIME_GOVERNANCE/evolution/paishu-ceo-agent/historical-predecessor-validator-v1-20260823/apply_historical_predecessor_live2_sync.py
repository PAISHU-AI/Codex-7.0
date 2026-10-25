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


PROPOSAL_SCHEMA = "paishu-rule-governor/historical-predecessor-live-sync-proposal-v2"
AUTH_SCHEMA = "paishu-rule-governor/historical-predecessor-live-sync-authorization-v1"
RECEIPT_SCHEMA = "paishu-rule-governor/historical-predecessor-live-sync-receipt-v1"
PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent"
LIVE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent")
CURRENT = PROJECT / "输出/资产包工作区/Current"
EXPECTED = {
    "tests/test_historical_predecessor_validator.py",
    "scripts/task_queue.py",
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


class Live2Error(RuntimeError):
    pass


def pairs(rows: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in rows:
        if key in result:
            raise Live2Error("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(value: str) -> None:
    raise Live2Error("non-finite JSON")


def strict_json(path: Path, *, private: bool = False) -> tuple[Any, str]:
    if not path.is_absolute() or path.is_symlink() or not path.is_file() or path.resolve(strict=True) != path:
        raise Live2Error("JSON path is not canonical regular file")
    if private and stat.S_IMODE(path.stat().st_mode) != 0o600:
        raise Live2Error("authorization mode must be 0600")
    data = path.read_bytes()
    try:
        value = json.loads(
            data.decode("utf-8"), object_pairs_hook=pairs,
            parse_constant=reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise Live2Error("invalid strict JSON") from exc
    return value, hashlib.sha256(data).hexdigest()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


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
            value = "symlink:" + os.readlink(path) if stat.S_ISLNK(info.st_mode) else sha(path)
            result[relative] = [value, stat.S_IMODE(info.st_mode)]
    return result


def other_live_digest() -> str:
    portable = inventory(PORTABLE)
    live = inventory(LIVE)
    rows = [
        [relative, live.get(relative), portable.get(relative)]
        for relative in sorted((set(portable) | set(live)) - EXPECTED)
    ]
    return hashlib.sha256(canonical(rows)).hexdigest()


def tree_digest(root: Path) -> str:
    rows = []
    for base, directories, files in os.walk(root, followlinks=False):
        directories.sort()
        files.sort()
        for name in files:
            path = Path(base) / name
            info = os.lstat(path)
            value = "symlink:" + os.readlink(path) if stat.S_ISLNK(info.st_mode) else sha(path)
            rows.append([path.relative_to(root).as_posix(), value, stat.S_IMODE(info.st_mode)])
    return hashlib.sha256(canonical(rows)).hexdigest()


def real14_digest() -> str:
    rows = []
    for relative in sorted(REAL14):
        path = PROJECT / relative
        rows.append([relative, sha(path), stat.S_IMODE(path.stat().st_mode)])
    return hashlib.sha256(canonical(rows)).hexdigest()


def checked_parent(path: Path, root: Path) -> None:
    if path.parent.is_symlink() or not path.parent.is_dir() or path.parent.resolve(strict=True) != path.parent:
        raise Live2Error("parent drift")
    path.parent.relative_to(root)


def preflight(proposal: dict[str, Any]) -> list[dict[str, Any]]:
    if proposal.get("schema_version") != PROPOSAL_SCHEMA or proposal.get("mutation_authority") is not False:
        raise Live2Error("proposal schema or authority drift")
    if sha(Path(__file__).resolve()) != proposal["apply_entry"]["sha256"]:
        raise Live2Error("apply entry drift")
    rows = proposal.get("targets")
    if not isinstance(rows, list) or len(rows) != 2 or {row.get("relative_target") for row in rows} != EXPECTED:
        raise Live2Error("target set drift")
    for row in rows:
        source = PORTABLE / row["relative_target"]
        target = LIVE / row["relative_target"]
        if Path(row["portable_source"]) != source or Path(row["live_target"]) != target:
            raise Live2Error("fixed path drift")
        checked_parent(source, PORTABLE)
        checked_parent(target, LIVE)
        if source.is_symlink() or not source.is_file() or sha(source) != row["portable_sha256"]:
            raise Live2Error("Portable source drift")
        if stat.S_IMODE(source.stat().st_mode) != row["portable_mode"]:
            raise Live2Error("Portable source mode drift")
        if row["live_pre_sha256"] == "missing":
            if target.exists() or target.is_symlink() or row["live_pre_mode"] is not None or row["apply_semantics"] != "no-overwrite-create":
                raise Live2Error("Live absence drift")
        elif (
            target.is_symlink() or not target.is_file()
            or sha(target) != row["live_pre_sha256"]
            or stat.S_IMODE(target.stat().st_mode) != row["live_pre_mode"]
            or row["apply_semantics"] != "atomic-replace-with-preimage"
        ):
            raise Live2Error("Live preimage drift")
    target_view = [
        {"live_target": row["live_target"], "live_pre_sha256": row["live_pre_sha256"]}
        for row in rows
    ]
    if hashlib.sha256(canonical(target_view)).hexdigest() != proposal["digests"]["target_set_digest"]:
        raise Live2Error("target digest drift")
    if hashlib.sha256(canonical(rows)).hexdigest() != proposal["digests"]["apply_digest"]:
        raise Live2Error("apply digest drift")
    original = proposal["source_proposal"]
    source_path = Path(original["path"])
    if source_path.is_symlink() or not source_path.is_file() or sha(source_path) != original["sha256"]:
        raise Live2Error("source proposal drift")
    protected = proposal["protected_state"]
    for field in ("queue", "runtime_version", "finding_snapshot"):
        path, expected = protected[field]
        target = Path(path)
        if target.is_symlink() or not target.is_file() or sha(target) != expected:
            raise Live2Error("protected file drift")
    if real14_digest() != protected["real14_manifest_digest"]:
        raise Live2Error("real Manifest drift")
    if tree_digest(CURRENT) != protected["current_tree_digest"]:
        raise Live2Error("Current drift")
    if other_live_digest() != protected["other_live_boundary_digest"]:
        raise Live2Error("other Live boundary drift")
    closure = {
        "source_proposal_sha256": original["sha256"],
        "apply_entry_sha256": proposal["apply_entry"]["sha256"],
        "queue_sha256": protected["queue"][1],
        "runtime_version_sha256": protected["runtime_version"][1],
        "finding_snapshot_sha256": protected["finding_snapshot"][1],
        "real14_manifest_digest": protected["real14_manifest_digest"],
        "current_tree_digest": protected["current_tree_digest"],
        "other_live_boundary_digest": protected["other_live_boundary_digest"],
    }
    if hashlib.sha256(canonical(closure)).hexdigest() != proposal["digests"]["closure_digest"]:
        raise Live2Error("closure digest drift")
    plan = {
        "target_set_digest": proposal["digests"]["target_set_digest"],
        "apply_digest": proposal["digests"]["apply_digest"],
        "closure_digest": proposal["digests"]["closure_digest"],
        "dependency_order": proposal["dependency_order"],
        "rollback": "restore1-remove1",
        "home_platform_permission_required": True,
        "authorized": False,
    }
    if hashlib.sha256(canonical(plan)).hexdigest() != proposal["digests"]["plan_digest"]:
        raise Live2Error("plan digest drift")
    return rows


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


def apply(proposal_path: Path, authorization_path: Path, receipt_path: Path) -> dict[str, Any]:
    proposal, proposal_sha = strict_json(proposal_path)
    rows = preflight(proposal)
    authorization, authorization_sha = strict_json(authorization_path, private=True)
    expected_auth = {
        "schema_version": AUTH_SCHEMA,
        "approved": True,
        "action_class": "A2",
        "proposal_sha256": proposal_sha,
        "apply_entry_sha256": proposal["apply_entry"]["sha256"],
        "target_set_digest": proposal["digests"]["target_set_digest"],
        "apply_digest": proposal["digests"]["apply_digest"],
        "closure_digest": proposal["digests"]["closure_digest"],
        "plan_digest": proposal["digests"]["plan_digest"],
        "home_platform_permission_independent": True,
        "live_only": True,
        "receipt_realpath": str(receipt_path),
    }
    if authorization != expected_auth:
        raise Live2Error("authorization drift")
    if not receipt_path.is_absolute() or receipt_path.exists() or receipt_path.is_symlink():
        raise Live2Error("receipt must be a new absolute path")
    preimage: tuple[bytes, int] | None = None
    created: Path | None = None
    replaced: Path | None = None
    receipt_created = False
    posthashes = {Path(row["live_target"]): row["portable_sha256"] for row in rows}
    try:
        for row in rows:
            source = Path(row["portable_source"])
            target = Path(row["live_target"])
            if row["apply_semantics"] == "no-overwrite-create":
                created = target
                publish_create(target, source.read_bytes(), row["portable_mode"])
            else:
                preimage = (target.read_bytes(), stat.S_IMODE(target.stat().st_mode))
                replaced = target
                publish_replace(target, source.read_bytes(), row["portable_mode"])
        for target, expected in posthashes.items():
            if target.is_symlink() or not target.is_file() or sha(target) != expected:
                raise Live2Error("posthash parity failure")
        if other_live_digest() != proposal["protected_state"]["other_live_boundary_digest"]:
            raise Live2Error("other Live boundary changed")
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "status": "LIVE2_SYNC_APPLIED_AWAITING_POST_GATES",
            "proposal_sha256": proposal_sha,
            "authorization_sha256": authorization_sha,
            "target_count": 2,
            "created_count": 1,
            "replaced_count": 1,
            "rollback_used": False,
            "posthash_parity": True,
            "live_mutated": True,
            "queue_mutated": False,
            "manifest_mutated": False,
            "current_mutated": False,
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
        if replaced is not None and preimage is not None:
            try:
                data, mode = preimage
                old_hash = hashlib.sha256(data).hexdigest()
                if replaced.is_file() and not replaced.is_symlink() and sha(replaced) == old_hash:
                    pass
                elif replaced.is_file() and not replaced.is_symlink() and sha(replaced) == posthashes[replaced]:
                    publish_replace(replaced, data, mode)
                else:
                    failures.append([str(replaced), "identity-drift"])
            except BaseException as exc:
                failures.append([str(replaced), type(exc).__name__])
        if created is not None:
            try:
                if created.exists() or created.is_symlink():
                    if created.is_symlink() or not created.is_file() or sha(created) != posthashes[created]:
                        failures.append([str(created), "identity-drift"])
                    else:
                        created.unlink()
            except BaseException as exc:
                failures.append([str(created), type(exc).__name__])
        if failures:
            raise Live2Error("compensation blocked: " + json.dumps(failures, sort_keys=True)) from original
        raise
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("preflight", "dry-run"):
        sub = commands.add_parser(command)
        sub.add_argument("--proposal", type=Path, required=True)
    execute = commands.add_parser("apply")
    execute.add_argument("--proposal", type=Path, required=True)
    execute.add_argument("--authorization", type=Path, required=True)
    execute.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command in {"preflight", "dry-run"}:
            proposal, proposal_sha = strict_json(args.proposal.resolve(strict=True))
            rows = preflight(proposal)
            result = {
                "status": "ready" if args.command == "preflight" else "DRY_RUN_READY",
                "proposal_sha256": proposal_sha,
                "target_count": len(rows),
                "mutation_performed": False,
            }
        else:
            result = apply(
                args.proposal.resolve(strict=True),
                args.authorization.resolve(strict=True),
                args.receipt,
            )
        print(json.dumps(result, sort_keys=True))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "blocked", "error_class": type(exc).__name__}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
