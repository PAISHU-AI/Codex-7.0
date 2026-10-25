#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
SERVICE_SOURCE="$PROJECT_ROOT/services/paishu-vector-knowledge-service"
RUNTIME_ROOT="$HOME/Library/Application Support/PAISHU/knowledge-service"
APP_ROOT="$RUNTIME_ROOT/app"
CONFIG_ROOT="$RUNTIME_ROOT/config"
ENV_FILE="$CONFIG_ROOT/.env"
LOG_ROOT="$HOME/Library/Logs/PAISHU/knowledge-service"
PLIST="$HOME/Library/LaunchAgents/com.paishu.vector-knowledge-service.plist"
BACKUP_PLIST="$HOME/Library/LaunchAgents/com.paishu.vector-knowledge-backup.plist"
MODE="dry-run"
BOOTSTRAP_INGEST=false
DEFAULT_COLLECTION="paishu-global-v4-siliconflow-qwen3-text06b"
TEXT_EMBEDDING_MODEL="Qwen/Qwen3-Embedding-0.6B"
VISUAL_EMBEDDING_MODEL="Qwen/Qwen3-VL-Embedding-8B"

usage() {
  cat <<'EOF'
Usage:
  install_local_service.sh [--dry-run]
  install_local_service.sh --apply [--bootstrap-ingest]

Default behavior is a read-only plan. --apply is required before this script
installs packages, writes credentials, changes PostgreSQL, or registers agents.
Bootstrap ingestion is a separate opt-in step.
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
    --bootstrap-ingest)
      BOOTSTRAP_INGEST=true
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

if [[ "$BOOTSTRAP_INGEST" == true && "$MODE" != "apply" ]]; then
  fail '--bootstrap-ingest requires --apply.'
fi

printf 'mode=%s\n' "$MODE"
printf '%s\n' 'Planned changes:'
printf '  Service source: %s\n' "$SERVICE_SOURCE"
printf '  Runtime/config: %s\n' "$RUNTIME_ROOT"
printf '  Launch agents: %s, %s\n' "$PLIST" "$BACKUP_PLIST"
printf '%s\n' '  Database: Homebrew PostgreSQL 17 + pgvector on loopback'
printf '  Default text collection: %s\n' "$DEFAULT_COLLECTION"
printf '  Default text embedding: SiliconFlow %s\n' "$TEXT_EMBEDDING_MODEL"
printf '  Bootstrap ingestion: %s\n' "$BOOTSTRAP_INGEST"

if [[ "$MODE" == "dry-run" ]]; then
  printf '%s\n' 'writes_performed=false'
  printf '%s\n' 'next_step=review_the_plan_then_rerun_with_--apply'
  exit 0
fi

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  PYTHON_BIN="$(command -v python3.12 || true)"
fi

if [[ -z "$PYTHON_BIN" || ! -x "$PYTHON_BIN" ]]; then
  fail 'python3.12 is required for the local knowledge service.'
fi

mkdir -p "$RUNTIME_ROOT" "$CONFIG_ROOT" "$LOG_ROOT" "$HOME/.local/bin" "$HOME/Library/LaunchAgents"

