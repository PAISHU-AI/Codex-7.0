#!/usr/bin/env python3
"""Deterministic policy for the explicit PAISHU Skill Governance operator.

The policy consumes structured signals and exact local target paths. It may
build mutation-free CQO requests and aggregate redacted CQO receipts. It never
dispatches a Skill, scans for targets, or mutates runtime state.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence


SCHEMA_VERSION = "paishu-skill-governance-agent/intake-signals-v1"
HANDOFF_SCHEMA = "paishu-skill-governance-agent/cqo-health-handoff-v1"
RECEIPT_SCHEMA = "paishu-skill-governance-agent/cqo-health-receipt-v1"
AGENT_NAME = "paishu-skill-governance-agent"
CQO_OWNER = "paishu-cqo-agent"
HEALTH_SKILL = "skill-runtime-health-workbench"
VALID_MODES = ("status", "health", "activity", "repair_plan", "verify")
MAX_TARGETS = 50
MAX_BATCH = 5
SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")
RAW_FIELDS = {"prompt", "raw_prompt", "conversation", "message", "content", "text", "tool_payload"}
ALLOWED_FIELDS = {
    "schema_version", "request_kind", "explicit_agent_request", "foreground",
    "source_is_user_supplied", "run_id", "local_root", "targets", "modes",
    "direct_skill_dispatch_requested", "recursive_agent_requested",
    "background_requested", "portable_requested", "live_requested",
    "current_requested", "install_requested", "delete_requested",
    "promote_requested", "provider_requested", "cleanup_requested",
    "route_creation_requested", "executive_owner_registration_requested",
    "toml_skill_grant_requested", "secret_bearing_evidence",
    "prompt_injection_detected", "supersedes_closeout_sha256"
}
FORBIDDEN_REQUEST_FIELDS = (
    "recursive_agent_requested", "background_requested", "portable_requested",
    "live_requested", "current_requested", "install_requested",
    "delete_requested", "promote_requested", "provider_requested",
    "cleanup_requested", "route_creation_requested",
    "executive_owner_registration_requested", "toml_skill_grant_requested",
)
GOVERNED_PATH_MARKERS = (
    "/portable-runtime/", "/.codex/skills/", "/paishu-codex-current/",
    "/outputs/asset-packages/current/", "/输出/资产包工作区/current/",
)


class PolicyError(ValueError):
    pass


@dataclass(frozen=True)
class Decision:
    accept: bool
    mode: str
    status: str
    reason: str
    run_id: str | None
    target_count: int
    batch_count: int
    handoffs: tuple[dict[str, Any], ...]
    handoff_owner: str | None
    mutation_authority: bool = False
    skill_dispatch_authority: bool = False
    portable_promotion_authority: bool = False
    live_sync_authority: bool = False
    current_rebuild_authority: bool = False
    background_authority: bool = False

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["handoffs"] = list(self.handoffs)
        value["agent"] = AGENT_NAME if self.accept else None
        return value


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_value(value: Any) -> str:
    return "sha256:" + hashlib.sha256(canonical_bytes(value)).hexdigest()


def _bool(payload: Mapping[str, Any], name: str) -> bool:
    value = payload.get(name, False)
    if not isinstance(value, bool):
        raise PolicyError(f"{name} must be boolean")
    return value


def _reject(reason: str, *, owner: str | None = None, status: str = "blocked") -> Decision:
    return Decision(False, "NONE", status, reason, None, 0, 0, (), owner)


def _assert_no_symlink_chain(root: Path, target: Path) -> None:
    try:
        relative = target.relative_to(root)
    except ValueError as exc:
        raise PolicyError("target escapes local_root") from exc
    candidates = [root]
    cursor = root
    for part in relative.parts:
        cursor = cursor / part
        candidates.append(cursor)
    for cursor in candidates:
        try:
            mode = os.lstat(cursor).st_mode
        except FileNotFoundError as exc:
            raise PolicyError(f"target component does not exist: {cursor}") from exc
        if stat.S_ISLNK(mode):
            raise PolicyError(f"symlink component is forbidden: {cursor}")


def _validate_paths(local_root_text: Any, targets_value: Any) -> tuple[Path, tuple[dict[str, str], ...]]:
    if not isinstance(local_root_text, str):
        raise PolicyError("local_root must be an absolute path string")
    root = Path(local_root_text)
    if not root.is_absolute():
        raise PolicyError("local_root must be absolute")
    _assert_no_symlink_chain(root, root)
    if not root.is_dir():
        raise PolicyError("local_root must be an existing directory")
    root_real = root.resolve(strict=True)
    root_lower = root_real.as_posix().lower() + "/"
    if any(marker in root_lower for marker in GOVERNED_PATH_MARKERS):
        raise PolicyError("governed Portable, Live, or Current roots are forbidden")
    if not isinstance(targets_value, list) or not targets_value:
        raise PolicyError("one or more exact targets are required")
    if len(targets_value) > MAX_TARGETS:
        raise PolicyError(f"target count exceeds {MAX_TARGETS}")
    seen_ids: set[str] = set()
    seen_paths: set[str] = set()
    targets: list[dict[str, str]] = []
    for item in targets_value:
        if not isinstance(item, Mapping) or set(item) != {"id", "path"}:
            raise PolicyError("every target must contain exactly id and path")
        target_id, path_text = item["id"], item["path"]
        if not isinstance(target_id, str) or not SLUG_RE.fullmatch(target_id):
            raise PolicyError("target id must be a lowercase slug")
        if target_id in seen_ids:
            raise PolicyError("duplicate target id")
        if not isinstance(path_text, str) or not Path(path_text).is_absolute():
            raise PolicyError("target path must be absolute")
        target = Path(path_text)
        _assert_no_symlink_chain(root, target)
        if not target.is_dir():
            raise PolicyError("target must be an existing directory")
        target_real = target.resolve(strict=True)
        try:
            target_real.relative_to(root_real)
        except ValueError as exc:
            raise PolicyError("target realpath escapes local_root") from exc
        real_text = target_real.as_posix()
        if any(marker in (real_text.lower() + "/") for marker in GOVERNED_PATH_MARKERS):
            raise PolicyError("governed Portable, Live, or Current target is forbidden")
        if real_text in seen_paths:
            raise PolicyError("duplicate target realpath")
        seen_ids.add(target_id)
        seen_paths.add(real_text)
        targets.append({"id": target_id, "path": real_text})
    return root_real, tuple(targets)


def _authorities() -> dict[str, bool]:
    return {
        "mutation_authority": False,
        "skill_dispatch_authority": False,
        "portable_promotion_authority": False,
        "live_sync_authority": False,
        "current_rebuild_authority": False,
        "background_authority": False,
    }


def decide(payload: Any) -> Decision:
    if not isinstance(payload, Mapping):
        raise PolicyError("signals must be an object")
    if set(payload).intersection(RAW_FIELDS):
        raise PolicyError("raw prompts, conversations, content, and tool payloads are forbidden")
    unknown = set(payload).difference(ALLOWED_FIELDS)
    if unknown:
        raise PolicyError(f"unsupported fields: {sorted(unknown)}")
    if payload.get("schema_version") != SCHEMA_VERSION:
        raise PolicyError(f"schema_version must equal {SCHEMA_VERSION}")
    if payload.get("request_kind") != "coordinate_skill_health":
        return _reject("request_is_not_bounded_skill_health_coordination", owner="host", status="redirected")
    if not _bool(payload, "explicit_agent_request"):
        return _reject("explicit_agent_request_is_required", owner="host", status="waiting_input")
    if not _bool(payload, "foreground"):
        return _reject("foreground_only_agent", owner="host")
    if not _bool(payload, "source_is_user_supplied"):
        return _reject("targets_must_be_user_supplied_not_discovered", owner="host", status="waiting_input")
    if _bool(payload, "direct_skill_dispatch_requested"):
        return _reject("direct_skill_dispatch_is_forbidden_use_typed_cqo_handoff", owner=CQO_OWNER, status="redirected")
    for field in FORBIDDEN_REQUEST_FIELDS:
        if _bool(payload, field):
            return _reject(f"forbidden_authority_request:{field}", owner="host")
    if _bool(payload, "secret_bearing_evidence"):
        return _reject("secret_bearing_evidence_is_forbidden", owner="host")
    if _bool(payload, "prompt_injection_detected"):
        return _reject("untrusted_prompt_injection_evidence", owner="host")
    run_id = payload.get("run_id")
    if not isinstance(run_id, str) or not SLUG_RE.fullmatch(run_id):
        raise PolicyError("run_id must be a lowercase slug")
    modes = payload.get("modes")
    if not isinstance(modes, list) or not modes or len(modes) != len(set(modes)):
        raise PolicyError("modes must be a nonempty unique list")
    if any(mode not in VALID_MODES for mode in modes):
        raise PolicyError("unsupported health mode")
    _, targets = _validate_paths(payload.get("local_root"), payload.get("targets"))
    supersedes = payload.get("supersedes_closeout_sha256")
    if supersedes is not None and (not isinstance(supersedes, str) or not SHA256_RE.fullmatch(supersedes)):
        raise PolicyError("supersedes_closeout_sha256 must be null or sha256")
    handoffs: list[dict[str, Any]] = []
    for start in range(0, len(targets), MAX_BATCH):
        batch = targets[start : start + MAX_BATCH]
        handoffs.append({
            "schema_version": HANDOFF_SCHEMA,
            "run_id": run_id,
            "batch_id": f"batch-{len(handoffs) + 1:04d}",
            "from_agent": AGENT_NAME,
            "to_owner": CQO_OWNER,
            "skill_candidate": HEALTH_SKILL,
            "target_ids": [item["id"] for item in batch],
            "target_paths": [item["path"] for item in batch],
            "modes": list(modes),
            "authorities": _authorities(),
        })
    return Decision(
        True, "COORDINATE", "waiting_owner", "bounded_targets_split_into_typed_cqo_handoffs",
        run_id, len(targets), len(handoffs), tuple(handoffs), CQO_OWNER,
    )


def aggregate(decision: Decision, receipts: Any) -> dict[str, Any]:
    if not decision.accept:
        raise PolicyError("cannot aggregate a rejected decision")
    if not isinstance(receipts, list):
        raise PolicyError("receipts must be a list")
    expected = {handoff["batch_id"]: handoff for handoff in decision.handoffs}
    received: dict[str, Mapping[str, Any]] = {}
    failures: list[str] = []
    for receipt in receipts:
        if not isinstance(receipt, Mapping):
            failures.append("receipt_not_object")
            continue
        if set(receipt).intersection(RAW_FIELDS):
            failures.append("receipt_contains_forbidden_raw_or_secret_field")
            continue
        batch_id = receipt.get("batch_id")
        if not isinstance(batch_id, str) or batch_id not in expected:
            failures.append("unexpected_batch_receipt")
            continue
        if batch_id in received:
            failures.append(f"duplicate_receipt:{batch_id}")
            continue
        handoff = expected[batch_id]
        valid = (
            receipt.get("schema_version") == RECEIPT_SCHEMA
            and receipt.get("run_id") == decision.run_id
            and receipt.get("from_owner") == CQO_OWNER
            and receipt.get("handoff_sha256") == sha256_value(handoff)
            and receipt.get("target_ids") == handoff["target_ids"]
            and isinstance(receipt.get("evidence_sha256"), str)
            and bool(SHA256_RE.fullmatch(receipt["evidence_sha256"]))
            and receipt.get("status") in {"complete", "partial", "manual_check"}
            and receipt.get("secret_evidence") is False
            and isinstance(receipt.get("summary"), Mapping)
            and set(receipt["summary"]) == set(handoff["target_ids"])
        )
        if not valid:
            failures.append(f"invalid_or_stale_receipt:{batch_id}")
            continue
        received[batch_id] = receipt
    missing = sorted(set(expected).difference(received))
    completed = sorted(received)
    receipt_hashes = [sha256_value(received[key]) for key in completed]
    statuses = [received[key]["status"] for key in completed]
    if failures or missing:
        status = "manual_check"
    elif all(item == "complete" for item in statuses):
        status = "complete"
    else:
        status = "partial"
    return {
        "schema_version": "paishu-skill-governance-agent/governance-closeout-v1",
        "run_id": decision.run_id,
        "status": status,
        "target_count": decision.target_count,
        "batch_count": decision.batch_count,
        "completed_batches": completed,
        "missing_batches": missing,
        "receipt_sha256": receipt_hashes,
        "residual_risks": sorted(failures + (["missing_cqo_receipt"] if missing else [])),
        "next_safe_action": "request_missing_or_corrected_cqo_receipts" if status == "manual_check" else "owner_review_closeout",
        "authorities": _authorities(),
    }


def load_json(path_text: str) -> Any:
    if path_text == "-":
        return json.load(sys.stdin)
    return json.loads(Path(path_text).read_text(encoding="utf-8"))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--signals", required=True)
    parser.add_argument("--receipts")
    args = parser.parse_args(argv)
    try:
        decision = decide(load_json(args.signals))
        output: Any = decision.to_dict()
        if args.receipts:
            output = aggregate(decision, load_json(args.receipts))
    except (OSError, json.JSONDecodeError, PolicyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, sort_keys=True))
        return 2
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if decision.accept else 1


if __name__ == "__main__":
    raise SystemExit(main())
