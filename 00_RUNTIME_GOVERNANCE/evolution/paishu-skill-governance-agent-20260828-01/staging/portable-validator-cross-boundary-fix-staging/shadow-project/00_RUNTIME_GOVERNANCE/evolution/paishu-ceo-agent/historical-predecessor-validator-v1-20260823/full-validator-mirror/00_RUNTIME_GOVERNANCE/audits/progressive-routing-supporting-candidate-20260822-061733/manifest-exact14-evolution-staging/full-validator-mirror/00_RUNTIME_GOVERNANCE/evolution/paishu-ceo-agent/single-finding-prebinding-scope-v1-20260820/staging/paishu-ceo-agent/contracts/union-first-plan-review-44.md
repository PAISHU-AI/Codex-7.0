# A1 Union-First Review Contract for REV156-44

Read When: the frozen `A1-DURABLE-MEMORY-SUCCESSOR-PLAN-REV156-44-READONLY.json`
has passed its current-snapshot validator and the user explicitly continues the
next A1 review layer.

Owner: `ceo-runtime-asset-governance` inside `paishu-ceo-agent`.

Validation: run the dedicated review tests, validate the source successor plan
against a fresh inventory, then validate the exclusively-created review artifact.

## Scope

This is a one-plan, metadata-only, union-first decision surface. It is not the
generic durable-memory union engine and does not alter that engine or the prior
seven-conflict review contract.

It is pinned to Queue `queue-958e54fce6ab1baa5a4b6f1d`, revision `156`, the
existing catalog hash and plan digest, both audit lineages and Finding IDs, the
original frozen plan, the predecessor 37-record successor plan, and the exact
44-record successor plan. A binding or current-fingerprint drift stops before
the review artifact is created.

The only permitted non-Portable output is one exclusively-created mode-`0600`
review artifact in the already-bound remediation directory, with schema:

```text
paishu-ceo-agent/union-first-plan-review-v1
```

No Queue claim/write, Portable or Live memory write, Live synchronization,
Current action, restore, deletion, routing change, Skill action, or provider
action is permitted.

## Privacy And Freshness Boundary

The validator performs three independent current inventories. It may stream file
bytes only to calculate SHA-256, mode, and size fingerprints; it never decodes,
retains, searches, copies, or outputs memory prose. Protected paths receive only
fingerprint checks and always remain `no_action_out_of_scope`.

The artifact contains no raw relative paths, prose, bodies, or source text.
Each record uses a one-way path hash, current fingerprints, authority context,
`blocked_review` freshness/supersession markers, and a manual review disposition.
No temporal metadata is extracted in this layer.

## Union-First Decision Rules

- Portable-only: preserve the canonical Portable variant pending manual review.
- Live-only: preserve the Live intake candidate pending Portable review.
- Same-path conflict: preserve both variants pending manual conflict review.
- Protected record: no action and no semantic inspection.

All decisions are evidence only. None is an automatic promotion, merge,
supersession, copy, overwrite, deletion, or synchronization instruction.

## Stop Conditions

Stop with `blocked` if any Queue, catalog, registry, audit, Finding, predecessor
plan, source-plan, inventory, side fingerprint, mode, size, record count, or
exclusive-output condition drifts. An existing artifact is never overwritten.

The next action after a valid artifact is a separately authorized, exact,
human-reviewed union-first resolution plan. It must not reuse this A1 review as
permission to apply any change.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.

<!-- PAISHU_META created_at=2026-08-07T23:29+08:00 updated_at=2026-08-07T23:29+08:00 last_verified_at=2026-08-07T23:29+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->
