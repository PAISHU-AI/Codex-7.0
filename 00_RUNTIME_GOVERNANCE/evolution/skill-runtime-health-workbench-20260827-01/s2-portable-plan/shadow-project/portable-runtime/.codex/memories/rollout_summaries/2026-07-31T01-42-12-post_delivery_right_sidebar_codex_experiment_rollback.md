thread_id: post-delivery-proposal-20260731-014212-957019
updated_at: 2026-07-31T01:42:12+08:00
rollout_path: memory_staging/post-delivery/20260731-014212-957019-右侧栏-Codex-实验回退.md
cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE 
source_proposal_sha256: sha256:abb462268bf2da39274d63498e2c3d42ca7b8efe5877bf2a03f61a27e277e90a
candidate_status: compiled_not_promoted
mutation_authority: false

# Right Sidebar Codex Experiment Rollback

Rollout context: This memory was compiled from a reviewed `paishu/post-delivery-memory-proposal-v1` staging note. It is a Portable-owned candidate only; it has not been promoted to Canonical Portable, mirrored to Live, or included in a rebuilt Current package by this compile step.

## Outcome

The right-sidebar Codex experiment was rolled back. The active runtime no longer keeps `codex-alt`, the alternate `.codex-alt` runtime, `.codex-bridge` status/advice files, bridge helper scripts, or the `left-codex-command-brief` active Skill.

## Key Steps

- Removed the alternate launcher/runtime bridge assets from the active state.
- Removed the explicit command-brief Skill from Canonical Portable and the Live mirror.
- Restored the installed-skill index from the pre-skill `PAISHU-Codex-Current.zip` baseline.
- Regenerated runtime governance manifests and source-review files after removal.

## Validation

- The deleted targets no longer existed.
- `codex-alt` no longer resolved.
- Main `codex --version` remained normal.
- Skill route verification passed.
- Source-review and runtime-version checks passed.
- `audit_portable_runtime.py` reported 296/296 Codex Skill parity clean while existing memory / agent-skill drift boundaries remained separately governed at that time.

## Reusable Knowledge

- The right-sidebar Codex experiment is not active runtime state.
- Historical bridge evidence is superseded and must not be used as current execution authority.
- Main Codex, the primary `$HOME/.codex` account/runtime, and the ChatGPT app bundled CLI remain the active path unless a future exact-target plan says otherwise.
