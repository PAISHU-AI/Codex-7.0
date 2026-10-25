# Queue Lock Terminal Candidates Exact Delete Precheck Plan - 2026-08-21

## Read When

- Before deleting any lock file listed in this plan.
- Before changing `00_RUNTIME_GOVERNANCE/queues/` lock cleanup policy.

## Owner

- PAISHU Cleaner / Runtime governance host.

## Update Trigger

- Any target lock path, paired queue JSON, queue state, revision, or hash changes.
- Any protected queue becomes terminal or any terminal queue becomes non-terminal.
- A dedicated queue-lock validator supersedes this precheck.

## Validation

- Source audit: `00_RUNTIME_GOVERNANCE/audits/queue-lock-review-readonly-20260821.md`.
- Current precheck: lstat, SHA-256, paired queue JSON parse, queue state, bounded text reference search, and process command-line match.
- Mutation authority: `false`.
- Deletion authority: `false` until a separate A2 exact-delete approval is granted.

## Scope

This precheck covers exactly 9 candidate lock files under:

```text
00_RUNTIME_GOVERNANCE/queues/
```

It explicitly excludes:

- paired `*.json` queue files;
- all `RUNNING`, `WAITING_APPROVAL`, and `PARTIAL` queue locks;
- Portable, Live, Current, package surfaces, knowledge roots, memory staging, and generated content surfaces.

## Current Precheck Summary

| Check | Result |
|---|---|
| Candidate count | 9 |
| Candidate file type | 9 regular files |
| Candidate symlinks | 0 |
| Candidate size | 9 empty files |
| Candidate lock SHA-256 | all `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| Paired queue JSON parse | 9 pass |
| Paired queue top-level state | 3 `COMPLETE`, 6 `CANCELLED` |
| Current process command-line references | none found except the checking command itself |
| Queue ID historical references | present; treated as lineage evidence, not lock-path dependency |
| Planned mutation | none in this precheck |

## Candidate Bindings

| Target lock | Queue state | Queue ID | Revision | Queue SHA-256 | Lock-path refs excluding pair |
|---|---|---|---:|---|---:|
| `00_RUNTIME_GOVERNANCE/queues/queue-20260810-041640-fresh-discovery-knowledge-audit-successor.json.lock` | `COMPLETE` | `queue-28961c860b713acf23e6efca` | 102 | `6ec049cfdaada6a1603d7e7b40fccc66c1607d872d32021f635c357985b99abc` | 4 |
| `00_RUNTIME_GOVERNANCE/queues/queue-20260812-205758-knowledge-os-2-a2-remediate.json.lock` | `CANCELLED` | `queue-d443fa523502d1c2a5f6142e` | 113 | `34c6d9efbb2890c460f4bc5a2707c16fc3e38f8967ac5499520b60ce34630291` | 1 |
| `00_RUNTIME_GOVERNANCE/queues/queue-20260813-010000-knowledge-os-2-governance-audit.json.lock` | `CANCELLED` | `queue-d443fa523502d1c2a5f6142e` | 1 | `23984bbaec7b793cb0b8481ff7736b26604f568ee75ae46649c4188992924c41` | 1 |
| `00_RUNTIME_GOVERNANCE/queues/queue-20260816-085555-multi-agent-memory-small-iteration-audit-successor.json.lock` | `COMPLETE` | `queue-28961c860b713acf23e6efca` | 102 | `2def4308237e1b47f26cda3a74159c723d23741a42befa190ef84f27c1072124` | 1 |
| `00_RUNTIME_GOVERNANCE/queues/queue-20260817-layout-quality-recovery-successor.json.lock` | `CANCELLED` | `queue-452cddc6a91a3468dc5ae47a` | 123 | `bd346766902730b4aeee7d5ac4c488f500d748f5c58b1175d610600b41245419` | 1 |
| `00_RUNTIME_GOVERNANCE/queues/queue-20260817-layout-quality-remediate.json.lock` | `CANCELLED` | `queue-452cddc6a91a3468dc5ae47a` | 105 | `1c28f2b8bbc16f6c9e244e02beca2305ab89cdaccdd2b12705178aecbb5c4723` | 2 |
| `00_RUNTIME_GOVERNANCE/queues/queue-20260820-033000-prompt-604-status-audit-successor.json.lock` | `CANCELLED` | `queue-d755ed901f67ca83c5a68afd` | 104 | `6a5aa581b5d4fe8b4d0028078bb943757730366889deb616de0a20f903bb5791` | 1 |
| `00_RUNTIME_GOVERNANCE/queues/queue-20260820-043000-prompt-604-g01-successor.json.lock` | `COMPLETE` | `queue-16164d40524eaaf19939473d` | 102 | `78eabd224d72289e1577a05ac3a9e939acf4be933239f3fba3c7d8db9fe2e38d` | 1 |
| `00_RUNTIME_GOVERNANCE/queues/queue-20260820-v6b-live-parity-audit-current.json.lock` | `CANCELLED` | `queue-6d622aa2da05379095a9313b` | 89 | `06281c16a4c490706437a89fdc2f325b145e45e22486b13e926458128d01f35d` | 2 |

Lock-path references are mostly this audit family and prior slimming reports. Queue ID references are numerous because queue IDs appear in lineage and evidence records; the exact-delete scope must preserve all paired queue JSON and evidence files.

## A2 Exact-Delete Preconditions

Before any deletion run, re-verify every target:

1. Target path still matches one of the 9 exact lock paths above.
2. `lstat` reports a regular file, not a symlink.
3. File size remains `0`.
4. Lock SHA-256 remains `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
5. Paired queue JSON exists and parses.
6. Paired queue top-level state remains `COMPLETE` or `CANCELLED`.
7. Paired queue SHA-256 matches the bound hash above.
8. No current process command line references the queue ID or lock filename, excluding the validator/delete command itself.
9. No target resolves outside `00_RUNTIME_GOVERNANCE/queues/`.
10. User grants explicit A2 approval for deleting exactly these 9 lock files.
11. Host/platform permission allows the exact delete command.

Any failed precondition must skip that target and stop the batch if more than one target drifts.

## Proposed Future Action

If all preconditions pass and A2 approval is granted, delete only the 9 `*.json.lock` files listed above. Do not delete, rewrite, move, archive, or compact any paired queue JSON, audit evidence, remediation evidence, Portable, Live, Current, or package artifact.

## Non-Actions In This Precheck

- No lock deletion.
- No queue JSON mutation.
- No archive, quarantine, or backup creation.
- No Portable/Live/Current/package mutation.
- No change to cleanup policy.

<!-- PAISHU_META updated_at=2026-08-21T03:47+08:00 last_verified_at=2026-08-21T03:47+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
