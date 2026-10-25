# CTO integrated external-Skill evolution packet

## Status

`partial / promotion-evidence-repaired / mutation_authority=false`

### Final bounded staging repair

This final subsection supersedes the Whiteboard digest and test count below.
The promotable Skill tree now carries the operational timeout contract, not
only the external review evidence.

- Whiteboard governed normalized tree:
  `sha256:37f2744322e17a4e0378d7c8331ea3b47475ad5d36b9dfcff64b028ceabd77ff`.
- `SKILL.md` SHA-256:
  `da3d72258f1b6f815ba60badd0ba20094571fb35c2b59c92d21210f252403590`.
- `references/runtime-contract.md` SHA-256:
  `8443d202e5673441da06ac905f6be6ee56529d608564e653f21c4dae64219faf`.
- Whiteboard tests: 14/14; system `quick_validate.py`: pass; compile: 4/4;
  JSON: 13/13; Manifest per-file hashes: 14/14.
- Before any `--execute`, the caller must read and satisfy the runtime contract,
  select a bounded wall-clock timeout, and terminate the whole adapter process
  on timeout. The run is then `failed`, produces no success receipt, and retains
  partial output/work paths as invalid evidence. Those paths are never resumed,
  overwritten, deleted automatically or published. Retry uses fresh paths and
  revalidates all hashes.
- Renderer behavior was not changed.

Berkshire system `quick_validate.py` and offline 5/5 tests pass. Its final
`VALIDATION.md` SHA-256 is
`b3516651aa16d46ce7fc1d92dbc2806f3e859b1bce6cffe8f793cf7c76484589`.
Deep Research remains blocked only because `UNIFUNCS_API_KEY` is absent.

### Confirmed execution refresh

This section supersedes earlier branch-readiness and next-action statements in
this packet where they differ.

| Branch | Confirmed execution result | Binding evidence | Remaining blocker |
|---|---|---|---|
| Whiteboard | `promotion_evidence_ready` | Governed normalized tree `sha256:37f2744322e17a4e0378d7c8331ea3b47475ad5d36b9dfcff64b028ceabd77ff`; zero-symlink v2 runtime receipt `d4245adee8cd78c803f2a76f38e3eac153e6c34101bbb56223ac0882f69ac0fd`; MP4 `d152f2ed2d74874ef4f0fb13b253d5fc80faf2f5899f7ee6ec9b715d379c5ef3`; render receipt `32bb8d9d30b5a0bd6f1c0ff55057967275e7babb6c9efefc84a5f52178d39142` | Independent CQO re-review and separate Portable-first authorization |
| Cangjie | `parent_mechanism_promotion_ready` | CQO review `1572b9eb9f6bb65e78d467c8a7ff5224a7041cd25f7753ac2d26c94413de58ca`; manifest `3b4085804e9f5c7c60087d8446aace255d34eee2d98a42da6ca5097f64aa3d3e`; final state `942620a3d3bc5cf261a2f8012d97403a903f7fd45c0708c5191ec3ff46023634` | Independent CQO re-review and separate Portable-first authorization; full book/noisy transcript is first-real-run `manual_check`, not a parent-mechanism blocker |
| Berkshire | `confirmation_received / provider_run_blocked` | Fail-closed receipt `fce9e799db5fbd92512932eee059b2cfabaa3c521eb252c3e670880de42e16c0`; `task_id=null` | `UNIFUNCS_API_KEY` is absent from the current process environment |

Whiteboard provisioning used exact binary wheels for NumPy `2.5.2` and
OpenCV-headless `4.14.0.94`, installed offline with `--no-index
--require-hashes` into the approved external cache. The first default venv was
retained only as invalid evidence because it contained four standard Python
entry symlinks. The active environment was rebuilt with `venv --copies`, has
zero symlinks, and reproduced the same MP4 byte-for-byte. No file was deleted or
overwritten.

