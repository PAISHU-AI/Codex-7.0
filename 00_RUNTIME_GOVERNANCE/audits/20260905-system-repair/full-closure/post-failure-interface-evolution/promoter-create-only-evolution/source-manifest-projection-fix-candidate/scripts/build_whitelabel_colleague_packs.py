#!/usr/bin/env python3
"""Build Mac and Windows white-label colleague packs from the sanitized profile."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from datetime import date
from pathlib import Path

from current_package_contract import (
    ASSET_PACKAGE_WORKSPACE_ROOT,
    COLLEAGUE_MAC_DELIVERY_DIR,
    COLLEAGUE_WINDOWS_DELIVERY_DIR,
    remove_delivery_surface_contents,
)


PROJECT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_ROOT = PROJECT / ASSET_PACKAGE_WORKSPACE_ROOT
PROMPTS_DIR = PROJECT / "skill_system/codex-v5"
RUNTIME_PROMPT = PROMPTS_DIR / "codex-prompt-v6.0-runtime.md"
FULL_PROMPT = PROMPTS_DIR / "codex-prompt-v6.0-full.md"
TEXT_SUFFIXES = {
    ".md",
    ".txt",
    ".json",
    ".toml",
    ".yaml",
    ".yml",
    ".sh",
    ".ps1",
    ".py",
    ".js",
    ".mjs",
    ".ts",
    ".tsx",
    ".css",
    ".html",
    ".csv",
}

ROLE_PLACEHOLDERS = {
    "assistant": {
        "placeholder": "<RoleAssistant>",
        "duty": "任务入口与路由专家",
        "default": "小灵",
        "sources": ("刘亦菲", "PAIHANG assistant"),
    },
    "host": {
        "placeholder": "<RoleHost>",
        "duty": "任务编排与交付专家",
        "default": "总控官",
        "sources": ("彼得·德鲁克",),
    },
    "architect": {
        "placeholder": "<RoleArchitect>",
        "duty": "系统架构专家",
        "default": "架构官",
        "sources": ("马丁·福勒",),
    },
    "coder": {
        "placeholder": "<RoleCoder>",
        "duty": "软件实现专家",
        "default": "工程师",
        "sources": ("林纳斯·托瓦兹",),
    },
    "debugger": {
        "placeholder": "<RoleDebugger>",
        "duty": "故障诊断专家",
        "default": "排障官",
        "sources": ("布兰登·格雷格",),
    },
    "project_assistant": {
        "placeholder": "<RoleProjectAssistant>",
        "duty": "项目知识与状态专家",
        "default": "项目官",
        "sources": ("蒂亚戈·福特",),
    },
    "rule_governor": {
        "placeholder": "<RoleRuleGovernor>",
        "duty": "运行时治理专家",
        "default": "规则官",
        "sources": ("吉恩·金",),
    },
    "research": {
        "placeholder": "<RoleResearchExpert>",
        "duty": "研究与事实核验专家",
        "default": "研究官",
        "sources": ("卡尔·萨根",),
    },
    "content": {
        "placeholder": "<RoleContentExpert>",
        "duty": "内容策略与文案专家",
        "default": "内容官",
        "sources": ("大卫·奥格威",),
    },
    "office": {
        "placeholder": "<RoleOfficeExpert>",
        "duty": "文档与办公交付专家",
        "default": "文档官",
        "sources": ("爱德华·塔夫特",),
    },
    "product": {
        "placeholder": "<RoleProductExpert>",
        "duty": "产品与需求专家",
        "default": "产品官",
        "sources": ("马蒂·卡根",),
    },
    "design": {
        "placeholder": "<RoleDesignExpert>",
        "duty": "UI/UX 与视觉设计专家",
        "default": "设计官",
        "sources": ("唐·诺曼",),
    },
    "security": {
        "placeholder": "<RoleSecurityExpert>",
        "duty": "安全与权限专家",
        "default": "安全官",
        "sources": ("布鲁斯·施奈尔",),
    },
    "automation": {
        "placeholder": "<RoleAutomationExpert>",
        "duty": "自动化与发布专家",
        "default": "自动化官",
        "sources": ("杰兹·亨布尔",),
    },
    "runtime_agent": {
        "placeholder": "<RoleRuntimeAgentExpert>",
        "duty": "Agent 与工具集成专家",
        "default": "运行官",
        "sources": ("安德烈·卡帕西",),
    },
    "multimedia": {
        "placeholder": "<RoleMultimediaExpert>",
        "duty": "多媒体与生成媒体专家",
        "default": "视觉官",
        "sources": ("雷菲克·阿纳多尔",),
    },
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", default=date.today().strftime("%Y%m%d"))
    parser.add_argument("--output-root", default=str(DEFAULT_OUTPUT_ROOT))
    parser.add_argument("--replace", action="store_true")
    return parser.parse_args()


def remove_path(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    elif path.exists() or path.is_symlink():
        path.unlink()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_checksum_inventory(root: Path, checksum_name: str = "CHECKSUMS.sha256") -> None:
    if not root.is_dir():
        return
    checksum_path = root / checksum_name
    excluded_names = {".DS_Store", "__pycache__", ".pytest_cache", ".git", ".venv"}
    lines: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path == checksum_path:
            continue
        relative = path.relative_to(root)
        if any(part in excluded_names or part.startswith("._") for part in relative.parts):
            continue
        if path.name == ".env" or path.name.startswith(".env.") or path.suffix in {".pyc", ".pyo", ".swp"}:
            continue
        lines.append(f"{sha256_file(path)}  {relative.as_posix()}\n")
    write_text(checksum_path, "".join(lines))


def write_text(path: Path, text: str, executable: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if executable:
        path.chmod(0o755)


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


def template_text_files(root: Path) -> None:
    replacements: list[tuple[str, str]] = []
    for role in ROLE_PLACEHOLDERS.values():
        placeholder = f"{role['placeholder']}（{role['duty']}）"
        for source in role["sources"]:
            replacements.insert(0, (f"{source}（{role['duty']}）", placeholder))
            replacements.insert(0, (f"{source}({role['duty']})", placeholder))
            replacements.append((source, str(role["placeholder"])))
    replacements.extend(
        [
            ("任务入口与路由专家<RoleAssistant>", "<RoleAssistant>（任务入口与路由专家）"),
            ("任务编排与交付专家<RoleHost>", "<RoleHost>（任务编排与交付专家）"),
            ("系统架构专家<RoleArchitect>", "<RoleArchitect>（系统架构专家）"),
            ("软件实现专家<RoleCoder>", "<RoleCoder>（软件实现专家）"),
            ("故障诊断专家<RoleDebugger>", "<RoleDebugger>（故障诊断专家）"),
            ("项目知识与状态专家<RoleProjectAssistant>", "<RoleProjectAssistant>（项目知识与状态专家）"),
            ("运行时治理专家<RoleRuleGovernor>", "<RoleRuleGovernor>（运行时治理专家）"),
            ("研究与事实核验专家<RoleResearchExpert>", "<RoleResearchExpert>（研究与事实核验专家）"),
            ("内容策略与文案专家<RoleContentExpert>", "<RoleContentExpert>（内容策略与文案专家）"),
            ("内容策略与文案专家<RoleContentExpert>", "<RoleContentExpert>（内容策略与文案专家）"),
            ("文档与办公交付专家<RoleOfficeExpert>", "<RoleOfficeExpert>（文档与办公交付专家）"),
            ("产品与需求专家<RoleProductExpert>", "<RoleProductExpert>（产品与需求专家）"),
            ("UI/UX 与视觉设计专家<RoleDesignExpert>", "<RoleDesignExpert>（UI/UX 与视觉设计专家）"),
            ("安全与权限专家<RoleSecurityExpert>", "<RoleSecurityExpert>（安全与权限专家）"),
            ("自动化与发布专家<RoleAutomationExpert>", "<RoleAutomationExpert>（自动化与发布专家）"),
            ("Agent 与工具集成专家<RoleRuntimeAgentExpert>", "<RoleRuntimeAgentExpert>（Agent 与工具集成专家）"),
            ("多媒体与生成媒体专家<RoleMultimediaExpert>", "<RoleMultimediaExpert>（多媒体与生成媒体专家）"),
            ("PAIHANG Cool Job", "<UserName>牛逼！"),
            ("PAIHANG Codex Runtime", "GPT Codex <UserName> HONE"),
            ("PAIHANG-user", "<UserName>"),
            ("PAIHANG", "<UserName>"),
        ]
    )

    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        original = decodable_text(path)
        if original is None:
            continue
        transformed = original
        for before, after in replacements:
            transformed = transformed.replace(before, after)
        if transformed != original:
            path.write_text(transformed, encoding="utf-8")


def colleague_system_prompt_text(source: Path) -> str:
    text = source.read_text(encoding="utf-8")
    for before, after in (
        ("PAI总牛逼！", "PAIHANG Cool Job"),
        ("PAI总牛逼!", "PAIHANG Cool Job"),
        ("PAI总牛逼", "PAIHANG Cool Job"),
        ("PAI总", "PAIHANG"),
        ("PAI-zong-NB", "PAIHANG"),
        ("PAI-zong", "PAIHANG"),
        ("PAISHU", "PAIHANG"),
        ("Paishu", "Paihang"),
        ("paishu", "paihang"),
        ("/Users/hinchamtsang", "$HOME"),
        ("hinchamtsang", "PAIHANG-user"),
        ("GPT Codex PAISHU HONE", "PAIHANG Codex Runtime"),
        ("刘亦菲", "PAIHANG assistant"),
    ):
        text = text.replace(before, after)
    for role in ROLE_PLACEHOLDERS.values():
        placeholder = f"{role['placeholder']}（{role['duty']}）"
        for source_name in role["sources"]:
            text = text.replace(f"{source_name}（{role['duty']}）", placeholder)
            text = text.replace(f"{source_name}({role['duty']})", placeholder)
            text = text.replace(source_name, str(role["placeholder"]))
    for before, after in (
        ("任务入口与路由专家<RoleAssistant>", "<RoleAssistant>（任务入口与路由专家）"),
        ("任务编排与交付专家<RoleHost>", "<RoleHost>（任务编排与交付专家）"),
        ("系统架构专家<RoleArchitect>", "<RoleArchitect>（系统架构专家）"),
        ("软件实现专家<RoleCoder>", "<RoleCoder>（软件实现专家）"),
        ("故障诊断专家<RoleDebugger>", "<RoleDebugger>（故障诊断专家）"),
        ("项目知识与状态专家<RoleProjectAssistant>", "<RoleProjectAssistant>（项目知识与状态专家）"),
        ("运行时治理专家<RoleRuleGovernor>", "<RoleRuleGovernor>（运行时治理专家）"),
        ("研究与事实核验专家<RoleResearchExpert>", "<RoleResearchExpert>（研究与事实核验专家）"),
        ("内容策略与文案专家<RoleContentExpert>", "<RoleContentExpert>（内容策略与文案专家）"),
        ("文档与办公交付专家<RoleOfficeExpert>", "<RoleOfficeExpert>（文档与办公交付专家）"),
        ("产品与需求专家<RoleProductExpert>", "<RoleProductExpert>（产品与需求专家）"),
        ("UI/UX 与视觉设计专家<RoleDesignExpert>", "<RoleDesignExpert>（UI/UX 与视觉设计专家）"),
        ("安全与权限专家<RoleSecurityExpert>", "<RoleSecurityExpert>（安全与权限专家）"),
        ("自动化与发布专家<RoleAutomationExpert>", "<RoleAutomationExpert>（自动化与发布专家）"),
        ("Agent 与工具集成专家<RoleRuntimeAgentExpert>", "<RoleRuntimeAgentExpert>（Agent 与工具集成专家）"),
        ("多媒体与生成媒体专家<RoleMultimediaExpert>", "<RoleMultimediaExpert>（多媒体与生成媒体专家）"),
        ("PAIHANG Cool Job", "<UserName>牛逼！"),
        ("PAIHANG Codex Runtime", "GPT Codex <UserName> HONE"),
        ("PAIHANG-user", "<UserName>"),
        ("PAIHANG", "<UserName>"),
    ):
        text = text.replace(before, after)
    return text


def write_packaged_system_prompts(target: Path, label: str) -> None:
    write_text(target / f"{label}.system-prompt-runtime.md", colleague_system_prompt_text(RUNTIME_PROMPT))
    write_text(target / f"{label}.system-prompt-full.md", colleague_system_prompt_text(FULL_PROMPT))


def role_defaults_json() -> str:
    payload = {
        key: {
            "placeholder": value["placeholder"],
            "duty": value["duty"],
            "default": value["default"],
        }
        for key, value in ROLE_PLACEHOLDERS.items()
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def install_guide(platform: str, destination_hint: str, script_name: str) -> str:
    return f"""# Codex HONE 同事白标安装包（{platform}）

