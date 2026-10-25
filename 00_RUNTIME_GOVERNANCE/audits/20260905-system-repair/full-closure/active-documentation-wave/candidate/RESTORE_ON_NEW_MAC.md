# Restore On New Mac

Read When: Before restoring PAISHU Codex code, Skills, personal custom Agents and Agent Skills while preserving Host memory on a new computer.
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

Apply is an A2 exact-target operation (legacy/internal A4). A plan-bound approval or owner green light
does not grant Codex filesystem/tool permission, and platform permission alone
does not authorize the plan. Both gates must match the current target paths,
pre-hashes, and action before apply may start.

The restore script is fail-closed for the three code/Skill/Agent roots and the
active Runtime prompt. Target-only or conflicting code assets and a different
active prompt remain blocking findings requiring a separately bound review.
Host memory is observed before and after the operation; it is never reconciled,
created or copied. Existing Host memory conflicts do not trigger an overwrite.
A changed memory observation causes failure without assigning the change to a
particular writer.

Current and workspace restore are scoped to code, Skills, custom Agents, Agent Skills and the active runtime prompt. Host `$HOME/.codex/memories` is observe-only: it is not created, copied or overwritten, even when absent. `CURRENT_PACKAGE_RUNTIME.md` remains a package-only read-only note; `memory_restored=false` is not full memory acceptance. Do not redirect the note into the platform’s append interface or propagate project-private facts into global memory.

Successful code restore reports `restore_scope=code-skills-agents-runtime-prompt`,
`memory_restored=false` and `host_memory_unchanged=true`. A ready dry-run does not
supply the separately required A2 approval or platform permission. The target
machine's Codex-managed `.system` remains intact.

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
bash scripts/verify_restored_runtime.sh --portable-authority-guard-only
bash scripts/verify_restored_runtime.sh
```

The focused guard proves in isolated temporary HOME directories that code,
Skills, Agents and prompt restore correctly while an existing memory sentinel
remains unchanged and an absent memories directory stays absent. The full
verifier reports code-domain verification and memory observations separately.
The guard-only mode does not verify real-HOME readiness or grant permission to
write memory; full memory acceptance remains a separate manual check.

The full audit must report zero missing routed skills, zero frontmatter errors,
zero duplicate skill names, and no code/Skill/Agent live/portable diff. Memory differences remain separately reported and must not be relabeled as full restoration. Read current counts from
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
