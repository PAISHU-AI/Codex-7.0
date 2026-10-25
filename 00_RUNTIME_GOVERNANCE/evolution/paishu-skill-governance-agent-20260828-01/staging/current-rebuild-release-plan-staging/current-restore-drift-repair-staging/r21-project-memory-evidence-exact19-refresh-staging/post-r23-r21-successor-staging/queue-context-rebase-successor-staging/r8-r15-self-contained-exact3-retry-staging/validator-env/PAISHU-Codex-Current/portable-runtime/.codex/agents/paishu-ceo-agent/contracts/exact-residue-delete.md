# Exact Residue Delete Contract

Read when a current `GLOBAL_CONTROL_PLANE` finding proposes deleting Python
bytecode residue. This capability is an A3, project-local executor; it grants no
Live synchronization, Current replacement, directory cleanup, or generic file
deletion authority.

## Outcome and fixed boundary

`scripts/exact_residue_delete.py` removes only an authorization-bound list of
canonical absolute `.pyc` and `.pyo` regular files below one canonical root.
The list is frozen before approval. Globs, wildcard characters, relative or
non-normalized paths, duplicate paths, multiple paths to one inode, hard links,
symlinks in the target path, directories, other suffixes, and paths outside the
root fail closed.

The executor never expands a directory, discovers additional targets during
apply, accepts a wildcard, invokes `find -delete`, calls a shell, or uses a
recursive deletion API. The only content mutation is:

```text
os.unlink(exact_basename, dir_fd=already_opened_exact_parent)
```

## Private artifacts

All three artifacts are strict JSON with duplicate keys and non-finite values
rejected:

- `paishu-ceo-agent/exact-residue-delete-plan-v1`
- `paishu-ceo-agent/exact-residue-delete-authorization-v1`
- `paishu-ceo-agent/exact-residue-delete-receipt-v1`

The plan, authorization, receipt, and receipt lock must be mode `0600`, regular,
non-symlink files at absolute normalized paths. The plan itself has
`mutation_authority=false`. The authorization must be a separately issued A3
decision with `decision=approved`, `mutation_authority=true`,
`exact_unlink_only=true`, `expires_on_drift=true`,
`external_side_effect=false`, and `data_leaves_device=false`. The executor does
not manufacture an approval.

For each target the plan binds exact realpath, regular-file type, SHA-256, size,
permission mode, device, inode, and link count. The authorization binds the
exact plan SHA-256, plan ID, root, receipt path, ordered target realpaths,
target-binding digest, and deterministic idempotency key. Any mismatch expires
the decision before mutation.

## Commands

Create a new private plan from explicit paths only:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 \
  portable-runtime/.codex/agents/paishu-ceo-agent/scripts/exact_residue_delete.py \
  plan \
  --root "/absolute/bound/root" \
  --target "/absolute/bound/root/a.pyc" \
  --target "/absolute/bound/root/b.pyo" \
  --receipt "/absolute/private/exact-residue-receipt.json" \
  --output "/absolute/private/exact-residue-plan.json"
```

Preview performs full validation and opens/hashes every target without creating
a receipt or unlinking anything:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 \
  portable-runtime/.codex/agents/paishu-ceo-agent/scripts/exact_residue_delete.py \
  preview --plan "/absolute/private/exact-residue-plan.json"
```

Apply requires the independently created, mode-0600 authorization:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 \
  portable-runtime/.codex/agents/paishu-ceo-agent/scripts/exact_residue_delete.py \
  apply \
  --plan "/absolute/private/exact-residue-plan.json" \
  --authorization "/absolute/private/exact-residue-authorization.json"
```

## Preflight, unlink, and idempotency

Before the first unlink in an invocation, all pending targets pass a complete
preflight. Each file is opened with `O_NOFOLLOW` where available; each parent is
opened as a directory with `O_NOFOLLOW` where available; file and directory-entry
identity, type, mode, size, link count, and SHA-256 are checked through retained
descriptors. Immediately before each exact unlink, descriptor and directory-entry
identity are checked again. A failed initial full preflight performs zero target
deletion.

The receipt starts in `APPLYING`, records every completed exact target after its
unlink, and ends in `COMPLETE`. A same-plan/same-authorization rerun accepts only
the bound receipt: `COMPLETE` returns `ALREADY_APPLIED` after proving every target
remains absent; `APPLYING` proves recorded targets remain absent, fully preflights
all pending targets, and resumes the exact remaining suffix. Reappeared targets,
receipt drift, or an unexplained missing pending target fail closed.

## Atomicity limit

POSIX/macOS provides no portable multi-file transactional unlink and no Python
primitive that atomically says "unlink this pathname only if it still names this
already-open file descriptor." The retained `dir_fd`, `O_NOFOLLOW`, inode/type
checks, full preflight, exact `unlink`, and per-target durable receipt minimize the
race window but cannot make a multi-file plan all-or-nothing. A process or disk
failure after an unlink and before its receipt update leaves an unexplained
missing pending target; the next run blocks for a fresh audit instead of guessing.
No rollback, quarantine, directory removal, or wildcard compensation is allowed.

## Frozen validation

Run only against temporary test roots:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 \
  portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_exact_residue_delete.py -v
```

The suite freezes schemas and covers private modes, preview non-mutation,
wildcards, duplicates, outside-root paths, symlinks, directories, hard links,
authorization drift, hash/type/realpath drift, zero-deletion full-preflight
failure, exact-only apply, receipt resume, reappearance rejection, and
same-plan idempotency.
