#!/usr/bin/env python3
"""Build a complete personal migration pack or a sanitized colleague derivative."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tomllib
import zipfile
from datetime import date
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
PORTABLE_RUNTIME = PROJECT / "portable-runtime"
EXCLUDED_NAMES = {".DS_Store", "__pycache__", ".git"}
COLLEAGUE_POLICY_VERSION = "depersonalized-commercial-sensitive-redaction-v2"
CUSTOM_AGENT_REQUIRED_FIELDS = ("name", "description", "developer_instructions")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("personal", "colleague"), required=True)
    parser.add_argument("--output-root", default="output/asset-packs")
    parser.add_argument("--date", default=date.today().strftime("%Y%m%d"), help="YYYYMMDD delivery suffix.")
    parser.add_argument("--replace", action="store_true", help="Replace only this profile/date delivery directory.")
    return parser.parse_args()


def ignore_copy(_: str, names: list[str]) -> set[str]:
    return {
        name
        for name in names
        if name in EXCLUDED_NAMES
        or ".bak-" in name
        or name.endswith((".pyc", ".pyo", ".swp"))
    }


def copy_tree(source: Path, destination: Path) -> None:
    shutil.copytree(source, destination, ignore=ignore_copy, dirs_exist_ok=True)


def copy_item(source: Path, payload: Path) -> None:
    destination = payload / source.relative_to(PROJECT)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.is_dir():
        copy_tree(source, destination)
    else:
        shutil.copy2(source, destination)


def remove_path(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    elif path.exists() or path.is_symlink():
        path.unlink()


def validate_personal_custom_agents(root: Path) -> list[Path]:
    definitions = sorted(path for path in root.glob("*.toml") if path.is_file()) if root.is_dir() else []
    if not definitions:
        raise SystemExit(f"missing_personal_custom_agents={root}")
    names: list[str] = []
    for path in definitions:
        try:
            payload = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
            raise SystemExit(f"invalid_custom_agent_toml={path}:{exc}") from exc
        for field in CUSTOM_AGENT_REQUIRED_FIELDS:
            value = payload.get(field)
            if not isinstance(value, str) or not value.strip():
                raise SystemExit(f"invalid_custom_agent_field={path}:{field}")
        names.append(str(payload["name"]).strip())
    if len(names) != len(set(names)):
        raise SystemExit("duplicate_custom_agent_names=1")
    return definitions


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_fingerprint(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(part in EXCLUDED_NAMES or part.startswith("._") for part in path.relative_to(root).parts):
            continue
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(sha256_file(path).encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def decodable_text(path: Path) -> str | None:
    try:
        raw = path.read_bytes()
    except OSError:
        return None
    if b"\0" in raw:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def sanitize_identifier(value: str) -> str:
    replacements = (
        ("PAI总牛逼！", "PAIHANG Cool Job"),
        ("PAI总牛逼!", "PAIHANG Cool Job"),
        ("PAI总牛逼", "PAIHANG Cool Job"),
        ("PAI总", "PAIHANG"),
        ("PAI-zong-NB", "PAIHANG"),
        ("PAI-zong", "PAIHANG"),
        ("PAISHU", "PAIHANG"),
        ("Paishu", "Shenlan"),
        ("paishu", "PAIHANG"),
        ("/Users/hinchamtsang", "$HOME"),
        ("hinchamtsang", "PAIHANG-user"),
        ("GPT Codex PAISHU HONE", "PAIHANG Codex Runtime"),
        ("迪丽热巴", "PAIHANG assistant"),
    )
    for before, after in replacements:
        value = value.replace(before, after)
    return value


def sanitize_colleague_copy(payload: Path) -> None:
    """Transform only the staging derivative; never touch source/live/portable roots."""
    for path in sorted(payload.rglob("*")):
        if not path.is_file():
            continue
        original = decodable_text(path)
        if original is None:
            continue
        transformed = sanitize_identifier(original)
        if transformed != original:
            path.write_text(transformed, encoding="utf-8")
    for path in sorted(payload.rglob("*"), key=lambda item: len(item.parts), reverse=True):
        replacement = sanitize_identifier(path.name)
        if replacement == path.name:
            continue
        target = path.with_name(replacement)
        if target.exists():
            raise SystemExit(f"sanitized_path_collision={target}")
        path.rename(target)


def write_runtime_rule_memory(path: Path) -> None:
    write_text(
        path,
        """# PAIHANG Runtime and Rule Memory

