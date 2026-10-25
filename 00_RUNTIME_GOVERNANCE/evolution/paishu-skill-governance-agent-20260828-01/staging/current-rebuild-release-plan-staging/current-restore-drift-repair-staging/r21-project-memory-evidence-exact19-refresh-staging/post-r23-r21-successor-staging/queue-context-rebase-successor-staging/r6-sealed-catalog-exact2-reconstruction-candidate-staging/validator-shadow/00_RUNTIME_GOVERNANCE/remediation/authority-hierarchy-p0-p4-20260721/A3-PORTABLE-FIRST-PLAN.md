# Authority Hierarchy and Cleaner P0-P4 A3 Plan

schema_version: paishu-ceo-agent/a3-portable-first-plan-v1
queue_id: queue-cd120f45851f4501f853e46e
run_id: authority-hierarchy-p0-p4-successor-20260721-032819
audit_id: audit-20260721-032819
artifact_set_sha256: eb57cad52679ac00ca0165c1e137ebffb2d185723a0362ca6af1f8da70f36978
finding_snapshot_sha256: c4967a7d70c2bb777ab5d9da702b9c53bf9886e0e2150f12a7cf9ed661f34f84
catalog_sha256: df004b45f62b6d178736e3bc7fa8f41519fefc2639cb4c5736902ab392438208
candidate_manifest_sha256: c058acde6002ff175e66e670031e76c727e7757e0f83b2c6b0c063f7998c2909
candidate_target_count: 69
phase: PLAN
mutation_authority: false
portable_apply_performed: false
live_sync_performed: false
current_rebuild_performed: false

## Objective

Compile one consistent, machine-verifiable authority model and a real Cleaner P0-P4 priority schema into a frozen isolated candidate. The candidate is review evidence only until a later current plan-bound A3 approval and platform permission authorize exact Portable/project targets.

## Authority model

- Canonical Portable is the highest and only runtime source authority. It is not permanently unchangeable: it evolves only through versioned audit, exact pre-hashes, A3 approval, Portable-first apply, and verification.
- Live is an A4 execution mirror and may never override Portable.
- Current is an A4 delivery derivative and may never block construction of its authorized replacement merely because the old derivative is stale.
- CEO is the highest bounded execution integrator, not a source authority, approval authority, platform authority, global router, or cross-owner superuser.
- Domain Owner is the department director for its registered domain. Skills are subordinate capabilities owned by exactly one director for the active dispatch.
- Execution direction is CEO -> Owner -> Skill. Reverse privilege, direct Skill escalation, unregistered cross-owner interference, and third-route creation fail closed.

## Cleaner P0-P4 matrix

- P0: fixed-safe, high-confidence cleanup candidate; still requires exact approved plan, engine preflight, and platform capability. The shipped strict engine remains zero-mutation when conditional inode-bound removal is unavailable.
- P1: grouped consolidation or move preview; never silently executed and subject to the Current-only no-repository-quarantine rule.
- P2: per-item owner review; no batch authority.
- P3: deferred, unknown, incomplete-evidence, or lower-confidence candidate; report-only and re-audited in a fresh bounded plan.
- P4: protected, prohibited, unique, unsafe, open, secret-adjacent, governance-critical, or explicitly retained asset; never actionable by Cleaner.

P0-P4 are cleanup priority classes only. None is an A0-A4 authority level, approval, platform permission, or mutation entitlement. High-risk governed-asset review remains a separate channel outside P0-P4.

## Finding slices

1. `G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT`: 44-target A3 project/Portable source slice for prompts, routing, CEO contracts, owner registry, version markers, validators, tests, and current operating documentation.
2. `G12-CLEANER-P0-P4-SCHEMA-MIGRATION`: 25-target A3 Portable/project source slice for Cleaner schema v2, engine classifications, report renderer, stable-ID migration, routing, validators, package/restore/closeout guards, and frozen tests.
3. `G09-PROJECT-EVIDENCE-HASH-DRIFT`: A3 append-only evidence/derived-graph slice executed only after the first two source slices establish final post-hashes.
4. `G08-DURABLE-MEMORY-UNION-BLOCKER`: manual-only, separate memory-specific A3/A4 transaction; excluded from this source candidate.
5. `G11-FRESH-SESSION-DISCOVERY-PENDING`: manual-only downstream verification after Live A4 parity.
6. `G15-LIVE-CURRENT-DERIVATIVES-STALE`: manual-only downstream A4 Live/Current lifecycle after strict post-audit and G08 settlement.

## Required gates

1. Candidate tree contains only declared targets and new declared files.
2. Every existing target binds its current SHA-256; new targets bind `missing`.
3. Authority contract and negative-dispatch tests pass.
4. Cleaner schema, engine, report, routing, and P0-P4 frozen tests pass.
5. Runtime-version, CEO, Cleaner, and Portable validators pass against the isolated candidate or a faithful integration staging root.
6. No candidate test writes canonical Portable, Live, Current, memory, evidence, or provider state.
7. A3 approval is separate from platform permission and is not created by this plan.
8. After A3 apply, generate a separate post-audit seven-artifact set before any A4 action.
9. A4 order remains Live parity -> fresh-session discovery -> post-fresh memory settlement -> Current build -> parity -> restore -> freshness -> checksum -> release.

## Candidate validation snapshot

- Manifest allowlist closure: `69/69` changed targets declared; unchanged staging copies excluded; generated `__pycache__` excluded.
- CEO Portable-only validator: `367` unit tests, `35/35` routing evals, `8/8` Governance Master evals, five internal capability IDs, zero errors.
- Cleaner Portable suite: `72/72` tests passed; Live parity intentionally remains downstream A4 evidence.
- Recovery, closeout, active-consumer, route, version, and memory regressions: new guarded restore and closeout tests passed; durable-memory reconciliation `14/14`; runtime-version and sole-route validators passed.
- Current-only residual: `docs/V5.5_BILINGUAL_USER_MANUAL.md` remains outside this file-replacement executor and must be removed only by a separately bound exact cleanup action before final release.
- G08 residual: Live and Portable contain three same-path managed aggregate conflicts plus Live-only/Portable-only rollout summaries. The v2 reconciliation contract fails closed; it does not copy Live bytes into Portable or hand-edit managed aggregates. A managed, Portable-owned compile/A3 transaction is still required before A4 parity.

## Compensation boundary

Before A3 apply, the candidate may be discarded without touching audited runtime. After a future exact A3 apply, compensation is limited to the same authorized targets and bound before-images; it never authorizes Live, Current, memory, deletion, installation, permission, or provider changes.
