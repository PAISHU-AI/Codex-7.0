#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

MODE="dry-run"

usage() {
  cat <<'USAGE'
Usage:
  scripts/restore_on_new_mac.sh --dry-run
  scripts/restore_on_new_mac.sh --apply

Default:
  --dry-run prints the exact restore actions without changing $HOME.

Apply mode:
  Restores portable-runtime/ only after a union-first preflight proves that
  no target-only or same-path conflicting asset would be overwritten.
  Codex-managed .system skills and repository-local memory .git metadata are
  excluded from the comparison and copy.
USAGE
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)
      MODE="dry-run"
      shift
      ;;
    --apply)
      MODE="apply"
      shift
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      echo "unknown_arg=$1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if ! command -v rsync >/dev/null 2>&1; then
  echo "missing_required_command=rsync" >&2
  exit 1
fi

for required in \
  "portable-runtime/.codex/skills" \
  "portable-runtime/.codex/memories" \
  "portable-runtime/.codex/agents" \
  "portable-runtime/.agents/skills"
do
  if [[ ! -d "$required" ]]; then
    echo "missing_required_runtime_dir=$required" >&2
    exit 1
  fi
done

ACTIVE_RUNTIME_PROMPT="$(python3 -c 'import json; print(json.load(open("00_RUNTIME_GOVERNANCE/state/runtime-version.json", encoding="utf-8"))["active_prompt_files"]["runtime"])')"
ACTIVE_RUNTIME_PROMPT_PATH="skill_system/codex-v5/$ACTIVE_RUNTIME_PROMPT"
if [[ ! -f "$ACTIVE_RUNTIME_PROMPT_PATH" ]]; then
  echo "missing_active_runtime_prompt=$ACTIVE_RUNTIME_PROMPT_PATH" >&2
  exit 1
fi

run_cmd() {
  if [[ "$MODE" == "dry-run" ]]; then
    printf 'DRY-RUN:'
    printf ' %q' "$@"
    printf '\n'
  else
    "$@"
  fi
}

union_preflight_dir() {
  local source="$1"
  local target="$2"
  local excluded_root_names="$3"

  python3 -B - "$source" "$target" "$excluded_root_names" <<'PY'
from __future__ import annotations

import filecmp
import os
import sys
from pathlib import Path, PurePosixPath


source = Path(sys.argv[1])
target = Path(sys.argv[2])
excluded = {name for name in sys.argv[3].split(",") if name}


def inventory(root: Path) -> dict[str, tuple[str, Path]]:
    items: dict[str, tuple[str, Path]] = {}
    if not root.exists():
        return items
    if not root.is_dir() or root.is_symlink():
        items["."] = ("invalid-root", root)
        return items

    def walk(directory: Path, prefix: PurePosixPath) -> None:
        with os.scandir(directory) as entries:
            for entry in entries:
                relative = prefix / entry.name
                if relative.parts and relative.parts[0] in excluded:
                    continue
                path = Path(entry.path)
                key = relative.as_posix()
                if entry.is_symlink():
                    items[key] = ("symlink", path)
                elif entry.is_dir(follow_symlinks=False):
                    items[key] = ("directory", path)
                    walk(path, relative)
                elif entry.is_file(follow_symlinks=False):
                    items[key] = ("file", path)
                else:
                    items[key] = ("other", path)

    walk(root, PurePosixPath())
    return items


source_items = inventory(source)
target_items = inventory(target)
target_only = sorted(set(target_items) - set(source_items))
conflicts: list[str] = []

for key in sorted(set(source_items) & set(target_items)):
    source_kind, source_path = source_items[key]
    target_kind, target_path = target_items[key]
    if source_kind != target_kind:
        conflicts.append(key)
    elif source_kind == "file" and not filecmp.cmp(source_path, target_path, shallow=False):
        conflicts.append(key)
    elif source_kind == "symlink" and os.readlink(source_path) != os.readlink(target_path):
        conflicts.append(key)
    elif source_kind in {"invalid-root", "other"}:
        conflicts.append(key)

label = source.as_posix()
if target_only or conflicts:
    print(
        f"union_preflight_failed={label} "
        f"target_only={len(target_only)} conflicting={len(conflicts)}"
    )
    raise SystemExit(1)

print(f"union_preflight_ok={label}")
PY
}

union_conflicts=0
if ! union_preflight_dir "portable-runtime/.codex/skills" "$HOME/.codex/skills" ".system"; then
  union_conflicts=$((union_conflicts + 1))
fi
if ! union_preflight_dir "portable-runtime/.codex/memories" "$HOME/.codex/memories" ".git"; then
  union_conflicts=$((union_conflicts + 1))
fi
if ! union_preflight_dir "portable-runtime/.codex/agents" "$HOME/.codex/agents" ""; then
  union_conflicts=$((union_conflicts + 1))
fi
if ! union_preflight_dir "portable-runtime/.agents/skills" "$HOME/.agents/skills" ""; then
  union_conflicts=$((union_conflicts + 1))
fi

if [[ -e "$HOME/.codex/AGENTS.md" ]]; then
  if [[ ! -f "$HOME/.codex/AGENTS.md" ]] || ! cmp -s "$ACTIVE_RUNTIME_PROMPT_PATH" "$HOME/.codex/AGENTS.md"; then
    echo "union_preflight_failed=active-runtime-prompt target_only=0 conflicting=1"
    union_conflicts=$((union_conflicts + 1))
  else
    echo "union_preflight_ok=active-runtime-prompt"
  fi
else
  echo "union_preflight_ok=active-runtime-prompt"
fi

if [[ "$union_conflicts" -ne 0 ]]; then
  echo "restore_union_review_required=1 conflict_groups=$union_conflicts"
  if [[ "$MODE" == "apply" ]]; then
    echo "restore_aborted_before_mutation=1" >&2
  else
    echo "restore_dry_run_complete=0" >&2
  fi
  echo "Apply is blocked until target-only and conflicting assets are reviewed and reconciled."
  exit 1
fi

restore_dir() {
  local source="$1"
  local target="$2"
  local excluded_root_name="$3"

  run_cmd mkdir -p "$(dirname "$target")"
  run_cmd mkdir -p "$target"

  # Codex provisions `.system` itself. Preserving the target copy avoids
  # overwriting platform-managed skills with a snapshot from another version.
  if [[ -n "$excluded_root_name" ]]; then
    run_cmd rsync -a --exclude "$excluded_root_name" "$source/" "$target/"
    return
  fi

  run_cmd rsync -a "$source/" "$target/"
}

echo "== PAISHU Codex new Mac restore =="
echo "mode=$MODE"
echo "project_root=$PROJECT_ROOT"

restore_dir "portable-runtime/.codex/skills" "$HOME/.codex/skills" ".system"
restore_dir "portable-runtime/.codex/memories" "$HOME/.codex/memories" ".git"
restore_dir "portable-runtime/.codex/agents" "$HOME/.codex/agents" ""
restore_dir "portable-runtime/.agents/skills" "$HOME/.agents/skills" ""
run_cmd mkdir -p "$HOME/.codex"
run_cmd cp "$ACTIVE_RUNTIME_PROMPT_PATH" "$HOME/.codex/AGENTS.md"

if [[ "$MODE" == "apply" ]]; then
  bash scripts/verify_restored_runtime.sh
  echo "restore_complete=1"
else
  echo "restore_dry_run_complete=1"
  echo "To apply on the target Mac, run: scripts/restore_on_new_mac.sh --apply"
fi
