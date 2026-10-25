# Cangjie longer repository-source pilot

## Verdict

`evidence_chain_repaired_parent_mechanism_promotion_ready`.

The corrected workflow completed a longer bounded repository-source run with a verified state/receipt chain, three generated Skill candidates, five extraction lanes, triple-verification decisions, links, and decoy fixtures. CQO independently matched all 18 frozen selection cases. The original promotion review failed only because the three child tree hashes did not reproduce under the project standard algorithm; candidate-delivery and complete evidence nodes have now been rebuilt from the frozen test-stage anchor.

## Source evidence

| Field | Value |
|---|---|
| Repository | `https://github.com/kangarooking/cangjie-skill` |
| Commit | `5f03a4cd8b521673f7a67ca6279330ec943bb369` |
| Tree | `200c75f96adc9509ed92b9b979b1137db785dbc0` |
| Bounded corpus | 19 instructional files plus one MIT license evidence file |
| Instructional size | 1,497 lines / 61,130 bytes |
| Listing digest | `6893ce2b9265110bb49f576e07d130a63287dc716a38de3a92754fe3aeed7a04` |
| Snapshot SHA-256 | `f786968c3409b6bcec6a6acdbfe2305a36e7a467894c75ee3809bd714cf86ed3` |

Every manifest file hash was re-read from the fixed `/private/tmp/cangjie-skill-20260826` clone. No upstream script or installer ran.

## Main state and receipts

| Evidence | Result |
|---|---|
| Stage sequence | `000000-intake` through `000009-complete` |
| Receipt count | 10 |
| Bound artifact count | 21 |
| Final state | `complete / complete` |
| Frozen test-stage receipt | `000007-test`, next-state SHA-256 `65e7f13abc6ca648575f16f51e00fcb524d368bde3b565259ae05d63af89ef96` |
| Rebuilt candidate-delivery receipt | `000008-candidate-delivery`, file SHA-256 `18de3ab085bd51c5a09c13e024ba500a2cdfe34cf2203af9320c20077b0f5ae0` |
| Rebuilt complete receipt | `000009-complete`, file SHA-256 `f44b40c1f29aeea904f322e6beea70f455293c4df07ca2532acaae2cafa3d2c8` |
| Final state SHA-256 | `942620a3d3bc5cf261a2f8012d97403a903f7fd45c0708c5191ec3ff46023634` |
| Current resume | `ok=true`, `resumable=true`, all source/rules/workflow/artifact/receipt bindings pass |
| Workflow SHA-256 | `eeab6c8f5282ebbc16fba47c9ebce72f36b23adfdad5f72e28b86cd54e9ad025` |
| Rules digest | `4a9f5676a8c09fd659f0d8ca391385afbb6ca19b675fa681f7301ce9f485a81b` |

The rebuilt pack manifest SHA-256 is `3b4085804e9f5c7c60087d8446aace255d34eee2d98a42da6ca5097f64aa3d3e`; CQO review binding SHA-256 is `2826944a475f09cd1280bf7380275cd64b3a563f5e7f6de6630060e135a6a87f`; evaluation results SHA-256 remains `e62152478c6423e4fb4e8e2d0fc2e22c925bc668bbd29a5270fbdcb95e131e6a` at the frozen test stage.

## Generated Skill candidates

| Skill | SKILL.md SHA-256 | Standard normalized-tree SHA-256 | Status |
|---|---|---|---|
| `whole-source-method-map` | `0cacf22a4e4955388cd6bf79c4671902955b203a2eaba3159a97b634c86cd542` | `sha256:ca636d91c822648845474ae1c1469527205d0b6c3d08cc487de633e725d3b9c0` | candidate-only |
| `triple-verified-method-unit` | `c7e13b969f4b7fbc2dba929c7b9f7314dc3f0716d4b7706f48e552c2a683055c` | `sha256:473e99ddf823faabd892165d36b38211ddfe3e3d57586300a684c9c1931c3a37` | candidate-only |
| `trigger-bound-skill-construction` | `bea927109c62cf513f98b03dcf95e0ea8ec9b88abe2555f1e38e7723eed2bee0` | `sha256:88c520d69cb2c1ccebb5b14644a23dfb63a1bc6708f915078fafd1d7690cfb01` | candidate-only |

