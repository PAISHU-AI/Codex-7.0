# Memory authority boundary review

Status: complete for bounded read-only classification; system settlement remains manual_check.
Mutation authority: false. No memory content was parsed or reproduced; no sessions were read. Only diagnostic evidence under this directory was created. Two independent inventories were identical during this observation.

## Current counts

The existing audit's exact excludes were obtained by AST-reading `DIFF_EXCLUDES`, then applied to native `diff -qr`. All 107 output lines are reproduced as redacted fingerprints in `LEGACY-DIFF-REDACTED.json`. At this observation, 94 only-in entries are actual files, not directories. The full non-Git settlement inventory and the audit-filtered regular-file inventory happen to have identical counts; this is an observed result, not a permanent equivalence.

| Boundary category | Portable files | Live files | Content/metadata conflicts | Portable-only | Live-only |
| --- | ---: | ---: | ---: | ---: | ---: |
| Host aggregate: MEMORY.md, memory_summary.md, raw_memories.md | 3 | 3 | 3 | 0 | 0 |
| Host rollout_summaries | 207 | 119 | 9 | 91 | 3 |
| Host memory skills subtree | 6 | 6 | 1 | 0 | 0 |
| User extension notes: extensions/ad_hoc/notes | 104 | 104 | 0 | 0 | 0 |
| Other legacy extension files | 4 | 4 | 0 | 0 | 0 |
| Other/manual-check: automations subtree | 1 | 1 | 0 | 0 | 0 |
| Total | 325 | 237 | 13 | 91 | 3 |

All 107 differences are on paths unavailable for direct Agent memory writes under the current platform instruction. There are zero observed differences in the 104-note append surface. Equal bytes do not establish provenance, correctness, or permission to overwrite an existing note.

## Authority and permission classification

1. Host-generated aggregate, rollout summaries and memory skills: treat Live as a platform-owned generated memory surface. Portable copies remain project-held artifacts; Portable cannot override platform ownership or manufacture a write permission. Do not mirror, delete, regenerate or amend these Live files through this Agent. This classification is based on the current platform memory interface and observed path categories; per-file historical authorship was not established by metadata.
2. `extensions/ad_hoc/notes`: current platform permits only a small timestamped update note after an explicit user memory-update request. A general system-repair instruction is not a blanket memory rewrite request. This is an append request surface, not an unrestricted bidirectional mirror and not permission to modify existing notes.
3. Other legacy extensions and automations: ownership provenance is not established by file names. Preserve and report manual_check. Present equality does not grant future write permission.
4. Portable-owned reviewed source assets: project source authority may govern these project artifacts under its own exact authorization, but that authority does not extend to the Host-generated Live counterparts. No changed Portable source is proposed or applied by this review.

## Confirmed contract mismatch

- `scripts/audit_portable_runtime.py:971` compares the entire memories root with shared runtime exclusions. It reports differences but has no memory authority dimension.
- `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py:7655` inventories all non-Git memory regular files. `snapshot_fresh_memory_roots` creates one digest per whole root. `validate_fresh_memory_settlement` at 7888-7903 derives drift from whole-root inequality and permits SUCCEEDED only for whole-root parity. Therefore stable independent Host evolution is treated as a repairable Portable-to-Live mirror defect.
- `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/durable-memory-union.md:14-17` claims sole Portable source authority over all memory; lines 26-43 explicitly admit rollout summary differences; lines 62-65 permit Portable-to-Live overlay. Those rules cannot grant the prohibited direct writes into Host-generated memory.
- `scripts/restore_on_new_mac.sh:571` sends the whole Portable memories root to `restore_dir`. Its existing preservation/exclusion behavior is not proof of a platform-authorized memory restoration path. This review did not execute restore or inspect any target account.
- `runtime-preservation-contract.json` currently covers custom_agents only. It is neither a memory policy nor an appropriate place to whitelist these 107 differences.

This is an authority/contract mismatch, not evidence that all 107 differences contain errors or stale knowledge. The audit does not prove which content is semantically preferable. A timestamp cannot resolve authority. The current settlement also names any changed root digest `host_side_effect_observed`; snapshots alone show a change, not the identity of the writer, particularly when Portable changed. Future attribution must distinguish observed change from proven actor.

## Legal next action

Preserve the 107 conflicts and retain existing strict settlement as manual_check until a separately reviewed source-contract evolution exists. No fake parity allowlist, no digest substitution, no ignored Host layer reported as green, and no old queue/result rewriting.

A future bounded contract revision should report separately:

- `portable_managed_source_integrity`: source validation against its explicitly declared project authority;
- `host_generated_observation`: stable/drift/unavailable observations with counts and hashes, always no Agent write authority;
- `user_note_request_surface`: explicitly requested append proposals, distinct from synchronization;
- `legacy_unknown_ownership`: manual_check, even when equality currently holds;
- `overall_status`: partial/manual_check while any mandatory acceptance domain is unresolved.

A successful managed-source comparison must never be called complete memory parity. Unknown Host acceptance cannot be used to release a queue task whose current contract still requires full parity. Any decision to permit a package build despite an independently evolving Host layer needs a revised acceptance contract, reviewed tests, and the existing precise evolution/apply permission gates; it cannot be silently inferred by an executor.

Minimum negative tests for that future revision: Host aggregate or rollout target write denied even with A2/legacy A4; existing note overwrite denied; no explicit memory request denies new note; unrecognized extension stays manual_check; same-path content conflicts remain visible; category relabeling cannot bypass policy; symlink rejected; inventory changes invalidate receipt; nonzero Host differences cannot yield full memory parity; old settlement receipts cannot become accepted by retroactive schema coercion.

## Evidence limits and verification

`SUMMARY.json` records stable two-pass inventory, 0 rejected symlink/nonregular entries, native diff exit 1, stderr length 0, complete category counts. `REDACTED-INVENTORY.json` contains only relative-path SHA256, content SHA256, sizes, modes and mtimes; file names and memory prose are absent. Hashing reads bytes to identify them; it does not parse or export the underlying memories.

No Skill was invoked, no source/manifest/Live/Current/Queue was changed, and no durable memory note was created. This bounded review is 100% complete (classification/evidence/report); global recovery progress is outside this subtask's authority.
