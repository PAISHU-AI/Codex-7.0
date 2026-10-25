# High-Risk Governed-Asset Audit Contract

Read When: before `AUDIT_HIGH_RISK` or `REVIEW_HIGH_RISK_SELECTION`.
Owner: `paishu-cleaner-agent` plus the host, authoritative asset owner, and
independent Rule Governor.
Update Trigger: category IDs, evidence/status vocabulary, Chinese copyback
format, plan binding, static hard blocks, or review-intake behavior changes.
Validation: run `tests/test_high_risk_audit.py`, all Cleaner tests, routing
evals, and the Portable Cleaner validator.

## 1. Separate zero-mutation surface

High-risk governed assets remain outside P0-P4 and never enter the ordinary
cleanup-priority matrix. The only modes are:

- `AUDIT_HIGH_RISK`: metadata-only audit and selection-plan creation.
- `REVIEW_HIGH_RISK_SELECTION`: exact Chinese copyback parsing into a review
  intake.

This channel is also separate from ordinary scan-cost tiers `S1_FAST` and
`S2_DEEP`. A high-risk request carrying either ordinary tier is invalid; neither
ordinary tier may absorb governed memory, Live, Current, or mechanism review.

The schemas are:

- `paishu-cleaner/high-risk-audit-request-v1`
- `paishu-cleaner/high-risk-audit-report-v1`
- `paishu-cleaner/high-risk-selection-plan-v1`
- `paishu-cleaner/high-risk-review-intake-v1`

This surface is no delete, no move, no rename, no mkdir, no build, no sync, and
no mutation authority. A parsed “申请删除” is only a deletion request awaiting the
authoritative owner’s fresh review. Every report/intake states
`mutation_authority=false`, `cleanup_writes_performed=false`, and
`runtime_mutation_performed=false`. JSON/text report creation is a report
artifact write, disclosed separately by CLI `report_files_created`; those
mutation fields never claim that no report file was created.

## 2. Categories and content boundary

Version 1 recognizes:

- `platform_memory`: long/platform memory;
- `project_memory_evidence_kg`: project memory, evidence, and KG;
- `user_preferences_profile_user_skills`: user preferences, profile, and
  user-skills;
- `live_runtime`: Live runtime;
- `current_package_artifacts`: Current directory, ZIP, and checksum;
- `governance_mechanism`: prompts, routes, hooks, contracts, scripts, Skills,
  Agents, manifests, and similar mechanisms;
- `other_governed_asset` or `other:<slug>`: bounded extensible other potentially
  stale governed assets.

The Cleaner never reads candidate or replacement contents. It never reads
secret, credential, auth, browser profile/state, or plugin runtime/cache
contents. It may use `lstat`, path/realpath/device metadata, keep-marker
existence, and caller-supplied external evidence. Local “hash evidence” is the
SHA-256 of the exact lstat fingerprint payload; any content/tree hash is only a
bound external evidence record and is never recomputed from candidate content.

## 3. Versioned evidence and candidate identity

Each candidate records Chinese category label, Chinese summary, exact original
identifier, exact normalized path, scope root, realpath, kind, complete lstat
snapshot, lstat-fingerprint SHA-256, and these evidence objects:

- authority: authoritative, superseded, or unknown;
- replacement: verified, none, or unknown, including an exact replacement
  identifier/path/lstat fingerprint when verified;
- references: referenced, unreferenced, or unknown;
- freshness: current, stale, or unknown;
- hash: verified, mismatch, or unknown, with algorithm, digest, and source;
- unique-memory, hold, and secret governance statuses with evidence IDs;
- Chinese risk and recommendation.

The stable candidate ID is a deterministic SHA-256-derived identifier over
category ID, exact original identifier, and exact path. The plan binds the full
candidate rows, scope-root fingerprints, Run ID, creation time, and zero-
mutation claims. Its review token is exactly:

```text
REVIEW-HIGH-RISK:<run_id>:<plan_sha256>
```

The token binds review intake only and is never a delete/move token.

## 4. Static hard blocks and evidence gates

Caller-supplied `superseded` or `not_held` evidence cannot waive static hard
blocks for:

- `.git` metadata;
- `.system` system assets;
- secret/credential/auth/browser profile or state paths;
- plugin runtime/cache paths;
- known canonical aggregate memory files such as `MEMORY.md`,
  `memory_summary.md`, and `.ai_project.md`;
- the active `PAISHU-Codex-Current` directory, ZIP, and checksum;
- detected keep markers and Cleaner recovery holds.

Do not path-class block every ordinary memory or every Portable candidate.
Those candidates remain reviewable, but an “申请删除” is blocked unless all of
the following are affirmative at audit and review time:

- authority is superseded;
- replacement is verified and unchanged;
- bounded references are unreferenced;
- freshness is stale;
- external hash evidence is verified;
- unique-memory status is `not_unique`;
- hold status is `not_held` and no hold is detected;
- secret status is `not_secret` and no secret risk is detected;
- risk is bounded and recommendation is `deletion_request_review`.

Any authoritative, current, unique-memory, held, secret, referenced, unknown,
mismatched, or unverified state fails closed. Complete cross-layer Runtime
governance or disposal still routes to `CEO_SCOPE_V1`; this Cleaner surface
cannot claim it.

## 5. Chinese copyback and revalidation

Exactly one user-copyable block begins with:

```text
【PAISHU 高风险治理资产选择单 v1】
```

It includes `运行ID：`, `计划SHA-256：`, `复核绑定：`, then one complete candidate
section with exact ID/original identifier/path and Chinese category, summary,
risk, recommendation, eligibility, and blocking reasons. The only editable
field is `选择：`, whose value is one of `保留`, `申请删除`, or `进一步复核`. The block
ends with `【选择单结束】`.

Parsing requires every planned candidate exactly once and rejects fixed-field
edits, missing/unknown/duplicate IDs, changed order, token/plan mismatch,
missing/changed/symlinked paths, root or device/scope drift, lstat-fingerprint
drift, replacement drift, newly detected secret/hold state, and any unsafe
evidence status. All scope roots, candidates, and verified replacements are
revalidated before any selection is accepted. The result remains a review
intake with `mutation_authority=false`; it never calls a cleanup mutation path.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.