The final representative MP4 is H.264, 480x270, 60 fps, 516 frames and 8.6
seconds. Five keyframes and all-frame statistics passed. The raw 1,110,702-byte
intermediate remains retained.

The Cangjie long pilot used the fixed repository snapshot as a 19-instructional
file plus one MIT-evidence-file corpus: 1,497 lines and 61,130 bytes. After CQO
review, the candidate-delivery and complete stages were rebuilt from the frozen
test-stage anchor. Receipts `000000-000007` remain unchanged; receipts `000008`
and `000009` now hash to `18de3ab085bd51c5a09c13e024ba500a2cdfe34cf2203af9320c20077b0f5ae0`
and `f44b40c1f29aeea904f322e6beea70f455293c4df07ca2532acaae2cafa3d2c8`.
The final state binds 21 artifacts, is resumable, and hashes to
`942620a3d3bc5cf261a2f8012d97403a903f7fd45c0708c5191ec3ff46023634`.
CQO independently matched 18/18 selections and bound the construct-boundary
`waiting_input` case.

The mandatory second confirmation for UniFuncs Deep Research was received, but
the confirmed action did not run because the required
environment key was absent. The worker checked presence only and did not read,
print or persist a secret. No provider request, task ID, report, cost, login,
trading or private-data action occurred. Configure the key in a future bounded
foreground environment before reusing the confirmed `u3 + report + link +
async` request.

This packet integrates three bounded intake branches. It is not an installation
receipt and does not authorize Canonical Portable promotion, Live mirroring,
Current rebuilding, dependency installation, provider access, cleanup, or
deletion.

## Branch decision matrix

| Branch | Decision | Exact candidate identity | Current readiness |
|---|---|---|---|
| SRT whiteboard animation | Adapt as a new PAISHU-owned Skill | `paishu-srt-whiteboard-animation` | `promotion_evidence_ready`; external-cache provisioning, real MP4 and visual QA passed |
| Cangjie RIA-TV++ | Merge into the existing owner | `skill-distillation-pro` in folder `37-skill-distillation-pro` | `parent_mechanism_promotion_ready`; CQO 18/18 and rebuilt receipt chain are bound |
| AI Berkshire | Adapt 21 upstream Skills into one workflow Skill | `paishu-investment-research-workbench` | second confirmation received; Provider run blocked because the environment key is absent |

The only active route remains `PAISHU Source Route`. The Cangjie source does not
become a parallel Skill. The Berkshire source does not become 21 installed
Skills.

## Fixed source evidence

| Source | Fixed commit | License at fixed commit | Key evidence |
|---|---|---|---|
| `geeklee/srt-whiteboard-animation` | `696a7243c0e6ffb6827676e539c2ca5ebae2bf6b` | MIT | source and per-file hashes in `whiteboard/source-review.json` |
| `kangarooking/cangjie-skill` | `5f03a4cd8b521673f7a67ca6279330ec943bb369` | MIT | tree `200c75f96adc9509ed92b9b979b1137db785dbc0`; license history MIT -> AGPL-3.0 -> MIT recorded |
| `xbtlin/ai-berkshire` | `2760dc48cfd3c4738229aa15c24571942af8f8ed` | MIT | 21 `codex-skills`; installer, tools, source classes and hashes reviewed |

Any future refresh must pin and review a new commit. A branch may not silently
follow upstream `main`.

## Candidate targets and baseline bindings

| Candidate | Staging tree digest | Proposed Canonical Portable target | Current target binding |
|---|---|---|---|
| Whiteboard | `sha256:37f2744322e17a4e0378d7c8331ea3b47475ad5d36b9dfcff64b028ceabd77ff` | `portable-runtime/.codex/skills/paishu-srt-whiteboard-animation/` | target absent at this audit; absence must be rechecked before apply |
| RIA-TV++ merge | `eeab6c8f5282ebbc16fba47c9ebce72f36b23adfdad5f72e28b86cd54e9ad025` | `portable-runtime/.codex/skills/37-skill-distillation-pro/` | current `SKILL.md` SHA-256 `9296e40cfe2744838e438567517dfe2ad6166b0f3055d5c6fb7b1b1340b473c0`; Portable and Live were byte-identical at audit time |
| Investment workflow | `51bb799b78d875be7b2d91c2061ae2a5982ccc8c78ea20b4a40611559810e317` | `portable-runtime/.codex/skills/paishu-investment-research-workbench/` | target absent at this audit; absence must be rechecked before apply |

