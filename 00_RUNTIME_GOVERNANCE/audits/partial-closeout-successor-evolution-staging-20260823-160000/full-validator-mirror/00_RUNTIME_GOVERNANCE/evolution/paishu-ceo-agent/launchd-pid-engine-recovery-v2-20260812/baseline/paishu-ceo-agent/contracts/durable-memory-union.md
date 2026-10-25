# Durable Memory Portable-Authority Reconciliation Contract

Read When: a fresh STATUS/AUDIT finds durable, non-secret memory that exists
only on Live, or verified Canonical Portable memory needs an exact A4 mirror.
Owner: `ceo-runtime-asset-governance` inside `paishu-ceo-agent`.
Update Trigger: the memory reconciliation schema, privacy boundary, A3/A4 binding,
rollback behavior, Portable-owned candidate compilation, or restore parity policy changes.
Validation: run `PYTHONDONTWRITEBYTECODE=1 python3
portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_durable_memory_union.py
-v` and `bash scripts/verify_restored_runtime.sh --portable-authority-guard-only`.

## Boundary

Canonical Portable is the sole memory source authority. Its identity and
precedence are invariant; its contents evolve only through reviewed,
exact-target A3 promotion. Live is an A4 execution mirror and never becomes a
same-path adjudication source.

`scripts/durable_memory_union.py` is the only Agent-owned surface for read-only
Live-only intake review and exact Portable-to-Live A4 reconciliation. It is not a general sync utility,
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
non-secret classification does not promote Live bytes. A Live-only item still
requires a separately compiled Portable-owned candidate containing its hash,
provenance, classification, exact target, plan and approval binding; only that
candidate may enter a separate A3 promotion.

## Strategies

- `review-live-only`: read-only A1 classification. A Live-only file produces a
  `live-only-intake-noop` entry with hash, mode, provenance, content class,
  `portable_promotion_required=true`, and `mutation_authority=false`. Portable
  bytes are never written. A same-path conflict fails closed. Portable-only
  bytes are preserved as no-ops.
- `mirror-portable-to-live`: exact A4 overlay from verified Portable into Live.
  Portable-only files and explicitly prehashed same-path differences use
  `atomic-copy-no-delete`; Live-only files remain read-only intake candidates
  and are never copied backward into Portable.

Retired `union` and `mirror-live-to-portable` strategies are rejected. No
strategy deletes, writes Live bytes into Portable, uses `rsync --delete`, or
silently resolves a review conflict in favor of Live. A Live-only item must first
pass the separate Portable-owned compile/A3 process; a later fresh A4 plan may
then mirror the verified Portable result to Live.

The plan derives A1 when it contains only intake/preserve no-ops and A4 when it
contains a Portable-to-Live write. There is no A3 write path in this executor.
The complete current difference set remains bound to one exact allowlist and
plan; splitting it to lower action class is forbidden.

## PLAN And Preview

Create a plan only from absolute existing non-symlink roots:

```bash
python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py plan \
  --live-root "$HOME/.codex/memories" \
  --portable-root "$PWD/portable-runtime/.codex/memories" \
  --allowlist /absolute/path/to/reviewed-allowlist.json \
  --strategy review-live-only \
  --output /absolute/path/to/frozen-plan.json

python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py preview \
  --plan /absolute/path/to/frozen-plan.json
```

The plan is created exclusively with mode `0600`. It binds both root realpaths,
the complete before and expected-after inventories, every Live-only intake hash,
mode, provenance and classification, each copied Portable source hash/mode,
each Live target absence/hash/mode precondition, every preserved no-op hash/mode,
the privacy class, operation order,
and one deterministic plan digest and plan ID. Preview is read-only and returns
exactly one of `ready`, `already_applied`, or `drifted`.

## AUTHORIZED_APPLY

Apply requires a regular, non-symlink authorization file with exact mode `0600`.
Its `action_class` must equal the class derived and frozen in the plan (`A1` for
read-only intake, `A4` whenever the plan mirrors Portable into Live):

```json
{
  "schema_version": "paishu-ceo-agent/durable-memory-reconciliation-authorization-v2",
  "approved": true,
  "action_class": "A4",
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

Only Portable-to-Live files are copied through same-directory temporary files, flushed, mode-set, and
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
actual reconciliation still needs a separately frozen plan and matching
memory-specific authorization. Live-only promotion is a distinct compiled A3
candidate process; this executor cannot perform it. Its frozen promotion manifest
normally requires every target parent to exist. The only exception is the optional
single `target_parent_directory` root-relative field: it may name exactly one
missing parent of the bound no-overwrite A3 file targets. The executor verifies
that the named directory is absent and non-symlink, its immediate parent already
exists and is non-symlink, every other target parent exists and is non-symlink,
and the missing-parent set is exactly that one path; it then creates it once with
non-recursive `mkdir(0755)`. Existing target parents, existing targets, symlinks,
unlisted parents, recursive creation, and every A4 directory path remain rejected.
CLOSEOUT stores only redacted plan,
authorization, result, and verification hashes; raw memory bytes are not copied
into Queue evidence.
