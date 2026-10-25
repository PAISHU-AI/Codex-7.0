# Cangjie mechanism intake review

## Decision

`rewrite` into the existing `skill-distillation-pro` as a staged candidate. Do not install the upstream meta-Skill or create a parallel route.

## Evidence snapshot

| Item | Verified value |
|---|---|
| Repository | `https://github.com/kangarooking/cangjie-skill` |
| Fixed commit | `5f03a4cd8b521673f7a67ca6279330ec943bb369` |
| Commit time | `2026-08-26T13:20:17+08:00` |
| Git tree | `200c75f96adc9509ed92b9b979b1137db785dbc0` |
| License | MIT at fixed commit |
| License SHA-256 | `1126322e2cc8d165adc4c792eeb195717de2bcc7b39be1ce77959d78e87ef685` |
| Upstream `SKILL.md` SHA-256 | `bd2be12615967a5f3b56e9f6b1c9214f20c6b4328107c51ec4addb0db751527a` |
| Existing Portable Skill | `portable-runtime/.codex/skills/37-skill-distillation-pro/` |
| Existing Portable `SKILL.md` SHA-256 | `9296e40cfe2744838e438567517dfe2ad6166b0f3055d5c6fb7b1b1340b473c0` |
| Portable/Live baseline | byte-identical for the existing one-file Skill |

The upstream repository was cloned read-only to `/private/tmp/cangjie-skill-20260826`. No upstream script, installer, dependency operation, symlink, or runtime copy was executed.

## Mechanism coverage

| Requested mechanism | Candidate coverage |
|---|---|
| Whole-book/content comprehension | Stage 0 overview with structure, interpretation, critique, applicability, source fingerprint |
| Five-lane extraction | Framework, principle, case, counterexample, glossary lanes; parallel waves bounded by Host capacity |
| Triple verification | independent support, predictive transfer, distinctiveness; accept/reject/merge ledger |
| RIA++ construction | source anchor, interpretation, prior application, future trigger, execution, boundary |
| Card links | depends-on, contrasts-with, composes-with plus index and graph |
| Bait pressure tests | positive, unrelated negative, sibling decoy, ambiguous boundary; independent blind review preferred |
| Resumable state | fingerprint-bound `PIPELINE_STATE.md` with stage invalidation and artifact hashes |
| Multiple callable Skills | pack layout, per-Skill validation, relationship graph, manifest and install status |
| Books/courses/video/podcasts | supported through source-kind and locator mappings; transcript required for media |

## Security and governance findings

- Upstream final delivery directly copies or symlinks generated Skills into Claude/Cursor roots. This is excluded because generation is not installation and runtime mutation needs separate authorization.
- Upstream requires five simultaneous sub-agents. This is translated into five independent logical lanes so the workflow cannot exceed current Agent capacity or create competing Primaries.
- Upstream Skill templates use extra frontmatter fields that may fail the current Codex validator. Source and relationship metadata are moved to manifests/references.
- Upstream depends conceptually on other meta-Skills and provider-specific acquisition. The candidate is self-contained and treats acquisition/transcription as a separate authorized input step.
- Upstream license changed from MIT to AGPL-3.0 and back to MIT. Any future refresh must bind a new commit and re-check the license instead of trusting `main`.
- Long-source distillation can reproduce protected text. The candidate requires rights review, short necessary anchors, original-language reconstruction, and source locators.

## Current boundary

This directory is a patch staging area only. `mutation_authority=false`. Canonical Portable, Live, Current, route indexes, and project memory were not modified. Promotion requires a separate exact-target plan, pre-hash binding, review, validation, and applicable authorization.

<!-- PAISHU_META updated_at=2026-08-26T00:00+08:00 last_verified_at=2026-08-26T00:00+08:00 authority_scope=project source_hash=sha256:bd2be12615967a5f3b56e9f6b1c9214f20c6b4328107c51ec4addb0db751527a freshness_status=intake-candidate supersedes=none -->

