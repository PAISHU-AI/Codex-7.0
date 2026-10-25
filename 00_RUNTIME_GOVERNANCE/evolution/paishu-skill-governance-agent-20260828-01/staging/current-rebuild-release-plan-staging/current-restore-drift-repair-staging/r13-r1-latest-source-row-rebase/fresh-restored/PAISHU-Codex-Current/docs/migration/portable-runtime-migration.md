# Portable Runtime Migration

## Read When

Before packing `GPT Codex PAISHU HONE` for another computer, restoring Codex on another computer, or checking whether this project contains all reusable Codex assets.

## Owner

Rule Governor + Project Assistant.

## Update Trigger

Runtime skills, user-skills, memory, personal custom Agents, Agent skills, prompt path constants, or portable asset locations change.

## Validation

Run the V6.0 runtime-version contract, source/target diff checks, both Custom-Agent validators, route checks, restore verification, package freshness, and gpt-image-2 model-scope checks after refresh or restore.

## Conclusion

Packing only the project files is not enough unless `portable-runtime/` is included and fresh.

The complete portable set is:

- `GPT Codex PAISHU HONE/`
- `portable-runtime/.codex/skills/`
- `portable-runtime/.codex/memories/`
- `portable-runtime/.codex/agents/`
- `portable-runtime/.agents/skills/`

## Delivery Profiles

- **个人资产包**：完整满血版个人 Codex 迁移安装包。
- **同事包**：去个人化、去商业敏感信息，保留通用能力、安装恢复工具与验证链路的可共享 Codex 安装资产包。
- **每日最小迁移资产包**：自上一接受快照以来，全部受治理资产更新的完整增量包；“最小”只表示不重复打包未变化文件。

Daily packaging requires an explicit first baseline:

```bash
python3 scripts/build_daily_asset_pack.py --bootstrap-state
python3 scripts/build_daily_asset_pack.py --date YYYYMMDD
```

Do not infer a complete first baseline from mtime. Daily completeness is proven by the accepted-state fingerprint, seven governed category declarations, maintained `scripts/` and `tests/` coverage, manifest/checksum equality, and reconstructed result-state fingerprint.

Large source clones are not part of the migration set. Keep them outside this workspace, for example under:

```text
/Users/hinchamtsang/Downloads/GPT-Codex-PAISHU-HONE-external-source/
```

The live runtime still reads from the new machine's home directory:

- `$HOME/.codex/skills`
- `$HOME/.codex/memories`
- `$HOME/.codex/agents`
- `$HOME/.codex/AGENTS.md` from the active Runtime prompt declared by
  `00_RUNTIME_GOVERNANCE/state/runtime-version.json`
- `$HOME/.agents/skills`

So the portable copy must be restored into those home paths on the new machine.

Codex-managed `.system` skills are not migration assets. Preserve the target machine's version and let Codex provide or update it.

## Refresh And Intake From This Machine

Do not refresh Canonical Portable by copying Live back into it. Live is an
execution mirror, not a second source. For Skills, Custom Agents, Agent Skills,
prompts, rules, and memories, any Live-only or differing item is first a
read-only intake candidate. It may enter Portable only after a Portable-owned
candidate is compiled with provenance, hashes and classification, then bound to
the current A1/A2 authorization model.

Start with read-only audits from the project root:

```bash
python3 -B scripts/audit_portable_runtime.py
diff -qr -x .git "$HOME/.codex/memories" "portable-runtime/.codex/memories"
```

Any later write into `$HOME/.codex` or `$HOME/.agents` is A2 and needs both an
exact plan-bound user authorization and host/platform filesystem or tool permission for
that specific action. User authorization never bypasses the platform gate,
and a platform approval never manufactures plan, digest, target, or pre-hash
bindings.

Platform memories require a Portable-authority check instead of an immediate copy:

```bash
diff -qr -x .git "$HOME/.codex/memories" "portable-runtime/.codex/memories"
```

