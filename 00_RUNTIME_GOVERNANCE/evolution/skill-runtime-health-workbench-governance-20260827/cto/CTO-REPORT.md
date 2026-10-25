# CTO Inspection Report: skill-runtime-health-workbench

Read When: Before continuing, repairing, mirroring, packaging, or accepting `skill-runtime-health-workbench`.
Owner: `paishu-cto-agent` review handoff to the existing CEO SKILL_FACTORY transaction owner.
Update Trigger: Skill bytes, target-path safety logic, frontmatter, source-review records, execution tier, Portable/Live state, or transaction ownership changes.
Validation: Re-run the official quick validator, strict frontmatter audit, focused tests, symlink-ancestor adversarial cases, source-review `--check`, execution-tier audit, and Portable runtime audit.

## Decision

`RETAIN`, but only as `repair-in-existing-transaction`; current status is `manual_check` and release-blocked. No merge or rejection is justified because the 1-5 exact-target local runtime diagnostic, four-way activity evidence separation, and hash-bound mutation-free repair plan are distinct from portfolio governance, bulk stocktake, external Skill discovery, ordinary application production audit, and project-memory maintenance.

No shadow was created. The existing transaction at `00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/` demonstrably remained active or ownership-ambiguous: r5 wrote the installed index at `2026-08-27T23:58:58+0800`, and receipts continued through `2026-08-28T00:01:27+0800` while this new transaction was starting. At `00:00:55`, the root transaction accidentally invoked a write-capable generator with `--help`; it then restored the affected derived manifests at `00:04:58` to their exact prior hashes. Portable Skill bytes, Live, and Current were unchanged by that accident. A second candidate or generator writer would violate single-owner transaction control.

## Release blockers

1. `SKILL.md` contains the unsupported frontmatter key `route`. Official `quick_validate.py` and the strict 337-Skill frontmatter audit both fail; this target is the sole strict-frontmatter failure.
2. `diagnose.py` rejects a direct symlink target but not symlinked ancestors. A temporary parent symlink alias to the real Portable root bypassed both `GOVERNED_SURFACE` and `SYMLINK_TARGET`, and the script treated the governed Skill as an ordinary local target.
3. The restored deterministic catalog set remains intentionally pre-S2 and inconsistent with the already-present Portable tree: installed/source manifests and execution tier omit the target, while the Portable installed index includes it. `skill-source-review.json` / `.md` also remain at 336 records. Read-only checks report `active-tier-set-does-not-match-portable-skills`, `record-count-mismatch`, and `skill-name-set-mismatch`.
4. Governed-surface output uses an irrelevant generic next action (`provide missing redacted activity evidence or close`) instead of directing the caller to CEO governance.

## Validation summary

| Gate | Result |
| --- | --- |
| Exact inventory | 4 files, 23,647 bytes, all mode `0644`; file hashes match the S2A receipt |
| Official quick validation | Fail: illegal `route` key |
| Strict frontmatter | Fail: 1 invalid of 337, this Skill only |
| Python AST | Pass |
| JSON / YAML parsing | Pass |
| JSON Schema meta + instance | Pass |
| Focused diagnostic tests | 12/12 pass |
| Implicit policy tests | 3/3 pass |
| Frozen implicit routing | 18/18 pass, 0 false positives |
| Execution-tier audit | Fail after restoration: 336 cataloged vs 337 Portable Skills |
| Network/provider/credentials | Pass: stdlib-only, no network/provider modules |
| Command execution/destructive/persistence | Pass: no shell/subprocess/eval/exec/write/delete/install/daemon path |
| Parent-symlink governed alias | Fail: governance bypass reproduced |
| Source review | Fail: missing 337th record |
| Derived manifest state | Exact pre-generator hashes restored; target remains absent from installed/source/tier manifests |
| Portable audit | Partial/fail: target absent from Live, invalid frontmatter; unrelated prior memory/Agent drift also remains |

## Required successor repair

The existing transaction owner should freeze current hashes, then:

1. Remove only the illegal `route` frontmatter line and rebind all dependent hashes.
2. Reject symlinks in every ancestor from the supplied target through the exact target, and classify governed surfaces against the resolved path. Preserve the lexical input path in evidence.
3. Add regression cases for parent-symlink aliases to Portable and Live, plus a governed-result next-action assertion.
4. Under a new exact frozen plan, regenerate installed/source/tier/runtime/source-review outputs after the repaired Skill tree is frozen; keep redistribution as `manual-review-required` unless the source owner adds an explicit license/attribution record.
5. Re-run every gate above. Live sync and Current rebuild remain separate and unauthorized.

## Write boundary

Only this `cto/` evidence package was created. Portable, Live, Current, existing evolution directories, manifests, indexes, permissions, and shadow were not modified by this CTO inspection.

<!-- PAISHU_META updated_at=2026-08-28T00:04+08:00 last_verified_at=2026-08-28T00:04+08:00 authority_scope=project-evidence source_hash=see-inspection-evidence freshness_status=current supersedes=none -->
