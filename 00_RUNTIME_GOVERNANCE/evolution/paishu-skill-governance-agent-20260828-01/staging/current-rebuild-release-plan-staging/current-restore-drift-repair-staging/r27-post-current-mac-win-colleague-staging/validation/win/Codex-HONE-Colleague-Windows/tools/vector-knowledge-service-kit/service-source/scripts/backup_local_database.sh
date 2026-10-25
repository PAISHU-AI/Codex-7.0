#!/usr/bin/env bash
set -euo pipefail

RUNTIME_ROOT="$HOME/Library/Application Support/<UserName>/knowledge-service"
BACKUP_ROOT="$RUNTIME_ROOT/backups"
RETENTION_DAYS="${<UserName>_KB_BACKUP_RETENTION_DAYS:-14}"
BREW_BIN="${BREW_BIN:-/opt/homebrew/bin/brew}"

if [[ ! -x "$BREW_BIN" ]]; then
  BREW_BIN="/usr/local/bin/brew"
fi
if [[ ! -x "$BREW_BIN" ]]; then
  echo "Homebrew is required to locate pg_dump." >&2
  exit 1
fi

PG_DUMP="$("$BREW_BIN" --prefix postgresql@17)/bin/pg_dump"
PG_RESTORE="$("$BREW_BIN" --prefix postgresql@17)/bin/pg_restore"
if [[ ! -x "$PG_DUMP" || ! -x "$PG_RESTORE" ]]; then
  echo "PostgreSQL 17 client utilities are unavailable." >&2
  exit 1
fi

mkdir -p "$BACKUP_ROOT"
chmod 700 "$BACKUP_ROOT"
timestamp="$(date '+%Y%m%d-%H%M%S')"
target="$BACKUP_ROOT/paihang_knowledge-${timestamp}.dump"
temporary="$target.partial"
trap 'rm -f "$temporary"' EXIT

# The launch agent runs as the local PostgreSQL administrator account.  Using
# peer authentication avoids placing the application password in a command
# line, backup file name, or log.
"$PG_DUMP" -d paihang_knowledge --format=custom --file "$temporary"
"$PG_RESTORE" --list "$temporary" >/dev/null
mv "$temporary" "$target"
chmod 600 "$target"
find "$BACKUP_ROOT" -type f -name 'paihang_knowledge-*.dump' -mtime "+$RETENTION_DAYS" -delete
printf 'backup=%s\n' "$target"
