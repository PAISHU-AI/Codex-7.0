# Current generated note restore permission readback

Result: **the generated note is not package-only under the currently inspected restore code**. It can be copied to `$HOME/.codex/memories/CURRENT_PACKAGE_RUNTIME.md` by --apply. This remains outside the current Agent memory-write interface. No apply or dry-run was executed for this review; HOME was not accessed.

Both inspected restore sources — workspace script and existing Current ZIP script — retain the same unconditional memory restore call at line 571. Their hashes differ and are separately bound in RESTORE-NOTE-PERMISSION.json; this conclusion does not assume ZIP freshness.

Static path:

1. Lines 103–113 accept a current package source manifest containing the one `CURRENT_PACKAGE_RUNTIME.md` source row. The source manifest's mutation_authority=false is only evidence metadata; no platform write permission is checked.
2. Lines 152–177 distinguish package from workspace to select the source inventory used for preservation. This branch does not disable memory installation.
3. Lines 486–488 invoke memory union preflight. Lack of a conflict is not authorization to write.
4. Lines 567–569 build MEMORY_EXCLUDES only from preservation entries whose target path already exists. If the generated target note is absent, it is not an existing target preservation entry and is not excluded.
5. Line 571 always calls `restore_dir "portable-runtime/.codex/memories" "$HOME/.codex/memories" ...`.
6. Lines 518–545 route this to `run_cmd mkdir` and `rsync -a`; lines 188–196 execute commands in apply mode. The generated package note therefore enters Host memory if preflight succeeds and the note is absent.

The workspace context likewise has no final memory-copy skip; preservation can protect existing conflicts while leaving source-only files eligible for copy. Neither generated-note status nor successful dry-run readiness grants permission to bypass the platform instruction limiting memory updates to an explicitly requested note append.

Minimum suggested disposition: retain the condensed runtime note at its current path inside the ZIP as a read-only package artifact, but remove/skip the Host memory mkdir/rsync action for Current restore; preserve Host memory without copying, renaming or redirecting this note into notes. The workspace branch should also report the memory domain as observation/manual_check instead of directly restoring it under current platform permissions. Update related restore acceptance and tests in the owning change so a green dry-run cannot conceal a prohibited write path.

This suggestion does not rename any source, delete old material, change Portable memory, authorize notes creation or perform a source edit. The separate restore owner must review its exact implementation and acceptance semantics.