Read When: After installing the colleague package or before changing runtime assets.
Owner: PAIHANG runtime administrator.
Update Trigger: Sanitized portable runtime baseline, installed skills, restore boundary, package profile, or global audit result changes.
Validation: Run the target owner's `paishu-ceo-agent` through `CEO_SCOPE_V1` for a read-only profile-aware global audit after restore.

## Runtime Continuity

- Treat the canonical portable runtime, live runtime, delivery folder, and ZIP as distinct layers.
- Preserve the target machine's Codex-managed `.system` skills during restore.
- Re-authenticate external services on the target computer; never copy secrets, OAuth state, browser profiles, plugin caches, app login state, or API keys.

## Rule Memory

- This colleague delivery keeps reusable runtime and rule memory only. Personal identities, owner profiles, overlays, project memories, project knowledge, and historical task summaries are intentionally excluded.
- Use exactly one active PAIHANG source route in this derivative. Compatibility groups are lookup metadata, not additional active routes.
- Verify the delivery SHA256, profile contract, installed-skill discovery, and post-restore global audit before normal work.

## Post-Install Gate

Open Codex from the extracted package root and submit a read-only profile-aware global-audit request. The host must route it through `CEO_SCOPE_V1` to the target owner's `paishu-ceo-agent`, the sole same-class entrypoint. Because this colleague package intentionally excludes personal custom Agents, an unavailable target CEO Agent is `manual_check`, not permission to fall back to a Skill.
""",
    )


def prepare_colleague_runtime(payload: Path) -> None:
    runtime = payload / "portable-runtime"
    memories = runtime / ".codex/memories"
    remove_path(memories)
    write_runtime_rule_memory(memories / "RUNTIME_RULES.md")

    preferences = runtime / ".codex/skills/yonghu-preferences"
    # Personal custom agents can embed owner-specific instructions and are not
    # a shareable colleague capability. Leave the target machine's agents alone.
    remove_path(runtime / ".codex/agents")
    # The colleague profile does not carry project service source. Disable the
    # source-bound vector-service skill instead of shipping a broken runtime
    # reference or silently embedding a branded service tree.
    remove_path(runtime / ".codex/skills/paishu-vector-knowledge-service")
    remove_path(preferences / "scripts/setup-project-maintenance.mjs")
    write_text(
        preferences / "references/owner.json",
        json.dumps(
            {
                "user_display_name": "PAIHANG",
                "assistant_display_name": "PAIHANG",
                "fixed_ending": "PAIHANG Cool Job",
                "scope": "colleague-distribution-default",
                "status": "active",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
    )
    communication = preferences / "user-skills/communication-style.md"
    with communication.open("a", encoding="utf-8") as handle:
        handle.write(
            "\n## PAIHANG Distribution Default\n\n"
            "- Default distribution identifier: `PAIHANG`.\n"
            "- When a fixed closing phrase is required, use `PAIHANG Cool Job`.\n"
        )


def write_guarded_restore_script(path: Path, *, include_personal_agents: bool) -> None:
    required_agent_dir = (
        " portable-runtime/.codex/agents" if include_personal_agents else ""
    )
    custom_agent_status = (
        "portable_to_live_exact_a4_required"
        if include_personal_agents
        else "skipped_personal_agents_excluded_target_untouched"
    )
    write_text(
        path,
        f"""#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${{BASH_SOURCE[0]}}")/.." && pwd)"
cd "$ROOT"

if [[ "${{1:-}}" == "--apply" ]]; then
  echo "restore_apply_forbidden=1" >&2
  echo "mutation_authority=false" >&2
  echo "next_step=bind_exact_portable_to_live_a4_plan" >&2
  exit 2
elif [[ "${{1:-}}" != "--dry-run" ]]; then
  echo "usage: scripts/restore_on_new_mac.sh --dry-run" >&2
  exit 2
fi

for required in portable-runtime/.codex/skills portable-runtime/.codex/memories portable-runtime/.agents/skills{required_agent_dir}; do
  [[ -d "$required" ]] || {{ echo "missing_required_runtime_dir=$required" >&2; exit 1; }}