此包是安装时白标衍生包。安装脚本会先询问姓名或品牌名，再把 `<UserName>`、固定结尾和角色显示名写入目标项目副本，并把包内 portable runtime 安装到当前用户的 Codex runtime 镜像。

## 安装

解压后在本目录运行：

```bash
{script_name}
```

目标目录：

```text
{destination_hint}
```

## 角色命名

- 快速模式：使用内置通用角色名，例如 `小灵（任务入口与路由专家）`、`总控官（任务编排与交付专家）`、`规则官（运行时治理专家）`。
- 高级模式：逐个输入每个角色的显示名，职责括号保持不变。

## 边界

- 安装脚本会创建项目落盘文件夹、替换白标占位符，并写入当前用户的 Codex runtime 镜像。
- Runtime 写入目标为当前用户的 `.codex/skills`、`.codex/agents` 和 `.agents/skills`；同事包不写入 `.codex/memories`。
- 写入前会检查同路径冲突；目标已存在且内容不同会失败退出，不删除、不覆盖冲突文件。
- 安装脚本不会复制 secrets、OAuth、浏览器登录态、插件缓存或源方 personal custom Agents；它只用个人化脚本生成目标用户自己的模板 Agents。
- 安装后重新打开 Codex，并运行包内验证或只读 global audit。

