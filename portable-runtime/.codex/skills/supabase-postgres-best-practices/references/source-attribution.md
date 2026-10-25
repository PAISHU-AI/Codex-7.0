# Source attribution and license notice

Upstream repository: https://github.com/supabase/agent-skills
Fixed official comparison commit: f4e22777fd8573537297b568c16e5a45a25927da
License: MIT.
Copyright/source attribution: Copyright (c) 2026 Supabase

Historical content-equivalent comparison snapshot; not asserted original intake commit.

Observed local changes:
- At the initial license inspection on 2026-10-03, one trailing space differed in references/_contributing.md and the other 34 inspected local files matched the fixed official snapshot. This is a historical comparison observation, not a claim that the current locally revised tree remains byte-identical.

Redistribution conditions and scope:
- Retain the adjacent complete official MIT LICENSE; bare license: MIT frontmatter is insufficient notice retention
- Historical snapshot is proven content match, not verified original intake event
- The local RLS performance reference contains a separately reviewed safety clarification; this documentation does not establish database deployment or runtime permission acceptance.
- No new PAISHU ownership claim for inherited files

This review records provenance and notice duties. It does not license unrelated
third-party assets, assign historical copyright to PAISHU, authorize Source
promotion, synchronize Live, rebuild Current, or grant public/full-package release.
PAISHU is the local management owner; management is not legal title.

## Fixed upstream file bytes

| Official file | SHA-256 |
|---|---|
| `skills/supabase-postgres-best-practices/SKILL.md` | `ccd6e4596bd51cf344fe76c464867c541ccc16b6d90ae7a9db449fb17588613b` |
| `LICENSE` | `b65e575eb4f04a13c187d64e958321298e2ab84d67aa8428819f362056ba292c` |

These hashes identify the retained official comparison file bytes, not the entire repository or an original import event.


## Local RLS safety clarification

The local `references/security-rls-performance.md` example uses a private-schema helper, an explicit caller UID and empty search path. Its illustrative transaction revokes broad function execution and selectively grants the authenticated role the schema usage and function execution required by the shown SELECT policy. The owning role and table configuration determine any RLS bypass; the row-dependent team parameter does not guarantee one execution per statement.

- Historical local reference SHA-256 before this clarification: `ee62c6e34468df8673d625291c1fcd7fb87041f122325eba224fc492cfe01bb3`.
- Locally revised reference SHA-256: `cc485f67e71f6211ef4d85565672b09584a3b5d0d426522544bd2ffd947f4329`.
- Official comparison snapshot remains `f4e22777fd8573537297b568c16e5a45a25927da`; later upstream snapshot `c9be0e931b7930f7d02126d04774d904c381e7d7` is a technical comparison, not copied verbatim.
- The adjacent complete MIT `LICENSE` remains unchanged: `b65e575eb4f04a13c187d64e958321298e2ab84d67aa8428819f362056ba292c`, including `Copyright (c) 2026 Supabase`.

This local documentation revision is not a migration of an existing database. No SQL, database connection, deployment or privilege modification has been executed by this review. Existing exposed helpers, inherited grants and policies require their own assessment.

<!-- PAISHU_META updated_at=2026-10-03T09:41:09.270375+00:00 last_verified_at=2026-10-03T09:41:09.270375+00:00 authority_scope=portable source_hash=sha256:ccd6e4596bd51cf344fe76c464867c541ccc16b6d90ae7a9db449fb17588613b freshness_status=current supersedes=none superseded_by=none -->
