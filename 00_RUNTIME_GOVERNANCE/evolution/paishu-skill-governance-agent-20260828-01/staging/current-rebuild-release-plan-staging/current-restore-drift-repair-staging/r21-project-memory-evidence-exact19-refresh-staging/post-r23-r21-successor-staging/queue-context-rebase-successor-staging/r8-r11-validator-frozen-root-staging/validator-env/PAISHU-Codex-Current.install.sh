#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZIP_PATH="${1:-"$SCRIPT_DIR/PAISHU-Codex-Current.zip"}"

if [[ ! -f "$ZIP_PATH" ]]; then
  echo "找不到 Current 安装 ZIP：$ZIP_PATH" >&2
  echo "用法：bash PAISHU-Codex-Current.install.sh /path/to/PAISHU-Codex-Current.zip" >&2
  exit 2
fi

if ! command -v unzip >/dev/null 2>&1; then
  echo "missing_required_command=unzip" >&2
  exit 2
fi

WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/paishu-codex-current-install.XXXXXX")"
cleanup() {
  rm -rf "$WORKDIR"
}
trap cleanup EXIT

unzip -q "$ZIP_PATH" -d "$WORKDIR"
PROJECT_DIR="$WORKDIR/PAISHU-Codex-Current"
if [[ ! -d "$PROJECT_DIR" ]]; then
  echo "ZIP 内未找到 PAISHU-Codex-Current/ 目录" >&2
  exit 3
fi

cd "$PROJECT_DIR"
bash scripts/restore_on_new_mac.sh --dry-run
bash scripts/restore_on_new_mac.sh --apply
bash scripts/verify_restored_runtime.sh

echo "current_install_complete=1"
echo "runtime 已写入：$HOME/.codex 和 $HOME/.agents"
echo "下一步：重新打开 Codex，让新 runtime 被发现。"
