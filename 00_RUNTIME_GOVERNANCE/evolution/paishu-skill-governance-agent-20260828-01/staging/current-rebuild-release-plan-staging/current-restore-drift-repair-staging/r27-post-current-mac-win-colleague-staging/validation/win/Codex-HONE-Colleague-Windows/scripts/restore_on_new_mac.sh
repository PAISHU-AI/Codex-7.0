#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ "${1:-}" == "--apply" ]]; then
  echo "restore_apply_forbidden=1" >&2
  echo "mutation_authority=false" >&2
  echo "next_step=bind_exact_portable_to_live_a4_plan" >&2
  exit 2
elif [[ "${1:-}" != "--dry-run" ]]; then
  echo "usage: scripts/restore_on_new_mac.sh --dry-run" >&2
  exit 2
fi

for required in portable-runtime/.codex/skills portable-runtime/.agents/skills; do
  [[ -d "$required" ]] || { echo "missing_required_runtime_dir=$required" >&2; exit 1; }
done
echo "restore_preview_source=portable-runtime"
echo "restore_preview_target=$HOME/.codex,$HOME/.agents"
echo "restore_preview_semantics=exact_portable_to_live_a4_required"
echo "mutation_authority=false"
echo "custom_agent_restore=skipped_personal_agents_excluded_target_untouched"
echo "restore_dry_run_ready=0"
echo "next_step=obtain_exact_plan_prehash_a4_approval_and_platform_permission"
