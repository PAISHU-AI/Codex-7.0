# PAISHU local skill merge review - 2026-08-02

Status: read-only review and staged candidate. Portable, Live, Current, and installed indexes have not been overwritten.

Merge rule: latest local PAISHU package is primary. Preserve only useful old PAISHU runtime association rules. Do not preserve old attribution, old upstream URLs, stale installation commands, or obsolete output-path rules.

## paishu-ppt-skill-main

Paths:
- Old portable: `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-ppt-skill-main`
- New source: `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/guizang-paishu-rebrand/working/paishu-ppt-skill-main`
- Candidate: `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/guizang-paishu-rebrand/merge-review/candidate/skills/paishu-ppt-skill-main`

File counts: old portable `34`, new source `37`, candidate `37`.
Old vs new: same `22`, modified `12`, old-only `0`, new-only `3`, union `37`.
New vs candidate: same `36`, modified `1`, removed from new `0`, added beyond new `0`, union `37`.

New-only files preserved in candidate:
- `SPONSORS.md`
- `assets/ppt-skill-showcase.png`
- `docs/unification-plan.md`

Candidate modifications relative to new source:
- `SKILL.md`

## paishu-social-card-skill

Paths:
- Old portable: `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-social-card-skill`
- New source: `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/guizang-paishu-rebrand/working/paishu-social-card-skill-main`
- Candidate: `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/guizang-paishu-rebrand/merge-review/candidate/skills/paishu-social-card-skill`

File counts: old portable `38`, new source `46`, candidate `46`.
Old vs new: same `19`, modified `19`, old-only `0`, new-only `8`, union `46`.
New vs candidate: same `38`, modified `8`, removed from new `0`, added beyond new `0`, union `46`.

New-only files preserved in candidate:
- `AGENT.md`
- `COMMERCIAL_LICENSING.md`
- `references/live-photo-production.md`
- `scripts/add-livephoto-maker-note.swift`
- `scripts/add-livephoto-mov-metadata.swift`
- `scripts/check-skill-docs.mjs`
- `scripts/make-video-contact-sheet.py`
- `scripts/package-live-photo.py`

Candidate modifications relative to new source:
- `AGENT.md`
- `HANDOFF.md`
- `README.en.md`
- `README.md`
- `SKILL.md`
- `references/live-photo-production.md`
- `references/production-workflow.md`
- `scripts/check-skill-docs.mjs`

## Merge decisions

- PPT: kept the new package as primary and merged the old installed PAISHU deck-production linkage into `SKILL.md`: locked trio routing, page-type landing rules, and final-output visual asset contract.
- PPT: did not preserve old `歸藏` attribution, `op7418` upstream URL, or old MIT license text. The candidate retains the new local PAISHU package attribution and AGPL-3.0 license from the latest package.
- Social card: kept the new package as primary, including Live Photo, material-first puzzle, triple collage, long-video intake, and new scripts/references.
- Social card: merged the old installed output-safety rule. User task output now belongs in the current project or user-requested output folder, never in the installed skill root.
- Social card: repaired associated path-rule layers: `AGENT.md`, `references/production-workflow.md`, `references/live-photo-production.md`, `README.md`, `README.en.md`, `HANDOFF.md`, and `scripts/check-skill-docs.mjs`. Historical `local-tests/` references remain only as source-maintenance history or negative checks.

## Association-layer review

- Installed directory names should stay unchanged: `paishu-ppt-skill-main` and `paishu-social-card-skill`. Do not install the social package as `paishu-social-card-skill-main`, or the installed index will drift.
- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md` already maps `paishu-ppt-skill-main -> paishu-ppt-skill` and `paishu-social-card-skill -> paishu-social-card-skill`; no name repair is needed if the target directory names stay unchanged.
- The live index currently matches the portable index for these two rows; Live should remain a mirror after any approved portable-first promotion.
- `skill-router-style.md` and `.ai_project.md` reference the skill names, not the social `-main` source-folder name; no route text rewrite is needed for this merge.
- `docs/memory/evidence/index.jsonl` contains an old hash evidence record for `portable-runtime/.codex/skills/paishu-ppt-skill-main/SKILL.md`. If promoted, add a fresh evidence/update record or invalidate the old hash-backed assumption in the next governed runtime audit.
- `docs/maintenance/workspace-health-upgrade-plan-20260731.md` mentions older drift around `paishu-social-card-skill-main`; keep it historical unless a runtime audit asks to supersede it.

## Validation

- `node scripts/check-skill-docs.mjs` in the social candidate: passed 27 checks.
- `node --check scripts/validate-swiss-deck.mjs` in the PPT candidate: passed.
- `node --check validate-social-deck.mjs` in the social candidate: passed.
- `node --check scripts/check-skill-docs.mjs` in the social candidate: passed.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile scripts/make-video-contact-sheet.py scripts/package-live-photo.py`: passed; generated `__pycache__` was removed.
- Residual attribution scan for `guizang`, `归藏`, `歸藏`, `op7418`, and `guohao`: no matches in candidate.
- Portable-vs-Live parity for both currently installed old skills: no differences before promotion.

## Promotion gate

No overwrite has been performed. Promotion should be portable-first: replace `portable-runtime/.codex/skills/paishu-ppt-skill-main` and `portable-runtime/.codex/skills/paishu-social-card-skill` from the candidate, validate portable runtime, then mirror to `$HOME/.codex/skills` only with explicit approval and platform permission.

Full file-by-file SHA-256 comparison: `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/guizang-paishu-rebrand/merge-review/reports/skill-merge-compare-2026-08-02.json`
