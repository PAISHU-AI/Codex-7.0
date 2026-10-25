# Portable Skill Tree Promotion Contract

Read When: a reviewed personal Skill candidate must be published into an absent Canonical Portable Skill root containing a manifest-defined bounded tree.
Owner: `ceo-skill-factory`; implementation is `scripts/promote_portable_skill_tree.py`.
Authority: plan/preview are A1 read-only. Apply requires a separate exact A1 authorization bound to the plan hash and target root. Live, Current, public/colleague distribution and provider actions are outside this contract.

## Inputs

- Existing canonical candidate root and existing non-symlink target parent.
- Absent canonical target root.
- Manifest with 1-64 exact relative file rows: path, SHA-256, byte size and mode. `SKILL.md` is mandatory. Root files are limited to the recognized Skill metadata set; nested files are limited to `agents`, `references`, `scripts`, and `assets`, with text/code suffixes required by the local candidate.
- Candidate tree digest over canonical JSON rows `{path,sha256,bytes}`.
- `rights_scope=personal-only` and `mutation_authority=false` in the manifest.

## Plan and preview

`plan` derives the exact directory set from the manifest and rejects symlinks, special files, hidden or secret-adjacent names, unsupported roots/directories/suffixes, excess depth/count/bytes, extra or missing files, absolute/traversal/duplicate/case-conflicting paths, source/hash/size/mode mismatch, target existence, target-parent symlink, or cross-filesystem state. It writes only a mode-0600 frozen plan outside governed roots. `preview` is read-only and returns `ready`, `already_applied`, or `drifted`.

## Apply

Apply requires a mode-0600 authorization with exact plan ID/hash and target root. It revalidates every identity and hash, creates a random same-parent staging root, creates only the plan-derived directories in canonical parent-first order, writes files with no-follow/no-overwrite, applies declared modes, fsyncs every file and directory, and rechecks the complete staging inventory. Publish uses an OS no-replace directory rename; absence of a supported primitive is a hard stop. Post-publish tree digest and every manifest hash must match.

Before publish, failure removes only the staging root created by the current run. It never deletes or mutates a preexisting target. A post-publish verification failure is a hard failure and grants no deletion or rollback authority.

## Forbidden

No symlink traversal, overwrite, merge, rsync, deletion of preexisting content, Live sync, Current rebuild, install command, provider access, publication, permission escalation, restore apply, or public/colleague redistribution.
