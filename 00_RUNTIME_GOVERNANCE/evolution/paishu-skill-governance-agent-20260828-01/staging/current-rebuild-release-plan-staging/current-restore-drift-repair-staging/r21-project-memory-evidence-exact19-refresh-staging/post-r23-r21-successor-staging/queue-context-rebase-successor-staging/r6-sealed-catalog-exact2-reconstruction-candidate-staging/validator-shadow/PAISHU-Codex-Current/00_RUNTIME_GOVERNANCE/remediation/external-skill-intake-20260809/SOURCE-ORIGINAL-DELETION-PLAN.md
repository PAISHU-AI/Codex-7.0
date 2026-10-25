# 88 个原始来源 ZIP 删除计划

## Scope

- Action class: A2 exact-target deletion.
- Source root: `/Users/hinchamtsang/Downloads/Claude Skills/精选Skills/站酷skills包/`
- Exact targets: the 88 ZIP file names and SHA-256 values in `SOURCE-MANIFEST.tsv`.
- Retained replacement: `source-zips/` under this same remediation directory.

## Frozen Preconditions

- User instruction: delete the 88 original source packages after retaining the PAISHU-rebranded source packages in the project.
- Manifest SHA-256: `35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88`.
- Source root contains exactly 88 ZIP files and no non-ZIP files at depth 1.
- Each source ZIP and its retained project copy must match the corresponding manifest SHA-256 and pass ZIP integrity validation immediately before deletion.
- The deletion command must remove only those 88 exact ZIP paths; it must not remove the source directory, project snapshot, expanded evidence, or any unrelated file.

## Verification After Apply

- Source root ZIP count is zero.
- Retained project source ZIP count remains 88 and still matches `SOURCE-MANIFEST.tsv`.
- A deletion receipt records the exact result and retained-source verification.

<!-- PAISHU_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=project source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
