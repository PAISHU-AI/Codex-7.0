#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  printf 'Usage: %s /absolute/path/to/knowledge-retrieval\n' "$0" >&2
  exit 2
fi

KNOWLEDGE_ROOT="$1"
CLI="$HOME/.local/bin/paihang-kb"

[[ "$KNOWLEDGE_ROOT" = /* ]] || {
  printf 'ERROR: Use an absolute path to the approved knowledge root.\n' >&2
  exit 2
}
[[ -d "$KNOWLEDGE_ROOT" ]] || {
  printf 'ERROR: Knowledge root does not exist: %s\n' "$KNOWLEDGE_ROOT" >&2
  exit 2
}
[[ -x "$CLI" ]] || {
  printf 'ERROR: paihang-kb is not installed. Run INSTALL-macOS.sh first.\n' >&2
  exit 1
}

"$CLI" health
"$CLI" ingest "$KNOWLEDGE_ROOT" \
  --collection paihang-global-v4-siliconflow-qwen3-text06b \
  --owner "<UserName> Knowledge Steward" \
  --access-tier internal
"$CLI" stale --overdue-days 180

printf '%s\n' 'Ingestion completed. Run a semantic search with:'
printf '%s\n' "  $CLI search \"<your question>\" --top-k 5"