done
echo "restore_preview_source=portable-runtime"
echo "restore_preview_target=$HOME/.codex,$HOME/.agents"
echo "restore_preview_semantics=exact_portable_to_live_a4_required"
echo "mutation_authority=false"
echo "custom_agent_restore={custom_agent_status}"
echo "restore_dry_run_ready=0"
echo "next_step=obtain_exact_plan_prehash_a4_approval_and_platform_permission"
""",
    )
    path.chmod(0o755)


def write_payload_profile(payload: Path, profile: str, input_fingerprint: str) -> None:
    metadata: dict[str, object] = {
        "profile": profile,
        "built_at": date.today().isoformat(),
        "archive_contract": "The delivery README.md is intentionally outside the ZIP.",
        "restore_contract": "read-only-preview-exact-portable-to-live-a4",
    }
    if profile == "personal":
        metadata.update(
            {
                "package_kind": "complete-full-owner-codex-migration-install-pack",
                "purpose": "Complete owner-local Codex runtime migration, excluding only platform-managed and credential-bearing assets.",
                "memory_policy": "Preserve full portable personal runtime and project memory.",
                "skill_authority": "portable-runtime/.codex/skills",
                "custom_agent_authority": "portable-runtime/.codex/agents",
                "custom_agent_policy": "complete-personal-custom-agent-runtime",
                "custom_agent_count": len(list((payload / "portable-runtime/.codex/agents").glob("*.toml"))),
                "portable_runtime_fingerprint": tree_fingerprint(payload / "portable-runtime"),
            }
        )
    else:
        metadata.update(
            {
                "package_kind": "shareable-codex-install-asset-pack",
                "privacy_policy": "depersonalized-and-commercial-sensitive-redacted",
                "purpose": "Shareable Codex installation asset package generated only from a depersonalized and commercial-sensitive-redacted staging copy.",
                "memory_policy": "Retain generated runtime and rule memory; exclude personal identity and project memory.",
                "brand": "PAIHANG",
                "fixed_ending": "PAIHANG Cool Job",
                "build_origin": "staging-copy",
                "sanitization_policy": COLLEAGUE_POLICY_VERSION,
                "portable_input_fingerprint": input_fingerprint,
                "sanitized_runtime_fingerprint": tree_fingerprint(payload / "portable-runtime"),
                "skill_authority": "portable-runtime/.codex/skills",
                "custom_agent_policy": "excluded-personal-custom-agents",
                "custom_agent_count": 0,
                "capability_exclusions": {
                    "local-vector-knowledge-service": "disabled because its project service source is not bundled in the colleague profile",
                    "personal-custom-agents": "excluded because owner-specific custom-agent instructions are not colleague-distribution assets"
                },
            }
        )
    write_text(payload / "PACKAGE_PROFILE.json", json.dumps(metadata, ensure_ascii=False, indent=2) + "\n")


def write_external_readme(delivery: Path, payload_name: str, profile: str) -> None:
    if profile == "personal":
        title = "完整满血版个人迁移安装包"
        identity = "此包完整保留个人 Codex 能力、偏好、规则、记忆和项目资产；只排除平台管理的 `.system` 与凭据/登录态。"
    else:
        title = "PAIHANG 同事可共享 Codex 安装资产包"
        identity = "此包已去个人化并移除商业敏感信息，保留可复用 Skills、通用规则与提示词、必要运行规则记忆、安装恢复工具及完整验证链路。"
    write_text(
        delivery / "README.md",
        f"""# {title} 安装说明

{identity}

此 `README.md` 故意位于 ZIP 外部；它是交付给 Codex 的安装说明书，不会被压缩进包内。

## 1. 校验与解压

在本文件所在目录执行：

```bash
shasum -a 256 -c {payload_name}.SHA256.txt
unzip -q {payload_name}.zip
cd {payload_name}
```

## 2. 恢复运行资产

先做只读预演：

```bash
bash scripts/restore_on_new_mac.sh --dry-run
```

包内脚本不提供 apply；它不能使用 `rsync --delete` 或 `rm -rf` 绕过治理。真实恢复必须由宿主为精确 Portable→Live 目标冻结 prehash/plan，分别取得 A4 批准与平台权限并通过严格 preflight。恢复会保留新电脑 Codex 自带的 `.system` skills。不要手动复制 OAuth、浏览器 profile、插件缓存、登录态或 API key；相关服务请在新电脑重新认证。