All three use only `name` and `description` frontmatter, reproduce under `scripts/build_pai_zong_nb_live_sync_plan.py::normalized_tree_hash`, and pass both the PAISHU strict Skill validator and system `quick_validate.py` using the cached `/opt/anaconda3/bin/python3` PyYAML environment.

## Extraction and verification behavior

- Five separate ledgers were produced: frameworks, principles, cases, counterexamples, and glossary.
- Decisions exercised `accept`, `merge`, `evidence_only`, and `reject` semantics.
- Every accepted unit records stable support context IDs, independence basis, and shared-cause checks.
- Three atomic Skills were accepted; forced concurrency, direct installation, digest presentation, and evidence records were not promoted as competing Skills.
- Only evidenced dependency/composition links were written.

## Pressure and degraded-source evidence

- 18 fixtures cover should-trigger, should-not-trigger, sibling decoy, and boundary cases.
- Frozen current-executor assessment remains 18/18 at the test-stage artifact.
- CQO independent review artifact SHA-256 is `1572b9eb9f6bb65e78d467c8a7ff5224a7041cd25f7753ac2d26c94413de58ca`.
- CQO independently matched all 18 cases with 0 mismatches, 0 negative failures, and 0 sibling-decoy failures.
- `construct-boundary-01` selects the construction Skill but must return `waiting_input` when completion-standard evidence is absent.
- Passing the degraded snapshot as the expected source to the completed run fails with `source realpath drift`.
- Supplying mismatched workflow or rules digests fails with `workflow SHA-256 drift` and `rules digest drift`.
- A separate degraded run omits `methodology/03-stage1.5-triple-verify.md`; it produced two valid receipts and stopped at `intake / blocked` with state SHA-256 `41a86e5713da437d2ea707e26a22ed1c3ce1dc3318ff2d7aa52a3c1b9f3feb3c`.
- The degraded state remains integrity-verifiable, but semantic workflow continuation is blocked until the missing fixed source is restored.

## Tests

- Long-pilot unit/contract tests: 8/8 pass.
- Fixed repository manifest hashes: pass.
- Main resume and receipt count: pass.
- Degraded intake block and drift failures: pass.
- Three Skill frontmatter surfaces: pass.
- Eval fixture/result identity and counts: pass.
- CQO independent review binding and exact source hash: pass.
- Standard normalized-tree reproduction for all three child Skills: pass.
- System `quick_validate.py`: 3/3 pass in the cached Anaconda/PyYAML environment.
- Candidate-only manifest boundary: pass.

## Findings and promotion decision

No new corrected-candidate capability defect was found, so no repair request was created. The CQO failure was an evidence-chain hash-algorithm defect and is now closed.

Residual findings:

1. A full book or noisy transcript remains a `first-real-run manual_check` before claiming production validation across all supported source families; CQO explicitly found it is not a parent-mechanism promotion blocker.
2. The repository provides repeated design/application examples, not independent empirical efficacy evidence.

`parent_mechanism_promotion_ready=true` after deterministic evidence-chain repair. This is capability/readiness evidence, not promotion permission. A1/A2, platform permission, Portable-first apply, Live sync, and Current rebuild remain separate. No Portable, Live, Current, provider, installation, or cleanup action occurred.

<!-- PAISHU_META updated_at=2026-08-26T16:00+08:00 last_verified_at=2026-08-26T16:00+08:00 authority_scope=project source_hash=sha256:942620a3d3bc5cf261a2f8012d97403a903f7fd45c0708c5191ec3ff46023634 freshness_status=intake-candidate supersedes=none -->
