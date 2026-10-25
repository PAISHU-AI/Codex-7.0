#!/usr/bin/env bash
set -euo pipefail

SERVICE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT_ROOT="$(cd "$SERVICE_ROOT/../.." && pwd)"
OUTPUT_ROOT="${1:-$HOME/Downloads/Codex-Agent/GUANGHE-<UserName>-Output/开发输出}"
STAMP="$(date '+%Y%m%d-%H%M%S')"
KIT_NAME="<UserName>-Vector-Knowledge-CrossPlatform-${STAMP}"
KIT_ROOT="$OUTPUT_ROOT/$KIT_NAME"
ARCHIVE="$OUTPUT_ROOT/$KIT_NAME.zip"
ARCHIVE_CHECKSUM="$OUTPUT_ROOT/$KIT_NAME.SHA256.txt"
STAGING_ROOT="$(mktemp -d "${TMPDIR:-/private/tmp}/${KIT_NAME}.XXXXXX")"

cleanup() {
  rm -rf "$STAGING_ROOT"
}
trap cleanup EXIT

if [[ -e "$KIT_ROOT" || -e "$ARCHIVE" || -e "$ARCHIVE_CHECKSUM" ]]; then
  printf 'ERROR: Refusing to overwrite an existing installation kit.\n' >&2
  exit 1
fi

for required_path in \
  "$SERVICE_ROOT/migration-kit/INSTALL-macOS.sh" \
  "$SERVICE_ROOT/migration-kit/INGEST-KNOWLEDGE.sh" \
  "$SERVICE_ROOT/migration-kit/INSTALL-Windows.ps1" \
  "$SERVICE_ROOT/migration-kit/INGEST-KNOWLEDGE.ps1" \
  "$SERVICE_ROOT/migration-kit/BACKUP-Windows.ps1" \
  "$SERVICE_ROOT/migration-kit/README-CrossPlatform.md" \
  "$PROJECT_ROOT/portable-runtime/.codex/skills/knowledge-base-architect/SKILL.md" \
  "$PROJECT_ROOT/portable-runtime/.codex/skills/structured-text-pipeline/SKILL.md" \
  "$PROJECT_ROOT/portable-runtime/.codex/skills/paihang-vector-knowledge-service/SKILL.md"; do
  [[ -f "$required_path" ]] || {
    printf 'ERROR: Required source is missing: %s\n' "$required_path" >&2
    exit 1
  }
done

mkdir -p "$OUTPUT_ROOT" "$KIT_ROOT/service-source" "$KIT_ROOT/skills"
rsync -a \
  --exclude '.env' \
  --exclude '.env.*' \
  --exclude '.venv' \
  --exclude '__pycache__' \
  --exclude '.pytest_cache' \
  --exclude '*.pyc' \
  --exclude '.DS_Store' \
  --exclude 'data' \
  "$SERVICE_ROOT/" \
  "$KIT_ROOT/service-source/"
rsync -a \
  --exclude '__pycache__' \
  --exclude '*.pyc' \
  "$PROJECT_ROOT/portable-runtime/.codex/skills/knowledge-base-architect/" \
  "$KIT_ROOT/skills/knowledge-base-architect/"
rsync -a \
  --exclude '__pycache__' \
  --exclude '*.pyc' \
  "$PROJECT_ROOT/portable-runtime/.codex/skills/structured-text-pipeline/" \
  "$KIT_ROOT/skills/structured-text-pipeline/"
rsync -a \
  --exclude '__pycache__' \
  --exclude '*.pyc' \
  "$PROJECT_ROOT/portable-runtime/.codex/skills/paihang-vector-knowledge-service/" \
  "$KIT_ROOT/skills/paihang-vector-knowledge-service/"

cp "$SERVICE_ROOT/migration-kit/INSTALL-macOS.sh" "$KIT_ROOT/INSTALL-macOS.sh"
cp "$SERVICE_ROOT/migration-kit/INGEST-KNOWLEDGE.sh" "$KIT_ROOT/INGEST-KNOWLEDGE.sh"
cp "$SERVICE_ROOT/migration-kit/INSTALL-Windows.ps1" "$KIT_ROOT/INSTALL-Windows.ps1"
cp "$SERVICE_ROOT/migration-kit/INGEST-KNOWLEDGE.ps1" "$KIT_ROOT/INGEST-KNOWLEDGE.ps1"
cp "$SERVICE_ROOT/migration-kit/README-CrossPlatform.md" "$KIT_ROOT/README.md"
chmod 700 "$KIT_ROOT/INSTALL-macOS.sh" "$KIT_ROOT/INGEST-KNOWLEDGE.sh"

{
  printf '%s\n' '<UserName> Vector Knowledge cross-platform installation kit'
  printf 'Generated: %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
  printf '%s\n' 'Canonical skill authority: portable-runtime/.codex/skills/'
  printf '%s\n' 'Platforms: macOS (Homebrew PostgreSQL 17 + pgvector), Windows (Docker Desktop pgvector/pgvector:pg17-bookworm)'
  printf '%s\n' 'Included skills: knowledge-base-architect, structured-text-pipeline, paihang-vector-knowledge-service'
  printf '%s\n' 'Excluded: current knowledge corpus, PostgreSQL data/backups, model cache, credentials, OAuth state, browser profiles, plugin caches'
} > "$KIT_ROOT/BUILD-METADATA.txt"

(
  cd "$KIT_ROOT"
  find . -type f ! -name 'CHECKSUMS.sha256' -print | LC_ALL=C sort | while IFS= read -r path; do
    shasum -a 256 "$path"
  done > CHECKSUMS.sha256
  shasum -a 256 -c CHECKSUMS.sha256
)

ditto -c -k --sequesterRsrc --keepParent "$KIT_ROOT" "$ARCHIVE"
(
  cd "$OUTPUT_ROOT"
  shasum -a 256 "$(basename "$ARCHIVE")" > "$(basename "$ARCHIVE_CHECKSUM")"
)

printf 'Kit directory: %s\n' "$KIT_ROOT"
printf 'Archive: %s\n' "$ARCHIVE"
printf 'Archive checksum: %s\n' "$ARCHIVE_CHECKSUM"
