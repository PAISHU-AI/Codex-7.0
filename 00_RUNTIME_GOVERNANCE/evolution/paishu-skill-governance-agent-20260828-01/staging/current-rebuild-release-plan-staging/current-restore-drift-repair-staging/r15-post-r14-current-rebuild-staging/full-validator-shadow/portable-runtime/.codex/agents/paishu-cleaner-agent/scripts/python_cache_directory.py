from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import uuid
from pathlib import Path
from typing import Callable, Iterable, Mapping


PYC_RE = re.compile(r"^(?P<stem>.+)\.(?P<tag>cpython-\d+)(?:\.opt-\d+)?\.pyc$")
SCHEMA = "paishu-cleaner/python-cache-item-plan-v1"


class PythonCacheSafetyError(RuntimeError):
    pass


def _canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _manifest(path: Path) -> tuple[list[dict[str, object]], str]:
    rows: list[dict[str, object]] = []
    root_stat = os.lstat(path)
    if not stat.S_ISDIR(root_stat.st_mode) or stat.S_ISLNK(root_stat.st_mode):
        raise PythonCacheSafetyError("target_not_plain_directory")
    rows.append({"relative": ".", "dev": root_stat.st_dev, "ino": root_stat.st_ino,
                 "mode": stat.S_IFMT(root_stat.st_mode), "nlink": root_stat.st_nlink})
    for base, directories, files in os.walk(path, topdown=True, followlinks=False):
        base_path = Path(base)
        for name in sorted(directories):
            child = base_path / name
            info = os.lstat(child)
            if stat.S_ISLNK(info.st_mode):
                raise PythonCacheSafetyError("symlink_in_tree")
            if not stat.S_ISDIR(info.st_mode):
                raise PythonCacheSafetyError("special_entry_in_tree")
            rows.append({"relative": str(child.relative_to(path)), "dev": info.st_dev,
                         "ino": info.st_ino, "mode": stat.S_IFMT(info.st_mode), "nlink": info.st_nlink})
        for name in sorted(files):
            child = base_path / name
            info = os.lstat(child)
            if stat.S_ISLNK(info.st_mode):
                raise PythonCacheSafetyError("symlink_in_tree")
            if not stat.S_ISREG(info.st_mode):
                raise PythonCacheSafetyError("special_entry_in_tree")
            if info.st_nlink != 1:
                raise PythonCacheSafetyError("hardlink_in_tree")
            rows.append({"relative": str(child.relative_to(path)), "dev": info.st_dev,
                         "ino": info.st_ino, "mode": stat.S_IFMT(info.st_mode),
                         "nlink": info.st_nlink, "size": info.st_size,
                         "sha256": _sha256_file(child)})
    return rows, hashlib.sha256(_canonical(rows)).hexdigest()


def inspect_cache(
    target: str,
    *,
    supported_tags: Iterable[str],
    open_checker: Callable[[str], Mapping[str, str]],
    explicit_regeneration: Mapping[str, str] | None = None,
) -> dict[str, object]:
    path = Path(target).absolute()
    if path.name != "__pycache__":
        raise PythonCacheSafetyError("target_name_not_pycache")
    rows, tree_sha = _manifest(path)
    tags = set(supported_tags)
    sources: list[dict[str, str]] = []
    pyc_rows = [row for row in rows if row["relative"] != "."]
    if not pyc_rows:
        raise PythonCacheSafetyError("empty_cache")
    for row in pyc_rows:
        relative = str(row["relative"])
        if "/" in relative:
            raise PythonCacheSafetyError("nested_cache_entry_unknown")
        match = PYC_RE.match(relative)
        if not match:
            raise PythonCacheSafetyError("unknown_cache_entry")
        source = path.parent / f"{match.group('stem')}.py"
        proof = (explicit_regeneration or {}).get(relative)
        if match.group("tag") not in tags and not proof:
            raise PythonCacheSafetyError("unsupported_cache_tag")
        if source.is_symlink() or not source.is_file():
            if not proof:
                raise PythonCacheSafetyError("direct_source_missing")
            sources.append({"pyc": relative, "proof": proof, "cache_tag": match.group("tag")})
            continue
        source_stat = os.lstat(source)
        if not stat.S_ISREG(source_stat.st_mode) or source_stat.st_nlink != 1:
            raise PythonCacheSafetyError("source_not_plain_single_link")
        sources.append({"pyc": relative, "source": str(source),
                        "source_sha256": _sha256_file(source), "cache_tag": match.group("tag")})
    for row in rows:
        check_path = str(path if row["relative"] == "." else path / str(row["relative"]))
        if open_checker(check_path).get("status") != "closed":
            raise PythonCacheSafetyError("open_entry")
    root = rows[0]
    item_id = hashlib.sha256(_canonical({"path": str(path), "dev": root["dev"], "ino": root["ino"]})).hexdigest()[:24]
    plan = {
        "schema": SCHEMA,
        "item_id": f"python-cache-{item_id}",
        "target": str(path),
        "priority": "P1",
        "priority_justification": "verified regenerable Python bytecode cache; exact per-item review required",
        "tree_sha256": tree_sha,
        "root_dev": root["dev"],
        "root_ino": root["ino"],
        "manifest": rows,
        "source_bindings": sources,
        "mutation_authority": False,
        "batch_authority": False,
    }
    plan["plan_sha256"] = hashlib.sha256(_canonical(plan)).hexdigest()
    return plan


