#!/usr/bin/env bash
set -euo pipefail

# Reject unsupported arguments before temporary restore/apply guards run.
if [[ $# -gt 1 || ( $# -eq 1 && "$1" != "--portable-authority-guard-only" ) ]]; then
  echo "unknown_or_extra_argument=1" >&2
  echo "Usage: scripts/verify_restored_runtime.sh [--portable-authority-guard-only]" >&2
  exit 2
fi

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

if [[ "${PAISHU_R16_GUARD_ACTIVE:-}" == "1" ]]; then
  echo "r16_nested_restore_verification_stub=1"
  exit 0
fi

echo "== Verify restored PAISHU Codex runtime =="

verify_portable_authority_restore_guard() {
  local test_home
  local test_output
  local sentinel

  cleanup_test_home() {
    python3 -B - "$1" <<'PY'
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path


target = Path(sys.argv[1]).resolve()
temp_root = Path(tempfile.gettempdir()).resolve()
if temp_root not in target.parents or not target.name.startswith("paishu-restore-union."):
    raise SystemExit("refusing_unbounded_test_cleanup=1")
shutil.rmtree(target)
PY
  }

  if grep -E -- '--delete|rm[[:space:]]+-rf' scripts/restore_on_new_mac.sh >/dev/null; then
    echo "destructive_restore_primitive_detected=1" >&2
    return 1
  fi

  test_home="$(mktemp -d "${TMPDIR:-/tmp}/paishu-restore-union.XXXXXX")"
  test_home="$(cd "$test_home" && pwd -P)"
  test_output="$test_home/restore-output.log"
  sentinel="$test_home/.codex/memories/target-only-sentinel.md"
  mkdir -p "$(dirname "$sentinel")"
  printf '%s\n' 'preserve-this-target-only-memory' > "$sentinel"

  if ! HOME="$test_home" bash scripts/restore_on_new_mac.sh --dry-run > "$test_output" 2>&1; then
    echo "dynamic_preservation_expected_dry_run_ready=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi
  if ! grep -q '^restore_dry_run_ready=1$' "$test_output"; then
    echo "dynamic_preservation_missing_dry_run_ready=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi
  if ! grep -q '^restore_dry_run_complete=1$' "$test_output"; then
    echo "dynamic_preservation_missing_dry_run_complete=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi
  if [[ "$(cat "$sentinel")" != "preserve-this-target-only-memory" ]]; then
    echo "union_first_guard_dry_run_sentinel_changed=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi

  if ! PAISHU_R16_GUARD_ACTIVE=1 HOME="$test_home" bash scripts/restore_on_new_mac.sh --apply > "$test_output" 2>&1; then
    echo "dynamic_preservation_expected_apply_success=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi
  if ! grep -q '^restore_complete=1$' "$test_output"; then
    echo "dynamic_preservation_missing_restore_complete=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi
  if [[ "$(cat "$sentinel")" != "preserve-this-target-only-memory" ]]; then
    echo "union_first_guard_sentinel_changed=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi
  if [[ ! -d "$test_home/.codex/skills" || ! -d "$test_home/.codex/agents" || ! -d "$test_home/.agents/skills" || ! -f "$test_home/.codex/AGENTS.md" ]]; then
    echo "dynamic_preservation_missing_restored_runtime=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi

  if [[ "$(find "$test_home/.codex/memories" -type f | wc -l | tr -d ' ')" != "1" ]] || ! grep -q '^memory_restored=false$' "$test_output" || ! grep -q '^host_memory_unchanged=true$' "$test_output"; then
    echo "host_memory_observe_only_guard_failed=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi
  for mapping in "portable-runtime/.codex/skills:.codex/skills" "portable-runtime/.codex/agents:.codex/agents" "portable-runtime/.agents/skills:.agents/skills"; do
    if ! diff -qr -x .system -x __pycache__ "${mapping%%:*}" "$test_home/${mapping#*:}" >/dev/null; then
      echo "restore_code_payload_mismatch=1" >&2
      cleanup_test_home "$test_home"
      return 1
    fi
  done
  local active_prompt
  active_prompt="$(python3 -c 'import json; print(json.load(open("00_RUNTIME_GOVERNANCE/state/runtime-version.json"))["active_prompt_files"]["runtime"])')"
  if ! cmp -s "skill_system/codex/$active_prompt" "$test_home/.codex/AGENTS.md"; then
    echo "restore_code_prompt_mismatch=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi
  cleanup_test_home "$test_home"

  test_home="$(mktemp -d "${TMPDIR:-/tmp}/paishu-restore-union.XXXXXX")"
  test_home="$(cd "$test_home" && pwd -P)"
  test_output="$test_home/restore-output.log"
  if ! PAISHU_R16_GUARD_ACTIVE=1 HOME="$test_home" bash scripts/restore_on_new_mac.sh --apply > "$test_output" 2>&1; then
    echo "absent_host_memory_code_restore_failed=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi
  if [[ -e "$test_home/.codex/memories" || -L "$test_home/.codex/memories" ]] || ! grep -q '^memory_restored=false$' "$test_output"; then
    echo "absent_host_memory_was_created=1" >&2
    cleanup_test_home "$test_home"
    return 1
  fi
  cleanup_test_home "$test_home"
  echo "portable_authority_observe_only_memory_guard_ok=1"
}

verify_portable_authority_restore_guard

verify_durable_memory_union_executor() {
  local executor="portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py"
  local contract="portable-runtime/.codex/agents/paishu-ceo-agent/contracts/durable-memory-union.md"
  local tests="portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_durable_memory_union.py"

  for required in "$executor" "$contract" "$tests"; do
    if [[ ! -f "$required" ]]; then
      echo "missing_durable_memory_union_asset=$required" >&2
      return 1
    fi
  done
  if grep -E -- '"mirror-live-to-portable"|"union"' "$executor" >/dev/null; then
    echo "retired_live_authority_memory_strategy_detected=1" >&2
    return 1
  fi
  for marker in 'review-live-only' 'mirror-portable-to-live' 'live-only-intake-noop' 'portable_promotion_required'; do
    if ! grep -F -- "$marker" "$executor" "$contract" >/dev/null; then
      echo "portable_authority_memory_marker_missing=$marker" >&2
      return 1
    fi
  done
  if ! PYTHONDONTWRITEBYTECODE=1 python3 "$tests" >/dev/null; then
    echo "durable_memory_union_regression_failed=1" >&2
    return 1
  fi
  echo "durable_memory_union_regression_ok=1"
}

verify_durable_memory_union_executor
if [[ "${1:-}" == "--portable-authority-guard-only" ]]; then
  echo "PASS: Code restore and Host-memory nonmutation guard passed; memory_restored=false."
  exit 0
fi

# The isolated guard proves that a conflicting target is rejected without
# mutation.  Full restored-runtime verification must additionally prove that
# the real current HOME is ready for an apply; a conflict here is release
# blocking and restore_on_new_mac.sh now exits non-zero for that dry run.
bash scripts/restore_on_new_mac.sh --dry-run >/dev/null
echo "restore_current_runtime_dry_run_ok=1"

for required in \
  "portable-runtime/.codex/skills" \
  "portable-runtime/.codex/memories" \
  "portable-runtime/.codex/agents" \
  "portable-runtime/.agents/skills" \
  "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py" \
  "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/durable-memory-union.md" \
  "scripts/restore_on_new_mac.sh" \
  "scripts/audit_portable_runtime.py" \
  "scripts/validate_paishu_ceo_agent.py" \
  "scripts/validate_paishu_cleaner_agent.py"
do
  if [[ ! -e "$required" ]]; then
    echo "missing_required_path=$required" >&2
    exit 1
  fi
done

AUDIT_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-verify-runtime.XXXXXX")"
CEO_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-verify-ceo.XXXXXX")"
CLEANER_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-verify-cleaner.XXXXXX")"
trap 'rm -f "$AUDIT_JSON" "$CEO_JSON" "$CLEANER_JSON"' EXIT
# The full audit may be non-green solely because observed Host memory differs.
# Preserve its actual status; the scoped verifier below still checks code domains.
AUDIT_STATUS=0
python3 scripts/audit_portable_runtime.py > "$AUDIT_JSON" || AUDIT_STATUS=$?
if [[ "$AUDIT_STATUS" -gt 1 ]]; then
  echo "runtime_audit_execution_failed=1" >&2
  exit "$AUDIT_STATUS"
fi
if [[ -n "${PAISHU_CURRENT_PROFILE_QUEUE:-}" && ! -e "Current.system-prompt-runtime.md" ]]; then
  # STATUS already ran the full developer validator in this exact Queue.
  # Reuse its validated receipt here; final_release_check runs the full validator again.
  python3 -B - "$PAISHU_CURRENT_PROFILE_QUEUE" "$CEO_JSON" <<'PY'
import hashlib, importlib.util, json, sys
from pathlib import Path
queue_path = Path(sys.argv[1]); output = Path(sys.argv[2])
project = Path.cwd()
engine_path = project / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
validator = project / "scripts/validate_paishu_ceo_agent.py"
spec = importlib.util.spec_from_file_location("restore_queue_engine", engine_path)
engine = importlib.util.module_from_spec(spec); spec.loader.exec_module(engine)
# A postbuild context already binds the exact new Source set independently.
# Legacy queue callers retain their original frozen validator requirement.
bridge = getattr(engine, "POSTBUILD_NATIVE_BRIDGE", None)
expected_validator_sha = (
    bridge.c["source_code_hashes"]["scripts/validate_paishu_ceo_agent.py"]
    if bridge is not None
    else "1a00b86b50fb715b2d6d2eccf64a0209caed190684799c4fa51c462ada3de0b6"
)
if hashlib.sha256(validator.read_bytes()).hexdigest() != expected_validator_sha:
    raise SystemExit("ceo_validator_source_drift")
queue = engine.load_queue(queue_path)
status = queue["tasks"]["STATUS-AGENT-INTEGRITY"]
restore = queue["tasks"]["VERIFY-RESTORE"]
evidence = status.get("command_evidence") or {}
expected_argv = [sys.executable, "-B", str(validator)]
if (queue.get("project_root") != str(project)
        or queue.get("current_stage") != "VERIFY"
        or restore.get("status") != "RUNNING"
        or not isinstance(restore.get("lease"), dict)
        or status.get("status") != "SUCCEEDED"
        or evidence.get("handler") != "validate-ceo-agent"
        or evidence.get("exit_code") != 0
        or evidence.get("argv") != expected_argv
        or not isinstance(evidence.get("stdout_sha256"), str)):
    raise SystemExit("ceo_status_reuse_gate_failed")
output.write_text(json.dumps({"ok": True, "validation_scope": "queue-status-reused",
    "status_stdout_sha256": evidence["stdout_sha256"], "developer_regressions_run_here": False}) + "\n")
PY
elif [[ -e "Current.system-prompt-runtime.md" || -L "Current.system-prompt-runtime.md" || -e "Current.system-prompt-full.md" || -L "Current.system-prompt-full.md" ]]; then
  python3 -B scripts/validate_paishu_ceo_agent.py --package-runtime-preflight >/dev/null
  python3 -B scripts/validate_paishu_ceo_agent.py --package-runtime > "$CEO_JSON"
else
  python3 -B scripts/validate_paishu_ceo_agent.py > "$CEO_JSON"
fi
python3 -B scripts/validate_paishu_cleaner_agent.py > "$CLEANER_JSON"

python3 - "$AUDIT_JSON" "$CEO_JSON" "$CLEANER_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
ceo = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
cleaner = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
errors: list[str] = []

memory_observation = data.get("diffs", {}).get("codex_memories", [])
print("memory_restored=false verification_scope=code-skills-agents-runtime-prompt")
print(f"host_memory_parity_observation={'different' if memory_observation else 'equal'} overall_runtime_audit_ok={str(data.get('ok') is True).lower()}")
for name, lines in data.get("diffs", {}).items():
    if name == "codex_memories":
        continue
    if lines:
        errors.append(f"diff_not_empty={name}")

validation = data.get("skill_validation", {})
for key in ("validator_failures", "frontmatter_errors", "duplicate_frontmatter_names"):
    if validation.get(key):
        errors.append(f"skill_validation_failed={key}")

custom_agents = data.get("custom_agent_validation", {})
if custom_agents.get("ok") is not True:
    errors.append("custom_agent_validation_failed")
if ceo.get("ok") is not True:
    errors.append("paishu_ceo_agent_validation_failed")
if cleaner.get("ok") is not True:
    errors.append("paishu_cleaner_agent_validation_failed")

routing = data.get("routing", {})
if routing.get("missing_routed_skills"):
    errors.append("missing_routed_skills")
if routing.get("active_route") != "PAISHU Source Route":
    errors.append("active_route_not_paishu_source_route")
if routing.get("active_route_count") != 1 or routing.get("active_route_ok") is not True:
    errors.append("active_route_not_unique")
if routing.get("legacy_compatibility_groups_ok") is not True:
    errors.append("legacy_compatibility_groups_not_ok")
if routing.get("legacy_groups_are_not_routes") is not True:
    errors.append("legacy_groups_not_explicitly_non_route")

role_library = data.get("role_library", {})
if role_library.get("missing_live_files") or role_library.get("missing_portable_files"):
    errors.append("role_library_missing_files")

prompt_constants = data.get("prompt_constants", {})
required_prompt_flags = (
    "prompt_files_ok",
    "runtime_bootstrap_contract",
    "full_reference_contract",
    "manifest_version_identity",
    "manifest_gate_policy_contract",
    "manifest_source_hash_contract",
    "role_activation_source_contract",
    "routing_behavior_validator_registered",
)
if not prompt_constants or any(prompt_constants.get(name) is not True for name in required_prompt_flags):
    errors.append("prompt_constants_not_ok")

if data.get("sensitive_content_hits"):
    errors.append("sensitive_content_hits_not_empty")

if errors:
    print("verify_failed=1")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print(
    "verify_ok=1 verification_scope=code-skills-agents-runtime-prompt memory_restored=false "
    f"live_codex_skills={data['live_counts']['codex_skills']} "
    f"portable_codex_skills={data['portable_counts']['codex_skills']} "
    f"live_memory_files={data['live_counts']['memory_files']} "
    f"portable_memory_files={data['portable_counts']['memory_files']} "
    f"live_custom_agents={data['live_counts']['custom_agents']} "
    f"portable_custom_agents={data['portable_counts']['custom_agents']} "
    f"live_agent_skills={data['live_counts']['agent_skills']} "
    f"portable_agent_skills={data['portable_counts']['agent_skills']}"
)
PY

PROMPT_FILES="$(find skill_system/codex -maxdepth 1 -type f -exec basename {} \; | sort)"
EXPECTED_PROMPTS="$(python3 -c 'import json; print(chr(10).join(sorted(json.load(open("00_RUNTIME_GOVERNANCE/state/runtime-version.json", encoding="utf-8"))["active_prompt_files"].values())))')"
if [[ "$PROMPT_FILES" != "$EXPECTED_PROMPTS" ]]; then
  echo "prompt_files_found:"
  printf '%s\n' "$PROMPT_FILES"
  exit 1
fi

echo "PASS: restored code/Skills/Agents/prompt match the checked package baseline; Host memory was not restored. Full memory acceptance remains separate."
