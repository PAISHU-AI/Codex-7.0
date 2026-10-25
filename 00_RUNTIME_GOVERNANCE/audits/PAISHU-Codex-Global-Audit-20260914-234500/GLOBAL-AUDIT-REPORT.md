# PAISHU Global Audit

overall_verdict: risky

state_sync_status: not_updated_read_only_audit

audited_assets_modified: false

## 1. Overall Verdict

The bounded V7 Portable and exact-two Live repairs pass; Current remains intentionally withheld behind fresh discovery, v4 settlement, and exact-six A2.

## 2. Audit Coverage

G01-G15 post-remediation evidence coverage is 15/15; five domains remain manual_check.

## 3. Authority Map

Canonical Portable remains the sole runtime source; Live mirrors match the repaired registry and runtime manifest, while Current remains unchanged.

## 4. G01-G15 Status Matrix

- G01: pass

- G02: pass

- G03: pass

- G04: pass

- G05: pass

- G06: pass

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

One report-only G09 Finding remains; repaired G01 and G06 Findings are closed by current evidence.

## 6. Evidence Checked and Evidence Missing

Runtime-manifest, routing, source-only audit, exact14, knowledge, privacy, and Queue evidence are current; fresh registry discovery and v4 settlement remain downstream.

## 7. Inventory and Runtime Summary

Nine authority layers are inventoried; Canonical Portable and Live runtime are current, while Current delivery parity remains pending.

## 8. Remediation Plan

Preserve G09 as report-only, complete fresh registry discovery and read-only v4 settlement, then stop at the exact-six Current A2 gate.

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
