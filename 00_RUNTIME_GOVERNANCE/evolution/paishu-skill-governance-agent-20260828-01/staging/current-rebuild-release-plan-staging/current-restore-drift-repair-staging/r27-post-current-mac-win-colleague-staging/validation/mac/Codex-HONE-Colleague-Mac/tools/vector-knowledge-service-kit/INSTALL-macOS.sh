#!/usr/bin/env bash
set -euo pipefail

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_ROOT="$HOME/<UserName>-Vector-Knowledge"
REPLACE_EXISTING_SKILLS=false
MODE="dry-run"

usage() {
  cat <<'EOF'
Usage:
  ./INSTALL-macOS.sh [--dry-run] [--replace-existing-skills] [--install-root /absolute/path]
  SILICONFLOW_API_KEY='...' ./INSTALL-macOS.sh --apply [--replace-existing-skills] [--install-root /absolute/path]

Safety gate:
  --dry-run                     Print the plan without writing anything (default).
  --apply                       Execute the reviewed plan.

Optional:
  --download-model              Deprecated no-op; kept only for old command compatibility.
  --replace-existing-skills     Replace only the three packaged Codex skill directories.
  --install-root PATH           Keep the reusable installation source at PATH.
  -h, --help                    Show this help.
EOF
}

fail() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)
      MODE="dry-run"
      ;;
    --apply)
      MODE="apply"
      ;;
    --download-model)
      printf '%s\n' 'NOTICE: --download-model is deprecated and ignored; SiliconFlow text embeddings are online-only.' >&2
      ;;
    --replace-existing-skills)
      REPLACE_EXISTING_SKILLS=true
      ;;
    --install-root)
      [[ $# -ge 2 ]] || fail '--install-root requires an absolute path.'
      INSTALL_ROOT="$2"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      fail "Unknown argument: $1"
      ;;
  esac
  shift
done

[[ "$(uname -s)" == "Darwin" ]] || fail 'This installer supports macOS only.'
[[ "$INSTALL_ROOT" = /* ]] || fail '--install-root must be an absolute path.'

printf '%s\n' 'Installation plan:'
printf '  Mode: %s\n' "$MODE"
printf '  Package directory: %s\n' "$KIT_ROOT"
printf '  Reusable service source: %s\n' "$INSTALL_ROOT/services/paihang-vector-knowledge-service"
printf '  Runtime and credentials: %s\n' "$HOME/Library/Application Support/<UserName>/knowledge-service"
printf '  Skill targets: %s\n' "$HOME/.codex/skills"
printf '%s\n' '  Database: Homebrew PostgreSQL 17 + pgvector, localhost only'
printf '%s\n' '  Persistence: current-user launch agents and 03:20 verified local backup'
printf '%s\n' '  Default embedding: SiliconFlow Qwen/Qwen3-Embedding-0.6B, collection paihang-global-v4-siliconflow-qwen3-text06b'
printf '  Replace existing skills: %s\n' "$REPLACE_EXISTING_SKILLS"

if [[ "$MODE" == "dry-run" ]]; then
  printf '%s\n' 'writes_performed=false'
  printf '%s\n' 'next_step=export_SILICONFLOW_API_KEY_then_rerun_with_--apply'
  exit 0
fi

[[ -n "${SILICONFLOW_API_KEY:-}" ]] || fail 'Export SILICONFLOW_API_KEY before --apply. The key is written only to the protected local runtime config.'
command -v brew >/dev/null 2>&1 || fail 'Homebrew is required. Install Homebrew first, then rerun this command.'
command -v python3.12 >/dev/null 2>&1 || fail 'python3.12 is required. Run: brew install python@3.12'
command -v rsync >/dev/null 2>&1 || fail 'rsync is required but was not found.'

for skill_name in knowledge-base-architect structured-text-pipeline paihang-vector-knowledge-service; do
  target="$HOME/.codex/skills/$skill_name"
  if [[ -e "$target" && "$REPLACE_EXISTING_SKILLS" != true ]]; then
    fail "Skill already exists: $target. Review it, then rerun with --replace-existing-skills if replacement is intended."
  fi
done

mkdir -p "$INSTALL_ROOT/services" "$HOME/.codex/skills"
rsync -a --delete \
  --exclude '.venv' \
  --exclude '__pycache__' \
  --exclude '.pytest_cache' \
  --exclude '*.pyc' \
  "$KIT_ROOT/service-source/" \
  "$INSTALL_ROOT/services/paihang-vector-knowledge-service/"

for skill_name in knowledge-base-architect structured-text-pipeline paihang-vector-knowledge-service; do
  rsync -a --delete \
    --exclude '__pycache__' \
    --exclude '*.pyc' \
    "$KIT_ROOT/skills/$skill_name/" \
    "$HOME/.codex/skills/$skill_name/"
done

printf '%s\n' 'Deploying the localhost-only service, PostgreSQL role/database, launch agents, and local backups...'
bash "$INSTALL_ROOT/services/paihang-vector-knowledge-service/scripts/install_local_service.sh" --apply

RUNTIME_ROOT="$HOME/Library/Application Support/<UserName>/knowledge-service"
VENV_PYTHON="$RUNTIME_ROOT/venv/bin/python"
[[ -x "$VENV_PYTHON" ]] || fail "Expected service Python was not created: $VENV_PYTHON"

"$HOME/.local/bin/paihang-kb" health

cat <<EOF

Installation completed.

Next, ingest an approved knowledge root:
  "$KIT_ROOT/INGEST-KNOWLEDGE.sh" "/absolute/path/to/knowledge-retrieval"

The service is local only: http://127.0.0.1:8765
Credentials were generated on this Mac and were not included in this package.
Restart Codex or start a new task before expecting the three installed skills to be discovered.
EOF
