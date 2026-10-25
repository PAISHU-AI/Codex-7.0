# Independent forward review — Cangjie RIA-TV++ candidate

## Verdict

`conditional_pass_for_staging` — The candidate is executable enough to produce a coherent multi-Skill candidate pack from the controlled fixture, and its core selection boundaries held in this review. It is not yet ready for Portable promotion because resumability governance has two machine-evidence gaps and the forward test did not cover a long source or a separate blind model reviewer.

## Findings first

### F1 — P1 — Per-stage atomic persistence is stated but not operationally evidenced

The candidate requires `PIPELINE_STATE.md` to be atomically updated after every stage. The artifact contract defines the final state shape but provides no transition receipt, append-only stage history, or deterministic atomic writer. This review can prove the final state is internally resumable, but it cannot prove every prior transition was persisted atomically.

Impact: an interrupted real long-source run could leave an ambiguous last-complete stage even though the final-state contract is clear.

Recommended correction: add a small standard-library state transition validator/writer or require per-stage receipts containing prior-state hash, next-state hash, stage, artifact hashes, and atomic-replace evidence.

### F2 — P1 — Output-root and applicable-rule fingerprints cannot be machine-checked from the state schema

The Skill body says resume only when source hash, prior artifacts, output root, and applicable rules match. `PIPELINE_STATE.md` binds source and completed artifact hashes but has no `output_root_realpath`, workflow/candidate contract hash, or applicable-rules digest.

Impact: a state can appear resumable after being moved to another root or after the governing workflow changes.

Recommended correction: add `output_root_realpath`, `workflow_sha256`, and a bounded `rules_digest` or explicit validator version to the state and pack manifest.

### F3 — P2 — “Independent support” remains a judgment without evidence-identity fields

The triple-verification ledger records supporting locators but not why contexts are independent. In the fixture, F-001 had clearly different cases and a counterexample; F-002 passed more narrowly using a rule, one positive case, and one negative case from the same synthetic source.

Impact: future reviewers may count repeated phrasing or one case split across chapters as independent support.

Recommended correction: add `support_context_id`, `independence_basis`, and `shared_cause_check` fields. Permit `merge` or `evidence_only` when independence is borderline.

### F4 — P2 — The Skill description summarizes the workflow before the full Skill is loaded

The candidate description includes both trigger and process summary. Under the selected writing-Skills review guidance, a workflow-heavy description can become a shortcut that reduces full-body loading.

Impact: discovery is likely adequate, but a future model may act from the frontmatter summary instead of reading the complete resumability and rights gates.

Recommended correction: keep the description focused on when multi-Skill distillation is needed and leave workflow mechanics in the body.

## What passed

### Source fixture and fingerprint

- Original local CC0 fixture: `fixture/mini-source.md`
- Locator coverage: `[S1]`–`[S8]`
- SHA-256: `29cc016eb6266370f836e8e28cde020d235245e3748cdd1da99bd47352d7197b`
- Deliberately mutated fixture SHA-256: `e8bca6a0b2ff51c2b660662cada9d9dbc41cf2ca84c10a940a41671012d4170d`
- The current source resumed successfully; the mutated source failed closed at earliest stage `intake`.

### Whole-source and five logical lanes

The run produced an overview with thesis, structure, claims, terminology, limitations, and output estimate. It then produced separate framework, principle, case, counterexample, and glossary ledgers. The lanes were serialized in one review task, so artifact separation is proven; absence of semantic contamination is not independently proven.

### Triple verification and accepted/rejected separation

- `F-001 probe-before-scale`: accepted.
- `F-002 rollback-trigger-ledger`: accepted with small-source evidence caveat.
- `P-001 independent windows`: merged into F-001 rather than duplicated.
- `P-002 generic goal writing`: rejected and retained separately with failed gates.

This demonstrates `accept`, `merge`, and `reject` paths instead of forcing every useful passage into a Skill.

### RIA++ construction

Both generated Skill candidates contain R, I, A1, A2, E, and B sections, executable steps, observable completion evidence, stop conditions, non-applicable cases, and sibling distinctions. Ruby/Psych parsed both YAML frontmatter surfaces successfully.

### Card linking

The index includes only two evidenced edges:

- `composes-with`: pre-scale probe can precede rollback governance;
- `contrasts-with`: pre-scale evidence versus post-launch control.

No artificial `depends-on` relationship was created.

### Bait and boundary pressure tests

The review used 16 cases across `should_trigger`, `should_not_trigger`, `sibling_decoy`, and `boundary` classes:

- total: 16;
- passed: 16;
- failed: 0;
- negative and sibling-decoy failures: 0.

Notable passes include routing an already-deployed error trigger to `rollback-trigger-ledger`, routing an unlaunched equipment test to `probe-before-scale`, rejecting summary-only prompts, and rejecting an unsafe irreversible medical “pilot.”

### Resumability and artifact hashes

`scripts/verify_review.py` checked the source fingerprint and 16 completed artifact hashes. The original source returned `resumable=true`; source mutation returned `resumable=false` with `source_fingerprint_drift`; a unit test also proved artifact-hash drift blocks resume.

Unit tests: 4/4 passed.

## Residual risks

- The fixture is original and intentionally small; long-book segmentation, context budgets, and partial transcript quality remain untested.
- The independent reviewer created and assessed the pressure cases in the same task. `blind_model_review=false`; a separate blind Agent review remains advisable before promotion.
- The system Skill validator was not the purpose of this review; generated Skill frontmatter was parsed with Ruby/Psych only.
- No actual installation, fresh-session discovery, Portable parity, Live mirror, Current rebuild, provider action, or cleanup occurred.

## Artifacts

- `run/PIPELINE_STATE.md`: source and 16 artifact bindings.
- `run/pack-manifest.json`: two Skill tree hashes, relationships, decisions, tests, exclusions, and risks.
- `run/eval-results.json`: all 16 routing cases and first actions.
- `scripts/verify_review.py`: read-only fingerprint, artifact, and eval verifier.
- `tests/test_review.py`: current resume, source drift, artifact drift, and eval-matrix tests.

## Final status

- Candidate modification: none.
- Review mutation authority: false.
- Installation status: `candidate_only`.
- Next safe action: correct F1–F3 in a new bounded candidate revision, then run a separate blind reviewer on a longer public-domain or user-authorized source.

<!-- PAISHU_META updated_at=2026-08-26T10:30+08:00 last_verified_at=2026-08-26T10:30+08:00 authority_scope=project source_hash=sha256:29cc016eb6266370f836e8e28cde020d235245e3748cdd1da99bd47352d7197b freshness_status=intake-candidate supersedes=none -->
