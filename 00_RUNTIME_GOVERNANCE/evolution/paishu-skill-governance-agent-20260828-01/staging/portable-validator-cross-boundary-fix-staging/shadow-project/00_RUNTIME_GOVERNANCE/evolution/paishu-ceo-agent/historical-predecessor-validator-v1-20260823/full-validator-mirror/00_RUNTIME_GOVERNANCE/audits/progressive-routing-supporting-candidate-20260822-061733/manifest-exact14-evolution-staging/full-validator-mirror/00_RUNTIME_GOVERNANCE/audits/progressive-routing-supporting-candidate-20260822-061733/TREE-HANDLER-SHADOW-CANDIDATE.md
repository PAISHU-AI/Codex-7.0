# Portable Skill Tree Promotion Handler — Shadow Candidate

Status: design-only, non-executable, `mutation_authority=false`.

Proposed entry point:

```text
scripts/promote_portable_skill_tree.py plan|preview|apply
```

Contract inputs: canonical candidate root, canonical Portable target root, exact three-directory order, eight-file relative-path/hash/size/mode manifest, candidate tree digest, target root precondition `missing`, plan ID/digest, personal-only rights flag, and a separate exact authorization for apply.

Shadow algorithm:

1. Resolve candidate and target without following symlinks; require same filesystem parent for staging/publish.
2. Verify target root absent and target parent existing, stable, non-symlink.
3. Verify candidate contains exactly `MANIFEST.md`, `SKILL.md`, `SOURCES.md`, `agents/openai.yaml`, and four declared reference files; reject extra, missing, duplicate, absolute or traversal members.
4. Recompute every file hash, size, mode and canonical tree digest.
5. `preview` returns `ready`, `already_applied`, or `drifted` and never writes.
6. `apply` revalidates private authorization, plan digest, root identities and all preconditions.
7. Create one random same-parent staging root with `0700`; create root layout in fixed order, write files no-follow/no-overwrite, set declared modes, fsync each file and directory.
8. Re-inventory staging and reject any extra/symlink/drift.
9. Atomically publish staging root to the absent target using a no-replace primitive; if unavailable, fail rather than emulate overwrite.
10. Recompute published tree digest and eight-file parity; emit only redacted hashes/receipt.

Pre-publish failure removes only the staging root created by this run. It never deletes or modifies a preexisting target. The handler does not sync Live, rebuild Current, publish packages, or grant public/colleague redistribution.