## 满血能力框架

包内包含 `tools/colleague-full-framework/` 和
`tools/personalize/create_personal_codex_capabilities.py`。主安装器会用目标
用户输入的姓名/品牌名与英文能力前缀执行 `--agent-set full`，生成：

- 16 个目标用户自有 Custom Agent 模板：CEO、12 个 C-Level、Cleaner、Content Design、Field Delivery；
- 空 `knowledge-retrieval/` 结构；
- 目标用户自己的 capability-builder Skill；
- 干净的 `AGENTS.md` 与治理规则；
- `docs/design/visual-layout-rules.md` 与
  `docs/design/content-file-output-rules.md`，用于承接通用视觉、排版和正式
  文件输出标准。

这些规则是白标模板，不包含源方长记忆原文、私人案例、项目证据、知识库正文、
数据库或凭据。

## 向量知识库

包内已包含 `tools/vector-knowledge-service-kit/` 和个人能力初始化脚本
`tools/personalize/create_personal_codex_capabilities.py`。主安装完成后，
Codex runtime 会拥有向量知识库 Skill；本地服务部署仍需在目标电脑单独
执行包内安装器，默认先 dry-run，apply 时使用目标用户自己的
`SILICONFLOW_API_KEY`，再摄取他自己的知识目录。
"""


def mac_bootstrap_installer(zip_name: str, script_name: str) -> str:
    template = """#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZIP_PATH="${1:-"$SCRIPT_DIR/__ZIP_NAME__"}"

if [[ ! -f "$ZIP_PATH" ]]; then
  echo "找不到 Mac 安装 ZIP：$ZIP_PATH" >&2
  echo "用法：bash __SCRIPT_NAME__ /path/to/__ZIP_NAME__" >&2
  exit 2
fi

WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/codex-hone-colleague-mac.XXXXXX")"
cleanup() {
  rm -rf "$WORKDIR"
}
trap cleanup EXIT

unzip -q "$ZIP_PATH" -d "$WORKDIR"
INSTALLER="$(find "$WORKDIR" -maxdepth 3 -type f -name install_mac.sh | head -n 1)"
if [[ -z "$INSTALLER" ]]; then
  echo "ZIP 内未找到 install_mac.sh" >&2
  exit 3
fi

