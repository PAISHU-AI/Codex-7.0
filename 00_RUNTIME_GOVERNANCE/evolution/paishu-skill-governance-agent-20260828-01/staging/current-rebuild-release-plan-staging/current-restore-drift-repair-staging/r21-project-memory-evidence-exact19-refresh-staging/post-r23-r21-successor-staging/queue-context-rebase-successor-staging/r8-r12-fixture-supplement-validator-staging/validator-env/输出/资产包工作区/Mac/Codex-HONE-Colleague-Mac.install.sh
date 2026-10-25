#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZIP_PATH="${1:-"$SCRIPT_DIR/Codex-HONE-Colleague-Mac.zip"}"

if [[ ! -f "$ZIP_PATH" ]]; then
  echo "找不到 Mac 安装 ZIP：$ZIP_PATH" >&2
  echo "用法：bash Codex-HONE-Colleague-Mac.install.sh /path/to/Codex-HONE-Colleague-Mac.zip" >&2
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
