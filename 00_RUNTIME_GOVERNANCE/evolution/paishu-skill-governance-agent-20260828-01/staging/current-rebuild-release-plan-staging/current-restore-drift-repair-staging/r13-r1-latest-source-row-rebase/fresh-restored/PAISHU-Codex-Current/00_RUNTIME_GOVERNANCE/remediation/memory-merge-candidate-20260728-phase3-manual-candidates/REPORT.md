# Phase 3 Manual Candidate Package

Generated: 2026-07-28T22:06:10.712066+08:00

## Result

- Status: `manual_skill_candidates_ready_memory_deferred`
- Mutation authority: `false`
- Runtime writes: none
- Skill candidates generated: `2`
- Full memory candidates generated: `0`
- Memory files deferred: `3`

## Skill Candidates

| Path | Candidate | Candidate hash | Next permission |
|---|---|---|---|
| `skills/knowledge-gated-ecommerce-article-delivery/SKILL.md` | `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase3-manual-candidates/candidate/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md` | `sha256:d2e5554d21ba6eb658b388400394133adf1676e5e3cbf6a456b6e33b27e92a50` | A2 exact-target Portable promotion later |
| `skills/paishu-content-file-design/SKILL.md` | `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase3-manual-candidates/candidate/skills/paishu-content-file-design/SKILL.md` | `sha256:0503613218fa2e34b3a3ed1dc0101eff6987b70a837f15636c21e93a920aab71` | A2 exact-target Portable promotion later |

## Absorbed Rules

- `knowledge-gated-ecommerce-article-delivery`: absorbed current 3,000字起 article length rule and stricter HTML/DOCX visible-text order parity requirement.
- `paishu-content-file-design`: absorbed A4 formal-PDF pagination gate, safe-area layering, avoidable split controls, stable running header/footer/page-number QA, and representative raster inspection; preserved Portable cross-carrier and PPT/deck hero-visual rules.

## Memory Decisions

| Path | Recommended decision | Reason |
|---|---|---|
| `MEMORY.md` | `keep_portable_and_defer_live_variant` | 19 hunks, 2 replace, live-only blocks 65, portable-only blocks 14; no safe full-file merge. |
| `memory_summary.md` | `keep_portable_and_defer_live_variant` | 9 hunks, 1 replace, live-only blocks 21, portable-only blocks 3; no safe full-file merge. |
| `raw_memories.md` | `keep_portable_and_defer_live_variant` | 106 hunks, 15 replace, live-only blocks 202, portable-only blocks 15; no safe full-file merge. |

## Files

- `phase3-decision.json`: source hashes, candidate hashes, and next permission requirements
- `owner_decision_recommended.json`: recommended memory decisions without full-file candidates
- `candidate/skills/.../SKILL.md`: two project-local skill candidates
- `diff-summary/*.md`: manual merge diff summaries
- `ARTIFACTS.json`: artifact hashes

## Boundary

This package is not an application authorization. A later apply step still needs exact target pre-hashes, A2 exact-target Portable promotion approval, platform permission, verification, and then separate Live/Current gates if requested.
