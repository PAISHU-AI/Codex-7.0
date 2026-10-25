#!/usr/bin/env bash
set -euo pipefail

ROOT="/Users/hinchamtsang/GPT Codex PAISHU HONE "
CONFIRM_VALUE="REVIEW_REQUIRED_20260811"
RISK_CONFIRM_VALUE="1"
LIST="$ROOT/00_RUNTIME_GOVERNANCE/cleanup-entrypoints/20260811-stale-assets-review/review-required-delete-paths.txt"

ROOT_REAL="$(cd "$ROOT" && pwd -P)"
DRY_RUN=1
if [[ "${PAISHU_CONFIRM_DELETE:-}" == "$CONFIRM_VALUE" && "${PAISHU_ASSUME_HIGH_RISK_DELETE:-}" == "$RISK_CONFIRM_VALUE" ]]; then
  DRY_RUN=0
fi

is_always_protected_path() {
  case "$1" in
    ""|"."|".."|../*|/*) return 0 ;;
    portable-runtime|portable-runtime/*) return 0 ;;
    "Asset package ZIP"|"Asset package ZIP"/*) return 0 ;;
    docs/memory|docs/memory/*) return 0 ;;
    00_RUNTIME_GOVERNANCE/queues) return 0 ;;
    00_RUNTIME_GOVERNANCE/audits|00_RUNTIME_GOVERNANCE/audits/*) return 0 ;;
    .codex|.codex/*|.agents|.agents/*) return 0 ;;
    AGENTS.md|.ai_project.md) return 0 ;;
    *) return 1 ;;
  esac
}

is_allowed_review_path() {
  case "$1" in
    memory_staging/post-delivery) return 0 ;;
    00_RUNTIME_GOVERNANCE/queues/*.lock) return 0 ;;
    downloaded-skills/*) return 0 ;;
    00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/raw) return 0 ;;
    00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/expanded) return 0 ;;
    00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/source-zips) return 0 ;;
    *) return 1 ;;
  esac
}

delete_or_preview() {
  local rel="$1"
  local target="$ROOT_REAL/$rel"

  if is_always_protected_path "$rel"; then
    echo "REFUSE always-protected path: $rel" >&2
    exit 2
  fi
  if ! is_allowed_review_path "$rel"; then
    echo "REFUSE unapproved review-required path: $rel" >&2
    exit 3
  fi

  if [[ ! -e "$target" ]]; then
    echo "SKIP missing: $rel"
    return
  fi

  local parent real_parent real_target
  parent="$(dirname "$target")"
  real_parent="$(cd "$parent" && pwd -P)"
  real_target="$real_parent/$(basename "$target")"
  case "$real_target" in
    "$ROOT_REAL"/*) ;;
    *)
      echo "REFUSE outside project root: $real_target" >&2
      exit 4
      ;;
  esac

  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "DRY-RUN high-risk delete: $rel"
  else
    rm -rf -- "$target"
    echo "DELETED high-risk candidate: $rel"
  fi
}

echo "PAISHU review-required delete entry"
echo "Root: $ROOT_REAL"
echo "Warning: this entry deletes review-required assets that were not recommended for direct deletion."
if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "Mode: dry-run. To delete, run with PAISHU_CONFIRM_DELETE=$CONFIRM_VALUE PAISHU_ASSUME_HIGH_RISK_DELETE=1"
else
  echo "Mode: high-risk delete"
fi

while IFS= read -r rel || [[ -n "$rel" ]]; do
  [[ -z "$rel" ]] && continue
  [[ "$rel" == \#* ]] && continue
  delete_or_preview "$rel"
done < "$LIST"