chmod +x "$INSTALLER"
cd "$(dirname "$INSTALLER")"
bash "$INSTALLER"
"""
    return template.replace("__ZIP_NAME__", zip_name).replace("__SCRIPT_NAME__", script_name)


def windows_bootstrap_installer(zip_name: str, script_name: str) -> str:
    template = r"""param(
  [string]$ZipPath = ""
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if ([string]::IsNullOrWhiteSpace($ZipPath)) {
  $ZipPath = Join-Path $ScriptDir "__ZIP_NAME__"
}

if (-not (Test-Path -LiteralPath $ZipPath -PathType Leaf)) {
  throw "找不到 Windows 安装 ZIP：$ZipPath。用法：powershell -ExecutionPolicy Bypass -File .\__SCRIPT_NAME__ -ZipPath C:\path\__ZIP_NAME__"
}

$TempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("codex-hone-colleague-windows-" + [System.Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $TempRoot | Out-Null

try {
  Expand-Archive -LiteralPath $ZipPath -DestinationPath $TempRoot -Force
  $Installer = Get-ChildItem -LiteralPath $TempRoot -Recurse -File -Filter "install_windows.ps1" | Select-Object -First 1
  if ($null -eq $Installer) {
    throw "ZIP 内未找到 install_windows.ps1"
  }
  powershell -ExecutionPolicy Bypass -File $Installer.FullName
}
finally {
  Remove-Item -LiteralPath $TempRoot -Recurse -Force -ErrorAction SilentlyContinue
}
"""
    return template.replace("__ZIP_NAME__", zip_name).replace("__SCRIPT_NAME__", script_name)


def mac_installer() -> str:
    return """#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

read -r -p "请输入你的姓名或品牌名：" USER_NAME
USER_NAME="${USER_NAME#"${USER_NAME%%[![:space:]]*}"}"
USER_NAME="${USER_NAME%"${USER_NAME##*[![:space:]]}"}"
if [[ -z "$USER_NAME" ]]; then
  echo "姓名或品牌名不能为空" >&2
  exit 2
fi
if [[ "$USER_NAME" == *"/"* || "$USER_NAME" == *":"* ]]; then
  echo "姓名或品牌名不能包含 / 或 :" >&2
  exit 2
fi

read -r -p "请输入英文能力前缀 [默认 codex-user]：" CAPABILITY_PREFIX
CAPABILITY_PREFIX="${CAPABILITY_PREFIX:-codex-user}"
CAPABILITY_PREFIX="${CAPABILITY_PREFIX#"${CAPABILITY_PREFIX%%[![:space:]]*}"}"
CAPABILITY_PREFIX="${CAPABILITY_PREFIX%"${CAPABILITY_PREFIX##*[![:space:]]}"}"
if [[ "$CAPABILITY_PREFIX" == *"/"* || "$CAPABILITY_PREFIX" == *":"* ]]; then
  echo "英文能力前缀不能包含 / 或 :" >&2
  exit 2
fi

echo "角色命名模式：1) 快速模式  2) 高级模式"
read -r -p "请选择 [1/2，默认 1]：" ROLE_MODE
ROLE_MODE="${ROLE_MODE:-1}"

RoleAssistant="小灵"
RoleHost="总控官"
RoleArchitect="架构官"
RoleCoder="工程师"
RoleDebugger="排障官"
RoleProjectAssistant="项目官"
RoleRuleGovernor="规则官"
RoleResearchExpert="研究官"
RoleContentExpert="内容官"
RoleOfficeExpert="文档官"
RoleProductExpert="产品官"
RoleDesignExpert="设计官"
RoleSecurityExpert="安全官"
RoleAutomationExpert="自动化官"
RoleRuntimeAgentExpert="运行官"
RoleMultimediaExpert="视觉官"

ask_role() {
  key="$1"
  duty="$2"
  current="$(eval "printf '%s' \\"\\${$key}\\"")"
  read -r -p "${duty}显示名 [默认 ${current}]：" value
  if [[ -n "$value" ]]; then
    eval "$key=\\$value"
  fi
}

if [[ "$ROLE_MODE" == "2" ]]; then
  ask_role RoleAssistant "任务入口与路由专家"
  ask_role RoleHost "任务编排与交付专家"
  ask_role RoleArchitect "系统架构专家"
  ask_role RoleCoder "软件实现专家"
  ask_role RoleDebugger "故障诊断专家"
  ask_role RoleProjectAssistant "项目知识与状态专家"
  ask_role RoleRuleGovernor "运行时治理专家"
  ask_role RoleResearchExpert "研究与事实核验专家"
  ask_role RoleContentExpert "内容策略与文案专家"
  ask_role RoleOfficeExpert "文档与办公交付专家"
  ask_role RoleProductExpert "产品与需求专家"
  ask_role RoleDesignExpert "UI/UX 与视觉设计专家"
  ask_role RoleSecurityExpert "安全与权限专家"
  ask_role RoleAutomationExpert "自动化与发布专家"
  ask_role RoleRuntimeAgentExpert "Agent 与工具集成专家"
  ask_role RoleMultimediaExpert "多媒体与生成媒体专家"
fi

DEST="$HOME/GPT Codex ${USER_NAME} HONE "
if [[ -e "$DEST" ]]; then
  echo "目标目录已存在：$DEST" >&2
  echo "请先移动旧目录，或换一个姓名/品牌名。" >&2
  exit 3
fi

mkdir -p "$DEST"
cp -R "$ROOT/." "$DEST/"

export WL_UserName="$USER_NAME"
export WL_RoleAssistant="$RoleAssistant"
export WL_RoleHost="$RoleHost"
export WL_RoleArchitect="$RoleArchitect"
export WL_RoleCoder="$RoleCoder"
export WL_RoleDebugger="$RoleDebugger"
export WL_RoleProjectAssistant="$RoleProjectAssistant"
export WL_RoleRuleGovernor="$RoleRuleGovernor"
export WL_RoleResearchExpert="$RoleResearchExpert"
export WL_RoleContentExpert="$RoleContentExpert"
export WL_RoleOfficeExpert="$RoleOfficeExpert"
export WL_RoleProductExpert="$RoleProductExpert"
export WL_RoleDesignExpert="$RoleDesignExpert"
export WL_RoleSecurityExpert="$RoleSecurityExpert"
export WL_RoleAutomationExpert="$RoleAutomationExpert"
export WL_RoleRuntimeAgentExpert="$RoleRuntimeAgentExpert"
export WL_RoleMultimediaExpert="$RoleMultimediaExpert"

python3 - "$DEST" <<'PY'
from __future__ import annotations
import json
import os
import sys
from pathlib import Path

root = Path(sys.argv[1])
suffixes = {".md", ".txt", ".json", ".toml", ".yaml", ".yml", ".sh", ".ps1", ".py", ".js", ".mjs", ".ts", ".tsx", ".css", ".html", ".csv"}
mapping = {"<UserName>": os.environ["WL_UserName"]}
for key, value in os.environ.items():
    if key.startswith("WL_Role"):
        mapping[f"<{key[3:]}>"] = value

for path in sorted(root.rglob("*")):
    if not path.is_file() or path.suffix.lower() not in suffixes:
        continue
    try:
        raw = path.read_bytes()
        if b"\\0" in raw:
            continue
        text = raw.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        continue
    updated = text
    for before, after in mapping.items():
        updated = updated.replace(before, after)
    if updated != text:
        path.write_text(updated, encoding="utf-8")

profile = {
    "user_name": mapping["<UserName>"],
    "destination": str(root),
    "role_names": {k[1:-1]: v for k, v in mapping.items() if k.startswith("<Role")},
    "mutation_authority": "project-folder-and-user-runtime-mirror",
}
(root / "WHITE_LABEL_PROFILE.json").write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
PY

chmod +x "$DEST/scripts/restore_on_new_mac.sh" 2>/dev/null || true
PERSONALIZER="$DEST/tools/personalize/create_personal_codex_capabilities.py"
if [[ ! -f "$PERSONALIZER" ]]; then
  echo "缺少个人化脚本：$PERSONALIZER" >&2
  exit 4
fi
PERSONALIZER_ARGS=(
  --home "$HOME"
  --workspace "$DEST"
  --owner-name "$USER_NAME"
  --brand-name "$USER_NAME"
  --prefix "$CAPABILITY_PREFIX"
  --agent-set full
)
python3 "$PERSONALIZER" --dry-run "${PERSONALIZER_ARGS[@]}" >/dev/null
python3 - "$DEST" <<'PY'
from __future__ import annotations
import hashlib
import json
import shutil
import sys
from pathlib import Path

root = Path(sys.argv[1])
home = Path.home()
runtime_pairs = [
    (root / "portable-runtime/.codex/skills", home / ".codex/skills"),
    (root / "portable-runtime/.agents/skills", home / ".agents/skills"),
]
excluded_names = {".DS_Store", "__pycache__", ".git"}
excluded_suffixes = {".pyc", ".pyo", ".swp"}

def should_skip(path: Path) -> bool:
    return any(part in excluded_names for part in path.parts) or path.suffix in excluded_suffixes

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

conflicts: list[str] = []
planned: list[tuple[Path, Path]] = []
for source_root, target_root in runtime_pairs:
    if not source_root.is_dir():
        raise SystemExit(f"missing_runtime_source={source_root}")
    for source in sorted(source_root.rglob("*")):
        if not source.is_file() or should_skip(source.relative_to(source_root)):
            continue
        target = target_root / source.relative_to(source_root)
        if target.exists():
            if not target.is_file() or digest(source) != digest(target):
                conflicts.append(str(target))
            continue
        planned.append((source, target))

if conflicts:
    for item in conflicts:
        print(f"runtime_conflict={item}", file=sys.stderr)
    print("runtime_install_aborted_before_mutation=1", file=sys.stderr)
    raise SystemExit(4)

copied = 0
for source, target in planned:
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    copied += 1

receipt = {
    "runtime_install": "complete",
    "mutation_authority": "user-runtime-mirror-no-delete-no-conflict-overwrite",
    "codex_skills_target": str(home / ".codex/skills"),
    "codex_memories_target": "skipped_colleague_profile_excludes_portable_memories",
    "agent_skills_target": str(home / ".agents/skills"),
    "personal_custom_agents": "pending_generation_from_target_owner_templates",
    "copied_files": copied,
    "conflicts": [],
}
(root / "RUNTIME_INSTALL_RECEIPT.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
PY
python3 "$PERSONALIZER" --apply "${PERSONALIZER_ARGS[@]}"
python3 - "$DEST" <<'PY'
from __future__ import annotations
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
runtime_receipt = root / "RUNTIME_INSTALL_RECEIPT.json"
init_receipt = root / "PERSONAL_CAPABILITY_INIT_RECEIPT.json"
receipt = json.loads(runtime_receipt.read_text(encoding="utf-8"))
init = json.loads(init_receipt.read_text(encoding="utf-8")) if init_receipt.is_file() else {}
receipt["personal_custom_agents"] = "generated_from_target_owner_templates"
receipt["generated_custom_agent_count"] = init.get("generated_custom_agent_count", 0)
receipt["personal_capability_init_receipt"] = str(init_receipt)
receipt["vector_service_install"] = "not_deployed_by_main_installer; use tools/vector-knowledge-service-kit separately"
runtime_receipt.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
PY
echo "安装完成：$DEST"
echo "runtime 已写入：$HOME/.codex 和 $HOME/.agents"
echo "下一步：重新打开 Codex，然后在 '$DEST' 运行只读验证。"
"""


def windows_installer() -> str:
    return r"""$ErrorActionPreference = "Stop"

$SourceRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$UserName = Read-Host "请输入你的姓名或品牌名"
$UserName = $UserName.Trim()
if ([string]::IsNullOrWhiteSpace($UserName)) {
  throw "姓名或品牌名不能为空"
}
if ($UserName -match '[\\/:*?"<>|]') {
  throw "姓名或品牌名不能包含 Windows 路径非法字符：\ / : * ? `" < > |"
}

$CapabilityPrefix = Read-Host "请输入英文能力前缀 [默认 codex-user]"
$CapabilityPrefix = $CapabilityPrefix.Trim()
if ([string]::IsNullOrWhiteSpace($CapabilityPrefix)) {
  $CapabilityPrefix = "codex-user"
}
if ($CapabilityPrefix -match '[\\/:*?"<>|]') {
  throw "英文能力前缀不能包含 Windows 路径非法字符：\ / : * ? `" < > |"
}

Write-Host "角色命名模式：1) 快速模式  2) 高级模式"
$RoleMode = Read-Host "请选择 [1/2，默认 1]"
if ([string]::IsNullOrWhiteSpace($RoleMode)) { $RoleMode = "1" }

$Roles = [ordered]@{
  RoleAssistant = @{ Duty = "任务入口与路由专家"; Default = "小灵" }
  RoleHost = @{ Duty = "任务编排与交付专家"; Default = "总控官" }
  RoleArchitect = @{ Duty = "系统架构专家"; Default = "架构官" }
  RoleCoder = @{ Duty = "软件实现专家"; Default = "工程师" }
  RoleDebugger = @{ Duty = "故障诊断专家"; Default = "排障官" }
  RoleProjectAssistant = @{ Duty = "项目知识与状态专家"; Default = "项目官" }
  RoleRuleGovernor = @{ Duty = "运行时治理专家"; Default = "规则官" }
  RoleResearchExpert = @{ Duty = "研究与事实核验专家"; Default = "研究官" }
  RoleContentExpert = @{ Duty = "内容策略与文案专家"; Default = "内容官" }
  RoleOfficeExpert = @{ Duty = "文档与办公交付专家"; Default = "文档官" }
  RoleProductExpert = @{ Duty = "产品与需求专家"; Default = "产品官" }
  RoleDesignExpert = @{ Duty = "UI/UX 与视觉设计专家"; Default = "设计官" }
  RoleSecurityExpert = @{ Duty = "安全与权限专家"; Default = "安全官" }
  RoleAutomationExpert = @{ Duty = "自动化与发布专家"; Default = "自动化官" }
  RoleRuntimeAgentExpert = @{ Duty = "Agent 与工具集成专家"; Default = "运行官" }
  RoleMultimediaExpert = @{ Duty = "多媒体与生成媒体专家"; Default = "视觉官" }
}

if ($RoleMode -eq "2") {
  foreach ($key in $Roles.Keys) {
    $value = Read-Host "$($Roles[$key].Duty)显示名 [默认 $($Roles[$key].Default)]"
    if (-not [string]::IsNullOrWhiteSpace($value)) {
      $Roles[$key].Default = $value.Trim()
    }
  }
}

$Destination = "D:\GPT Codex $UserName HONE"
if (Test-Path -LiteralPath $Destination) {
  throw "目标目录已存在：$Destination。请先移动旧目录，或换一个姓名/品牌名。"
}

New-Item -ItemType Directory -Force -Path $Destination | Out-Null
Copy-Item -Path (Join-Path $SourceRoot "*") -Destination $Destination -Recurse -Force

$Replacements = @{"<UserName>" = $UserName}
foreach ($key in $Roles.Keys) {
  $Replacements["<$key>"] = $Roles[$key].Default
}

$Suffixes = @(".md", ".txt", ".json", ".toml", ".yaml", ".yml", ".sh", ".ps1", ".py", ".js", ".mjs", ".ts", ".tsx", ".css", ".html", ".csv")
Get-ChildItem -LiteralPath $Destination -Recurse -File | Where-Object { $Suffixes -contains $_.Extension.ToLowerInvariant() } | ForEach-Object {
  $text = Get-Content -LiteralPath $_.FullName -Raw -Encoding UTF8
  $updated = $text
  foreach ($key in $Replacements.Keys) {
    $updated = $updated.Replace($key, $Replacements[$key])
  }
  if ($updated -ne $text) {
    Set-Content -LiteralPath $_.FullName -Value $updated -Encoding UTF8
  }
}

$Profile = [ordered]@{
  user_name = $UserName
  destination = $Destination
  role_names = [ordered]@{}
  mutation_authority = "project-folder-and-user-runtime-mirror"
}
foreach ($key in $Roles.Keys) {
  $Profile.role_names[$key] = $Roles[$key].Default
}
$Profile | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $Destination "WHITE_LABEL_PROFILE.json") -Encoding UTF8

$Personalizer = Join-Path $Destination "tools\personalize\create_personal_codex_capabilities.py"
if (-not (Test-Path -LiteralPath $Personalizer -PathType Leaf)) {
  throw "缺少个人化脚本：$Personalizer"
}
$PythonCmd = Get-Command py.exe -ErrorAction SilentlyContinue
if ($null -ne $PythonCmd) {
  $PythonExe = $PythonCmd.Source
  $PythonBaseArgs = @("-3")
} else {
  $PythonCmd = Get-Command python.exe -ErrorAction SilentlyContinue
  if ($null -eq $PythonCmd) {
    throw "需要 Python 3 才能生成同事专属 Agent/Skill 框架。请安装 Python 后重试。"
  }
  $PythonExe = $PythonCmd.Source
  $PythonBaseArgs = @()
}
$DryRunArgs = $PythonBaseArgs + @($Personalizer, "--dry-run", "--home", $HOME, "--workspace", $Destination, "--owner-name", $UserName, "--brand-name", $UserName, "--prefix", $CapabilityPrefix, "--agent-set", "full")
& $PythonExe @DryRunArgs | Out-Null
if ($LASTEXITCODE -ne 0) {
  throw "personalizer_dry_run_failed=$LASTEXITCODE"
}

$RuntimePairs = @(
  @{ Source = (Join-Path $Destination "portable-runtime\.codex\skills"); Target = (Join-Path $HOME ".codex\skills") },
  @{ Source = (Join-Path $Destination "portable-runtime\.agents\skills"); Target = (Join-Path $HOME ".agents\skills") }
)

$Conflicts = New-Object System.Collections.Generic.List[string]
$Planned = New-Object System.Collections.Generic.List[object]
foreach ($pair in $RuntimePairs) {
  if (-not (Test-Path -LiteralPath $pair.Source -PathType Container)) {
    throw "missing_runtime_source=$($pair.Source)"
  }
  Get-ChildItem -LiteralPath $pair.Source -Recurse -File | Where-Object {
    $_.Name -ne ".DS_Store" -and $_.Extension.ToLowerInvariant() -notin @(".pyc", ".pyo", ".swp")
  } | ForEach-Object {
    $relative = [System.IO.Path]::GetRelativePath($pair.Source, $_.FullName)
    $target = Join-Path $pair.Target $relative
    if (Test-Path -LiteralPath $target) {
      if (-not (Test-Path -LiteralPath $target -PathType Leaf)) {
        $Conflicts.Add($target)
      } else {
        $sourceHash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
        $targetHash = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
        if ($sourceHash -ne $targetHash) {
          $Conflicts.Add($target)
        }
      }
    } else {
      $Planned.Add([pscustomobject]@{ Source = $_.FullName; Target = $target })
    }
  }
}

if ($Conflicts.Count -gt 0) {
  foreach ($item in $Conflicts) {
    Write-Error "runtime_conflict=$item"
  }
  throw "runtime_install_aborted_before_mutation=1"
}

$Copied = 0
foreach ($item in $Planned) {
  $parent = Split-Path -Parent $item.Target
  New-Item -ItemType Directory -Force -Path $parent | Out-Null
  Copy-Item -LiteralPath $item.Source -Destination $item.Target -Force
  $Copied += 1
}

$ApplyArgs = $PythonBaseArgs + @($Personalizer, "--apply", "--home", $HOME, "--workspace", $Destination, "--owner-name", $UserName, "--brand-name", $UserName, "--prefix", $CapabilityPrefix, "--agent-set", "full")
& $PythonExe @ApplyArgs
if ($LASTEXITCODE -ne 0) {
  throw "personalizer_apply_failed=$LASTEXITCODE"
}

$InitReceiptPath = Join-Path $Destination "PERSONAL_CAPABILITY_INIT_RECEIPT.json"
$GeneratedAgentCount = 0
if (Test-Path -LiteralPath $InitReceiptPath -PathType Leaf) {
  $InitReceipt = Get-Content -LiteralPath $InitReceiptPath -Raw -Encoding UTF8 | ConvertFrom-Json
  $GeneratedAgentCount = $InitReceipt.generated_custom_agent_count
}

$RuntimeReceipt = [ordered]@{
  runtime_install = "complete"
  mutation_authority = "user-runtime-mirror-no-delete-no-conflict-overwrite"
  codex_skills_target = (Join-Path $HOME ".codex\skills")
  codex_memories_target = "skipped_colleague_profile_excludes_portable_memories"
  agent_skills_target = (Join-Path $HOME ".agents\skills")
  personal_custom_agents = "generated_from_target_owner_templates"
  generated_custom_agent_count = $GeneratedAgentCount
  personal_capability_init_receipt = $InitReceiptPath
  vector_service_install = "not_deployed_by_main_installer; use tools/vector-knowledge-service-kit separately"
  copied_files = $Copied
  conflicts = @()
}
$RuntimeReceipt | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $Destination "RUNTIME_INSTALL_RECEIPT.json") -Encoding UTF8

Write-Host "安装完成：$Destination"
Write-Host "runtime 已写入：$HOME\.codex 和 $HOME\.agents"
Write-Host "下一步：重新打开 Codex，然后在 `"$Destination`" 运行只读验证。"
"""


def zip_dir(root: Path, archive: Path) -> str:
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as handle:
        for path in sorted(root.rglob("*")):
            if path.is_file() and path.name != ".DS_Store":
                handle.write(path, path.relative_to(root.parent))
    checksum = sha256_file(archive)
    write_text(archive.with_suffix(archive.suffix + ".SHA256.txt"), f"{checksum}  {archive.name}\n")
    return checksum


def find_base_payload(base_delivery: Path) -> Path:
    candidates = sorted(path for path in base_delivery.iterdir() if path.is_dir() and path.name.startswith("PAIHANG-Codex-Colleague-Asset-Pack-"))
    if len(candidates) != 1:
        raise SystemExit(f"expected_one_base_payload={base_delivery}")
    return candidates[0]


def build_platform_pack(base_payload: Path, delivery: Path, platform: str) -> dict[str, str]:
    folder_name = f"Codex-HONE-Colleague-{platform}"
    target = delivery / folder_name
    shutil.copytree(base_payload, target)
    template_text_files(target)
    write_checksum_inventory(target / "tools/vector-knowledge-service-kit")
    write_packaged_system_prompts(target, "Mac" if platform == "Mac" else "Win")
    write_text(target / "WHITE_LABEL_ROLES.json", role_defaults_json() + "\n")
    if platform == "Mac":
        write_text(
            target / "WHITE_LABEL_INSTALL.md",
            install_guide("Mac", "$HOME/GPT Codex <UserName> HONE ", "bash install_mac.sh"),
        )
        write_text(target / "install_mac.sh", mac_installer(), executable=True)
    else:
        write_text(
            target / "WHITE_LABEL_INSTALL.md",
            install_guide("Windows", r"D:\GPT Codex <UserName> HONE", r"powershell -ExecutionPolicy Bypass -File .\install_windows.ps1"),
        )
        write_text(target / "install_windows.ps1", windows_installer())

    profile_path = target / "PACKAGE_PROFILE.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    profile.update(
        {
            "package_kind": "white-label-colleague-install-pack",
            "platform": platform.lower(),
            "install_time_placeholders": {
                "user_name": "<UserName>",
                "fixed_ending": "<UserName>牛逼！",
                "role_names": {key: value["placeholder"] for key, value in ROLE_PLACEHOLDERS.items()},
            },
            "install_destination": "$HOME/GPT Codex <UserName> HONE " if platform == "Mac" else r"D:\GPT Codex <UserName> HONE",
            "runtime_install_targets": [
                "$HOME/.codex/skills" if platform == "Mac" else r"%USERPROFILE%\.codex\skills",
                "$HOME/.codex/agents" if platform == "Mac" else r"%USERPROFILE%\.codex\agents",
                "$HOME/.agents/skills" if platform == "Mac" else r"%USERPROFILE%\.agents\skills",
            ],
            "runtime_install_policy": "no-delete, no same-path conflict overwrite, source-owner personal custom Agents excluded, target-owner template Agents generated by personalizer",
            "install_time_personal_framework_policy": "generate target-owned full framework with --agent-set full; no source-owner memories, knowledge, evidence, databases, secrets, or private Agent implementations",
            "mutation_authority": "project-folder-and-user-runtime-mirror-install-time-white-label",
        }
    )
    profile_path.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    archive = delivery / f"{folder_name}.zip"
    checksum = zip_dir(target, archive)
    return {"platform": platform.lower(), "folder": str(target), "archive": str(archive), "sha256": checksum}


def build_bootstrap_installers(delivery: Path, packs: list[dict[str, str]]) -> list[dict[str, str]]:
    results = []
    for pack in packs:
        archive = Path(pack["archive"])
        platform = pack["platform"]
        if platform == "mac":
            path = delivery / f"{archive.stem}.install.sh"
            content = mac_bootstrap_installer(archive.name, path.name)
            executable = True
        elif platform == "windows":
            path = delivery / f"{archive.stem}.install.ps1"
            content = windows_bootstrap_installer(archive.name, path.name)
            executable = False
        else:
            raise SystemExit(f"unsupported_platform={platform}")
        write_text(path, content, executable=executable)
        checksum = sha256_file(path)
        write_text(path.with_suffix(path.suffix + ".SHA256.txt"), f"{checksum}  {path.name}\n")
        prompt_source = Path(pack["folder"]) / ("Mac.system-prompt-runtime.md" if platform == "mac" else "Win.system-prompt-runtime.md")
        prompt_path = delivery / f"{archive.stem}.system-prompt-runtime.txt"
        shutil.copy2(prompt_source, prompt_path)
        prompt_checksum = sha256_file(prompt_path)
        write_text(prompt_path.with_suffix(prompt_path.suffix + ".SHA256.txt"), f"{prompt_checksum}  {prompt_path.name}\n")
        results.append(
            {
                "platform": platform,
                "archive": str(archive),
                "path": str(path),
                "sha256": checksum,
                "external_runtime_prompt": str(prompt_path),
                "external_runtime_prompt_sha256": prompt_checksum,
                "purpose": "one-to-one external bootstrap: unzip this package and run embedded installer",
            }
        )
    return results


def publish_platform_deliverables(white_delivery: Path, packs: list[dict[str, str]], installers: list[dict[str, str]]) -> dict[str, str]:
    targets = {
        "mac": PROJECT / COLLEAGUE_MAC_DELIVERY_DIR,
        "windows": PROJECT / COLLEAGUE_WINDOWS_DELIVERY_DIR,
    }
    for target in targets.values():
        remove_delivery_surface_contents(target)

    published: dict[str, str] = {}
    by_platform = {item["platform"]: item for item in installers}
    for pack in packs:
        platform = pack["platform"]
        target = targets[platform]
        archive = Path(pack["archive"])
        installer = Path(by_platform[platform]["path"])
        prompt = Path(by_platform[platform]["external_runtime_prompt"])
        files = (
            archive,
            archive.with_suffix(archive.suffix + ".SHA256.txt"),
            installer,
            installer.with_suffix(installer.suffix + ".SHA256.txt"),
            prompt,
            prompt.with_suffix(prompt.suffix + ".SHA256.txt"),
        )
        for source in files:
            destination = target / source.name
            shutil.copy2(source, destination)
        published[platform] = str(target)
    return published


def main() -> int:
    from rights_source_selection import public_preflight
    public_preflight(PROJECT)
    args = parse_args()
    output_root = Path(args.output_root).resolve()
    base_suffix = f"{args.date}-whitelabel-base"
    output_root.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="paishu-colleague-staging-") as staging:
        staging_root = Path(staging)
        base_delivery = staging_root / "colleague" / base_suffix
        white_delivery = staging_root / "colleague-whitelabel" / args.date
        white_delivery.mkdir(parents=True)

        build_result = subprocess.run(
            [
                sys.executable,
                str(PROJECT / "scripts/build_asset_pack.py"),
                "--profile",
                "colleague",
                "--output-root",
                str(staging_root),
                "--date",
                base_suffix,
                "--replace",
            ],
            check=False,
        )
        if build_result.returncode:
            return build_result.returncode

        base_payload = find_base_payload(base_delivery)
        packs = [
            build_platform_pack(base_payload, white_delivery, "Mac"),
            build_platform_pack(base_payload, white_delivery, "Windows"),
        ]
        bootstrap_installers = build_bootstrap_installers(white_delivery, packs)
        published = publish_platform_deliverables(white_delivery, packs, bootstrap_installers)
        results = {
            "date": args.date,
            "base_payload": str(base_payload),
            "packs": packs,
            "bootstrap_installers": bootstrap_installers,
            "published_deliverable_dirs": published,
            "staging_policy": "ephemeral-tempdir-deleted-after-publish",
        }
        write_text(white_delivery / "WHITE_LABEL_PACKS_MANIFEST.json", json.dumps(results, ensure_ascii=False, indent=2) + "\n")
        print(f"white_label_staging={white_delivery}")
        for platform, destination in published.items():
            print(f"{platform}_deliverable_dir={destination}")
        for pack in results["packs"]:
            print(f"archive={pack['archive']}")
            print(f"sha256={pack['sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