If this reports a Live-only record or same-path conflict, stop. A Live-only item
may produce only a read-only intake record; a same-path conflict fails closed.
The current restore script is not a memory-reconciliation or promotion tool and
will block apply until Canonical Portable owns the reviewed result. `.git`
metadata is repository-local and is excluded from runtime parity.

The Agent-owned executor is
`portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py`;
its normative boundary is
`portable-runtime/.codex/agents/paishu-ceo-agent/contracts/durable-memory-union.md`.
Use `plan` and `preview` first. The allowlist must exactly cover the current
differences and classify each selected UTF-8 text file as durable and non-secret.
`review-live-only` is A1 and produces `live-only-intake-noop` evidence without
writing Portable. `mirror-portable-to-live` is the only mutation strategy and is
A2; it copies only verified Portable bytes into Live. Retired `union` and
`mirror-live-to-portable` strategies are rejected, and same-path review conflicts
never resolve in favor of Live.

An A2 apply requires a regular mode-`0600` authorization bound to the plan
digest, plan ID and sorted exact Live target realpaths. Whole-root and per-entry
prehash drift abort before mutation. A mid-apply or posthash failure rolls back
all touched targets; a completed same-plan rerun is zero-mutation and returns
`already_applied`. Never run apply merely to make restore pass, and never place
raw memory content in the plan, authorization, queue result or closeout evidence.

Do not copy:

- `$HOME/.codex/sessions`
- app/plugin caches
- OAuth/token files
- browser profiles
- API keys or local secret files
- large external source clones such as `codex-paishu`
- Codex-managed `.system` skills

## Restore On New Computer

Put the unpacked folder under the target user's Home directory, then use the
restore script rather than copying the skills directory manually. Prefer
`$HOME` so the command works when the new Mac user name is not `hinchamtsang`:

```bash
if [ -d "$HOME/GPT Codex PAISHU HONE " ]; then
  cd "$HOME/GPT Codex PAISHU HONE "
elif [ -d "$HOME/GPT Codex PAISHU HONE" ]; then
  cd "$HOME/GPT Codex PAISHU HONE"
else
  echo "找不到 GPT Codex PAISHU HONE 文件夹，请确认它在 $HOME 下"
  exit 1
fi

bash scripts/restore_on_new_mac.sh --dry-run
bash scripts/restore_on_new_mac.sh --apply
bash scripts/verify_restored_runtime.sh
python3 -B scripts/audit_portable_runtime.py
bash scripts/final_release_check.sh --package PAISHU-Codex-Current
```

Restore is union-first and fail-closed. It completes all conflict checks before
creating or copying any runtime path. Codex-managed `.system` skills and
transient Python `__pycache__` directories are excluded from both comparison and
copy semantics. A target-only durable asset, same-path content/type conflict, or
different active Runtime prompt makes both dry-run and apply exit nonzero with
`restore_dry_run_ready=0`; apply also exits before mutation with
`restore_aborted_before_mutation=1`. The operator must reconcile the exact
conflict through a separately approved plan; the restore script never deletes
the target to force parity. A fail-closed conflict is expected safety behavior,
but it is not a ready dry-run and must not be normalized to exit code zero.

After restore:

1. Open Codex on the new machine.
2. Let the applicable PAISHU capability owner determine whether an external provider is needed; do not restore credentials or log in merely because an adapter is installed.
3. Re-authenticate only the selected external service after the user separately authorizes authentication; `agently-cli`, `workctl`, `dws`, cloud, SDK, and other adapters all follow the same boundary.
4. Validate installed skills, `agent-skills-policy.json`, explicit-invocation YAML, and route files.
5. Start a fresh Codex task with one unnamed `CEO_SCOPE_V1` read-only G01-G15 or
   owner-capsule request and verify the host automatically delegates to
   `paishu-ceo-agent`; also retain one explicit status probe. Disk parity alone
   does not prove semantic routing or spawned-session discovery.