if [[ ! -f "$ENV_FILE" ]]; then
  [[ -n "${SILICONFLOW_API_KEY:-}" ]] || fail 'SILICONFLOW_API_KEY is required to create the SiliconFlow online embedding config. Export it in this shell, then rerun --apply.'
  db_password=${PAISHU_SECRET_REF_912B99067E1A} rand -hex 24)"
  api_token="$(openssl rand -hex 32)"
  umask 077
  {
    printf '%s\n' "DATABASE_URL=postgresql://paishu_kb:${db_password}@127.0.0.1:5432/paishu_knowledge"
    printf '%s\n' "KNOWLEDGE_SERVICE_API_TOKEN=${api_token}"
    printf '%s\n' 'KNOWLEDGE_SERVICE_HOST=127.0.0.1'
    printf '%s\n' 'KNOWLEDGE_SERVICE_PORT=8765'
    printf '%s\n' "KNOWLEDGE_DEFAULT_COLLECTION=${DEFAULT_COLLECTION}"
    printf '%s\n' 'EMBEDDING_PROVIDER=siliconflow'
    printf '%s\n' "EMBEDDING_MODEL=${TEXT_EMBEDDING_MODEL}"
    printf '%s\n' 'EMBEDDING_DIMENSIONS=768'
    printf '%s\n' 'EMBEDDING_DEVICE=cpu'
    printf '%s\n' 'EMBEDDING_LOCAL_FILES_ONLY=false'
    printf '%s\n' 'EMBEDDING_API_URL=https://api.siliconflow.cn/v1/embeddings'
    printf '%s\n' "EMBEDDING_API_KEY=${SILICONFLOW_API_KEY}"
    printf '%s\n' 'EMBEDDING_QUERY_PREFIX='
    printf '%s\n' 'EMBEDDING_PASSAGE_PREFIX='
    printf '%s\n' 'EMBEDDING_REQUEST_TIMEOUT_SECONDS=120'
    printf '%s\n' "VISUAL_EMBEDDING_MODEL=${VISUAL_EMBEDDING_MODEL}"
  } > "$ENV_FILE"
  chmod 600 "$ENV_FILE"
fi

set -a
. "$ENV_FILE"
set +a
if [[ "${EMBEDDING_PROVIDER:-}" == "siliconflow" && -z "${EMBEDDING_API_KEY:-}" ]]; then
  fail 'Existing config uses SiliconFlow but EMBEDDING_API_KEY is missing.'
fi
db_password="${PAISHU_SECRET_REF_02D7DA96D118}"
db_password="${PAISHU_SECRET_REF_EE195458482F}"

brew install postgresql@17 pgvector
brew services start postgresql@17

POSTGRES_PREFIX="$(brew --prefix postgresql@17)"
PSQL="$POSTGRES_PREFIX/bin/psql"
CREATEDB="$POSTGRES_PREFIX/bin/createdb"
PG_ISREADY="$POSTGRES_PREFIX/bin/pg_isready"

for _ in {1..30}; do
  if "$PG_ISREADY" -h 127.0.0.1 -p 5432 >/dev/null 2>&1; then
    break
  fi
  sleep 2
done
"$PG_ISREADY" -h 127.0.0.1 -p 5432 >/dev/null

if [[ -z "$("$PSQL" -d postgres -Atqc "SELECT 1 FROM pg_roles WHERE rolname = 'paishu_kb'")" ]]; then
  "$PSQL" -d postgres -v ON_ERROR_STOP=1 -c "CREATE ROLE paishu_kb LOGIN"
fi

# Keep the generated database password out of argv and shell-expanded SQL.
# psql reads it from this command-scoped environment value and quotes it as a
# literal through its own variable facility.
PAISHU_DB_PASSWORD="${PAISHU_SECRET_REF_7B2B93254753}" "$PSQL" -d postgres -v ON_ERROR_STOP=1 <<'SQL'
\getenv role_password PAISHU_DB_PASSWORD
ALTER ROLE paishu_kb PASSWORD :'${PAISHU_SECRET_REF_D9E4EE193AA8}';
SQL

if [[ -z "$("$PSQL" -d postgres -Atqc "SELECT 1 FROM pg_database WHERE datname = 'paishu_knowledge'")" ]]; then
  "$CREATEDB" -O paishu_kb paishu_knowledge
fi

# Extensions are enabled once by the local PostgreSQL administrator.  The
# application role remains limited to its own schema and data migrations.
"$PSQL" -d paishu_knowledge -v ON_ERROR_STOP=1 \
  -c "CREATE EXTENSION IF NOT EXISTS vector; CREATE EXTENSION IF NOT EXISTS pg_trgm;"

rsync -a --delete --exclude '.venv' --exclude '__pycache__' --exclude '.pytest_cache' "$SERVICE_SOURCE/" "$APP_ROOT/"
chmod 700 "$APP_ROOT/scripts/backup_local_database.sh"

