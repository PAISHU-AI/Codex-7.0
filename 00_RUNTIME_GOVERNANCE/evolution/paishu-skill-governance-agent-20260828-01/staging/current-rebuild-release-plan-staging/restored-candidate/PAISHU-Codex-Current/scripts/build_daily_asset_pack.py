#!/usr/bin/env python3
"""Build a content-addressed daily migration supplement from canonical project assets."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

from current_package_contract import ASSET_PACKAGE_WORKSPACE_ROOT


GOVERNED_PROJECT_ITEMS = (
    "skill_system/codex-v5",
    "scripts",
    "services",
    "tests",
    "knowledge-retrieval",
    "docs",
    "00_RUNTIME_GOVERNANCE",
    ".ai_project.md",
    "AGENTS.md",
    "README.md",
    "START_HERE.md",
    "RESTORE_ON_NEW_MAC.md",
    "package.json",
    "portable-runtime/MANIFEST.md",
)
PORTABLE_ITEMS = (
    "portable-runtime/.codex/skills",
    "portable-runtime/.codex/memories",
    "portable-runtime/.codex/agents",
    "portable-runtime/.codex/overlays",
    "portable-runtime/.agents/skills",
)
DECLARED_SCOPES = (
    "project",
    "portable-codex-skills",
    "portable-codex-memories",
    "portable-custom-agents",
    "portable-agent-skills",
)
DECLARED_CATEGORIES = (
    "skills",
    "rules-and-prompts",
    "memories",
    "user-preferences-persona-overlay",
    "custom-agents",
    "agent-skills",
    "project-governance-knowledge",
    "migration-validation",
)
LEGACY_DECLARED_CATEGORIES = tuple(category for category in DECLARED_CATEGORIES if category != "custom-agents")
IGNORED_PARTS = {".DS_Store", "__pycache__", ".git", ".system", ".pytest_cache"}
IGNORED_SUFFIXES = (".pyc", ".pyo", ".swp")
SENSITIVE_NAMES = {
    ".env",
    "credentials.json",
    "cookies",
    "login data",
    "oauth.json",
    "secrets.json",
}
SCHEMA_VERSION = 2


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--output-root", default=str(ASSET_PACKAGE_WORKSPACE_ROOT))
    parser.add_argument("--state-file", default="00_RUNTIME_GOVERNANCE/state/daily-asset-pack-state.json")
    parser.add_argument("--date", default=datetime.now().strftime("%Y%m%d"), help="Local YYYYMMDD label.")
    parser.add_argument(
        "--bootstrap-state",
        action="store_true",
        help="Create the first full accepted inventory state without emitting a delivery.",
    )
    return parser.parse_args()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def snapshot_fingerprint(files: dict[str, dict[str, object]]) -> str:
    digest = hashlib.sha256()
    for relative, metadata in sorted(files.items()):
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(str(metadata["sha256"]).encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def merge_plan_id(base_fingerprint: str, result_fingerprint: str) -> str:
    digest = hashlib.sha256()
    digest.update(b"daily-three-way-merge-v1\0")
    digest.update(base_fingerprint.encode("ascii"))
    digest.update(b"\0")
    digest.update(result_fingerprint.encode("ascii"))
    return digest.hexdigest()


def scope_for(relative: str) -> str:
    if relative.startswith("portable-runtime/.codex/skills/"):
        return "portable-codex-skills"
    if relative.startswith("portable-runtime/.codex/memories/"):
        return "portable-codex-memories"
    if relative.startswith("portable-runtime/.codex/agents/"):
        return "portable-custom-agents"
    if relative.startswith("portable-runtime/.agents/skills/"):
        return "portable-agent-skills"
    return "project"


def category_for(relative: str) -> str:
    if relative.startswith("portable-runtime/.codex/skills/yonghu-preferences/"):
        return "user-preferences-persona-overlay"
    if relative.startswith("portable-runtime/.codex/overlays/"):
        return "user-preferences-persona-overlay"
    if relative.startswith("portable-runtime/.codex/skills/"):
        return "skills"
    if relative.startswith("portable-runtime/.codex/memories/"):
        return "memories"
    if relative.startswith("portable-runtime/.codex/agents/"):
        return "custom-agents"
    if relative.startswith("portable-runtime/.agents/skills/"):
        return "agent-skills"
    if relative.startswith("skill_system/codex-v5/"):
        return "rules-and-prompts"
    if relative.startswith(("scripts/", "tests/")) or relative in {
        "START_HERE.md",
        "RESTORE_ON_NEW_MAC.md",
        "package.json",
    }:
        return "migration-validation"
    return "project-governance-knowledge"


def is_ignored(relative: Path, state_relative: Path | None) -> bool:
    if state_relative is not None and relative == state_relative:
        return True
    if any(part in IGNORED_PARTS or part.startswith("._") or ".bak-" in part for part in relative.parts):
        return True
    return relative.name.endswith(IGNORED_SUFFIXES)


def is_sensitive(relative: Path) -> bool:
    for index, part in enumerate(relative.parts):
        lowered = part.lower()
        if lowered in SENSITIVE_NAMES:
            return True
        if lowered.startswith(".env."):
            # A committed template is governed source, not runtime credential
            # state. Only the exact final filename is allowed; directories and
            # every other .env.* variant remain blocked.
            if lowered == ".env.example" and index == len(relative.parts) - 1:
                continue
            return True
    return False


def iter_files(project: Path, state_file: Path) -> list[Path]:
    roots = [project / item for item in (*GOVERNED_PROJECT_ITEMS, *PORTABLE_ITEMS)]
    try:
        state_relative = state_file.relative_to(project)
    except ValueError:
        state_relative = None
    found: dict[str, Path] = {}
    for root in roots:
        if not root.exists():
            continue
        candidates = [root] if root.is_file() else root.rglob("*")
        for path in candidates:
            if not path.is_file() or path.is_symlink():
                continue
            relative = path.relative_to(project)
            if is_ignored(relative, state_relative):
                continue
            if is_sensitive(relative):
                raise SystemExit(f"blocked_sensitive_path={relative.as_posix()}")
            found[relative.as_posix()] = path
    return [found[key] for key in sorted(found)]


def inventory(project: Path, state_file: Path) -> dict[str, dict[str, object]]:
    result: dict[str, dict[str, object]] = {}
    for path in iter_files(project, state_file):
        relative = path.relative_to(project).as_posix()
        stat = path.stat()
        result[relative] = {
            "sha256": sha256_file(path),
            "size": stat.st_size,
            "mtime_ns": stat.st_mtime_ns,
            "scope": scope_for(relative),
            "category": category_for(relative),
        }
    return result


def read_state(path: Path) -> dict[str, object] | None:
    if not path.is_file():
        return None
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"invalid_daily_state={path}:{exc}") from exc
    if state.get("schema_version") != SCHEMA_VERSION or not isinstance(state.get("files"), dict):
        raise SystemExit(f"unsupported_daily_state={path}")
    files = state["files"]
    if state.get("snapshot_fingerprint") != snapshot_fingerprint(files):
        raise SystemExit(f"daily_state_fingerprint_mismatch={path}")
    declared_categories = state.get("declared_categories")
    if (
        state.get("coverage_policy") != "complete-governed-change-set-since-accepted-state"
        or not isinstance(declared_categories, list)
        or set(declared_categories) not in (set(DECLARED_CATEGORIES), set(LEGACY_DECLARED_CATEGORIES))
        or any(
            not isinstance(metadata, dict)
            or metadata.get("category") != category_for(relative)
            for relative, metadata in files.items()
        )
    ):
        raise SystemExit(f"daily_state_coverage_mismatch={path}")
    return state


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_external_readme(delivery: Path, package_name: str, target_date: str) -> None:
    write_text(
        delivery / "README.md",
        f"""# PAISHU 每日最小迁移资产包（{target_date}）

