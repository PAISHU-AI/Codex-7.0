# PAISHU Global Audit

overall_verdict: risky

state_sync_status: not_updated_read_only_audit

audited_assets_modified: false

## 1. Overall Verdict

One exact Portable manifest A1 repair is ready; exact-two Live remains a separate A2 gate.

## 2. Audit Coverage

G01-G15 fresh audit coverage is 15/15; two domains fail and six remain manual_check.

## 3. Authority Map

Canonical Portable remains source authority; Live and Current remain unchanged.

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

Three Findings cover Portable manifest A1, exact-two Live A2, and report-only G09.

## 6. Evidence Checked and Evidence Missing

Static and Queue-bound evidence is current; real tokenizer, dependency closure, and fresh-session shadow remain missing.

## 7. Inventory and Runtime Summary

Nine authority layers are inventoried; source activation and delivery parity remain intentionally incomplete.

## 8. Remediation Plan

Apply only the one Portable manifest target, verify source, then stop at the exact-two Live A2 approval gate.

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