Candidate digests are review bindings, not promotion permission. Recompute the
complete candidate tree digest and every target pre-hash immediately before any
future apply. Drift invalidates the plan.

## What each branch absorbed

### Whiteboard

- SRT parsing and 25-35 second scene proposals.
- Semantic scene ledger and ordered annotation contract.
- Read-only dependency and codec probe.
- Typed still-image handoff to `gpt-image-2-knowledge-visualizer`, followed by
  the registered GPT-Image-2 execution chain.
- Explicit exclusions for Skill-local `.venv`, implicit install, overwrite,
  browser launch and provider activity.

The upstream `prepare_env.py` and writable preview were not copied into the
candidate. The renderer and stream engine remain fixed-commit, fixed-hash
external-cache sources and can run only through the candidate's receipt-bound
adapter. The adapter requires an explicit execution flag, a complete runtime
receipt, new output/work paths, no symlink components, `ffmpeg -n`, retained raw
intermediates and unchanged input hashes. Approved dependency provisioning and
the representative real MP4 run completed successfully in the external cache.

### Cangjie RIA-TV++

- Whole-source comprehension for books, courses, repositories, video
  transcripts and podcast transcripts.
- Five logical extraction lanes: framework, principle, case, counterexample and
  glossary.
- Triple verification: independent support, predictive transfer and
  non-common distinctiveness.
- RIA++ construction, typed card relationships, sibling-decoy pressure tests,
  and fingerprint-bound resumable `PIPELINE_STATE.md`.
- Candidate-only multi-Skill output with source, rejection, manifest, test and
  install-status evidence.

The five lanes are logical lanes and may run in bounded waves; they do not grant
five simultaneous Agents or competing Primary Owners.

### AI Berkshire workflow

- `SCREEN`, `RESEARCH`, `TRACK` and `DRIFT` modes.
- A/B/C source-sufficiency grading and primary-source priority.
- Two-source metric reconciliation with period, currency, unit, accounting
  basis and retrieval-date context.
- Standard-library `Decimal` calculations and evidence-ledger validation.
- Mandatory contrary evidence, bear case, failure paths, thesis baseline,
  falsifiers and evidence-based drift.
- Reuse of current PAISHU financial modeling and evidence Skills instead of
  duplicating them.

The upstream installer, fixed home output paths, permission bypass guidance,
provider/token scripts, living-investor persona simulation, return claims and
trade actions were excluded.

## Validation evidence

| Branch | Tests | Structural validation | Residual manual check |
|---|---|---|---|
| Whiteboard | 14/14 passed | PAISHU strict and system `quick_validate.py`: pass; compile 4/4; per-file hashes 14/14; real MP4 and visual QA pass | Timeout/termination and interrupted-exclusive-copy behavior are now governed inside the Skill tree; partial paths remain retained invalid evidence |
| Cangjie | 12/12 candidate plus 8/8 long-pilot tests passed | Parent and three generated Skills pass system `quick_validate.py`; CQO independent 18/18 bound; normalized child trees and final state reproduce | Full book/noisy transcript remains first-real-run `manual_check` |
| Berkshire | 5/5 passed | Decimal CLI and evidence ledger pass; fail-closed receipt parses | Deep Research report absent because `UNIFUNCS_API_KEY` is absent |

The former PyYAML import blocker is resolved. Existing cached PyYAML environments
were reused without installing or upgrading dependencies, and current system
`quick_validate.py` passed the Whiteboard candidate, Cangjie parent candidate,
all three generated Cangjie Skills, and the Berkshire candidate.

