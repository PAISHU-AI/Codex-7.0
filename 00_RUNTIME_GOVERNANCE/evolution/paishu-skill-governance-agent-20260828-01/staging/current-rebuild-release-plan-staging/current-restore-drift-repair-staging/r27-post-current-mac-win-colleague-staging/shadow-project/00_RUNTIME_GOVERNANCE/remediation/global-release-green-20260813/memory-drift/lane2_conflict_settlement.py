#!/usr/bin/env python3
"""Lane 2 same-path conflict settlement helper.

Default mode is dry-run.  It consumes the post-nonconflict inventory, verifies
the eight current same-path conflicts, builds deterministic in-memory target
bytes, and emits only hashes/metadata.  It never writes candidate bodies to the
remediation directory.  Runtime mutation happens only with --apply and an
expected dry-run plan hash.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import tempfile
from difflib import SequenceMatcher
from pathlib import Path, PurePosixPath
from typing import Any


INVENTORY_SCHEMA = "paishu-ceo-agent/durable-memory-successor-inventory-v1"
PLAN_SCHEMA = "paishu-global-release/lane2-conflict-settlement-plan-v1"
RESULT_SCHEMA = "paishu-global-release/lane2-conflict-settlement-result-v1"
EXPECTED_CONFLICTS = {
    "MEMORY.md",
    "memory_summary.md",
    "raw_memories.md",
    "rollout_summaries/2026-07-22T09-07-03-Vprb-paishu_personal_ip_knowledge_base_vector_sync_wechat_bio.md",
    "rollout_summaries/2026-07-30T11-37-15-Q9Gt-tcl_excel_row_aligned_terms_and_video_tool_recommendation.md",
    "rollout_summaries/2026-08-10T05-08-03-9jQV-global_web_deck_pptx_html_editing_preference.md",
    "skills/html-editable-delivery/SKILL.md",
    "skills/paishu-content-file-design/SKILL.md",
}
SAFE_SUFFIXES = {".md"}
SECRET_PATTERNS = (
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(
        rb"(?i)(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret)"
        rb"\s*[:=]\s*['\"]?[A-Za-z0-9_./+\-=]{16,}"
    ),
    re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(rb"\bgh[opusr]_[A-Za-z0-9]{20,}\b"),
)
MAX_BYTES = 2 * 1024 * 1024


class ConflictSettlementError(RuntimeError):
    pass


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return "sha256:" + digest.hexdigest()


def safe_root(value: str, label: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise ConflictSettlementError(f"{label} must be absolute")
    resolved = path.resolve(strict=True)
    if resolved != path or not path.is_dir() or path.is_symlink():
        raise ConflictSettlementError(f"{label} must be a canonical non-symlink directory")
    return path


def safe_relative(value: str) -> str:
    pure = PurePosixPath(value)
    if (
        not value
        or pure.is_absolute()
        or value != pure.as_posix()
        or any(part in {"", ".", "..", ".git"} for part in pure.parts)
    ):
        raise ConflictSettlementError(f"unsafe relative path: {value!r}")
    if pure.suffix.casefold() not in SAFE_SUFFIXES:
        raise ConflictSettlementError(f"unsupported suffix: {value}")
    return value


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ConflictSettlementError(f"cannot load JSON: {path}") from exc


def validate_side(side: dict[str, Any], label: str) -> None:
    if set(side) != {"presence", "sha256", "mode", "size"}:
        raise ConflictSettlementError(f"{label} field set mismatch")
    if side["presence"] != "present":
        raise ConflictSettlementError(f"{label} must be present")
    if not isinstance(side["sha256"], str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", side["sha256"]):
        raise ConflictSettlementError(f"{label} invalid sha256")
    if not isinstance(side["mode"], str) or not re.fullmatch(r"0[0-7]{3}", side["mode"]):
        raise ConflictSettlementError(f"{label} invalid mode")
    if not isinstance(side["size"], int) or side["size"] < 0:
        raise ConflictSettlementError(f"{label} invalid size")


def load_inventory(path: Path) -> dict[str, Any]:
    data = load_json(path)
    required = {
        "schema_version",
        "portable_root",
        "live_root",
        "portable_count",
        "live_count",
        "portable_digest",
        "live_digest",
        "difference_count",
        "class_totals",
        "protected_count",
        "records",
    }
    if not isinstance(data, dict) or set(data) != required or data["schema_version"] != INVENTORY_SCHEMA:
        raise ConflictSettlementError("inventory schema mismatch")
    if data["class_totals"] != {"live_only": 0, "portable_only": 0, "same_path_conflict": 8}:
        raise ConflictSettlementError("inventory must be post-nonconflict conflict-only")
    actual_paths: set[str] = set()
    for row in data["records"]:
        if not isinstance(row, dict) or set(row) != {"relative_path", "kind", "portable", "live"}:
            raise ConflictSettlementError("inventory record field set mismatch")
        relative = safe_relative(row["relative_path"])
        if row["kind"] != "same_path_conflict":
            raise ConflictSettlementError(f"unexpected non-conflict record: {relative}")
        validate_side(row["portable"], relative + ".portable")
        validate_side(row["live"], relative + ".live")
        actual_paths.add(relative)
    if actual_paths != EXPECTED_CONFLICTS or data["difference_count"] != 8:
        raise ConflictSettlementError("conflict coverage mismatch")
    return data


def read_bound_file(path: Path, expected_sha: str, expected_size: int) -> bytes:
    if not path.is_file() or path.is_symlink():
        raise ConflictSettlementError(f"not a regular file: {path}")
    info = path.stat(follow_symlinks=False)
    if info.st_size != expected_size or info.st_size > MAX_BYTES:
        raise ConflictSettlementError(f"size drift or limit exceeded: {path}")
    payload = path.read_bytes()
    if sha256_bytes(payload) != expected_sha:
        raise ConflictSettlementError(f"hash drift: {path}")
    payload.decode("utf-8")
    if any(pattern.search(payload) for pattern in SECRET_PATTERNS):
        raise ConflictSettlementError(f"secret-pattern rejected: {path}")
    return payload


def is_line_subsequence(left: list[bytes], right: list[bytes]) -> bool:
    iterator = iter(right)
    return all(any(item == candidate for candidate in iterator) for item in left)


def line_union(left: list[bytes], right: list[bytes]) -> list[bytes]:
    matcher = SequenceMatcher(a=left, b=right, autojunk=False)
    output: list[bytes] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            output.extend(left[i1:i2])
        elif tag == "delete":
            output.extend(left[i1:i2])
        elif tag == "insert":
            output.extend(right[j1:j2])
        elif tag == "replace":
            output.extend(left[i1:i2])
            output.extend(right[j1:j2])
        else:
            raise ConflictSettlementError(f"unknown diff opcode: {tag}")
    return output


def parse_blocks(lines: list[bytes], heading_pattern: bytes) -> tuple[list[bytes], list[tuple[bytes, list[bytes]]]]:
    regex = re.compile(heading_pattern)
    headings: list[int] = [index for index, line in enumerate(lines) if regex.match(line.rstrip(b"\r\n"))]
    if not headings:
        raise ConflictSettlementError("structured block heading missing")
    preamble = lines[: headings[0]]
    blocks: list[tuple[bytes, list[bytes]]] = []
    for offset, start in enumerate(headings):
        end = headings[offset + 1] if offset + 1 < len(headings) else len(lines)
        match = regex.match(lines[start].rstrip(b"\r\n"))
        if match is None:
            raise ConflictSettlementError("heading match drift")
        blocks.append((match.group(1), lines[start:end]))
    if len({key for key, _ in blocks}) != len(blocks):
        raise ConflictSettlementError("duplicate structured block key")
    return preamble, blocks


def merge_keyed_blocks(portable_bytes: bytes, live_bytes: bytes, pattern: bytes) -> bytes:
    portable_lines = portable_bytes.splitlines(keepends=True)
    live_lines = live_bytes.splitlines(keepends=True)
    live_preamble, live_blocks = parse_blocks(live_lines, pattern)
    portable_preamble, portable_blocks = parse_blocks(portable_lines, pattern)
    portable_map = {key: block for key, block in portable_blocks}
    live_keys = [key for key, _ in live_blocks]
    output = live_preamble if live_preamble else portable_preamble
    for key, live_block in live_blocks:
        portable_block = portable_map.get(key)
        if portable_block is None:
            output.extend(live_block)
        elif portable_block == live_block:
            output.extend(live_block)
        else:
            output.extend(line_union(portable_block, live_block))
    for key, portable_block in portable_blocks:
        if key not in live_keys:
            output.extend(portable_block)
    merged = b"".join(output)
    if not merged.endswith(b"\n"):
        merged += b"\n"
    return merged


def select_rollout_archived_path(portable_bytes: bytes, live_bytes: bytes) -> bytes:
    portable_lines = portable_bytes.splitlines(keepends=True)
    live_lines = live_bytes.splitlines(keepends=True)
    if len(portable_lines) != len(live_lines):
        raise ConflictSettlementError("rollout line count mismatch")
    differences = [index for index, (left, right) in enumerate(zip(portable_lines, live_lines)) if left != right]
    if differences != [2]:
        raise ConflictSettlementError("rollout conflict is not the expected single metadata line")
    left = portable_lines[2]
    right = live_lines[2]
    if b"rollout_path: " not in left or b"/.codex/sessions/" not in left:
        raise ConflictSettlementError("portable rollout metadata is not session path")
    if b"rollout_path: " not in right or b"/.codex/archived_sessions/" not in right:
        raise ConflictSettlementError("live rollout metadata is not archived session path")
    return live_bytes


def frontmatter_name(payload: bytes) -> str:
    text = payload.decode("utf-8")
    lines = text.splitlines()
    if len(lines) < 3 or lines[0] != "---":
        raise ConflictSettlementError("frontmatter missing")
    for line in lines[1:20]:
        if line.startswith("name: "):
            return line.split(":", 1)[1].strip()
    raise ConflictSettlementError("frontmatter name missing")


def build_candidate(relative: str, portable_bytes: bytes, live_bytes: bytes) -> tuple[bytes, str]:
    if relative == "MEMORY.md":
        return (
            merge_keyed_blocks(portable_bytes, live_bytes, rb"^# Task Group:\s*(.+)$"),
            "task_group_keyed_union_preserve_live_order_and_portable_only_blocks",
        )
    if relative == "raw_memories.md":
        return (
            merge_keyed_blocks(portable_bytes, live_bytes, rb"^## Thread `([^`]+)`"),
            "thread_keyed_union_preserve_live_order_and_portable_only_blocks",
        )
    if relative == "memory_summary.md":
        return live_bytes, "select_live_generated_summary_after_only_side_files_settled"
    if relative.startswith("rollout_summaries/"):
        return select_rollout_archived_path(portable_bytes, live_bytes), "select_live_archived_rollout_path_metadata_only"
    if relative == "skills/paishu-content-file-design/SKILL.md":
        if not is_line_subsequence(portable_bytes.splitlines(keepends=True), live_bytes.splitlines(keepends=True)):
            raise ConflictSettlementError("paishu-content-file-design live is not a line superset")
        return live_bytes, "select_live_line_superset"
    if relative == "skills/html-editable-delivery/SKILL.md":
        if frontmatter_name(portable_bytes) != "html-editable-delivery" or frontmatter_name(live_bytes) != "html-editable-delivery":
            raise ConflictSettlementError("html-editable-delivery identity mismatch")
        return live_bytes, "select_live_active_memory_skill_variant_after_identity_check"
    raise ConflictSettlementError(f"no strategy for {relative}")


def target_sides(candidate: bytes, portable_bytes: bytes, live_bytes: bytes) -> list[str]:
    sides: list[str] = []
    if candidate != portable_bytes:
        sides.append("portable")
    if candidate != live_bytes:
        sides.append("live")
    return sides


def build_plan(inventory: dict[str, Any], inventory_path: Path) -> dict[str, Any]:
    portable_root = safe_root(inventory["portable_root"], "portable_root")
    live_root = safe_root(inventory["live_root"], "live_root")
    entries: list[dict[str, Any]] = []
    for row in inventory["records"]:
        relative = safe_relative(row["relative_path"])
        portable_bytes = read_bound_file(portable_root / relative, row["portable"]["sha256"], row["portable"]["size"])
        live_bytes = read_bound_file(live_root / relative, row["live"]["sha256"], row["live"]["size"])
        candidate, strategy = build_candidate(relative, portable_bytes, live_bytes)
        if any(pattern.search(candidate) for pattern in SECRET_PATTERNS):
            raise ConflictSettlementError(f"candidate secret-pattern rejected: {relative}")
        writes = target_sides(candidate, portable_bytes, live_bytes)
        if not writes:
            raise ConflictSettlementError(f"candidate unexpectedly matches both sides: {relative}")
        entries.append(
            {
                "relative_path": relative,
                "strategy": strategy,
                "target_sha256": sha256_bytes(candidate),
                "target_size": len(candidate),
                "target_mode": row["live"]["mode"],
                "portable_precondition": row["portable"],
                "live_precondition": row["live"],
                "target_sides_to_write": writes,
                "operation": "atomic-replace-no-delete",
            }
        )
    body = {
        "schema_version": PLAN_SCHEMA,
        "operation": "PLAN",
        "inventory_path": str(inventory_path),
        "inventory_sha256": sha256_file(inventory_path),
        "portable_root": str(portable_root),
        "live_root": str(live_root),
        "entry_count": len(entries),
        "entries": entries,
        "mutation_contract": {
            "mutation_authority": "none_in_plan_or_dry_run; apply_requires_user_A2_host_platform_permission_and_expected_plan_sha256",
            "authorized_action": "exact_lane2_same_path_conflict_settlement_only",
            "candidate_bodies_emitted": False,
            "delete_allowed": False,
            "provider_action_allowed": False,
            "queue_mutation_allowed": False,
            "current_rebuild_allowed": False,
            "live_runtime_script_execution_allowed": False,
            "writes_are_limited_to_prehashed_conflict_targets": True,
        },
    }
    plan_sha = sha256_bytes(canonical_json(body))
    return {**body, "plan_sha256": plan_sha, "plan_id": "lane2-conflict-" + plan_sha[7:23]}


def validate_side_precondition(path: Path, expected: dict[str, Any]) -> None:
    if not path.is_file() or path.is_symlink():
        raise ConflictSettlementError(f"target side is unsafe: {path}")
    if sha256_file(path) != expected["sha256"]:
        raise ConflictSettlementError(f"target side hash drift: {path}")
    if path.stat(follow_symlinks=False).st_size != expected["size"]:
        raise ConflictSettlementError(f"target side size drift: {path}")


def atomic_write(path: Path, payload: bytes, mode: str) -> None:
    fd, raw_temp = tempfile.mkstemp(prefix=".paishu-lane2-conflict.", dir=path.parent)
    temp = Path(raw_temp)
    try:
        with os.fdopen(fd, "wb") as writer:
            writer.write(payload)
            writer.flush()
            os.fsync(writer.fileno())
        os.chmod(temp, int(mode, 8))
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()


def apply_plan(plan: dict[str, Any]) -> list[dict[str, Any]]:
    roots = {"portable": Path(plan["portable_root"]), "live": Path(plan["live_root"])}
    applied: list[dict[str, Any]] = []
    for row in plan["entries"]:
        relative = safe_relative(row["relative_path"])
        portable_path = roots["portable"] / relative
        live_path = roots["live"] / relative
        portable_bytes = read_bound_file(portable_path, row["portable_precondition"]["sha256"], row["portable_precondition"]["size"])
        live_bytes = read_bound_file(live_path, row["live_precondition"]["sha256"], row["live_precondition"]["size"])
        candidate, strategy = build_candidate(relative, portable_bytes, live_bytes)
        if strategy != row["strategy"] or sha256_bytes(candidate) != row["target_sha256"] or len(candidate) != row["target_size"]:
            raise ConflictSettlementError(f"candidate drift: {relative}")
        for side in row["target_sides_to_write"]:
            target = roots[side] / relative
            expected = row["portable_precondition"] if side == "portable" else row["live_precondition"]
            validate_side_precondition(target, expected)
            atomic_write(target, candidate, row["target_mode"])
            if sha256_file(target) != row["target_sha256"]:
                raise ConflictSettlementError(f"post-write hash mismatch: {relative}")
            applied.append(
                {
                    "relative_path": relative,
                    "target_side": side,
                    "operation": row["operation"],
                    "post_sha256": row["target_sha256"],
                }
            )
    return applied


def write_json_exclusive(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    try:
        fd = os.open(path, flags, 0o600)
    except FileExistsError as exc:
        raise ConflictSettlementError(f"refusing to overwrite output: {path}") from exc
    with os.fdopen(fd, "wb") as handle:
        handle.write(canonical_json(payload))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", required=True)
    parser.add_argument("--plan-output")
    parser.add_argument("--result-output")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--expected-plan-sha256")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    inventory_path = Path(args.inventory).resolve(strict=True)
    inventory = load_inventory(inventory_path)
    plan = build_plan(inventory, inventory_path)
    if args.expected_plan_sha256 and args.expected_plan_sha256 != plan["plan_sha256"]:
        raise ConflictSettlementError("expected plan hash mismatch")
    if args.plan_output:
        write_json_exclusive(Path(args.plan_output), plan)
    result: dict[str, Any] = {
        "schema_version": RESULT_SCHEMA,
        "operation": "apply" if args.apply else "dry-run",
        "plan_id": plan["plan_id"],
        "plan_sha256": plan["plan_sha256"],
        "entry_count": len(plan["entries"]),
        "mutation_performed": False,
        "candidate_bodies_emitted": False,
    }
    if args.apply:
        if not args.expected_plan_sha256:
            raise ConflictSettlementError("apply requires --expected-plan-sha256")
        result["applied"] = apply_plan(plan)
        result["mutation_performed"] = True
    if args.result_output:
        write_json_exclusive(Path(args.result_output), result)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ConflictSettlementError, UnicodeDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, sort_keys=True), file=os.sys.stderr)
        raise SystemExit(2)