6. In a separate fresh task, submit one unnamed bounded cleanup-scan request with
   an exact test directory and verify the Host evaluates `CEO_SCOPE_V1` first,
   then automatically delegates the CEO miss through `CLEANER_SCOPE_V1` to
   `paishu-cleaner-agent`. Retain one explicit Cleaner probe, one isolated-word
   negative case, and one CEO/Runtime-cleanup conflict case that must remain with
   `paishu-ceo-agent`. Do not authorize deletion during discovery verification.

## Validation Checklist

Run these checks after refresh or restore:

```bash
find "$HOME/.codex/skills" -maxdepth 2 -name SKILL.md | wc -l
find "$HOME/.codex/agents" -maxdepth 1 -name '*.toml' | wc -l
find "$HOME/.agents/skills" -maxdepth 2 -name SKILL.md | wc -l
find "$HOME/.codex/memories" -type f ! -path '*/.git/*' | wc -l
```

Then validate:

- `quick_validate.py` passes for installed skills.
- `installed-professional-skills-index.md` still has exactly `Engineering compatibility group` and `Content / Creative compatibility group`.
- `brand-visual-asset-system` exists under `$HOME/.codex/skills`.
- `gpt-image-2-visual-engine` is present as the sole built-in image execution owner; all registered image verticals depend on it and no retired image Skill folder remains.
- `yonghu-preferences/user-skills/communication-style.md` is present so address/persona/tone are restored.
- `bash scripts/verify_restored_runtime.sh --portable-authority-guard-only` proves that
  a target-only memory sentinel blocks apply and survives unchanged, and runs the
  frozen durable-memory executor regression suite entirely in temporary roots.
- `bash scripts/verify_restored_runtime.sh` first repeats that isolated guard,
  then requires a real `restore_on_new_mac.sh --dry-run` against the current HOME
  before auditing runtime parity, routes, prompt constants, and both personal
  Custom Agents. The guard-only mode does not prove current-HOME readiness.
- A conflict in either dry-run must return nonzero and include
  `restore_dry_run_ready=0`; only a zero exit with
  `restore_dry_run_ready=1` is ready to proceed.
- Live parity, Current directory/ZIP freshness, checksum, fresh-task Agent
  discovery, and the full release gate remain separate final validations. None is
  implied by an isolated restore regression or by a governance green light.
- In the V6.0 VERIFY sequence, first validate the independent post-audit set,
  then build `PAISHU-Codex-Current`, then run Current-dependent parity, full
  restored-runtime verification, package freshness, checksum, and the release
  gate. Do not require an old Current to pass before its replacement can be built.

## Current Source Notes

- Use `portable-runtime/.codex/skills/` as the canonical skill source for inspection, package rebuilding, and single-route verification.
- The portable runtime is the package source; live runtime remains the running mirror.
- `portable-runtime/.codex/memories/` is the memory mirror, not a substitute for live validation.
- `portable-runtime/.codex/agents/` is the personal custom-Agent authority; `$HOME/.codex/agents/` is its execution mirror. A same-named Skill is not a compatibility substitute.
- `00_RUNTIME_GOVERNANCE/state/runtime-version.json` names the active V6.0 prompt
  pair and direct dependency markers. The `skill_system/codex-v5/` directory is a
  retained lineage location, not the active version label.
- `/Users/hinchamtsang/Downloads/GPT-Codex-PAISHU-HONE-external-source/` is the external holding area for large source clones. It is not included in normal migration packs.

## Post-Delivery Closeout

After refreshing, restoring, auditing, packaging, or otherwise completing a migration-related delivery, run:

```bash
scripts/post_delivery_closeout.sh \
  --title "迁移交付标题" \
  --summary "本次交付完成了什么" \
  --deliverable "交付路径" \
  --validation "审计或验证结果" \
  --memory "需要沉淀的迁移规则"
```

This stages a `mutation_authority=false` delivery-memory proposal and emits only a read-only residue-candidate report. Closeout never writes Canonical Portable or Live memory: a reviewed proposal must first become a Portable-owned compiled candidate, then flow Portable-to-Live under the current A1/A2 authorization model and platform-permission gates. Any cleanup continuation requires a separate bounded `paishu-cleaner-agent` workflow; migration closeout never deletes.
