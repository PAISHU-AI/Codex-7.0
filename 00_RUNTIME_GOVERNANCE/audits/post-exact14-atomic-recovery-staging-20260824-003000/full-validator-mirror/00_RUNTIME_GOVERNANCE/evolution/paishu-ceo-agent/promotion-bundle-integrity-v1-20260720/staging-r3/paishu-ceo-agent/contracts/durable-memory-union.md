# Durable Memory Union Contract

Read When: a fresh STATUS/AUDIT finds durable, non-secret memory that exists
only on one side of Live/Portable, or a reviewed same-path aggregate needs an
explicit directional mirror.
Owner: `ceo-runtime-asset-governance` inside `paishu-ceo-agent`.
Update Trigger: the memory reconciliation schema, privacy boundary, A3/A4 binding,
rollback behavior, or restore parity policy changes.
Validation: run `PYTHONDONTWRITEBYTECODE=1 python3
portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_durable_memory_union.py
-v` and `bash scripts/verify_restored_runtime.sh --union-first-guard-only`.

## Boundary

`scripts/durable_memory_union.py` is the only Agent-owned executor for reviewed
Live/Portable durable-memory reconciliation. It is not a general sync utility,
backup tool, memory ingester, Cleaner path, or restore shortcut. It never reads
Codex sessions, deletes files, traverses symlinks, creates missing target
directories, changes `.git`, writes Current, or operates outside the two exact
roots in its frozen plan.

The operator must supply a complete allowlist for every current non-`.git`
difference. Each entry contains only:

```json
{
  "relative_path": "rollout_summaries/example.md",
  "content_class": "redacted-rollout-summary",
  "durable": true,
  "non_secret": true
}
```

Allowed content classes are:

- `durable-project-governance`
- `durable-runtime-governance`
- `redacted-rollout-summary`
- `redacted-user-preference`

Only UTF-8 `.json`, `.jsonl`, `.md`, `.toml`, and `.txt` files up to 2 MiB are
eligible. Credential-, token-, session-, cookie-, OAuth-, keychain-, secret-,
private-key-, browser-profile-, and `.env`-named paths fail closed. A bounded
secret-pattern scan rejects private keys and recognizable API/access-token
assignments. Passing this scan is not authority: the explicit durable and
non-secret classification plus the plan-bound A3/A4 authorization remain required.

## Strategies

- `union`: copy a file that exists on only one side to the other side. A
  different file at the same relative path is ambiguous and rejected.
- `mirror-live-to-portable`: for every allowlisted difference with a Live
  source, copy Live to Portable; this includes Live-only paths and reviewed
  same-path conflicts. A Portable-only path is frozen as
  `preserve-target-noop`: it is privacy/prehash verified but never copied or
  deleted.
- `mirror-portable-to-live`: the inverse directional overlay. A Portable source
  is copied to Live; a Live-only path is frozen as `preserve-target-noop`.

No strategy has deletion semantics. A directional mirror is an exact approved
overlay for the allowlisted files, not `rsync --delete`. On a reviewed conflict,
the selected directional source replaces the other side; the executor preserves
unique assets, not both byte variants of one conflicting relative path.

The normal lossless two-stage flow for mixed differences is: first run
`mirror-live-to-portable`, which overlays reviewed Live conflicts and Live-only
files while preserving Portable-only files as no-ops; Portable then contains the
lossless union of path identities. After a fresh diff/plan, run
`mirror-portable-to-live` to copy the remaining Portable-only files into Live and
reach byte parity. Each plan is independently prehashed, authorized, verified,
and idempotent.

The plan derives its action class from the actual target sides, not merely the
strategy name. A plan whose every write target is Portable is A3. Any plan that
writes Live is A4, including a one-way Portable-to-Live union and a union that
writes both sides. Therefore `mirror-live-to-portable` is A3 and
`mirror-portable-to-live` is A4 when it performs the second-stage Live writes. A
plan containing only verified preserve no-ops is A1 and has no authorization
targets. Splitting one audited stage into smaller plans
to lower its action class is forbidden; the complete current difference set must
remain bound to one exact allowlist and plan.

## PLAN And Preview

Create a plan only from absolute existing non-symlink roots:

```bash
python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py plan \
  --live-root "$HOME/.codex/memories" \
  --portable-root "$PWD/portable-runtime/.codex/memories" \
  --allowlist /absolute/path/to/reviewed-allowlist.json \
  --strategy union \
  --output /absolute/path/to/frozen-plan.json

python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py preview \
  --plan /absolute/path/to/frozen-plan.json
```

The plan is created exclusively with mode `0600`. It binds both root realpaths,
the complete before and expected-after inventories, each copied source hash and
mode, each copy-target absence/hash/mode precondition, every preserved no-op
hash/mode, the privacy class, operation order,
and one deterministic plan digest and plan ID. Preview is read-only and returns
exactly one of `ready`, `already_applied`, or `drifted`.

## AUTHORIZED_APPLY

Apply requires a regular, non-symlink authorization file with exact mode `0600`.
Its `action_class` must equal the class derived and frozen in the plan (`A3` in
the Portable-only example below; `A4` whenever the plan writes Live):

```json
{
  "schema_version": "paishu-ceo-agent/durable-memory-union-authorization-v1",
  "approved": true,
  "action_class": "A3",
  "plan_id": "memory-union-<16 hex>",
  "plan_sha256": "sha256:<64 hex>",
  "target_realpaths": ["/sorted/exact/target/path.md"]
}
```

Run only after the authorizer independently verifies the plan and exact targets:

```bash
python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py apply \
  --plan /absolute/path/to/frozen-plan.json \
  --authorization /absolute/path/to/mode-0600-authorization.json
```

Before the first write, apply revalidates the plan digest, exact derived action
class, authorization field set and mode, exact sorted realpaths of actual copy
targets only, both root realpaths and whole-tree
prehashes, every entry type/hash/mode, every source privacy gate, and target
parent existence. Any drift produces zero planned writes.

Files are copied through same-directory temporary files, flushed, mode-set, and
atomically replaced. Existing target bytes and modes are held only in a private
process-local temporary rollback record. If any copy or post-inventory check
fails, every touched target is restored in reverse order; a rollback failure is
reported as a hard failure and must not be represented as successful parity.

After a successful apply, both complete inventories must equal the plan's frozen
posthashes. Rerunning the same authorized plan against that exact post-state is
idempotent: it returns `already_applied`, performs no mutation, and does not
consume or manufacture a new approval. A partial or unrelated later state is
`drifted` and requires a new audit, allowlist, plan, and authorization.

## VERIFY And CLOSEOUT

An executor result is not Live/Portable parity evidence by itself. VERIFY must
first complete fresh-session registry discovery and then the fixed A1
post-fresh memory settlement. That settlement binds before/after Portable and
Live memory digests and differences, derives whether a host side effect was
observed, and never writes or authorizes a union. Only a passing settlement may
unlock Current build, then parity, restore, freshness, checksum, and the full
release gate. Drift or incomplete evidence requires a fresh successor audit;
actual reconciliation still needs a separately frozen union plan and matching
memory-specific A3/A4 authorization. CLOSEOUT stores only redacted plan,
authorization, result, and verification hashes; raw memory bytes are not copied
into Queue evidence.
