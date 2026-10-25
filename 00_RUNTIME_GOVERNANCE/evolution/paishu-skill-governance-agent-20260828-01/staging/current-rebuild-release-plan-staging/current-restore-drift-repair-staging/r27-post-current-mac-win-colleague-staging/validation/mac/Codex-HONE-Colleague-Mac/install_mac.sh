#!/usr/bin/env bash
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
  current="$(eval "printf '%s' \"\${$key}\"")"
  read -r -p "${duty}显示名 [默认 ${current}]：" value
  if [[ -n "$value" ]]; then
    eval "$key=\$value"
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
        if b"\0" in raw:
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
(root / "WHITE_LABEL_PROFILE.json").write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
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
(root / "RUNTIME_INSTALL_RECEIPT.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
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
runtime_receipt.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
PY
echo "安装完成：$DEST"
echo "runtime 已写入：$HOME/.codex 和 $HOME/.agents"
echo "下一步：重新打开 Codex，然后在 '$DEST' 运行只读验证。"
