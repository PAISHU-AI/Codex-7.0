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

The Agent-local `evolution_engine.py` is a read-only validator and isolated-ledger
writer, not a promotion executor or an authentication boundary. A caller-supplied
`actor=rule-governor` string is only audit metadata and can never authorize or
perform `WAITING_APPROVAL -> PROMOTING`. That transition and every canonical write
must go through the project-level `scripts/apply_agent_evolution_promotion.py`,
which is outside the Agent candidate target surface. The external executor must
independently repeat all bundle, approval, source, target, and hash checks; a pass
from the Agent-local validator is necessary evidence, never sufficient authority.

### Strict waiting bundle

There is one machine path into `WAITING_APPROVAL`: validate the complete
`paishu-ceo-agent/evolution-waiting-bundle-v1` and then create a new ledger.
The bundle binds all of the following without omissions, extras, or duplicate
targets:

- the exact source `SHADOW_PASS` ledger and its SHA-256;
- the frozen evaluation manifest, candidate manifest, promotion plan, and waiting
  packet by non-symlink realpath plus current file SHA-256;
- the proposal product target set and the independently frozen integration-test
  target set;
- every candidate or Rule-Governor-integration source realpath and post-hash;
- every canonical Portable target realpath and live pre-hash;
- the canonical candidate hash, ordered target-binding digest, plan digest,
  validation-set digest, and external promoter realpath/hash; and
- explicit `false` boundaries for Live, Memory, Current, cleanup, approval, and
  mutation authority.

The project root determines both allowed roots. The only pre-hash authority is
`<PROJECT_ROOT>/portable-runtime/.codex/agents/paishu-ceo-agent/` resolved directly
at validation time. `PAISHU-Codex-Current`, its ZIP, the Live mirror, baseline
copies, old transactions, unrelated staging, manifests, receipts, and previously
recorded hashes are never pre-hash authorities. Format-correct SHA text is not
evidence. Leaf or ancestor symlinks, path escape, realpath drift, non-regular
files, source/post-hash drift, target-set drift, or artifact digest drift fail
closed before the waiting ledger is written.

The validation set is not an opaque or transcribed SHA. The waiting bundle's
`validation_set.id` must equal `evaluation_manifest.evaluation_id`, and its
`validation_set.sha256` must equal `evaluation_manifest.frozen_cases.sha256`.
Both `frozen_cases.path` and `frozen_evaluator.path` are clean paths inside the
current transaction; the validator reopens the non-symlink regular files and
recomputes their raw-byte SHA-256 on every initial validation and later waiting
refresh. A missing file, duplicate reference, path escape, symlink, manifest drift,
format-only substitute, or live digest mismatch fails closed.

Packet validity and apply-time freshness are two independent gates. Passing the
first gate permits only a new `WAITING_APPROVAL` ledger with `approved=false` and
`mutation_authority=false`. Before any later promotion decision, the read-only
waiting-readiness gate must reload the actual waiting ledger, the waiting bundle,
external promoter, all artifacts and sources, and every canonical Portable target.
Any drift returns failure without changing the ledger, attempt count, output file,
or target. This Agent-local gate never reads, creates, or validates mutation
authorization.

Only after that read-only refresh may the independent project Rule Governor build
`paishu-rule-governor/evolution-promotion-bundle-v1`. The two schemas are distinct
and neither is a compatibility alias for the other. In the project bundle,
artifact key `waiting` points to the exact Agent waiting-bundle file, while artifact
key `waiting_ledger` points to the subsequently generated `WAITING_APPROVAL` ledger.
The waiting ledger's `promotion.bundle_sha256` must equal the project bundle's
`artifacts.waiting.sha256`. The project bundle adds current size/mode evidence,
its executor binding, and its own canonical self-hash. The external executor must
independently parse and recompute both layers before its first write; it cannot
trust the Agent-local validation result as authority.

An approved external authorization binds exact target realpaths, pre-hashes, candidate hash,
evaluation manifest, plan digest, waiting-ledger digest, bundle digest, external
promoter digest, validation set, compensation scope, and cleanup boundaries.
The authorization is exact A3 Portable authority only. Host/platform filesystem
permission is a separate gate and is deliberately absent from the authorization
packet; neither gate manufactures the other.

The external Rule Governor executor must derive the canonical Portable root from
its own project location, hold its governed promotion lock, re-read strict JSON
without duplicate keys, recompute all hashes and target sets, and prepare
same-transaction temporary preimages before the first canonical write. It must
publish staged files by same-directory temporary file, flush/fsync, atomic replace,
and parent-directory fsync. Because POSIX does not provide a multi-file atomic
replace, the truthful guarantee is a crash-recoverable compensated transaction:
on failure it restores only bound preimages, never overwrites third-party drift,
and records `COMPENSATION_BLOCKED` when safe compensation is impossible.

Apply and verify canonical Portable under the exact A3 authorization first,
including focused tests and route/eval checks, then stop that transaction. Only a
later, separate foreground transaction with exact-target A4 approval and
independent host/platform permission may write the Live mirror. After that
authorized exact-byte mirror and byte-parity verification, perform fresh-session
discovery followed by the fixed A1 post-fresh Portable/Live memory settlement.
The settlement cannot write memory or authorize a union. Drift or incomplete
evidence blocks Current and requires a fresh successor plus any separately
audited, memory-specific A3/A4 union plan. Only after settlement passes may a
separately authorized Current package build, parity, restore, freshness, checksum,
and release gates run; only the independent `rule-governor` may mark `CURRENT`.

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

Neither `evolution_engine.py` nor the external Rule Governor promoter may be
treated as a routine self-edit target. A future change to either security surface
requires a separately frozen, independently evaluated governance transaction; the
Agent-local engine never exposes an `apply` or `promote` command.
