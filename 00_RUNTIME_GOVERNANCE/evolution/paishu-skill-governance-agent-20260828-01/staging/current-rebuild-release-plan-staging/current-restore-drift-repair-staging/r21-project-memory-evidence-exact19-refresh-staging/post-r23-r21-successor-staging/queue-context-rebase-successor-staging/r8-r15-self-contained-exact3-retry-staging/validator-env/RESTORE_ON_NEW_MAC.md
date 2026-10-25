# Restore On New Mac

Read When: Before restoring PAISHU Codex skills, personal custom Agents, memories, and Agent skills on a new computer.
Owner: Project assistant + Rule Governor.
Update Trigger: `portable-runtime/` layout, restore commands, source package names, or re-authentication requirements change.
Validation: Run `python3 scripts/audit_portable_runtime.py` after restore and verify Codex loads the expected Skills and custom Agents.

## Before You Start

Copy the whole `GPT Codex PAISHU HONE` folder to the new Mac.

Do not copy app login state, OAuth tokens, API keys, browser profiles, plugin caches, or large external source clones as part of this restore.

The active runtime is V6.0. Resolve the exact runtime/full prompt filenames from
`00_RUNTIME_GOVERNANCE/state/runtime-version.json`; do not infer them from the
retained `skill_system/codex-v5/` lineage directory name.

## Restore Runtime Mirrors

Put the folder under the target user's Home directory and enter it with a
username-independent command. This handles both the current folder name with a
trailing space and a normalized folder name without that trailing space:

```bash
if [ -d "$HOME/GPT Codex PAISHU HONE " ]; then
  cd "$HOME/GPT Codex PAISHU HONE "
elif [ -d "$HOME/GPT Codex PAISHU HONE" ]; then
  cd "$HOME/GPT Codex PAISHU HONE"
else
  echo "找不到 GPT Codex PAISHU HONE 文件夹，请确认它在 $HOME 下"
  exit 1
fi
```

From the project root on the new Mac:

Recommended dry-run:

```bash
bash scripts/restore_on_new_mac.sh --dry-run
```

Apply restore:

```bash
bash scripts/restore_on_new_mac.sh --apply
```

Apply is an A4 exact-target operation. A plan-bound approval or owner green light
does not grant Codex filesystem/tool permission, and platform permission alone
does not authorize the plan. Both gates must match the current target paths,
pre-hashes, and action before apply may start.

The restore script is union-first and fail-closed. Before any write, it checks all
four runtime roots plus the active Runtime prompt. If the target contains a
target-only asset, a same-path content/type conflict, or a different active
prompt, both `--dry-run` and `--apply` exit nonzero and emit
`restore_dry_run_ready=0`; apply additionally emits
`restore_aborted_before_mutation=1`. A conflict result is not a successful dry
run even though it is expected fail-closed behavior. Review and reconcile those
assets through a separately bound plan, then rerun the dry-run.

Do not use a raw `cp -R`, `rm -rf`, or `rsync --delete` replacement. On a clean
or already identical target, the script performs non-deleting copies, preserves
the target machine's Codex-managed `.system` skills, and excludes repository-local
memory `.git` metadata. It does not create a rollback backup because it does not
delete or overwrite an unresolved target asset.

## Re-Authenticate

After restore:

1. Open Codex.
2. Re-login to external services.
3. Re-authenticate `agently-cli` if mail workflows are needed.
4. Reconnect any plugin, browser, cloud, GitHub, deployment, or API services as needed.

## Validate

Run from this workspace root:

```bash
python3 scripts/audit_portable_runtime.py
python3 scripts/clean_after_delivery.py
bash scripts/final_release_check.sh
bash scripts/verify_restored_runtime.sh --union-first-guard-only
bash scripts/verify_restored_runtime.sh
```

The focused guard must prove in an isolated temporary HOME that a target-only
memory sentinel blocks apply and remains unchanged. The full verifier always
runs that isolated union-first guard and the durable-memory executor regression,
then runs a real `restore_on_new_mac.sh --dry-run` against the current HOME before
the remaining runtime checks. `--union-first-guard-only` stops before the real
HOME readiness check and is not a substitute for the full verifier or a release
gate. A real-HOME conflict therefore leaves verification nonzero with
`restore_dry_run_ready=0` until the conflict is reviewed.

The full audit must report zero missing routed skills, zero frontmatter errors,
zero duplicate skill names, and no live/portable diff. Read current counts from
`00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json`; do not rely on
a fixed historical count. Do not claim restore, fresh-session discovery, Current
freshness, or release acceptance until their separate final checks complete.

For a V6.0 release, the strict post-audit validator must pass before building the
replacement Current. Build Current before running Current-dependent parity,
restored-runtime, or package-freshness checks; otherwise a missing or stale old
Current can incorrectly prevent its own replacement.

Then run two independent fresh-task discovery checks:

1. Submit one unnamed read-only `CEO_SCOPE_V1` status request plus one explicit
   `paishu-ceo-agent` probe.
2. Submit one unnamed read-only bounded cleanup-scan request with an exact test
   directory plus one explicit `paishu-cleaner-agent` probe. Confirm the passive
   route is `CEO_SCOPE_V1` miss -> `CLEANER_SCOPE_V1`, and do not approve deletion.

Each must appear as an independent Agent task. A TOML file on disk without
successful fresh-session discovery is not sufficient.

## Canonical Portable Runtime

The old source archives have been promoted into the canonical portable runtime and deleted from the workspace. Use this path for skill inspection and package rebuilding:

```text
portable-runtime/.codex/skills/
```

Live Codex reads installed skills from:

```text
$HOME/.codex/skills/
```

Do not move live installed skills into route folders unless nested Codex skill discovery is separately tested and approved.

Personal custom Agents are restored from `portable-runtime/.codex/agents/` to `$HOME/.codex/agents/`. Do not replace them with Skills, `AGENTS.md`, Plugins, MCP servers, or automations.