def apply_exact(
    plan: Mapping[str, object],
    approval: Mapping[str, object],
    *,
    mutation_authority: bool,
    replayed_receipt_ids: set[str],
    open_checker: Callable[[str], Mapping[str, str]],
    unlink_hook: Callable[[Path], None] | None = None,
    after_rename_hook: Callable[[Path, Path], None] | None = None,
) -> dict[str, object]:
    if not mutation_authority:
        raise PythonCacheSafetyError("mutation_authority_required")
    expected = {"item_id": plan.get("item_id"), "plan_sha256": plan.get("plan_sha256"),
                "target": plan.get("target"), "approved": True}
    if any(approval.get(key) != value for key, value in expected.items()):
        raise PythonCacheSafetyError("exact_item_approval_mismatch")
    receipt_id = str(approval.get("receipt_id", ""))
    if not receipt_id or receipt_id in replayed_receipt_ids:
        raise PythonCacheSafetyError("receipt_replay_or_missing")
    target = Path(str(plan["target"]))
    rows, tree_sha = _manifest(target)
    if tree_sha != plan.get("tree_sha256") or rows[0]["dev"] != plan.get("root_dev") or rows[0]["ino"] != plan.get("root_ino"):
        raise PythonCacheSafetyError("pre_rename_tree_drift")
    for row in rows:
        current = target if row["relative"] == "." else target / str(row["relative"])
        if open_checker(str(current)).get("status") != "closed":
            raise PythonCacheSafetyError("open_entry")
    quarantine = target.parent / f".paishu-cleaner-python-cache-txn-{uuid.uuid4().hex}"
    os.rename(target, quarantine)
    deleted: list[str] = []
    def restore(reason: str) -> dict[str, object]:
        if target.exists() or target.is_symlink():
            return {"schema": "paishu-cleaner/python-cache-receipt-v1", "receipt_id": receipt_id,
                    "status": "blocked", "reason": reason + ":restore_conflict",
                    "quarantine_path": str(quarantine), "deleted": deleted}
        os.rename(quarantine, target)
        return {"schema": "paishu-cleaner/python-cache-receipt-v1", "receipt_id": receipt_id,
                "status": "blocked", "reason": reason + ":restored",
                "quarantine_path": None, "deleted": deleted}
    try:
        if after_rename_hook:
            after_rename_hook(target, quarantine)
        moved_rows, moved_sha = _manifest(quarantine)
        if moved_sha != plan.get("tree_sha256") or moved_rows[0]["ino"] != plan.get("root_ino"):
            return restore("post_rename_tree_drift")
        remover = unlink_hook or (lambda entry: entry.unlink())
        expected_rows = {
            str(row["relative"]): row for row in moved_rows if row["relative"] != "."
        }
        files = [quarantine / relative for relative in expected_rows]
        for entry in sorted(files, key=lambda p: len(p.parts), reverse=True):
            relative = str(entry.relative_to(quarantine))
            expected_row = expected_rows[relative]
            current = os.lstat(entry)
            if (
                current.st_dev != expected_row["dev"]
                or current.st_ino != expected_row["ino"]
                or stat.S_IFMT(current.st_mode) != expected_row["mode"]
                or current.st_nlink != expected_row["nlink"]
            ):
                raise PythonCacheSafetyError("pre_unlink_entry_binding_drift")
            if entry.is_dir():
                entry.rmdir()
            else:
                if current.st_size != expected_row["size"] or _sha256_file(entry) != expected_row["sha256"]:
                    raise PythonCacheSafetyError("pre_unlink_entry_content_drift")
                remover(entry)
                deleted.append(str(entry.relative_to(quarantine)))
        quarantine.rmdir()
        replayed_receipt_ids.add(receipt_id)
        return {"schema": "paishu-cleaner/python-cache-receipt-v1", "receipt_id": receipt_id,
                "status": "succeeded", "reason": "quarantine_verified_recursive_unlink",
                "quarantine_path": None, "deleted": deleted, "item_id": plan["item_id"],
                "plan_sha256": plan["plan_sha256"]}
    except Exception as exc:
        if quarantine.exists():
            if deleted:
                return {"schema": "paishu-cleaner/python-cache-receipt-v1", "receipt_id": receipt_id,
                        "status": "blocked", "reason": f"partial_failure:{type(exc).__name__}",
                        "quarantine_path": str(quarantine), "deleted": deleted}
            return restore(f"unlink_failure:{type(exc).__name__}")
        return {"schema": "paishu-cleaner/python-cache-receipt-v1", "receipt_id": receipt_id,
                "status": "blocked", "reason": f"transaction_failure:{type(exc).__name__}",
                "quarantine_path": None, "deleted": deleted}
