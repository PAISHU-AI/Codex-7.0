# G12 Finding: canonical `.codex` zero-scan false green

- Finding ID: `G12-next-read-zero-scan-false-green`
- Severity: high
- Status: open; Phase 0 evidence only
- Action: `approval_required`
- Mutation authority: `false`

Four identical Skill-local `audit_next_read.py` files have SHA-256 `2f30cd9d6c8f5b1671e98a99191d42ba85306414b03ba84ca027504aa8526f19`. They resolve the requested root to an absolute path and then reject any path part beginning with `.`, so the canonical ancestor `.codex` excludes every Markdown file. The scripts do not require an existing root, a `SKILL.md`, non-zero discovery, non-zero scan coverage, or a critical anchor. An empty or missing root therefore returns success.

Observed evidence:

| Skill | Markdown present | Next-Read headers | Scanner observed | Exit |
|---|---:|---:|---:|---:|
| `skill-forge` | 133 | 133 | 0 files / 0 links | 0 |
| `ad-copywriter` | 17 | 16 | 0 files / 0 links | 0 |
| `master-voice-writer` | 21 | 20 | 0 files / 0 links | 0 |
| `sdse-strategic-diagnosis` | 25 | 24 | 0 files / 0 links | 0 |

Phase 1 must make coverage explicit: expected/resolved roots, discovered/scanned files, parsed nodes, blocks found, registry matches, exclusions with reasons, orphan/unreachable nodes, forbidden edges, cycles, source-hash and projection mismatches. If the expected root contains governed assets, `files_scanned=0`, `nodes_parsed=0`, a missing anchor, or a silently excluded `.codex` must fail or return `manual_check`.

No scanner was modified in Phase 0.
