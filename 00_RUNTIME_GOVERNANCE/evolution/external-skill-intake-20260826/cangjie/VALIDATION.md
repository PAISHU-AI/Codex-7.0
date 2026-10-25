# Cangjie candidate validation

## Result

`staging-pass`, candidate-only. Independent-review P1/P2 corrections are implemented; Portable promotion remains out of scope.

| Check | Result | Evidence |
|---|---|---|
| Upstream fixed revision | pass | commit `5f03a4cd8b521673f7a67ca6279330ec943bb369`, tree `200c75f96adc9509ed92b9b979b1137db785dbc0` |
| License at fixed revision | pass | MIT, SHA-256 `1126322e2cc8d165adc4c792eeb195717de2bcc7b39be1ce77959d78e87ef685` |
| Existing Portable/Live baseline | pass | existing `SKILL.md` byte-identical, SHA-256 `9296e40cfe2744838e438567517dfe2ad6166b0f3055d5c6fb7b1b1340b473c0` |
| PAISHU strict frontmatter parser | pass | parsed only `name` and `description`; `validate_skill` returned `Skill is valid!` |
| Candidate contract and state tests | pass | 12/12 `unittest` cases passed |
| Deterministic state schemas | pass | state and transition-receipt JSON parsed; schemas reject undeclared fields and bind required fingerprints |
| Atomic writer/verifier | pass | init, transition, receipt-chain verification, artifact binding, and atomic-replace evidence exercised |
| Drift failure cases | pass | source, artifact, output-root, workflow, rules, receipt mutation, and orphan-receipt drift all fail closed |
| Independent-support evidence | pass | verification contract now requires `support_context_id`, `independence_basis`, and `shared_cause_check`; borderline evidence may be `evidence_only` |
| Discovery description | pass | frontmatter is trigger-focused on explicit multi-Skill packs and excludes summary/review/transcript-cleanup requests |
| Identity and route protection | pass | candidate name remains `skill-distillation-pro`; no parallel `cangjie-skill` |
| Direct mutation pattern test | pass | no `rm -rf`, symlink command, direct `.codex/skills` copy, or permission-bypass marker |
| System `quick_validate.py` | pass in cached environment | parent candidate plus 3/3 generated child Skills passed with `/opt/anaconda3/bin/python3`; default and bundled Python still lack PyYAML but are no longer the validation path |
| Canonical promotion / Live sync / Current rebuild | not performed | outside this staging-only task |

Corrected candidate file-set digest: `sha256:eeab6c8f5282ebbc16fba47c9ebce72f36b23adfdad5f72e28b86cd54e9ad025` over the sorted per-file SHA-256 listing.

Key corrected files:

- candidate `SKILL.md`: `sha256:3bfc33e1a742445b7152e374dd53afeb65f72d8a5f7991c92793aa8ccce5841f`
- state writer/verifier: `sha256:2efc933f42a99706a497ace7e9d8bad11f24945733e5546c3013f76e1d1ef001`
- pipeline-state schema: `sha256:a56da8ec5a0986836736da0e36a880d0186ba1b0cbfd308a1c3e17aa75704f2e`
- transition-receipt schema: `sha256:9deffcc68e9eadd3b68a7474a4190433e20fcf4aca431da3fc8304a05cbdf0e2`

## Test command

```text
python3 -B -m unittest discover -s 00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/cangjie/tests -p test_*.py -v
```

## Independent-review finding closure

| Finding | Closure |
|---|---|
| F1 P1: atomic persistence lacked machine evidence | Added deterministic standard-library writer, per-transition receipt snapshots/hashes, atomic-replace evidence, receipt-chain verification, and orphan-receipt failure test. |
| F2 P1: output root and rules were not bound | State now binds `output_root_realpath`, `workflow_sha256`, and `rules_digest`; verifier accepts expected values and fails on drift. |
| F3 P2: independence was not evidenced | Added stable context identity, explicit independence rationale, shared-cause check, and `evidence_only` fallback. |
| F4 P2: workflow-heavy description | Description now states only the explicit multi-Skill-pack trigger and exclusions; mechanics remain in the body/references. |

## Residual risk

- A full book or noisy transcript remains a first-real-run `manual_check`; it is not a parent-mechanism promotion blocker under the CQO capability verdict.
- The upstream license changed historically. Any refresh must re-pin and re-audit a new commit.
- Promotion would materially change a Canonical Portable Skill and therefore still needs a separate exact pre-hash plan, authorization, platform permission, and post-apply validation.

## Next safe action

The longer fixed-repository pilot and CQO independent 18/18 selection review now pass after rebuilding the normalized-tree candidate-delivery evidence chain. Parent-mechanism promotion readiness is supported, but this document grants no promotion permission. A full book or noisy transcript remains a first-real-run `manual_check`, not a parent-mechanism promotion blocker.

Post-review evidence:

- CQO review SHA-256: `1572b9eb9f6bb65e78d467c8a7ff5224a7041cd25f7753ac2d26c94413de58ca`.
- Corrected final state SHA-256: `942620a3d3bc5cf261a2f8012d97403a903f7fd45c0708c5191ec3ff46023634`.
- Rebuilt candidate-delivery receipt SHA-256: `18de3ab085bd51c5a09c13e024ba500a2cdfe34cf2203af9320c20077b0f5ae0`.
- Rebuilt complete receipt SHA-256: `f44b40c1f29aeea904f322e6beea70f455293c4df07ca2532acaae2cafa3d2c8`.
- Standard normalized-tree hashes: `ca636d91...`, `473e99dd...`, `88c520d6...`.
- Long-pilot tests: 8/8 pass; system `quick_validate.py`: 3/3 pass using cached Anaconda/PyYAML.

<!-- PAISHU_META updated_at=2026-08-26T16:00+08:00 last_verified_at=2026-08-26T16:00+08:00 authority_scope=project source_hash=sha256:942620a3d3bc5cf261a2f8012d97403a903f7fd45c0708c5191ec3ff46023634 freshness_status=intake-candidate supersedes=none -->
