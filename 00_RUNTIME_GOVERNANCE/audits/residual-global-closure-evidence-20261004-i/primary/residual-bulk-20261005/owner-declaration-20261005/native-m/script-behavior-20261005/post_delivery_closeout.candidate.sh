#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3}"

usage() {
  cat <<'USAGE'
Usage:
  scripts/post_delivery_closeout.sh \
    --title "交付标题" \
    --summary "交付摘要" \
    --deliverable "交付文件或路径" \
    --validation "验证结果" \
    [--memory "需要沉淀的长期记忆"] \
    [--include-output-junk] \
    [--include-runtime-junk]

Default:
  - Always stages a mutation_authority=false memory proposal under memory_staging/post-delivery/.
  - Never writes Canonical Portable or Live memory.
  - Emits a read-only residue-candidate report; it never performs cleanup.
  - Any cleanup continuation requires a fresh bounded paishu-cleaner-agent workflow.
USAGE
}

TITLE=""
SUMMARY=""
MEMORY=""
INCLUDE_OUTPUT_JUNK=0
INCLUDE_RUNTIME_JUNK=0
MEMORY_ARGS=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --title)
      TITLE="${2:?missing --title value}"
      shift 2
      ;;
    --summary)
      SUMMARY="${2:?missing --summary value}"
      shift 2
      ;;
    --deliverable)
      MEMORY_ARGS+=("--deliverable" "${2:?missing --deliverable value}")
      shift 2
      ;;
    --validation)
      MEMORY_ARGS+=("--validation" "${2:?missing --validation value}")
      shift 2
      ;;
    --memory)
      MEMORY="${2:?missing --memory value}"
      shift 2
      ;;
    --include-output-junk)
      INCLUDE_OUTPUT_JUNK=1
      shift
      ;;
    --include-runtime-junk)
      INCLUDE_RUNTIME_JUNK=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ -z "$TITLE" || -z "$SUMMARY" ]]; then
  usage >&2
  exit 2
fi

cd "$PROJECT_ROOT"

MEMORY_CMD=(
  "$PYTHON_BIN"
  "scripts/post_delivery_memory_update.py"
  "--title" "$TITLE"
  "--summary" "$SUMMARY"
)
if [[ ${#MEMORY_ARGS[@]} -gt 0 ]]; then
  MEMORY_CMD+=("${MEMORY_ARGS[@]}")
fi
if [[ -n "$MEMORY" ]]; then
  MEMORY_CMD+=("--memory" "$MEMORY")
fi
"${MEMORY_CMD[@]}"

CLEAN_CMD=("$PYTHON_BIN" "scripts/clean_after_delivery.py")
if [[ "$INCLUDE_OUTPUT_JUNK" -eq 1 ]]; then
  CLEAN_CMD+=("--include-output-junk")
fi
if [[ "$INCLUDE_RUNTIME_JUNK" -eq 1 ]]; then
  CLEAN_CMD+=("--include-runtime-junk")
fi

"${CLEAN_CMD[@]}"