此交付是自上一接受快照以来，全部受治理资产更新的完整增量包。它不是完整运行时，也不是覆盖安装包；“最小”表示只包含变化内容，“完整”表示受治理类别不得遗漏。`README.md` 故意位于 ZIP 外部。

## 校验

```bash
shasum -a 256 -c {package_name}.SHA256.txt
unzip -q {package_name}.zip
python3 scripts/audit_asset_pack_profile.py --profile daily --delivery-dir <本交付目录> --state-file <接收端已接受状态文件>
python3 <解压后目录>/delta/scripts/plan_daily_merge.py --delivery-dir <本交付目录> --target-root <目标运行时根目录>
```

## 接收边界

由 `CEO_SCOPE_V1` 唯一路由至 `paishu-ceo-agent`，通过包内 `plan_daily_merge.py` 先执行只读 `--dry-run` merge plan。plan 会输出稳定 `plan_id`，并区分 `safe_add`、`safe_update`、`already_applied` 与冲突；`DELETE-MANIFEST.json` 中的条目全部是 proposal-only；不得自动删除目标文件。

只有用户批准具体 plan 后，CEO Agent 才可生成精确 `--apply` 命令逐项融合。目标电脑现有运行时是默认权威；冲突不得覆盖，replace、整体覆盖和删除仍需再次单独确认。

