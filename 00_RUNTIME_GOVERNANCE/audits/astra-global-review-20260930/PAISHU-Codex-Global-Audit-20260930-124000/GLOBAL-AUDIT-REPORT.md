# PAISHU Global Audit

审查状态：partial；verdict: risky。此为当前只读审查与 Sol 修复交接，不是完成的全局 Queue AUDIT。

overall_verdict: risky
state_sync_status: not_updated_read_only_audit
audited_assets_modified: false

## 1. Overall Verdict

12 registered checks plus registry/catalog and 129 Queue validations were run. No audited source or Queue changed.

## 2. Audit Coverage

G01-G15 has 15/15 disposition coverage. The bounded inventory now records 393 item-level assets with completed metadata/location checks: 367 structural pass and 26 manual_check. static_inventory_coverage=100% refers only to these explicit terminally reviewed records. Complete scripts/Plugins/Apps/knowledge-universe enumeration and runtime execution remain manual_check; this is not 100% global coverage.

## 3. Authority Map

Portable source, Live execution mirror, Current derivative and Host-managed memory remain separate.

## 4. G01-G15 Status Matrix

| Domain | Status | Evidence |
|---|---|---|
| G01 | manual_check | Paths resolve; source/mirrors valid except Host memory; Queue conflict unresolved. |
| G02 | pass | V7.0.0 runtime version contract passes. |
| G03 | manual_check | Authority and source contracts read; historical docs remain, no full semantic rule-conflict proof. |
| G04 | pass | 16 role display contract passes. |
| G05 | manual_check | 338 frontmatters/tiers and lifecycle pass; full dynamic execution is not proved. |
| G06 | pass | Registered routing controls pass; inherited full-history support failure is a dispatch configuration incident, not grounds to weaken rules. |
| G07 | manual_check | Fixed bootstrap loaded; preference content parity passes, native title UI proof remains absent. |
| G08 | manual_check | Host memory observe-only; 226 differences. |
| G09 | fail | 88 evidence errors: 67 mismatches,9 missing active sources,12 missing invalidation references. |
| G10 | manual_check | 854 metadata rows and80 markdown-first assets pass; vector runtime not checked. |
| G11 | manual_check | Current exposed tools known; provider auth/E2E and fresh-session discovery not run. |
| G12 | manual_check | Two valid RUNNING ledgers remain; no new/parallel queue created. |
| G13 | fail | Auditor path containment defect reproduced using harmless temp fixture; content scanner reported zero sensitive hits, not a comprehensive security certification. |
| G14 | manual_check | Installer source inspected through package checks; no restore/apply run in evidence-only phase. |
| G15 | fail | Current checksum/layout passes but content freshness fails. |

## 5. Findings

- G13-EVIDENCE-PATH-ESCAPE (high): Project evidence auditor accepts ../ source and absolute invalidation references.
- G12-QUEUE-COORDINATION-CONFLICT (high): Two valid RUNNING ledgers overlap a newer completed audit.
- G09-EVIDENCE-STALE (medium): Project evidence audit has 67 hash mismatches and 9 missing active sources.
- G09-RETIRED-REFERENCES (medium): 12 invalidation references are missing; 11 concern retired GPT-Image-2 names and one removed FIDELITY_AUDIT.json.
- G15-CURRENT-PACKAGE-FRESHNESS (medium): Current checksum/layout pass but Portable-to-ZIP has 64 missing,58 extra,53 changed; whole source comparison 2291 missing,58 extra,284 changed.
- G08-HOST-MEMORY-DIVERGENCE (medium): Portable memory 325 files vs Host 174; current parity has 226 differences (previous audit 221). Skills/18 Agents/11 adapters have zero drift.
- G11-RUNTIME-PROOF-GAPS (low): Provider auth/E2E and fresh-session discovery not proved by this static audit; vector projection status not_checked.

## 6. Evidence Checked and Evidence Missing

Checks and exact hashes are in parent CHECK-RECEIPTS*.json and QUEUE-CANDIDATES.json. Missing: full dynamic E2E, vector health, restore, fresh-session discovery, canonical Queue closeout.

## 7. Inventory and Runtime Summary

Portable/Live Skills 338/338, custom Agents18/18, adapters11/11 with zero drift; memories325/174 with226 differences. Knowledge854 metadata; new-contract80 assets/859 sources/1956 documents.

## 8. Remediation Plan

Use REMEDIATION-PLAN.md and parent EXACT-TARGET-PREHASHES.json.

## 9. Manual Checks and Approvals

Project source repairs can be staged with exact targets; Portable promotion, Live, Current, deletion and Host memory stay separate. Two valid active Queues require coordinator resolution before global Queue mutation.

## 10. Artifact Paths

/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/astra-global-review-20260930/PAISHU-Codex-Global-Audit-20260930-124000/GLOBAL-AUDIT-REPORT.md
/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/astra-global-review-20260930/PAISHU-Codex-Global-Audit-20260930-124000/G01-G15-STATUS.json
/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/astra-global-review-20260930/PAISHU-Codex-Global-Audit-20260930-124000/FINDINGS.jsonl
/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/astra-global-review-20260930/PAISHU-Codex-Global-Audit-20260930-124000/EVIDENCE-INDEX.jsonl
/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/astra-global-review-20260930/PAISHU-Codex-Global-Audit-20260930-124000/INVENTORY-PARITY.json
/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/astra-global-review-20260930/PAISHU-Codex-Global-Audit-20260930-124000/REMEDIATION-PLAN.md
/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/astra-global-review-20260930/PAISHU-Codex-Global-Audit-20260930-124000/VALIDATION-SUMMARY.md

## 11. Memory and Evidence Sync

memory_sync_status: not_updated_read_only_audit
Queue fingerprint/repetition/closeout not advanced because compatible active lineage selection is unresolved. No memory proposal or installation performed.


Artifact-repair scope: original Astra observation snapshot retained. Later authorized code, ledger and INDEX remediation is separate and recorded by Sol; original audited_assets_modified=false describes the Astra evidence-only phase, not a claim that later repairs never wrote source. Strict format pass never grants Queue acceptance, runtime release or A2 permission.
