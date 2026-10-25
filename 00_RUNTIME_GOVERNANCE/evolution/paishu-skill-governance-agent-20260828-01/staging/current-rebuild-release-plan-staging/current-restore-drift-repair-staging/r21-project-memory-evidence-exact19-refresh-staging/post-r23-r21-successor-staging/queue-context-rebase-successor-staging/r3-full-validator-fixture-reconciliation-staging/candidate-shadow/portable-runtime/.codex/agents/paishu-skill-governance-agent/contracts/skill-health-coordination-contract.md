# Skill Health Coordination Contract

## Scope

The operator coordinates a user-supplied exact set of local Skill targets across
one foreground run. It may not discover targets, inspect Skill content, broaden
scope, or operate on Canonical Portable, Live, Current, or external systems.

## Intake

The structured intake must be explicit, foreground, local, and exact. Each target
has a stable slug ID and absolute path under the supplied local root. Target
paths must exist as non-symlink directories and every ancestor from the root to
the target must be non-symlink. Duplicate IDs, duplicate realpaths, traversal,
path escape, secret-bearing inputs, raw prompt fields, and governed runtime
surfaces fail closed.

## Batching

Targets retain input order and are split into consecutive batches of at most five.
Every batch becomes one `cqo-health-handoff-v1` packet. The packet requests
review from `paishu-cqo-agent` and lists `skill-runtime-health-workbench` only as a subordinate
candidate. It grants no Skill dispatch or mutation authority.

## Receipt Review

One CQO receipt is required for every batch. It must bind the run ID, batch ID,
handoff SHA-256, exact target IDs, and redacted evidence SHA-256. Missing,
duplicate, stale, secret-bearing, or mismatched receipts keep the batch at
`manual_check`. An acknowledgement is not a diagnostic receipt.

## Aggregation

Aggregate each target independently across `status`, `health`, `activity`, and
`repair_recommendations`. Do not average missing evidence into a pass. Repair
recommendations are non-authorizing and never applied by this Agent.

## Supersession

A later run may reference a prior closeout hash, but cannot overwrite it. The
new run owns its own target lock, handoffs, receipts, and closeout. Conflicting
or stale evidence remains visible as residual risk.

## Denied Authority

This contract fixes mutation, direct Skill dispatch, Portable promotion, Live
sync, Current rebuild, cleanup, provider, background, recursive Agent, route,
and Executive Owner authority to false.