## 3. 触发 Codex 全局审核

完成恢复后，保持终端位于已解压包根目录，重新打开 Codex，并向 Codex 发送以下指令：

```text
对已安装运行时执行只读 profile-aware global audit：宿主先按 CEO_SCOPE_V1 自动派出唯一的 paishu-ceo-agent；识别 PACKAGE_PROFILE.json 的 {profile} profile；检查 canonical portable runtime、live runtime、技能发现、路由、运行/规则记忆、敏感信息与身份/项目记忆边界、README 包外契约、包 SHA256；先报告 Cleaner P0-P4 清理优先级和独立 G01-G15 治理发现，任何修复另走绑定计划与批准。若目标电脑尚无个人 paishu-ceo-agent，标记 manual_check，不得回退到同类 Skill。
```

只有该 global audit 通过后，才把此运行时作为后续工作的基线。
""",
    )


def zip_payload(delivery: Path, payload: Path) -> tuple[Path, Path]:
    archive = delivery / f"{payload.name}.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as handle:
        for path in sorted(payload.rglob("*")):
            if path.is_file() and path.name != ".DS_Store":
                handle.write(path, path.relative_to(delivery))
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    checksum_path = delivery / f"{payload.name}.SHA256.txt"
    write_text(checksum_path, f"{checksum}  {archive.name}\n")
    return archive, checksum_path


def build(profile: str, output_root: Path, suffix: str, replace: bool) -> Path:
    if not PORTABLE_RUNTIME.is_dir():
        raise SystemExit(f"missing_portable_runtime={PORTABLE_RUNTIME}")
    if profile == "personal":
        validate_personal_custom_agents(PORTABLE_RUNTIME / ".codex/agents")
    input_fingerprint = tree_fingerprint(PORTABLE_RUNTIME)
    package_name = f"PAI-Personal-Codex-Asset-Pack-{suffix}" if profile == "personal" else f"PAIHANG-Codex-Colleague-Asset-Pack-{suffix}"
    delivery = output_root / profile / suffix
    if delivery.exists():
        if not replace:
            raise SystemExit(f"delivery_exists={delivery}; use --replace only for this profile/date delivery")
        remove_path(delivery)
    payload = delivery / package_name
    payload.mkdir(parents=True)

    # All transformations below happen only inside this fresh staging directory.
    copy_item(PORTABLE_RUNTIME, payload)
    if profile == "personal":
        for item in (
            "skill_system/codex-v5",
            "scripts",
            "services/paishu-vector-knowledge-service",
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
        ):
            source = PROJECT / item
            if not source.exists():
                raise SystemExit(f"missing_required_item={item}")
            copy_item(source, payload)
        # The delivery-specific README is intentionally external; carrying the
        # workspace README at the payload root would violate that contract.
        remove_path(payload / "README.md")
        remove_path(payload / "portable-runtime/.codex/skills/.system")
        write_guarded_restore_script(
            payload / "scripts/restore_on_new_mac.sh",
            include_personal_agents=True,
        )
    else:
        remove_path(payload / "portable-runtime/.codex/skills/.system")
        prepare_colleague_runtime(payload)
        write_guarded_restore_script(
            payload / "scripts/restore_on_new_mac.sh",
            include_personal_agents=False,
        )
        sanitize_colleague_copy(payload)

    write_payload_profile(payload, profile, input_fingerprint)
    write_external_readme(delivery, package_name, profile)
    zip_payload(delivery, payload)
    return delivery


def main() -> int:
    args = parse_args()
    output_root = (PROJECT / args.output_root).resolve()
    delivery = build(args.profile, output_root, args.date, args.replace)
    audit = PROJECT / "scripts/audit_asset_pack_profile.py"
    result = subprocess.run(
        ["python3", str(audit), "--profile", args.profile, "--delivery-dir", str(delivery)],
        check=False,
    )
    if result.returncode:
        return result.returncode
    restore_audit = PROJECT / "scripts/audit_asset_pack_restore_contract.py"
    restore_result = subprocess.run(
        ["python3", str(restore_audit), "--profile", args.profile, "--delivery-dir", str(delivery)],
        check=False,
    )
    if restore_result.returncode:
        return restore_result.returncode
    print(f"delivery_dir={delivery}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
