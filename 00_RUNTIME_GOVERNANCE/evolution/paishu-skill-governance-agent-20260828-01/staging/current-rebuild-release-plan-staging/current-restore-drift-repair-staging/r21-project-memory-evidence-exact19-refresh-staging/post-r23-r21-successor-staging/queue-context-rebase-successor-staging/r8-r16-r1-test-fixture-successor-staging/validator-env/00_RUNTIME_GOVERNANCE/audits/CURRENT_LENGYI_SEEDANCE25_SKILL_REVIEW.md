# Lengyi Seedance 2.5 Skill Review

Read When: Before further merging, packaging, distributing, or auditing the `seedance-prompt` 30s cinematic workflow.
Owner: Rule Governor.
Update Trigger: Any future intake from `woyin2024/lengyi-seedance2.5-prompt` or Seedance 2.5 source refresh.
Validation: `python3 -B scripts/generate_skill_source_review.py --check`, `python3 -B scripts/audit_skill_lifecycle.py`, and `python3 -B scripts/audit_portable_runtime.py`.

## Source Snapshot

- Repository: `https://github.com/woyin2024/lengyi-seedance2.5-prompt`
- Fixed commit: `a43cdfd3bfa5ee7900f71584b2b04f0143abb381`
- Review date: 2026-07-31
- Local review path: `/private/tmp/lengyi-seedance25-prompt-a43cdfd`

## Files Reviewed

| File | SHA-256 |
|---|---|
| `SKILL.md` | `a2dbfc7f179afae463b8d47e0e176f14e19420cbf69a8e89ebb7a02a54eff9d8` |
| `references/templates.md` | `089958f6255c5f04e8c919c65f6a9d0a810b3b3578220b57915d82c73bf1609d` |
| `README.md` | `657a62706b99427b59448f7b4903bf59de02b31298fedfafcf08c45d0f66dc33` |
| `README.zh.md` | `cdf6bbb33282187ea7195f7e811c3df2e9f976d55752c049ab2ddc33701f684c` |
| `LICENSE` | `25eddb7c829cdc518dab455e4262f909eb671136872b43280738d33519088f31` |

## Safety Review

- No executable scripts, package managers, postinstall hooks, CLI runners, hidden dependencies, launch agents, shell-profile edits, remote uploads, or provider credentials were present.
- Promotional image files, QR code, and author profile content were not copied into the runtime Skill.
- The repository carries an MIT `LICENSE`; the README also asks for commercial authorization. For PAISHU runtime use, only mechanism-level local adaptation is accepted, with source attribution and no bundled promotional assets.
- The upstream skill overlaps with the existing `seedance-prompt`; installing it as a second active Skill would create trigger duplication. It was therefore not installed separately.

## Intake Decision

Decision: selective mechanism fusion into existing `seedance-prompt`.

Accepted mechanisms:

- Idea/theme/story/novel fragment to a 20-30s cinematic multi-shot prompt.
- Required subject and scene asset-image T2I anchors before video prompting.
- Shot count derived from story rhythm and shot types.
- Anti-chaos-cut rules: cut only for a narrative/viewpoint/information/action reason.
- Pure-picture shot bodies with strong verb, camera movement, and environmental/light dynamic.
- 4000-character budget and pre-delivery QA.

Rejected or modified:

- No second active `lengyi-seedance2.5-prompt` Skill.
- No universal claim that `720P` follows prompts best or that `4K` is poor; this is treated as user experience, not official Seedance 2.5 fact.
- No fixed clean-audio line for every Seedance task; it is scoped to the cinematic 30s workflow and can be overridden by explicit sound/music requirements.
- No API model IDs, pricing, parameters, or availability assertions.

## Landed Files

- `portable-runtime/.codex/skills/seedance-prompt/references/zh/cinematic-30s.md`
- `portable-runtime/.codex/skills/seedance-prompt/references/en/cinematic-30s.md`
- `portable-runtime/.codex/skills/seedance-prompt/references/source-attribution-lengyi-seedance25.md`
- Updated `portable-runtime/.codex/skills/seedance-prompt/SKILL.md`, `README.md`, and both Seedance 2.5 reference pages.