### Root verification addendum — 2026-08-26

Root reused the already present, previously verified cached PyYAML environment
without installing or upgrading any dependency. The current system
`skill-creator/scripts/quick_validate.py` then passed all three candidate roots:

- `paishu-srt-whiteboard-animation`: `Skill is valid!`
- corrected `skill-distillation-pro`: `Skill is valid!`
- `paishu-investment-research-workbench`: `Skill is valid!`

Root also reran the branch suites after the final candidate revisions:

- Whiteboard: 14/14 passed after the final runtime-contract test was added.
- Cangjie candidate: 12/12 passed.
- Cangjie independent review: 4/4 passed.
- Berkshire: 5/5 passed.

This addendum resolves the system-validator environment manual check for the
current candidate bytes. Whiteboard provisioning/visual QA and Cangjie CQO
review are also complete. Berkshire Provider execution remains blocked by the
absent environment key. Portable promotion, Live mirroring, fresh-session
discovery and Current rebuilding remain separate.

## Frozen next-step plan

The following order is fixed for the next governed transaction. A failed gate
stops later phases.

1. **Fresh independent CQO promotion review**
   - Re-read the repaired Whiteboard manifest/tree evidence and the rebuilt
     Cangjie candidate-delivery/complete chain.
   - Bind Whiteboard normalized tree
     `sha256:37f2744322e17a4e0378d7c8331ea3b47475ad5d36b9dfcff64b028ceabd77ff`.
   - Bind Cangjie CQO review, child normalized trees, receipts `000008-000009`
     and final state exactly as recorded above.
2. **Fresh preflight and exact Portable-first proposal**
   - Recheck the two new targets remain absent and bind the current
     `37-skill-distillation-pro` tree pre-hash.
   - Rerun system `quick_validate.py`, PAISHU frontmatter/lifecycle/source/route
     checks and branch tests against exactly the reviewed candidate bytes.
   - Produce a separate hash-bound Portable-first apply plan. This packet does
     not authorize that apply.
3. **Berkshire Provider retry remains independent**
   - The second confirmation is already recorded.
   - Retry only in a bounded foreground process where `UNIFUNCS_API_KEY` is
     present. Do not accept the key in chat or persist it in evidence.
   - Until a real report is received, do not claim Deep Research completion or
     evidence-backed design deltas.
4. **Post-promotion stages remain separate**
   - After a separately authorized Portable apply, validate Canonical Portable.
   - Live mirroring needs its own applicable authorization and platform
     permission. Fresh-session discovery follows Live parity.
   - Current rebuilding and packaging are separate decisions and are not implied
     by Skill promotion.

## Residual risk and next safe action

- Whiteboard provisioning and visual evidence pass. Its remaining operational
  risks are bounded renderer timeout/whole-process termination and the
  possibility that interrupted exclusive-copy leaves a new partial final file.
  Such a path remains invalid evidence and must not be resumed, overwritten,
  deleted automatically or published.
- Cangjie parent-mechanism evidence passes independent CQO selection review and
  reproducible receipt/state validation. Full-book and noisy-transcript behavior
  remains a first-real-run `manual_check`, not a promotion blocker.
- Berkshire is high-stakes and time-sensitive; it must verify current primary
  sources on every real use and cannot produce personalized investment advice or
  trade execution.
- Upstream licenses and commits may drift; only the fixed evidence above was
  reviewed.

Next safe action: appoint fresh independent CQO promotion review over the repaired
evidence. Keep Canonical Portable, Live and Current unchanged until that review
passes and a separate exact Portable-first plan is authorized. Berkshire may be
retried later when the environment key is available.

<!-- PAISHU_META updated_at=2026-08-26T00:00+08:00 last_verified_at=2026-08-26T00:00+08:00 authority_scope=project source_hash=unknown freshness_status=intake-candidate supersedes=none -->
