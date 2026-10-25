# Independent CQO installer and plan review

Status: `PASS`

The exact Portable-only plan is ready for an explicit A1 approval. It creates
three absent Skill trees and atomically replaces five deterministic derived
files. There is no ninth logical target. It does not authorize Live, Current,
provider, publication, cleanup, source changes, or project-memory changes.

## Frozen bindings

- Embedded normalized `plan_sha256`:
  `c05d06322ec31940a047e89a3b2a97a379a97743741348c1dbd523fa1fffb420`
- `target_set_sha256`:
  `0fde74568b95c1c8113551ed5eda577fc4154f7c24e4f5007577cd68ffe811d9`
- Handler file SHA-256:
  `0e539780eafb56f055b18681196f4fe0e577b810508e250e074af65a5b1a0fee`
- Plan file byte SHA-256:
  `fa3814516e081b7a834696a29a36a13f3109fde5e170dffc070c0fe81d70119c`
- Plan and authorization schema modes: `0600`.
- Read-only check: `ready`, target count `8`.

## Exact targets

1. `portable-runtime/.codex/skills/logo-designer`
2. `portable-runtime/.codex/skills/vi-system-designer`
3. `portable-runtime/.codex/skills/graphic-design-rules`
4. `portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md`
5. `00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json`
6. `00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json`
7. `00_RUNTIME_GOVERNANCE/manifests/skill-sources.json`
8. `00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md`

## Independent checks

- Target count, duplicate rejection, and hardcoded allowlist equality pass.
- Candidate sources are restricted to exact approved candidate roots; postimages
  are restricted to the exact postimage root.
- Project root, source roots, target roots, and existing parent components reject
  symlinks and realpath escape.
- Candidate rows bind both the Round-3 reviewed canonical-row digest and a
  separately named execution acceptance tree hash. The algorithms are not
  conflated.
- The handler validates the plan before staging, again after staging, immediately
  checks each target before publication, uses no-replace for Skill directories,
  and verifies each target after publication.
- Publication is per-target atomic only. The eight-target sequence is explicitly
  non-global-atomic. A caught failure reports committed, pending, and staged
  residual targets; it creates no rollback copy and performs no rollback.
- Installer tests: 3/3 PASS, covering parent symlink rejection, source-binding
  escape, and an injected partial failure after one committed tree.
- Five postimages add only the three reviewed Skills: original 337 installed and
  source records remain unchanged, tier changes are explicit-only additions,
  the passive compatibility index adds three rows plus its version metadata, and
  the source Markdown adds three rows under the sole `PAISHU Source Route`.

## Known later release blocker

The generic `skill-source-review.json/.md` pair is not in this eight-target plan.
After Portable apply, its 337-record set will be stale against 340 Skills. The
three supplied sources also have no declared license. A separate exact
source-review reconciliation and full-release gate will therefore remain
release-blocking. This plan must not be described as Live, Current, or full
release completion.

The CQO did not execute apply or modify any of the eight target paths.
