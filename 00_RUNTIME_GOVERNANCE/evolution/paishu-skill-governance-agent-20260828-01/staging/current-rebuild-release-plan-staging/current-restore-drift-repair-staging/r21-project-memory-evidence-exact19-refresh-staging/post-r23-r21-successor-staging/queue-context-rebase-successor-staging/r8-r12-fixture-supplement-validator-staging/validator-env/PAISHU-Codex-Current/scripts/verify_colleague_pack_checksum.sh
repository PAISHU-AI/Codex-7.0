#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

if [[ $# -gt 1 ]]; then
  echo "usage: $0 [checksum-file]" >&2
  exit 2
fi

if [[ $# -eq 1 ]]; then
  CHECKSUM_FILE="$1"
  if [[ ! -f "$CHECKSUM_FILE" && "$CHECKSUM_FILE" == "PAISHU-Codex-Current.SHA256.txt" ]]; then
    CHECKSUM_FILE="输出/资产包工作区/Current/$CHECKSUM_FILE"
  fi
else
  CHECKSUM_CANDIDATES=()
  while IFS= read -r candidate; do
    CHECKSUM_CANDIDATES+=("$candidate")
  done < <(find . -maxdepth 1 -type f -name 'PAISHU-Codex-Current.SHA256.txt' -print | sort)
  if [[ "${#CHECKSUM_CANDIDATES[@]}" -ne 1 ]]; then
    echo "expected_one_checksum_file=${CHECKSUM_CANDIDATES[*]:-none}; pass the checksum file explicitly" >&2
    exit 2
  fi
  CHECKSUM_FILE="${CHECKSUM_CANDIDATES[0]#./}"
fi

if [[ ! -f "$CHECKSUM_FILE" ]]; then
  echo "missing_checksum_file=$CHECKSUM_FILE" >&2
  exit 1
fi

ZIP_NAME="$(awk '{print $2}' "$CHECKSUM_FILE" | head -n 1)"
if [[ -z "$ZIP_NAME" ]]; then
  echo "missing_zip_for_checksum=$ZIP_NAME" >&2
  exit 1
fi

CHECKSUM_DIR="$(cd "$(dirname "$CHECKSUM_FILE")" && pwd)"
ZIP_FILE="$CHECKSUM_DIR/$ZIP_NAME"
if [[ ! -f "$ZIP_FILE" ]]; then
  echo "missing_zip_for_checksum=$ZIP_FILE" >&2
  exit 1
fi

(
  cd "$CHECKSUM_DIR"
  shasum -a 256 -c "$(basename "$CHECKSUM_FILE")"
)

ZIP_LIST="$(mktemp "${TMPDIR:-/tmp}/paishu-pack-zip-list.XXXXXX")"
trap 'rm -f "$ZIP_LIST"' EXIT
zipinfo -1 "$ZIP_FILE" > "$ZIP_LIST"

if rg -n '(^__MACOSX/|/\.DS_Store$|(^|/)\.git(/|$)|(^|/)__pycache__/|(^|/)\.pytest_cache/|(^|/)\._[^/]+$|\.pyc$|\.pyo$)' "$ZIP_LIST"; then
  echo "package_hygiene_failed=$ZIP_FILE" >&2
  exit 1
fi

if rg -n '(^|/)(output|outputs|tmp|skill_staging|downloaded-skills|downloaded-source|skill_system/backups|skill_system/paishu-rebranded-skills)(/|$)|codex-paishu' "$ZIP_LIST"; then
  echo "package_scope_failed=$ZIP_FILE" >&2
  exit 1
fi

if ! rg -q '^[^/]+/portable-runtime/\.codex/skills/[^/]+/SKILL\.md$' "$ZIP_LIST"; then
  echo "package_missing_installed_expanded_skills=$ZIP_FILE" >&2
  exit 1
fi

if rg -n '^[^/]+/(development-skills|office-creative-skills)(/|$)' "$ZIP_LIST"; then
  echo "package_contains_retired_old_source_dirs=$ZIP_FILE" >&2
  exit 1
fi

if rg -n '^[^/]+/portable-runtime/\.codex/memories/(MEMORY\.md|memory_summary\.md|raw_memories\.md|rollout_summaries)(/|$)' "$ZIP_LIST"; then
  echo "package_contains_historical_memory=$ZIP_FILE" >&2
  exit 1
fi

if rg -n '^[^/]+/portable-runtime/\.codex/skills/\.system(/|$)' "$ZIP_LIST"; then
  echo "package_contains_codex_managed_system_skills=$ZIP_FILE" >&2
  exit 1
fi

if rg -n '(^|/)INDEX\.md\.bak-' "$ZIP_LIST"; then
  echo "package_contains_generated_index_backup=$ZIP_FILE" >&2
  exit 1
fi

echo "checksum_ok=$CHECKSUM_FILE"
echo "package_hygiene_ok=$ZIP_FILE"
