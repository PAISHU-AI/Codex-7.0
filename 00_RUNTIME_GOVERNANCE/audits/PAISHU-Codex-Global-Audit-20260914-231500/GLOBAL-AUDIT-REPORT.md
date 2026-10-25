# PAISHU Global Audit

overall_verdict: risky

state_sync_status: not_updated_read_only_audit

audited_assets_modified: false

## 1. Overall Verdict

The exact registry repair is successful; release remains blocked on one Portable runtime-manifest evidence rebind and one separate Live1 mirror.

## 2. Audit Coverage

G01-G15 source post-audit coverage is 15/15; two domains fail and six remain manual_check.

## 3. Authority Map

Canonical Portable remains the sole runtime source; runtime-manifest evidence is stale, Live registry is pre-repair, and Current is withheld.

## 4. G01-G15 Status Matrix

- G01: fail

- G02: pass

- G03: pass

- G04: manual_check

- G05: pass

- G06: fail

- G07: pass

- G08: manual_check

- G09: manual_check

- G10: pass

- G11: manual_check

- G12: pass

- G13: pass

- G14: manual_check

- G15: manual_check

## 5. Findings

Three Findings cover the exact Portable runtime-manifest rebind, exact Live1 registry mirror, and report-only G09 drift.

## 6. Evidence Checked and Evidence Missing

Current source, Queue, routing, manifest, project-memory, and privacy evidence was re-observed; fresh Live discovery remains downstream of Live1.

## 7. Inventory and Runtime Summary

Nine authority layers are inventoried; Portable evidence and Live parity remain intentionally incomplete.

## 8. Remediation Plan

Stop at a new exact-target plan boundary: Portable runtime-manifest first, then Live1 registry under separate A2 authority.

## 9. Manual Checks and Approvals

No Portable promotion, Live synchronization, Current rebuild, provider action, permission change, memory write, or deletion is authorized.

## 10. Artifact Paths

- GLOBAL-AUDIT-REPORT.md

- G01-G15-STATUS.json

- FINDINGS.jsonl

- EVIDENCE-INDEX.jsonl

- INVENTORY-PARITY.json

- REMEDIATION-PLAN.md

- VALIDATION-SUMMARY.md

## 11. Memory and Evidence Sync

Audit evidence is isolated; memory_sync_status: not_updated_read_only_audit.
