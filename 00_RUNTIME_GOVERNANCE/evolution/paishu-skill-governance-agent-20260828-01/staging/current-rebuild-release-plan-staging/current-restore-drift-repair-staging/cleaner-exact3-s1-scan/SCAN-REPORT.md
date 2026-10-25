# PAISHU Cleaner exact3 S1_FAST scan

- Schema: `paishu-cleaner/scan-report-v2`
- Run ID: `cleaner-exact3-s1-20260829-01`
- Mode/tier: `SCAN / S1_FAST`
- Status: `waiting_approval`
- Runtime mutation: `false`
- Cleanup mutation authority: `false`

## Result

The three Live paths still match the approved inode, mtime, mode, link count,
no-symlink, and empty-directory fingerprints. `hatch-pet` remains absent.

However, all three exact relative paths also exist as empty directories in
Canonical Portable. Therefore they are not currently Live-only cleanup targets.
Deleting only the Live copies would create Portable/Live drift and a later
restore would recreate them.

Live runtime assets remain governed assets outside the ordinary P0-P4 cleanup
matrix. P0-P4 counts are all zero. No P0 token or deletion authority is emitted.

| ID | Live path | Frozen fingerprint | Canonical Portable counterpart | Decision |
|---|---|---|---|---|
| exact3-01 | `/Users/hinchamtsang/.codex/skills/ai-training-courseware-expert/{engines,shared,references,scripts,examples}` | dev 16777232, inode 197619676, mtime 1783007839000000000, mode 0755, nlink 2, empty | present, empty | preserve pending authority decision |
| exact3-02 | `/Users/hinchamtsang/.codex/skills/structured-text-pipeline/references` | dev 16777232, inode 222796310, mtime 1786537279000000000, mode 0755, nlink 2, empty | present, empty | preserve pending authority decision |
| exact3-03 | `/Users/hinchamtsang/.codex/skills/tender-writing-expert/{engines,shared,references}` | dev 16777232, inode 197622029, mtime 1783007839000000000, mode 0755, nlink 2, empty | present, empty | preserve pending authority decision |

## Reference boundary

The scan searched only eligible regular text files within the three Live parent
Skills and their Canonical Portable counterparts. It did not follow symlinks or
read memory, secret, auth, browser, plugin-cache, configuration, or asset
content. Exact-literal hits were zero. S1_FAST does not claim a complete
semantic reference index.

## Frozen deletion candidate

The exact3 candidate is retained only as a blocked review artifact:
`BLOCKED_CANONICAL_PORTABLE_COUNTERPARTS`. It has no executable token and no
mutation authority. Empty-directory removal would be individually verifiable
with one `rmdir` per target, but any future path must first resolve Canonical
Portable authority and must rerun SCAN if any fingerprint changes.

## Next safe action

An independent Rule Governor must choose one of two authority-consistent paths:

1. Preserve the three empty directories on both Portable and Live and adjust
   restore/package comparison so canonical empty directories are not treated as
   target-only drift; or
2. Build a new Portable-first exact3 removal plan, verify Canonical Portable,
   then separately mirror the same removal to Live.

Do not approve Live-only deletion from this scan.
