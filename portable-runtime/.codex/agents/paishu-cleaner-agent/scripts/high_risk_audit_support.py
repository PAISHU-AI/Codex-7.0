#!/usr/bin/env python3
"""Evidence normalization helpers for high-risk Cleaner audits."""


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



class HighRiskAuditError(cleaner.CleanupSafetyError):
    """Raised when high-risk audit or copyback review must fail closed."""


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha256_json(value: Any) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def _exact_keys(value: Mapping[str, Any], expected: set[str], context: str) -> None:
    actual = set(value)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise HighRiskAuditError(
            f"{context} fields mismatch; missing={missing}, extra={extra}"
        )


def _mapping(value: Any, context: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise HighRiskAuditError(f"{context} must be an object")
    return value


def _text(
    value: Any,
    context: str,
    *,
    maximum: int = 1024,
    require_zh: bool = False,
) -> str:
    if not isinstance(value, str) or not value or len(value) > maximum:
        raise HighRiskAuditError(f"{context} must be a non-empty bounded string")
    if any(ord(character) < 32 or ord(character) == 127 for character in value):
        raise HighRiskAuditError(f"{context} may not contain control characters")
    if require_zh and not ZH_RE.search(value):
        raise HighRiskAuditError(f"{context} must contain a Chinese summary")
    return value


def _optional_text(value: Any, context: str, *, maximum: int = 1024) -> str | None:
    if value is None:
        return None
    return _text(value, context, maximum=maximum)


def _text_list(value: Any, context: str, *, allow_empty: bool = False) -> list[str]:
    if not isinstance(value, list) or (not value and not allow_empty) or len(value) > 128:
        raise HighRiskAuditError(f"{context} must be a bounded string list")
    result = [_text(item, f"{context}[]", maximum=2048) for item in value]
    if len(result) != len(set(result)):
        raise HighRiskAuditError(f"{context} may not contain duplicates")
    return result


def _parse_timestamp(value: Any, context: str) -> str:
    text = _text(value, context, maximum=64)
    try:
        dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise HighRiskAuditError(f"{context} must be ISO-8601") from exc
    return text


def _absolute_path(value: Any, context: str) -> str:
    raw = _text(value, context, maximum=4096)
    if not os.path.isabs(os.path.expanduser(raw)):
        raise HighRiskAuditError(f"{context} must be absolute")
    path = os.path.abspath(os.path.expanduser(raw))
    if path != raw:
        raise HighRiskAuditError(f"{context} must already be normalized")
    return path


def _path_metadata(path: str, context: str, *, require_directory: bool = False) -> dict[str, Any]:
    try:
        info = os.lstat(path)
    except OSError as exc:
        raise HighRiskAuditError(f"{context} cannot be lstat'ed: {type(exc).__name__}") from exc
    if stat.S_ISLNK(info.st_mode):
        raise HighRiskAuditError(f"{context} may not be a symlink")
    is_directory = stat.S_ISDIR(info.st_mode)
    if require_directory and not is_directory:
        raise HighRiskAuditError(f"{context} must be a directory")
    if not (is_directory or stat.S_ISREG(info.st_mode)):
        raise HighRiskAuditError(f"{context} must be a regular file or directory")
    realpath = os.path.realpath(path)
    if realpath != path:
        raise HighRiskAuditError(f"{context} contains a symlinked path component")
    kind = "directory" if is_directory else "regular_file"
    snapshot = cleaner._stat_snapshot(info)
    fingerprint_payload = {
        "path": path,
        "realpath": realpath,
        "kind": kind,
        "lstat": snapshot,
    }
    return {
        **fingerprint_payload,
        "lstat_fingerprint_sha256": _sha256_json(fingerprint_payload),
    }


def _secret_path_reason(path: str) -> str | None:
    parts = Path(path).parts[1:]
    for component in parts:
        lowered = component.lower()
        if lowered in SECRET_COMPONENTS:
            return f"secret_component:{component}"
        if cleaner.SECRET_NAME_RE.search(component) or cleaner.PRIVATE_KEY_NAME_RE.match(
            component
        ):
            return f"secret_named_component:{component}"
    name = os.path.basename(path)
    if cleaner._looks_like_env(name):
        return f"environment_file:{name}"
    compound_name = cleaner._compound_base_name(name)
    if Path(compound_name).suffix.lower() in cleaner.KEY_CERT_EXTENSIONS:
        return f"key_or_certificate:{name}"
    if compound_name.lower() in {item.lower() for item in cleaner.CONFIG_NAMES if item.startswith(".")}:
        if compound_name.lower() in {".netrc", ".npmrc", ".pypirc", ".authinfo", ".authinfo.gpg"}:
            return f"credential_configuration:{name}"
    return None


def _static_protection_reasons(path: str, _category_id: str) -> list[str]:
    """Return hard blocks that caller-supplied evidence can never waive."""

    lowered_parts = [component.lower() for component in Path(path).parts[1:]]
    basename = os.path.basename(path).lower()
    reasons: list[str] = []
    if ".git" in lowered_parts:
        reasons.append("hard_block_git_path")
    if ".system" in lowered_parts:
        reasons.append("hard_block_system_path")
    if (
        "plugin-cache" in lowered_parts
        or "plugin_cache" in lowered_parts
        or "plugin-runtime" in lowered_parts
        or "plugin_runtime" in lowered_parts
        or any(
            lowered_parts[index] in {"plugin", "plugins"}
            and lowered_parts[index + 1] in {"cache", "caches"}
            for index in range(max(0, len(lowered_parts) - 1))
        )
        or any(
            lowered_parts[index] == ".codex"
            and lowered_parts[index + 1] in {"plugin", "plugins"}
            for index in range(max(0, len(lowered_parts) - 1))
        )
    ):
        reasons.append("hard_block_plugin_cache")
    if basename in {"memory.md", "memory_summary.md", ".ai_project.md"}:
        reasons.append("hard_block_durable_memory")
    if (
        "paishu-codex-current" in lowered_parts
        or basename
        in {
            "paishu-codex-current.zip",
            "paishu-codex-current.zip.sha256",
            "paishu-codex-current.sha256",
        }
    ):
        reasons.append("hard_block_current_authority")
    return reasons


def _hold_reason(path: str, scope_root: str, *, is_directory: bool) -> str | None:
    for component in Path(os.path.relpath(path, scope_root)).parts:
        if any(component.lower().startswith(prefix) for prefix in cleaner.RECOVERY_TRANSACTION_PREFIXES):
            return f"recovery_hold:{component}"
    current = path if is_directory else os.path.dirname(path)
    while cleaner._is_within(current, scope_root):
        for marker in cleaner.KEEP_MARKERS:
            marker_path = os.path.join(current, marker)
            try:
                info = os.lstat(marker_path)
            except OSError:
                continue
            if stat.S_ISREG(info.st_mode) and not stat.S_ISLNK(info.st_mode):
                return f"keep_marker:{marker_path}"
        if current == scope_root:
            break
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    return None


def _validate_scope_roots(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list) or not value or len(value) > 16:
        raise HighRiskAuditError("scope_roots must contain 1-16 bounded roots")
    roots: list[dict[str, Any]] = []
    home = os.path.abspath(os.path.expanduser("~"))
    for raw in value:
        path = _absolute_path(raw, "scope_root")
        if path == Path(path).anchor or path == home or len(Path(path).parts) <= 2:
            raise HighRiskAuditError("broad root/HOME scope is forbidden")
        if _secret_path_reason(path):
            raise HighRiskAuditError("secret-bearing scope roots are forbidden")
        roots.append(_path_metadata(path, "scope_root", require_directory=True))
    root_paths = [root["path"] for root in roots]
    if len(root_paths) != len(set(root_paths)):
        raise HighRiskAuditError("duplicate scope roots are forbidden")
    for index, left in enumerate(root_paths):
        for right in root_paths[index + 1 :]:
            if cleaner._is_within(left, right) or cleaner._is_within(right, left):
                raise HighRiskAuditError("overlapping scope roots are forbidden")
    return sorted(roots, key=lambda row: row["path"])


def _scope_for_path(path: str, roots: Sequence[Mapping[str, Any]], context: str) -> Mapping[str, Any]:
    matches = [root for root in roots if cleaner._is_within(path, str(root["path"]))]
    if len(matches) != 1:
        raise HighRiskAuditError(f"{context} must be inside exactly one scope root")
    return matches[0]


def _category(value: Any) -> tuple[str, str]:
    category_id = _text(value, "category", maximum=96)
    if category_id in CATEGORY_LABELS_ZH:
        return category_id, CATEGORY_LABELS_ZH[category_id]
    if OTHER_CATEGORY_RE.fullmatch(category_id):
        return category_id, "其他可能陈旧的治理资产"
    raise HighRiskAuditError(f"unsupported high-risk category: {category_id}")


def _evidence_base(
    raw: Any,
    context: str,
    *,
    allowed_statuses: set[str],
    identifier_key: str,
) -> dict[str, Any]:
    value = _mapping(raw, context)
    _exact_keys(
        value,
        {"status", identifier_key, "summary_zh", "evidence_identifiers"},
        context,
    )
    status = _text(value["status"], f"{context}.status", maximum=32)
    if status not in allowed_statuses:
        raise HighRiskAuditError(f"{context}.status is invalid")
    return {
        "status": status,
        identifier_key: _text(value[identifier_key], f"{context}.{identifier_key}"),
        "summary_zh": _text(
            value["summary_zh"], f"{context}.summary_zh", require_zh=True
        ),
        "evidence_identifiers": _text_list(
            value["evidence_identifiers"], f"{context}.evidence_identifiers"
        ),
    }


def _authority_evidence(raw: Any) -> dict[str, Any]:
    return _evidence_base(
        raw,
        "authority_evidence",
        allowed_statuses={"authoritative", "superseded", "unknown"},
        identifier_key="authority_identifier",
    )


def _replacement_evidence(
    raw: Any,
    roots: Sequence[Mapping[str, Any]],
    candidate_path: str,
) -> dict[str, Any]:
    context = "replacement_evidence"
    value = _mapping(raw, context)
    _exact_keys(
        value,
        {"status", "original_identifier", "path", "summary_zh", "evidence_identifiers"},
        context,
    )
    status = _text(value["status"], f"{context}.status", maximum=32)
    if status not in {"verified", "none", "unknown"}:
        raise HighRiskAuditError("replacement_evidence.status is invalid")
    identifier = _optional_text(value["original_identifier"], f"{context}.original_identifier")
    raw_path = value["path"]
    metadata: dict[str, Any] | None = None
    if status == "verified":
        if identifier is None or raw_path is None:
            raise HighRiskAuditError("verified replacement requires identifier and path")
        path = _absolute_path(raw_path, f"{context}.path")
        if path == candidate_path:
            raise HighRiskAuditError("replacement path must differ from candidate path")
        root = _scope_for_path(path, roots, f"{context}.path")
        metadata = _path_metadata(path, f"{context}.path")
        if metadata["lstat"]["device"] != root["lstat"]["device"]:
            raise HighRiskAuditError("replacement crosses its scope-root device")
    else:
        if identifier is not None or raw_path is not None:
            raise HighRiskAuditError("non-verified replacement must not claim identifier/path")
    return {
        "status": status,
        "original_identifier": identifier,
        "path_metadata": metadata,
        "summary_zh": _text(
            value["summary_zh"], f"{context}.summary_zh", require_zh=True
        ),
        "evidence_identifiers": _text_list(
            value["evidence_identifiers"], f"{context}.evidence_identifiers"
        ),
    }


def _reference_evidence(raw: Any) -> dict[str, Any]:
    context = "reference_evidence"
    value = _mapping(raw, context)
    _exact_keys(value, {"status", "identifiers", "summary_zh", "evidence_identifiers"}, context)
    status = _text(value["status"], f"{context}.status", maximum=32)
    if status not in {"referenced", "unreferenced", "unknown"}:
        raise HighRiskAuditError("reference_evidence.status is invalid")
    return {
        "status": status,
        "identifiers": _text_list(
            value["identifiers"], f"{context}.identifiers", allow_empty=True
        ),
        "summary_zh": _text(
            value["summary_zh"], f"{context}.summary_zh", require_zh=True
        ),
        "evidence_identifiers": _text_list(
            value["evidence_identifiers"], f"{context}.evidence_identifiers"
        ),
    }


def _freshness_evidence(raw: Any) -> dict[str, Any]:
    context = "freshness_evidence"
    value = _mapping(raw, context)
    _exact_keys(
        value,
        {"status", "observed_at", "basis_identifier", "summary_zh", "evidence_identifiers"},
        context,
    )
    status = _text(value["status"], f"{context}.status", maximum=32)
    if status not in {"current", "stale", "unknown"}:
        raise HighRiskAuditError("freshness_evidence.status is invalid")
    return {
        "status": status,
        "observed_at": _parse_timestamp(value["observed_at"], f"{context}.observed_at"),
        "basis_identifier": _text(
            value["basis_identifier"], f"{context}.basis_identifier"
        ),
        "summary_zh": _text(
            value["summary_zh"], f"{context}.summary_zh", require_zh=True
        ),
        "evidence_identifiers": _text_list(
            value["evidence_identifiers"], f"{context}.evidence_identifiers"
        ),
    }


def _hash_evidence(raw: Any) -> dict[str, Any]:
    context = "hash_evidence"
    value = _mapping(raw, context)
    _exact_keys(
        value,
        {"status", "algorithm", "digest", "source_identifier", "summary_zh"},
        context,
    )
    status = _text(value["status"], f"{context}.status", maximum=32)
    if status not in {"verified", "mismatch", "unknown"}:
        raise HighRiskAuditError("hash_evidence.status is invalid")
    algorithm = _text(value["algorithm"], f"{context}.algorithm", maximum=32)
    if algorithm != "sha256":
        raise HighRiskAuditError("hash_evidence.algorithm must be sha256")
    digest = _optional_text(value["digest"], f"{context}.digest", maximum=64)
    if status == "verified" and (digest is None or not SHA256_RE.fullmatch(digest)):
        raise HighRiskAuditError("verified hash evidence requires a lowercase SHA-256")
    if digest is not None and not SHA256_RE.fullmatch(digest):
        raise HighRiskAuditError("hash_evidence.digest must be a lowercase SHA-256")
    return {
        "status": status,
        "algorithm": algorithm,
        "digest": digest,
        "source_identifier": _text(
            value["source_identifier"], f"{context}.source_identifier"
        ),
        "summary_zh": _text(
            value["summary_zh"], f"{context}.summary_zh", require_zh=True
        ),
        "content_read_by_cleaner": False,
    }


def _governance_status(raw: Any) -> dict[str, Any]:
    context = "governance_status"
    value = _mapping(raw, context)
    _exact_keys(value, {"unique_memory", "hold", "secret"}, context)
    specifications = {
        "unique_memory": {"unique", "not_unique", "unknown"},
        "hold": {"held", "not_held", "unknown"},
        "secret": {"secret", "not_secret", "unknown"},
    }
    result: dict[str, Any] = {}
    for key, statuses in specifications.items():
        result[key] = _evidence_base(
            value[key],
            f"{context}.{key}",
            allowed_statuses=statuses,
            identifier_key="basis_identifier",
        )
    return result


def _risk(raw: Any) -> dict[str, str]:
    context = "risk"
    value = _mapping(raw, context)
    _exact_keys(value, {"level", "summary_zh"}, context)
    level = _text(value["level"], f"{context}.level", maximum=16)
    if level not in {"critical", "high", "medium", "low", "unknown"}:
        raise HighRiskAuditError("risk.level is invalid")
    return {
        "level": level,
        "summary_zh": _text(value["summary_zh"], f"{context}.summary_zh", require_zh=True),
    }


def _recommendation(raw: Any) -> dict[str, str]:
    context = "recommendation"
    value = _mapping(raw, context)
    _exact_keys(value, {"action", "summary_zh"}, context)
    action = _text(value["action"], f"{context}.action", maximum=32)
    if action not in {"retain", "deletion_request_review", "manual_review"}:
        raise HighRiskAuditError("recommendation.action is invalid")
    return {
        "action": action,
        "summary_zh": _text(value["summary_zh"], f"{context}.summary_zh", require_zh=True),
    }


def _stable_candidate_id(category: str, original_identifier: str, path: str) -> str:
    digest = _sha256_json(
        {
            "category": category,
            "original_identifier": original_identifier,
            "path": path,
        }
    )
    return f"HR-{digest[:20].upper()}"


def _blocking_reasons(candidate: Mapping[str, Any]) -> list[str]:
    reasons: list[str] = []
    if candidate["authority_evidence"]["status"] != "superseded":
        reasons.append("authority_not_superseded")
    if candidate["replacement_evidence"]["status"] != "verified":
        reasons.append("replacement_not_verified")
    if candidate["reference_evidence"]["status"] != "unreferenced":
        reasons.append("references_not_unreferenced")
    if candidate["freshness_evidence"]["status"] != "stale":
        reasons.append("freshness_not_stale")
    if candidate["hash_evidence"]["status"] != "verified":
        reasons.append("hash_not_verified")
    if candidate["governance_status"]["unique_memory"]["status"] != "not_unique":
        reasons.append("unique_memory_not_cleared")
    if candidate["governance_status"]["hold"]["status"] != "not_held":
        reasons.append("hold_not_cleared")
    if candidate["governance_status"]["secret"]["status"] != "not_secret":
        reasons.append("secret_not_cleared")
    if candidate["detected_safety"]["secret_reason"] is not None:
        reasons.append("detected_secret_path")
    if candidate["detected_safety"]["hold_reason"] is not None:
        reasons.append("detected_hold")
    if candidate["risk"]["level"] in {"critical", "unknown"}:
        reasons.append("risk_not_bounded")
    if candidate["recommendation"]["action"] != "deletion_request_review":
        reasons.append("recommendation_not_deletion_review")
    reasons.extend(candidate["detected_safety"]["static_protection_reasons"])
    return reasons


def _candidate(raw: Any, roots: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    context = "candidate"
    value = _mapping(raw, context)
    _exact_keys(
        value,
        {
            "category",
            "original_identifier",
            "path",
            "summary_zh",
            "authority_evidence",
            "replacement_evidence",
            "reference_evidence",
            "freshness_evidence",
            "hash_evidence",
            "governance_status",
            "risk",
            "recommendation",
        },
        context,
    )
    category, category_label = _category(value["category"])
    original_identifier = _text(
        value["original_identifier"], "candidate.original_identifier", maximum=2048
    )
    path = _absolute_path(value["path"], "candidate.path")
    root = _scope_for_path(path, roots, "candidate.path")
    metadata = _path_metadata(path, "candidate.path")
    if metadata["lstat"]["device"] != root["lstat"]["device"]:
        raise HighRiskAuditError("candidate crosses its scope-root device")
    is_directory = metadata["kind"] == "directory"
    candidate: dict[str, Any] = {
        "candidate_id": _stable_candidate_id(category, original_identifier, path),
        "category": {"id": category, "label_zh": category_label},
        "summary_zh": _text(
            value["summary_zh"], "candidate.summary_zh", maximum=2048, require_zh=True
        ),
        "original_identifier": original_identifier,
        "scope_root": root["path"],
        "path_metadata": metadata,
        "authority_evidence": _authority_evidence(value["authority_evidence"]),
        "replacement_evidence": _replacement_evidence(
            value["replacement_evidence"], roots, path
        ),
        "reference_evidence": _reference_evidence(value["reference_evidence"]),
        "freshness_evidence": _freshness_evidence(value["freshness_evidence"]),
        "hash_evidence": _hash_evidence(value["hash_evidence"]),
        "governance_status": _governance_status(value["governance_status"]),
        "detected_safety": {
            "secret_reason": _secret_path_reason(path),
            "hold_reason": _hold_reason(path, str(root["path"]), is_directory=is_directory),
            "static_protection_reasons": _static_protection_reasons(path, category),
            "candidate_content_read": False,
            "replacement_content_read": False,
        },
        "risk": _risk(value["risk"]),
        "recommendation": _recommendation(value["recommendation"]),
        "ordinary_cleanup_priority": None,
        "mutation_authority": False,
    }
    reasons = _blocking_reasons(candidate)
    candidate["blocking_reasons"] = reasons
    candidate["blocking_reasons_zh"] = [BLOCKING_REASON_ZH[reason] for reason in reasons]
    candidate["selectable_for_deletion_request"] = not reasons
    return candidate


def _selection_plan_payload(
    *,
    run_id: str,
    created_at: str,
    roots: Sequence[Mapping[str, Any]],
    candidates: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    return {
        "schema": PLAN_SCHEMA,
        "run_id": run_id,
        "created_at": created_at,
        "scope_roots": list(roots),
        "candidates": list(candidates),
        "mutation_authority": False,
        "ordinary_cleanup_route": None,
    }


def _selection_block(report: Mapping[str, Any]) -> str:
    lines = [
        "【PAISHU 高风险治理资产选择单 v1】",
        f"运行ID：{report['run_id']}",
        f"计划SHA-256：{report['plan']['plan_sha256']}",
        f"复核绑定：{report['plan']['review_token']}",
        "声明：本选择单只形成删除申请或复核受理，不授予、触发或执行任何删除。",
        "填写规则：每项只能选择“保留”“申请删除”或“进一步复核”；默认保留。",
        "",
    ]
    for candidate in report["candidates"]:
        lines.extend(
            [
                f"候选ID：{candidate['candidate_id']}",
                f"分类：{candidate['category']['label_zh']}",
                f"中文摘要：{candidate['summary_zh']}",
                "原始标识JSON："
                + json.dumps(candidate["original_identifier"], ensure_ascii=False),
                "精确路径JSON："
                + json.dumps(candidate["path_metadata"]["path"], ensure_ascii=False),
                f"风险：{candidate['risk']['summary_zh']}",
                f"建议：{candidate['recommendation']['summary_zh']}",
                "可申请删除："
                + ("是" if candidate["selectable_for_deletion_request"] else "否"),
                "阻断原因JSON："
                + json.dumps(candidate["blocking_reasons_zh"], ensure_ascii=False),
                "选择：保留",
                "",
            ]
        )
    lines.append("【选择单结束】")
    return "\n".join(lines) + "\n"


__all__ = [name for name in globals() if not name.startswith("__")]

