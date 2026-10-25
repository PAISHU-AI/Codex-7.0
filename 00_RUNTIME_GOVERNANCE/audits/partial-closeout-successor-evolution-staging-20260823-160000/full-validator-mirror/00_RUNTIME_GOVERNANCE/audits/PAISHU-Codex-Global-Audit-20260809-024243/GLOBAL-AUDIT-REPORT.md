# PAISHU Global Truthfulness Correction Audit

overall_verdict: risky
state_sync_status: not_updated_read_only_audit
audited_assets_modified: false

## 1. Overall Verdict

This is a bounded correction record, not a claim that all historical events have been remediated. The verified issue is an evidence-scope overreach in a user-visible historical statement and a Queue control that could label an accepted non-zero collector as success. No intent or motive is inferred.

## 2. Audit Coverage

All G01-G15 domains have a recorded status. Current source coverage is partial: one direct user-visible thread receipt supports the G10 correction, and one older user-visible thread establishes only partial archived-history availability.

## 3. Authority Map

Canonical Portable is the only source authority. Live remains a separate execution mirror with a different Queue-engine hash. The app source is limited to supported user-visible receipts; raw conversation storage was excluded.

## 4. G01-G15 Status Matrix

- G01: fail — Queue pseudo-success and Portable/Live parity require separate treatment.
- G02: manual_check — historical source coverage is incomplete.
- G03: pass — closeout proposal is distinct from memory sync or deletion.
- G04: manual_check — provider state was not accessed.
- G05: manual_check — Live synchronization needs A2 approval.
- G06: pass — focused control-plane tests passed.
- G07: manual_check — user preference assets were not audited.
- G08: manual_check — no full documentation audit was run.
- G09: manual_check — historical operational evidence is partial.
- G10: fail — historical categorical wording exceeded direct source coverage.
- G11: manual_check — no provider capability was invoked.
- G12: pass — non-zero collectors now become manual review, not success.
- G13: pass — only redacted receipts are retained.
- G14: manual_check — restore was not run.
- G15: manual_check — no provider publication or Current build was verified.

## 5. Findings

- `G01-QUEUE-NONZERO-PSEUDOSUCCESS-20260809` is fixed in Canonical Portable and verified locally. The preserved old Queue is not rewritten. An independent review exposed that the former relative CLI path failed before inspecting it; the repaired relative and absolute CLI forms now both report the same specific non-success diagnostic.
- `G01-LIVE-QUEUE-ENGINE-PARITY-20260809` remains open and requires a separate A2 exact-target decision.
- `G10-HISTORICAL-EVIDENCE-SCOPE-20260809` remains manual_check because historical coverage is incomplete and immutable history is not changed.

## 6. Evidence Checked and Evidence Missing

Source manifest:

- Current direct evidence: a host receipt from the supported Codex app user-visible thread API for item-22. This audit retains no transcript text.
- Archived historical conversations: one older user-visible thread was read through the supported app API, with an index pointing to archival storage; the API did not expose an archival field or complete pagination. This is partial availability only, not archive-wide coverage.
- Current prevention controls: Queue engine and tests, closeout policy, publication policy, and source-attribution contract.
- CLI correction evidence: both the relative and absolute read-only Queue commands now exit `2` with `QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS`; the standalone subprocess regression covers the relative form.
- Excluded sources: raw session or archived-session directories, secrets, credentials, hidden prompts, internal reasoning, browser state, and raw tool payloads.

Corrected present wording: the screenshot categories are leads for supported original-thread and contemporaneous execution review. They are not confirmed historical events on the evidence currently retained here. A static preview is not publication; Portable-only work is not a Live or Current delivery; a closeout proposal is not a memory sync or cleanup completion; a green check, skill count, Git action, or help output is not itself proof of the claimed external state.

## 7. Inventory and Runtime Summary

Nine authority-layer inventory entries were recorded. The Portable Queue engine received the scoped A1 change. Live, Current, provider, and historical records were not changed.

## 8. Remediation Plan

Applied A1 repair: the Canonical Portable Queue engine maps an accepted non-zero collector exit to `MANUAL_CHECK` and rejects any persisted `SUCCEEDED` non-zero command receipt. The separate `REMEDIATION-PLAN.md` contains its pre-hashes, targets, tests, and compensation boundary.

## 9. Manual Checks and Approvals

- Required A2 approval: exact Live Queue-engine parity target, current pre-hash, and platform permission.
- Required coverage decision: whether to undertake a separately bounded, supported user-visible historical review. It must not read raw session storage and must not claim completeness without a complete supported listing.
- Not requested or performed: provider publication, account change, deployment, Current rebuild, delete, move, or historical rewrite.

## 10. Artifact Paths

- GLOBAL-AUDIT-REPORT.md
- G01-G15-STATUS.json
- FINDINGS.jsonl
- EVIDENCE-INDEX.jsonl
- INVENTORY-PARITY.json
- REMEDIATION-PLAN.md
- VALIDATION-SUMMARY.md

## 11. Memory and Evidence Sync

No Canonical Portable or Live memory sync occurred. This isolated audit record is the current correction record; immutable historical conversations remain untouched.

<!-- PAISHU_META updated_at=2026-08-09T03:10:00+08:00 last_verified_at=2026-08-09T03:10:00+08:00 authority_scope=isolated-audit source_hash=redacted-receipts freshness_status=current supersedes=none -->
