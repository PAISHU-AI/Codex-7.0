# A1 Same-Path Conflict Review Contract

Read When: a frozen `durable-memory-successor-plan-v1` contains same-path
conflicts and the current task explicitly authorizes a Portable-only A1 review.

Owner: `ceo-runtime-asset-governance` inside `paishu-ceo-agent`.

Validation: run the dedicated unit test, validate the target Queue read-only,
and run `scripts/validate_paishu_ceo_agent.py --portable-only`.

## Scope

This is a distinct, read-only review surface.  It does not change the
successor-plan v1 schema or `scripts/durable_memory_union.py`; it does not add
a Queue task, alter a Queue, promote, merge, synchronize, rebuild, restore,
delete, route, invoke a Skill, or call a provider.

The only permitted output is one exclusively-created regular mode-`0600` JSON
review artifact in the frozen plan's existing remediation directory.  It uses
the following schema:

```text
paishu-ceo-agent/same-path-conflict-a1-review-v1
```

The output is an A1 evidence artifact, not an approval, promotion candidate,
or completion record.  Every record keeps `mutation_authority=false` and is
limited to `metadata_only_review` or `no_action_out_of_scope`.

## Frozen Binding

The reviewer accepts only the one exact current successor plan and verifies,
before any output is created:

1. the canonical Queue ID, revision, SHA-256, catalog SHA-256, and plan digest;
2. the successor-plan file SHA-256 and self hash;
3. the preserved old frozen-plan SHA-256;
4. both primary and post-audit seven-artifact lineages by byte hash;
5. the catalog's hash-bound internal capability registry;
6. exactly 37 plan records and exactly seven `same_path_conflict` records; and
7. every conflict's exact Portable/Live SHA-256, mode, size, authority,
   freshness, and supersession evidence.

The script performs the complete preflight three times.  The canonical
preflight snapshots must be byte-identical.  Any Queue, plan, audit, catalog,
registry, side-hash, mode, size, metadata, or snapshot drift fails closed and
creates no review artifact.

## Privacy Boundary

Protected conflicts are never opened, decoded, scanned, or copied.  Their
existing plan-side hashes/modes/sizes are retained as metadata evidence only;
their output action is always `no_action_out_of_scope`.

For a non-protected `.md` conflict, the reviewer may inspect only bounded
frontmatter and `PAISHU_META` tail windows.  It returns only these structured
fields when they are strictly valid:

```text
created_at
updated_at
last_verified_at
source_hash
authority_scope
freshness_status
supersedes
superseded_by
```

The extractor never emits or retains a prose/body field.  Missing, malformed,
duplicate, contradictory, or unsupported metadata is `blocked_review`; it does
not become a guessed freshness or supersession decision.  Even valid metadata
only permits `metadata_review_required`, never an automatic resolution.

## Artifact Invariants

Each artifact includes its own SHA-256 calculated over canonical JSON with the
`self_sha256` field removed.  It records the exact source bindings, the three
identical preflight snapshot hashes, and seven unique review records.  The
artifact must state all of the following as false:

```text
mutation_authority
queue_mutation
memory_write
live_sync
current_rebuild
deletion
restore
routing_change
skill_action
provider_action
```

The output is created with `O_CREAT|O_EXCL` and mode `0600`; an existing path,
symlink, non-regular target, or mode drift is a failure.  Validation must not
write the Queue, a memory root, Live, Current, or any existing plan.

## Stop Conditions

Stop with `blocked` when any frozen binding drifts, the conflict count is not
seven, metadata is unavailable for an otherwise eligible item, a protected
body would need inspection, or exclusive output creation cannot be proven.
The next action is always a new bounded review/audit decision; this contract
does not authorize any repair.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.

<!-- PAISHU_META created_at=2026-08-07T22:47+08:00 updated_at=2026-08-07T22:47+08:00 last_verified_at=2026-08-07T22:47+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->