VENV="$RUNTIME_ROOT/venv"
if [[ ! -x "$VENV/bin/python" ]]; then
  "$PYTHON_BIN" -m venv "$VENV"
fi
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/pip" install --upgrade "$APP_ROOT"
PAISHU_KB_MIGRATIONS_DIR="$APP_ROOT/migrations" \
  "$VENV/bin/paishu-kb-migrate" --env-file "$ENV_FILE"
ln -sfn "$VENV/bin/paishu-kb" "$HOME/.local/bin/paishu-kb"

"$PYTHON_BIN" - "$PLIST" "$VENV/bin/python" "$APP_ROOT" "$ENV_FILE" "$LOG_ROOT" "${KNOWLEDGE_SERVICE_PORT:-8765}" <<'PY'
import plistlib
import sys
from pathlib import Path

plist_path, python, app_root, env_file, log_root = map(Path, sys.argv[1:6])
port = sys.argv[6]
payload = {
    "Label": "com.paishu.vector-knowledge-service",
    "ProgramArguments": [
        str(python), "-m", "uvicorn", "paishu_kb.main:app",
        "--host", "127.0.0.1", "--port", port, "--workers", "1",
    ],
    "WorkingDirectory": str(app_root),
    "EnvironmentVariables": {"PAISHU_KB_ENV_FILE": str(env_file)},
    "RunAtLoad": True,
    "KeepAlive": True,
    "ThrottleInterval": 5,
    "ProcessType": "Background",
    "StandardOutPath": str(log_root / "service.out.log"),
    "StandardErrorPath": str(log_root / "service.err.log"),
}
with plist_path.open("wb") as handle:
    plistlib.dump(payload, handle)
PY

"$PYTHON_BIN" - "$BACKUP_PLIST" "$APP_ROOT" "$LOG_ROOT" <<'PY'
import plistlib
import sys
from pathlib import Path

plist_path, app_root, log_root = map(Path, sys.argv[1:4])
payload = {
    "Label": "com.paishu.vector-knowledge-backup",
    "ProgramArguments": ["/bin/bash", str(app_root / "scripts/backup_local_database.sh")],
    "WorkingDirectory": str(app_root),
    "EnvironmentVariables": {"PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"},
    "StartCalendarInterval": {"Hour": 3, "Minute": 20},
    "ProcessType": "Background",
    "StandardOutPath": str(log_root / "backup.out.log"),
    "StandardErrorPath": str(log_root / "backup.err.log"),
}
with plist_path.open("wb") as handle:
    plistlib.dump(payload, handle)
PY

launchctl bootout "gui/$(id -u)" "$PLIST" >/dev/null 2>&1 || true
launchctl bootout "gui/$(id -u)" "$BACKUP_PLIST" >/dev/null 2>&1 || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
launchctl bootstrap "gui/$(id -u)" "$BACKUP_PLIST"
launchctl kickstart -k "gui/$(id -u)/com.paishu.vector-knowledge-service"

for _ in {1..30}; do
  if curl --fail --silent "http://127.0.0.1:${KNOWLEDGE_SERVICE_PORT:-8765}/health" >/dev/null; then
    break
  fi
  sleep 2
done
curl --fail --silent "http://127.0.0.1:${KNOWLEDGE_SERVICE_PORT:-8765}/health"
printf '\n'
"$APP_ROOT/scripts/backup_local_database.sh"

if [[ "$BOOTSTRAP_INGEST" == true ]]; then
  "$VENV/bin/paishu-kb" --env-file "$ENV_FILE" ingest "$PROJECT_ROOT/knowledge-retrieval" \
    --collection "${KNOWLEDGE_DEFAULT_COLLECTION:-$DEFAULT_COLLECTION}" \
    --owner "PAISHU Knowledge Steward" \
    --access-tier internal
  "$VENV/bin/paishu-kb" --env-file "$ENV_FILE" search "客户素材需要提交什么" --top-k 3
else
  echo "Service deployed without bootstrap ingestion. Use the reviewed ingest command separately, or rerun an approved deployment with --bootstrap-ingest."
fi
