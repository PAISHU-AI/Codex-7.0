#!/usr/bin/env python3
"""Plan-owned multi-file transaction with full rollback; never self-authorizes."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import sys
from pathlib import Path, PurePosixPath

PLAN_SCHEMA = "paishu-skill-health/fresh-plan-v1"
AUTH_SCHEMA = "paishu-skill-health/fresh-authorization-v1"


class TransactionError(RuntimeError):
    pass


def digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def mode(path: Path) -> int:
    return stat.S_IMODE(os.lstat(path).st_mode)


def reject_symlink_components(path: Path) -> None:
    text = os.path.abspath(path)
    if text == "/var" or text.startswith("/var/"):
        text = "/private" + text
    elif text == "/tmp" or text.startswith("/tmp/"):
        text = "/private" + text
    absolute = Path(text)
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current /= part
        try:
            current_mode = os.lstat(current).st_mode
        except FileNotFoundError:
            return
        if stat.S_ISLNK(current_mode):
            raise TransactionError("symlink component rejected")


def safe_rel(value: str) -> Path:
    rel = PurePosixPath(value)
    if rel.is_absolute() or not rel.parts or any(part in {"", ".", ".."} for part in rel.parts):
        raise TransactionError("unsafe relative path")
    return Path(*rel.parts)


def under(root: Path, relative: str, *, exists: bool = True) -> Path:
    reject_symlink_components(root)
    base = root.resolve(strict=True)
    path = root / safe_rel(relative)
    reject_symlink_components(path)
    resolved = path.resolve(strict=exists)
    try:
        resolved.relative_to(base)
    except ValueError as exc:
        raise TransactionError("path escape") from exc
    return resolved


def read_plan(path: Path) -> dict:
    reject_symlink_components(path)
    if path.is_symlink() or not path.is_file():
        raise TransactionError("plan type rejected")
    plan = json.loads(path.read_text(encoding="utf-8"))
    subject = dict(plan)
    embedded = subject.pop("plan_sha256", None)
    if plan.get("schema") != PLAN_SCHEMA or embedded != digest(canonical(subject)):
        raise TransactionError("plan digest rejected")
    if plan.get("mutation_authority") is not False or plan.get("approved") is not False or plan.get("apply_performed") is not False:
        raise TransactionError("plan authority rejected")
    if plan.get("target_set_sha256") != digest(canonical(plan.get("targets"))):
        raise TransactionError("target set digest rejected")
    return plan


def verify_file(path: Path, expected_hash: str, expected_mode: str, expected_realpath: str | None = None) -> None:
    reject_symlink_components(path)
    if path.is_symlink() or not path.is_file():
        raise TransactionError("target/source type rejected")
    if expected_realpath is not None and str(path.resolve(strict=True)) != expected_realpath:
        raise TransactionError("target realpath drift")
    if mode(path) != int(expected_mode, 8):
        raise TransactionError("file mode drift")
    if digest(path.read_bytes()) != expected_hash:
        raise TransactionError("file hash drift")


def preflight(plan: dict, packet_root: Path, project_root: Path) -> list[tuple[dict, Path, Path]]:
    prepared = []
    seen = set()
    for row in plan["targets"]:
        target_rel = row["target"]
        if target_rel in seen:
            raise TransactionError("duplicate target")
        seen.add(target_rel)
        target = under(project_root, target_rel)
        source = under(packet_root, row["source"])
        verify_file(target, row["pre_sha256"], row["mode"], row["target_realpath"])
        verify_file(source, row["post_sha256"], row["mode"])
        if target.parent.stat().st_dev != source.parent.stat().st_dev:
            raise TransactionError("cross-filesystem source rejected")
        prepared.append((row, target, source))
    if not prepared:
        raise TransactionError("empty transaction")
    return prepared


def validate_auth(path: Path, plan_path: Path, plan: dict, handler_path: Path, project_root: Path, confirmation: str) -> None:
    reject_symlink_components(path)
    if path.is_symlink() or not path.is_file() or mode(path) != 0o600:
        raise TransactionError("authorization must be exact mode 0600")
    expected_confirmation = "APPLY_FRESH_SKILL_HEALTH_" + plan["plan_sha256"].removeprefix("sha256:").upper()
    expected = {
        "schema": AUTH_SCHEMA, "approved": True, "apply": True,
        "plan_file_sha256": digest(plan_path.read_bytes()), "plan_sha256": plan["plan_sha256"],
        "handler_sha256": digest(handler_path.read_bytes()), "target_set_sha256": plan["target_set_sha256"],
        "targets": [row["target"] for row in plan["targets"]], "project_root_realpath": str(project_root.resolve(strict=True)),
        "confirmation": expected_confirmation, "mutation_authority": False,
    }
    if confirmation != expected_confirmation or json.loads(path.read_text(encoding="utf-8")) != expected:
        raise TransactionError("authorization binding rejected")


def write_stage(path: Path, data: bytes, file_mode: int) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), file_mode)
    try:
        offset = 0
        while offset < len(data):
            count = os.write(fd, data[offset:])
            if count <= 0:
                raise TransactionError("short stage write")
            offset += count
        os.fchmod(fd, file_mode)
        os.fsync(fd)
    finally:
        os.close(fd)


def apply_transaction(prepared: list[tuple[dict, Path, Path]], transaction_id: str, inject_after: int | None = None) -> None:
    staged: list[tuple[dict, Path, Path, Path]] = []
    committed: list[tuple[dict, Path, Path]] = []
    try:
        for index, (row, target, source) in enumerate(prepared):
            temp = target.parent / f".{target.name}.{transaction_id}.{index}.stage"
            rollback = target.parent / f".{target.name}.{transaction_id}.{index}.rollback"
            if temp.exists() or rollback.exists():
                raise TransactionError("transaction residue preexists")
            write_stage(temp, source.read_bytes(), int(row["mode"], 8))
            verify_file(temp, row["post_sha256"], row["mode"])
            staged.append((row, target, temp, rollback))
        for index, (row, target, temp, rollback) in enumerate(staged):
            os.replace(target, rollback)
            try:
                os.replace(temp, target)
                verify_file(target, row["post_sha256"], row["mode"], row["target_realpath"])
            except BaseException:
                if target.exists():
                    os.unlink(target)
                os.replace(rollback, target)
                raise
            committed.append((row, target, rollback))
            if inject_after is not None and index == inject_after:
                raise TransactionError("fault injection")
        for row, target, rollback in committed:
            os.unlink(rollback)
            verify_file(target, row["post_sha256"], row["mode"], row["target_realpath"])
        for parent in {target.parent for _, target, _ in committed}:
            fd = os.open(parent, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    except BaseException:
        for row, target, rollback in reversed(committed):
            if rollback.exists():
                if target.exists():
                    os.unlink(target)
                os.replace(rollback, target)
        for row, target, temp, rollback in staged:
            if temp.exists():
                os.unlink(temp)
            if rollback.exists():
                if target.exists():
                    os.unlink(target)
                os.replace(rollback, target)
        for row, target, source in prepared:
            verify_file(target, row["pre_sha256"], row["mode"], row["target_realpath"])
        raise


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--packet-root", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--authorization", type=Path)
    parser.add_argument("--confirmation")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    handler = Path(__file__).resolve(strict=True)
    try:
        plan = read_plan(args.plan)
        prepared = preflight(plan, args.packet_root.resolve(strict=True), args.project_root.resolve(strict=True))
        if not args.apply:
            print(json.dumps({"status": "ready", "mutation_performed": False, "target_count": len(prepared)}, sort_keys=True))
            return 0
        if args.authorization is None or args.confirmation is None:
            raise TransactionError("apply requires exact authorization")
        validate_auth(args.authorization, args.plan, plan, handler, args.project_root, args.confirmation)
        apply_transaction(prepared, plan["transaction_id"])
        print(json.dumps({"status": "applied", "mutation_performed": True, "target_count": len(prepared)}, sort_keys=True))
        return 0
    except TransactionError as exc:
        print(json.dumps({"status": "blocked", "error": str(exc), "mutation_performed": False}, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
