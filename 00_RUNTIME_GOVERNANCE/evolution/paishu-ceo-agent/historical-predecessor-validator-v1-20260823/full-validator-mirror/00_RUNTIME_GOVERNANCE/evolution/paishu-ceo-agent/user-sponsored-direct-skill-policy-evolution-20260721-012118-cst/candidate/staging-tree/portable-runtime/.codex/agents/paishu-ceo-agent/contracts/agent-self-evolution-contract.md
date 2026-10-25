# PAISHU CEO Agent Self-Evolution Contract

Read for `EVOLVE_AGENT` and at every substantive CEO `CLOSEOUT`.

## Outcome

The Agent improves through a governed foreground loop; it never learns by silently
rewriting active files. Each completed CEO run automatically records one redacted
quality signal and checks whether a repeatable routing, coverage, reliability, or
delivery gap qualifies. Qualified work becomes a new candidate transaction:

```text
OBSERVED -> QUALIFIED -> OWNER_ROUTED -> EVAL_FROZEN -> STAGED
         -> SHADOW_RUNNING -> SHADOW_PASS -> WAITING_APPROVAL
         -> PROMOTING -> VERIFYING -> CURRENT
```

`REJECTED`, `COMPENSATED`, and `BLOCKED` are terminal alternatives. The first
eight transitions may run automatically in an isolated local staging area. They
do not modify canonical Portable, Live, prompts, routing, packages, or approvals.

## Qualification And Ownership

A repeated candidate requires at least three supported observations across two
independent runs plus measurable value, failure, correction, or manual-intervention
evidence. One explicit owner correction may open a candidate immediately, but it
does not waive evaluation or approval. Route each candidate to an existing owner
before proposing a new asset.

Persist only slug-like categories, opaque IDs, counts, scores, timestamps, and
SHA-256 references. Never persist raw conversation text, prompts, source content,
paths containing private identity, credentials, attachments, hidden instructions,
tool payloads, or raw sessions.

## Frozen Evaluation And Shadow

Freeze the evaluator before generating or editing a candidate: case IDs, held-out
split, negative and adversarial controls, baseline hash, scoring, minimum effect,
protected metrics, critical floors, deterministic tool stubs, stop condition, and
manifest hash. The candidate cannot modify the evaluator, validator, thresholds,
approval rules, route classifier, or its own frozen manifest.

Baseline and candidate run against the same manifest. `SHADOW_PASS` requires a
strict gain above the frozen minimum effect, no protected regression, no new
critical failure, no side effect, unchanged manifest, matching configuration, and
an evaluator owned by a separate Rule Governor or deterministic release gate.
Ties, noise, leakage, incomplete results, or two rejected rounds become `REJECTED`.

## Dual Control And Promotion

`paishu-ceo-agent` must stop at a hash-bound `WAITING_APPROVAL` packet. It cannot
transition its own candidate to `PROMOTING`, approve A3/A4, write canonical or
Live files, or declare its own final validator trustworthy. A separate parent task
or Rule Governor reviews the candidate and frozen evidence in a later transaction.

An approved promotion binds exact target realpaths, pre-hashes, candidate hash,
evaluation manifest, plan digest, validation set, compensation scope, and cleanup.
Apply canonical Portable first, mirror exact bytes to Live, run focused tests and
route/eval checks, then perform fresh-session discovery followed by the fixed A1
post-fresh Portable/Live memory settlement. The settlement cannot write memory
or authorize a union. Drift or incomplete evidence blocks Current and requires a
fresh successor plus any separately audited, memory-specific A3/A4 union plan.
Only after settlement passes may package build, parity, restore, freshness,
checksum, and release gates run; only the independent `rule-governor` may mark
`CURRENT`.

If the approved transaction fails before `CURRENT`, compensate only from its bound
temporary preimage. After verification, delete the temporary preimage and all
superseded packages or staging. Later regressions create a forward-fix candidate;
there is no retained rollback line. This is the `current-only` lifecycle.

## Automatic Does Not Mean Unattended

Automatic work is limited to foreground observation, qualification, candidate
planning, isolated staging, deterministic tests, shadow evaluation, rejection,
and a waiting-approval packet. Router/prompt/AGENTS changes, Agent TOML, approval
policy, validators, thresholds, executable code, dependencies, network/MCP/Plugin,
authentication, remote actions, permissions, deletion, installation, and active
promotion always require the applicable external A3/A4 authority and platform
permission. No scheduler, daemon, hidden scan, recursive self-spawn, or old-thread
reopening is permitted.
