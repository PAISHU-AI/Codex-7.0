# PAISHU Local Skill Merge Apply Plan - 2026-08-02

Plan ID: `paishu-local-skill-merge-2026-08-02-v1`
Status: not applied. This is the exact plan for approval-bound promotion after 1:1 review.

## Scope

- A3 Portable promotion: replace only these two canonical portable skill directories from the staged candidate:
  - `portable-runtime/.codex/skills/paishu-ppt-skill-main`
  - `portable-runtime/.codex/skills/paishu-social-card-skill`
- A4 Live mirror, only after Portable validation and separate platform permission:
  - `/Users/hinchamtsang/.codex/skills/paishu-ppt-skill-main`
  - `/Users/hinchamtsang/.codex/skills/paishu-social-card-skill`
- Current package rebuild is not included in this plan. It is a separate A4 action after Portable/Live parity passes.

## Exact Inputs

- PPT old Portable: `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-ppt-skill-main`
  - files: `34`, bytes: `2293036`, tree_sha256: `sha256:172877a154eb706e453e030030a19f113d0008600574f9e5b05315d279e9acde`
- PPT current Live: `/Users/hinchamtsang/.codex/skills/paishu-ppt-skill-main`
  - files: `34`, bytes: `2293036`, tree_sha256: `sha256:172877a154eb706e453e030030a19f113d0008600574f9e5b05315d279e9acde`
- PPT merge candidate: `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/guizang-paishu-rebrand/merge-review/candidate/skills/paishu-ppt-skill-main`
  - files: `37`, bytes: `5930119`, tree_sha256: `sha256:db45aa6a1326e1d857713dbc1d9168948a7493dd47243b520f95ee430754c801`
- Social old Portable: `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-social-card-skill`
  - files: `38`, bytes: `2194809`, tree_sha256: `sha256:b5009baa6810f2374eacd0de310ac718148d1f573551c0baaf305f128efebe4e`
- Social current Live: `/Users/hinchamtsang/.codex/skills/paishu-social-card-skill`
  - files: `38`, bytes: `2194809`, tree_sha256: `sha256:b5009baa6810f2374eacd0de310ac718148d1f573551c0baaf305f128efebe4e`
- Social merge candidate: `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/guizang-paishu-rebrand/merge-review/candidate/skills/paishu-social-card-skill`
  - files: `46`, bytes: `2304045`, tree_sha256: `sha256:ff1a8790decd6b16f5d41cb9c664cbefe4977de8f0de0755af9bb29255a8e64f`

Precondition: just before apply, the two Portable tree hashes and two Live tree hashes above must still match. If any hash drifts, stop and re-run the 1:1 review.

## Merge Content

- PPT candidate preserves the latest PAISHU package and adds back the useful old installed PAISHU association layer in `SKILL.md`: locked deck chain, page-type landing rules, and final-output visual contract.
- PPT candidate preserves latest package new-only files: `SPONSORS.md`, `assets/ppt-skill-showcase.png`, `docs/unification-plan.md`.
- Social candidate preserves the latest Live Photo/video capability files: `AGENT.md`, `COMMERCIAL_LICENSING.md`, `references/live-photo-production.md`, and Live Photo helper scripts.
- Social candidate repairs old-version association/output path conflict across `SKILL.md`, `AGENT.md`, `references/production-workflow.md`, `references/live-photo-production.md`, `README.md`, `README.en.md`, `HANDOFF.md`, and `scripts/check-skill-docs.mjs`.

## License And Attribution Decision

- Old PPT installed license: MIT with old `op7418 / 歸藏` copyright.
- New PPT candidate license: AGPL-3.0 with PAISHU package attribution.
- Old and new Social Card license: AGPL-3.0.
- Proposed decision under user instruction “以最新版本为主”：keep the latest PAISHU candidate licenses and attribution. Do not preserve old `歸藏`, `guizang`, `op7418`, or `guohao` attribution strings in the installed runtime.

## Association Repair

- Keep installed directory names unchanged: `paishu-ppt-skill-main` and `paishu-social-card-skill`. Do not install social as `paishu-social-card-skill-main`.
- No immediate index edit is needed if target directory names stay unchanged; portable and live installed-professional-skills-index rows already point to the correct names.
- After promotion, refresh or supersede old evidence hash `ev.2026-07-28.pptx-visual-enrichment.008`, because it points to the old PPT `SKILL.md` hash.
- After promotion, run portable audit and final release checks before considering Current rebuild.

## Apply Sequence

1. Recompute pre-hashes for the four current target directories and confirm exact match with this plan.
2. Portable-first copy: mirror candidate contents into the two `portable-runtime/.codex/skills/...` target directories, deleting only obsolete files inside those two target directories.
3. Validate candidate-in-portable: frontmatter/readability scan, attribution scan, `node --check`, social `node scripts/check-skill-docs.mjs`, and `scripts/audit_portable_runtime.py` if available for this scope.
4. If Portable passes and user grants A4/platform permission, mirror the two portable directories byte-for-byte to `/Users/hinchamtsang/.codex/skills/...`.
5. Validate Portable/Live parity for both skills.
6. Do not rebuild Current in this plan; prepare a separate Current rebuild gate only after Live parity passes.

## Validation Already Completed On Candidate

- Social `node scripts/check-skill-docs.mjs`: 27 checks passed.
- PPT `node --check scripts/validate-swiss-deck.mjs`: passed.
- Social `node --check validate-social-deck.mjs`: passed.
- Social `node --check scripts/check-skill-docs.mjs`: passed.
- Social Python helper scripts compiled; generated `__pycache__` was removed.
- Candidate residual attribution scan for `guizang`, `归藏`, `歸藏`, `op7418`, and `guohao`: no matches.
- Candidate symlink scan: no symlinks found.
- Current old Portable/Live parity for both target skills: byte-identical before apply.

## Approval Required

A3 approval should explicitly cover: apply this exact plan to Portable, keep latest AGPL/PAISHU attribution, and delete/replace only contents inside the two target Portable skill directories.

A4 approval should be separate and should explicitly cover: mirror the two validated Portable skill directories to `/Users/hinchamtsang/.codex/skills/` with platform filesystem permission.