融合后执行 profile-aware global audit，并重新验证 canonical portable runtime、live mirror、路由、技能发现、记忆边界、ZIP 与 SHA256。凭据、OAuth、浏览器 profile、插件缓存、登录态和 API key 不属于此包。
""",
    )


def zip_payload(delivery: Path, payload: Path) -> tuple[Path, Path]:
    archive = delivery / f"{payload.name}.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as handle:
        for path in sorted(payload.rglob("*")):
            if path.is_file():
                handle.write(path, path.relative_to(delivery))
    checksum_path = delivery / f"{payload.name}.SHA256.txt"
    write_text(checksum_path, f"{sha256_file(archive)}  {archive.name}\n")
    return archive, checksum_path


def atomic_write_state(path: Path, state: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    write_json(temporary, state)
    os.replace(temporary, path)


def make_state(current: dict[str, dict[str, object]], now: datetime, sequence: str | None) -> dict[str, object]:
    return {
        "schema_version": SCHEMA_VERSION,
        "updated_at": now.astimezone().isoformat(),
        "last_sequence": sequence,
        "snapshot_fingerprint": snapshot_fingerprint(current),
        "coverage_policy": "complete-governed-change-set-since-accepted-state",
        "declared_categories": list(DECLARED_CATEGORIES),
        "files": current,
    }


def build(project: Path, output_root: Path, state_file: Path, target_date: str) -> tuple[Path, dict[str, object]]:
    try:
        datetime.strptime(target_date, "%Y%m%d")
    except ValueError as exc:
        raise SystemExit("invalid_date=expected-YYYYMMDD") from exc
    if not project.is_dir():
        raise SystemExit(f"missing_project_root={project}")

    current = inventory(project, state_file)
    previous_state = read_state(state_file)
    if previous_state is None:
        raise SystemExit(f"missing_daily_state={state_file}; run --bootstrap-state first")
    previous = previous_state["files"]
    changed_paths = [
        path
        for path, metadata in current.items()
        if path not in previous or previous[path].get("sha256") != metadata["sha256"]
    ]
    deleted_paths = sorted(path for path in previous if path not in current)
    changed_paths.sort()
    if not changed_paths and not deleted_paths:
        raise SystemExit("no_daily_changes=1")

    now = datetime.now()
    sequence = now.strftime("%Y%m%d-%H%M%S-%f")
    package_name = f"PAI-Daily-Codex-Delta-{target_date}-{sequence}"
    delivery = output_root / "daily" / target_date / sequence
    if delivery.exists():
        raise SystemExit(f"delivery_exists={delivery}")
    payload = delivery / package_name
    delta = payload / "delta"
    delta.mkdir(parents=True)

    entries: list[dict[str, object]] = []
    for relative in changed_paths:
        source = project / relative
        destination = delta / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        metadata = current[relative]
        entries.append(
            {
                "path": relative,
                "sha256": metadata["sha256"],
                "size": metadata["size"],
                "scope": metadata["scope"],
                "category": metadata["category"],
            }
        )

    delete_entries = [
        {
            "path": relative,
            "previous_sha256": previous[relative]["sha256"],
            "scope": previous[relative]["scope"],
            "category": previous[relative]["category"],
        }
        for relative in deleted_paths
    ]
    base_fingerprint = previous_state.get("snapshot_fingerprint") if previous_state else None
    result_fingerprint = snapshot_fingerprint(current)
    profile = {
        "schema_version": SCHEMA_VERSION,
        "profile": "daily",
        "package_type": "daily-minimal-migration",
        "package_kind": "complete-governed-asset-change-set",
        "built_at": now.astimezone().isoformat(),
        "sequence": sequence,
        "target_date": target_date,
        "authority": "portable-runtime/.codex/skills",
        "declared_scopes": list(DECLARED_SCOPES),
        "declared_categories": list(DECLARED_CATEGORIES),
        "coverage_policy": "complete-governed-change-set-since-accepted-state",
        "selection_policy": "sha256-content-hash-against-explicit-accepted-state",
        "window_started_at": previous_state["updated_at"],
        "window_ended_at": now.astimezone().isoformat(),
        "base_state_fingerprint": base_fingerprint,
        "result_state_fingerprint": result_fingerprint,
        "merge_plan_id": merge_plan_id(str(base_fingerprint), result_fingerprint),
        "changed_count": len(entries),
        "deletion_count": len(delete_entries),
        "deletions_are_proposals": True,
        "state_update_policy": "after-successful-profile-audit-only",
        "archive_contract": "The delivery README.md is intentionally outside the ZIP.",
    }
    write_json(payload / "PACKAGE_PROFILE.json", profile)
    write_json(payload / "BASE-STATE.json", previous_state)
    write_json(payload / "MANIFEST.json", {"schema_version": SCHEMA_VERSION, "entries": entries})
    write_json(
        payload / "DELETE-MANIFEST.json",
        {"schema_version": SCHEMA_VERSION, "mode": "proposal-only", "entries": delete_entries},
    )
    write_text(
        payload / "CHECKSUMS.txt",
        "".join(f"{entry['sha256']}  delta/{entry['path']}\n" for entry in entries),
    )
    write_external_readme(delivery, package_name, target_date)
    zip_payload(delivery, payload)

    next_state = make_state(current, now, sequence)
    return delivery, next_state


def main() -> int:
    args = parse_args()
    project = Path(args.project_root).expanduser().resolve()
    output_root = Path(args.output_root).expanduser()
    if not output_root.is_absolute():
        output_root = project / output_root
    state_file = Path(args.state_file).expanduser()
    if not state_file.is_absolute():
        state_file = project / state_file

    state_file = state_file.resolve()
    if args.bootstrap_state:
        if state_file.exists():
            raise SystemExit(f"daily_state_exists={state_file}; bootstrap never replaces accepted state")
        now = datetime.now()
        current = inventory(project, state_file)
        atomic_write_state(state_file, make_state(current, now, None))
        print(f"state_file={state_file}")
        print("daily_state_bootstrapped=1")
        return 0

    delivery, next_state = build(project, output_root.resolve(), state_file, args.date)
    audit = Path(__file__).resolve().parent / "audit_asset_pack_profile.py"
    result = subprocess.run(
        [
            sys.executable,
            str(audit),
            "--profile",
            "daily",
            "--delivery-dir",
            str(delivery),
            "--state-file",
            str(state_file),
        ],
        check=False,
    )
    if result.returncode:
        print("daily_state_updated=0", file=sys.stderr)
        return result.returncode
    atomic_write_state(state_file, next_state)
    print(f"delivery_dir={delivery}")
    print(f"state_file={state_file}")
    print("daily_state_updated=1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
