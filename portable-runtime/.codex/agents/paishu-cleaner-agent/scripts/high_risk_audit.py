#!/usr/bin/env python3
"""Plan-bound audit and Chinese review intake for high-risk governed assets.

This module is deliberately separate from ordinary Cleaner P0/P1/P2 handling.
It reads candidate metadata only, emits a versioned audit/selection plan, and
parses one Chinese copyback block into a zero-mutation review intake. It never
grants deletion authority and never reads candidate or replacement contents.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import stat
import sys
import uuid
from pathlib import Path
from typing import Any, Mapping, Sequence


SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import cleanup_engine as cleaner  # noqa: E402


REQUEST_SCHEMA = "paishu-cleaner/high-risk-audit-request-v1"
REPORT_SCHEMA = "paishu-cleaner/high-risk-audit-report-v1"
PLAN_SCHEMA = "paishu-cleaner/high-risk-selection-plan-v1"
INTAKE_SCHEMA = "paishu-cleaner/high-risk-review-intake-v1"
MODE_AUDIT = "AUDIT_HIGH_RISK"
MODE_REVIEW = "REVIEW_HIGH_RISK_SELECTION"
MAX_INPUT_BYTES = 16 * 1024 * 1024

CATEGORY_LABELS_ZH = {
    "platform_memory": "长期记忆／平台记忆",
    "project_memory_evidence_kg": "项目记忆／证据／知识图谱",
    "user_preferences_profile_user_skills": "用户偏好／画像／用户技能",
    "live_runtime": "Live 运行时",
    "current_package_artifacts": "Current 目录／ZIP／校验和",
    "governance_mechanism": "治理机制／提示词／路由／钩子／契约／脚本／Skill／Agent／清单",
    "other_governed_asset": "其他可能陈旧的治理资产",
}
OTHER_CATEGORY_RE = re.compile(r"other:[a-z0-9][a-z0-9._-]{0,63}\Z")
RUN_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{7,127}\Z")
SHA256_RE = re.compile(r"[0-9a-f]{64}\Z")
ZH_RE = re.compile(r"[\u3400-\u9fff]")

CHOICES = {
    "保留": "retain",
    "申请删除": "deletion_request",
    "进一步复核": "manual_review",
}

SECRET_COMPONENTS = {
    ".ssh",
    ".gnupg",
    ".aws",
    ".azure",
    ".gcloud",
    ".kube",
    "secrets",
    "credentials",
    "private-keys",
    "certificates",
    "keychains",
    "cookies",
    "sessions",
    "auth-state",
    "login-state",
    "browser-state",
    "browser-profile",
    "browser-profiles",
    "chrome-profile",
    "chrome-profiles",
    "user data",
    "oauth",
    "oauth-state",
}

BLOCKING_REASON_ZH = {
    "authority_not_superseded": "权威状态不是已被替代",
    "replacement_not_verified": "替代项未完成验证",
    "references_not_unreferenced": "引用状态不是明确无引用",
    "freshness_not_stale": "新鲜度状态不是明确陈旧",
    "hash_not_verified": "哈希证据未验证",
    "unique_memory_not_cleared": "唯一记忆状态未明确排除",
    "hold_not_cleared": "保留状态未明确排除",
    "secret_not_cleared": "秘密状态未明确排除",
    "detected_secret_path": "路径规则检测到秘密或凭据风险",
    "detected_hold": "路径或祖先检测到保留标记",
    "risk_not_bounded": "风险仍为关键或未知",
    "recommendation_not_deletion_review": "建议动作不是删除复核",
    "hard_block_git_path": "Git 元数据路径属于静态硬阻断",
    "hard_block_system_path": "系统内置 .system 路径属于静态硬阻断",
    "hard_block_plugin_cache": "插件缓存或插件运行态属于静态硬阻断",
    "hard_block_durable_memory": "长期或可能唯一的持久记忆属于静态硬阻断",
    "hard_block_current_authority": "当前 Current 权威交付物属于静态硬阻断",
}


from high_risk_audit_support import *

def build_audit_report(
    request: Mapping[str, Any],
    *,
    run_id: str | None = None,
    now: dt.datetime | None = None,
) -> dict[str, Any]:
    value = _mapping(request, "audit request")
    _exact_keys(value, {"schema", "scope_roots", "candidates"}, "audit request")
    if value["schema"] != REQUEST_SCHEMA:
        raise HighRiskAuditError(f"request schema must equal {REQUEST_SCHEMA}")
    roots = _validate_scope_roots(value["scope_roots"])
    raw_candidates = value["candidates"]
    if not isinstance(raw_candidates, list) or not raw_candidates or len(raw_candidates) > 512:
        raise HighRiskAuditError("candidates must contain 1-512 items")
    candidates = [_candidate(raw, roots) for raw in raw_candidates]
    candidates.sort(
        key=lambda row: (
            row["category"]["id"],
            row["path_metadata"]["path"],
            row["original_identifier"],
        )
    )
    candidate_ids = [candidate["candidate_id"] for candidate in candidates]
    candidate_paths = [candidate["path_metadata"]["path"] for candidate in candidates]
    if len(candidate_ids) != len(set(candidate_ids)):
        raise HighRiskAuditError("duplicate stable candidate IDs are forbidden")
    if len(candidate_paths) != len(set(candidate_paths)):
        raise HighRiskAuditError("duplicate candidate paths are forbidden")
    actual_run_id = run_id or str(uuid.uuid4())
    if not isinstance(actual_run_id, str) or not RUN_ID_RE.fullmatch(actual_run_id):
        raise HighRiskAuditError("run_id must be a bounded slug/UUID")
    current = now or dt.datetime.now(dt.timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=dt.timezone.utc)
    created_at = current.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")
    payload = _selection_plan_payload(
        run_id=actual_run_id,
        created_at=created_at,
        roots=roots,
        candidates=candidates,
    )
    plan_sha256 = _sha256_json(payload)
    report: dict[str, Any] = {
        "schema": REPORT_SCHEMA,
        "version": 1,
        "mode": MODE_AUDIT,
        "run_id": actual_run_id,
        "created_at": created_at,
        "scope_roots": roots,
        "candidates": candidates,
        "plan": {
            "schema": PLAN_SCHEMA,
            "run_id": actual_run_id,
            "plan_sha256": plan_sha256,
            "review_token": f"REVIEW-HIGH-RISK:{actual_run_id}:{plan_sha256}",
            "candidate_ids": candidate_ids,
            "mutation_authority": False,
        },
        "cleanup_writes_performed": False,
        "runtime_mutation_performed": False,
        "mutation_authority": False,
        "ordinary_cleanup_route": None,
        "candidate_content_read": False,
        "selection_block_zh": "",
    }
    report["selection_block_zh"] = _selection_block(report)
    return report


def _load_json(path: str, context: str) -> dict[str, Any]:
    try:
        raw = cleaner._read_text_nofollow(path, max_bytes=MAX_INPUT_BYTES)
        value = json.loads(raw)
    except (OSError, UnicodeError, json.JSONDecodeError, cleaner.CleanupSafetyError) as exc:
        raise HighRiskAuditError(f"cannot load {context}: {type(exc).__name__}") from exc
    if not isinstance(value, dict):
        raise HighRiskAuditError(f"{context} root must be an object")
    return value


def _validate_report(report: Mapping[str, Any]) -> None:
    _exact_keys(
        report,
        {
            "schema",
            "version",
            "mode",
            "run_id",
            "created_at",
            "scope_roots",
            "candidates",
            "plan",
            "cleanup_writes_performed",
            "runtime_mutation_performed",
            "mutation_authority",
            "ordinary_cleanup_route",
            "candidate_content_read",
            "selection_block_zh",
        },
        "audit report",
    )
    if (
        report["schema"] != REPORT_SCHEMA
        or report["version"] != 1
        or report["mode"] != MODE_AUDIT
    ):
        raise HighRiskAuditError("audit report schema/version/mode mismatch")
    if not RUN_ID_RE.fullmatch(str(report["run_id"])):
        raise HighRiskAuditError("audit report run_id is invalid")
    if any(
        report[field] is not False
        for field in (
            "cleanup_writes_performed",
            "runtime_mutation_performed",
            "mutation_authority",
            "candidate_content_read",
        )
    ) or report["ordinary_cleanup_route"] is not None:
        raise HighRiskAuditError("audit report claims forbidden mutation/ordinary cleanup state")
    roots = report["scope_roots"]
    candidates = report["candidates"]
    if not isinstance(roots, list) or not isinstance(candidates, list) or not candidates:
        raise HighRiskAuditError("audit report roots/candidates are invalid")
    plan = _mapping(report["plan"], "audit report plan")
    _exact_keys(
        plan,
        {
            "schema",
            "run_id",
            "plan_sha256",
            "review_token",
            "candidate_ids",
            "mutation_authority",
        },
        "audit report plan",
    )
    if plan["schema"] != PLAN_SCHEMA or plan["run_id"] != report["run_id"]:
        raise HighRiskAuditError("audit report plan identity mismatch")
    if plan["mutation_authority"] is not False:
        raise HighRiskAuditError("review plan may not grant mutation authority")
    ids = [candidate.get("candidate_id") for candidate in candidates if isinstance(candidate, Mapping)]
    if len(ids) != len(candidates) or len(ids) != len(set(ids)):
        raise HighRiskAuditError("audit report contains unknown/duplicate candidate IDs")
    if plan["candidate_ids"] != ids:
        raise HighRiskAuditError("audit report candidate order/ID set drifted")
    payload = _selection_plan_payload(
        run_id=str(report["run_id"]),
        created_at=str(report["created_at"]),
        roots=roots,
        candidates=candidates,
    )
    digest = _sha256_json(payload)
    if plan["plan_sha256"] != digest:
        raise HighRiskAuditError("audit report plan SHA-256 mismatch")
    expected_token = f"REVIEW-HIGH-RISK:{report['run_id']}:{digest}"
    if plan["review_token"] != expected_token:
        raise HighRiskAuditError("audit report review token mismatch")
    if report["selection_block_zh"] != _selection_block(report):
        raise HighRiskAuditError("audit report Chinese selection block drifted")


def _revalidate_metadata(expected: Mapping[str, Any], context: str) -> dict[str, Any]:
    current = _path_metadata(str(expected.get("path")), context)
    if current != dict(expected):
        raise HighRiskAuditError(f"{context} lstat/realpath fingerprint drifted")
    return current


def _revalidate_report_paths(report: Mapping[str, Any]) -> None:
    current_roots: dict[str, dict[str, Any]] = {}
    for root in report["scope_roots"]:
        current = _path_metadata(str(root.get("path")), "scope_root", require_directory=True)
        if current != dict(root):
            raise HighRiskAuditError("scope root fingerprint drifted")
        current_roots[current["path"]] = current
    for candidate in report["candidates"]:
        candidate_id = str(candidate.get("candidate_id"))
        metadata = _revalidate_metadata(
            _mapping(candidate.get("path_metadata"), f"candidate {candidate_id} path"),
            f"candidate {candidate_id} path",
        )
        scope_root = candidate.get("scope_root")
        root = current_roots.get(str(scope_root))
        if root is None or not cleaner._is_within(metadata["path"], root["path"]):
            raise HighRiskAuditError(f"candidate {candidate_id} scope drifted")
        if metadata["lstat"]["device"] != root["lstat"]["device"]:
            raise HighRiskAuditError(f"candidate {candidate_id} device drifted")
        category = candidate.get("category")
        if not isinstance(category, Mapping):
            raise HighRiskAuditError(f"candidate {candidate_id} category is invalid")
        stable_id = _stable_candidate_id(
            str(category.get("id")),
            str(candidate.get("original_identifier")),
            metadata["path"],
        )
        if stable_id != candidate_id:
            raise HighRiskAuditError(f"candidate {candidate_id} stable ID drifted")
        replacement = _mapping(
            candidate.get("replacement_evidence"),
            f"candidate {candidate_id} replacement",
        )
        replacement_metadata = replacement.get("path_metadata")
        if replacement.get("status") == "verified":
            if not isinstance(replacement_metadata, Mapping):
                raise HighRiskAuditError(f"candidate {candidate_id} replacement metadata missing")
            current_replacement = _revalidate_metadata(
                replacement_metadata,
                f"candidate {candidate_id} replacement",
            )
            _scope_for_path(
                current_replacement["path"],
                list(current_roots.values()),
                f"candidate {candidate_id} replacement",
            )
        elif replacement_metadata is not None:
            raise HighRiskAuditError(f"candidate {candidate_id} replacement status drifted")


def _parse_choices(report: Mapping[str, Any], selection_text: str) -> dict[str, str]:
    if not isinstance(selection_text, str) or len(selection_text.encode("utf-8")) > MAX_INPUT_BYTES:
        raise HighRiskAuditError("selection block must be bounded text")
    expected_lines = str(report["selection_block_zh"]).splitlines()
    actual_lines = selection_text.splitlines()
    choices: dict[str, str] = {}
    current_id: str | None = None
    normalized_lines: list[str] = []
    known_ids = {str(candidate["candidate_id"]) for candidate in report["candidates"]}
    for line in actual_lines:
        if line.startswith("候选ID："):
            current_id = line.removeprefix("候选ID：")
            if current_id not in known_ids:
                raise HighRiskAuditError(f"selection contains unknown candidate ID: {current_id}")
        if line.startswith("选择："):
            if current_id is None:
                raise HighRiskAuditError("selection choice appears before a candidate ID")
            if current_id in choices:
                raise HighRiskAuditError(f"duplicate candidate selection: {current_id}")
            choice = line.removeprefix("选择：")
            if choice not in CHOICES:
                raise HighRiskAuditError(f"candidate {current_id} has an invalid choice")
            choices[current_id] = choice
            normalized_lines.append("选择：保留")
        else:
            normalized_lines.append(line)
    if set(choices) != known_ids:
        missing = sorted(known_ids - set(choices))
        raise HighRiskAuditError(f"selection is missing candidate IDs: {missing}")
    if normalized_lines != expected_lines:
        raise HighRiskAuditError("selection block fixed fields/order were edited")
    return choices


def _parse_selection_impl(
    report_or_path: Mapping[str, Any] | str,
    selection_text: str,
) -> dict[str, Any]:
    report = _load_json(report_or_path, "audit report") if isinstance(report_or_path, str) else dict(report_or_path)
    _validate_report(report)
    _revalidate_report_paths(report)
    choices = _parse_choices(report, selection_text)
    selections: list[dict[str, Any]] = []
    deletion_requests: list[str] = []
    for candidate in report["candidates"]:
        candidate_id = str(candidate["candidate_id"])
        choice = choices[candidate_id]
        action = CHOICES[choice]
        current_secret = _secret_path_reason(str(candidate["path_metadata"]["path"]))
        current_hold = _hold_reason(
            str(candidate["path_metadata"]["path"]),
            str(candidate["scope_root"]),
            is_directory=candidate["path_metadata"]["kind"] == "directory",
        )
        reasons = list(candidate.get("blocking_reasons", []))
        if current_secret and "detected_secret_path" not in reasons:
            reasons.append("detected_secret_path")
        if current_hold and "detected_hold" not in reasons:
            reasons.append("detected_hold")
        if action == "deletion_request" and reasons:
            raise HighRiskAuditError(
                f"candidate {candidate_id} deletion request is blocked: {sorted(reasons)}"
            )
        status = {
            "retain": "retained_by_selection",
            "manual_review": "manual_review_requested",
            "deletion_request": "deletion_request_recorded_waiting_owner_review",
        }[action]
        if action == "deletion_request":
            deletion_requests.append(candidate_id)
        selections.append(
            {
                "candidate_id": candidate_id,
                "original_identifier": candidate["original_identifier"],
                "path": candidate["path_metadata"]["path"],
                "choice_zh": choice,
                "action": action,
                "status": status,
                "blocking_reasons": reasons,
            }
        )
    return {
        "schema": INTAKE_SCHEMA,
        "version": 1,
        "mode": MODE_REVIEW,
        "run_id": report["run_id"],
        "plan_sha256": report["plan"]["plan_sha256"],
        "review_token": report["plan"]["review_token"],
        "status": "review_intake_only",
        "selections": selections,
        "deletion_request_candidate_ids": deletion_requests,
        "next_action_zh": "仅受理复核申请；由权威资产所有者重新审查，当前不执行删除。",
        "cleanup_writes_performed": False,
        "runtime_mutation_performed": False,
        "mutation_authority": False,
        "ordinary_cleanup_route": None,
        "revalidated": True,
    }


def parse_selection(
    report_or_path: Mapping[str, Any] | str,
    selection_text: str,
) -> dict[str, Any]:
    """Fail closed on malformed as well as semantically unsafe review input."""

    try:
        return _parse_selection_impl(report_or_path, selection_text)
    except HighRiskAuditError:
        raise
    except (AttributeError, IndexError, KeyError, TypeError) as exc:
        raise HighRiskAuditError(
            f"malformed high-risk report/selection structure: {type(exc).__name__}"
        ) from exc


def _outside_scope_output(path: str, roots: Sequence[Mapping[str, Any]]) -> str:
    destination = cleaner._validate_new_output_path(path)
    if any(cleaner._is_within(destination, str(root["path"])) for root in roots):
        raise HighRiskAuditError("audit/selection outputs must be outside every audited scope root")
    return destination


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    audit_parser = commands.add_parser("audit", help="build a metadata-only high-risk audit plan")
    audit_parser.add_argument("--request", required=True)
    audit_parser.add_argument("--run-id")
    audit_parser.add_argument("--output", help="new JSON report path outside audited roots")
    audit_parser.add_argument(
        "--selection-block-output",
        help="new Chinese selection text path outside audited roots",
    )

    review_parser = commands.add_parser(
        "parse-selection",
        help="parse a plan-bound Chinese block into zero-mutation review intake",
    )
    review_parser.add_argument("--report", required=True)
    review_parser.add_argument("--selection-file", required=True)
    review_parser.add_argument("--output", help="new JSON intake path outside audited roots")

    args = parser.parse_args(argv)
    report_files_created: list[str] = []
    try:
        if args.command == "audit":
            request = _load_json(args.request, "audit request")
            report = build_audit_report(request, run_id=args.run_id)
            roots = report["scope_roots"]
            output_paths = [path for path in (args.output, args.selection_block_output) if path]
            normalized = [_outside_scope_output(path, roots) for path in output_paths]
            if len(normalized) != len(set(normalized)):
                raise HighRiskAuditError("report and selection outputs must be distinct")
            if args.output:
                destination = _outside_scope_output(args.output, roots)
                cleaner._write_output(
                    destination,
                    json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                )
                report_files_created.append(destination)
            if args.selection_block_output:
                destination = _outside_scope_output(args.selection_block_output, roots)
                cleaner._write_output(destination, report["selection_block_zh"])
                report_files_created.append(destination)
            if not output_paths:
                print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
            else:
                print(
                    json.dumps(
                        {
                            "ok": True,
                            "mode": MODE_AUDIT,
                            "run_id": report["run_id"],
                            "plan_sha256": report["plan"]["plan_sha256"],
                            "review_token": report["plan"]["review_token"],
                            "cleanup_writes_performed": False,
                            "runtime_mutation_performed": False,
                            "report_files_created": report_files_created,
                            "mutation_authority": False,
                        },
                        ensure_ascii=False,
                    )
                )
            return 0

        report = _load_json(args.report, "audit report")
        selection_text = cleaner._read_text_nofollow(
            args.selection_file,
            max_bytes=MAX_INPUT_BYTES,
        )
        intake = parse_selection(report, selection_text)
        if args.output:
            destination = _outside_scope_output(args.output, report["scope_roots"])
            cleaner._write_output(
                destination,
                json.dumps(intake, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            )
            report_files_created.append(destination)
        intake_response = {**intake, "report_files_created": report_files_created}
        print(json.dumps(intake_response, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (HighRiskAuditError, cleaner.CleanupSafetyError, OSError, ValueError) as exc:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": str(exc),
                    "cleanup_writes_performed": False,
                    "runtime_mutation_performed": False,
                    "report_files_created": report_files_created,
                    "mutation_authority": False,
                },
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
