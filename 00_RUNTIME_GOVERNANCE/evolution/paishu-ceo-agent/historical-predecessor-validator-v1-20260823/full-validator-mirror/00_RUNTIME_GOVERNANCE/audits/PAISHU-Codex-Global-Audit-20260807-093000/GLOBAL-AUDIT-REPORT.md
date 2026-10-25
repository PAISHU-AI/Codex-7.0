# PAISHU Codex Global Audit 20260807 FDE Live and Current
overall_verdict: risky
state_sync_status: not_updated_read_only_audit
audited_assets_modified: false

## Overall Verdict
Risky: G01-G15 current coverage is complete. Portable FDE is valid, but Live FDE is absent, six Live-only memory notes block settlement and restore readiness, and the Current exact-target contract conflicts with the builder write surface.

## Audit Coverage
G01 G02 G03 G04 G05 G06 G07 G08 G09 G10 G11 G12 G13 G14 G15 are covered at 15/15.

## Authority Map
Project, canonical_portable, live_runtime, system, plugin, overlay, package, registry, and app layers were inventoried.

## G01-G15 Status Matrix
- G01: pass - prompt and runtime-contract evidence passed.
- G02: pass - runtime version evidence passed.
- G03: manual_check - project metadata and evidence freshness need separate review.
- G04: pass - role and routing evidence passed.
- G05: pass - Skill governance collectors passed.
- G06: manual_check - Portable FDE validates, but Live FDE is absent.
- G07: manual_check - preference lifecycle drift is outside scope.
- G08: manual_check - six durable-memory notes are Live-only.
- G09: manual_check - project evidence records have current integrity findings.
- G10: pass - knowledge governance collector passed.
- G11: manual_check - provider and fresh-session FDE checks were not run.
- G12: pass - automation entrypoints were inspected read-only.
- G13: manual_check - independent privacy evidence retains Runtime and memory drift.
- G14: manual_check - restore_dry_run_ready=0.
- G15: manual_check - Current is stale and exact target coverage is inconsistent.

## Findings
- G06-FDE-LIVE-MIRROR-MISSING-20260807: high open approval_required.
- G08-DURABLE-MEMORY-LIVE-ONLY-20260807: high manual_check.
- G14-RESTORE-NOT-READY-20260807: high manual_check.
- G15-CURRENT-PACKAGE-AND-TARGET-CONTRACT-STALE-20260807: high manual_check.
- G03-PROJECT-EVIDENCE-FRESHNESS-20260807: medium manual_check.
- G07-PREFERENCE-LIFECYCLE-DRIFT-20260807: medium manual_check.
- G11-PROVIDER-AND-FRESH-DISCOVERY-MANUAL-20260807: medium manual_check.

## Evidence Checked and Evidence Missing
Current Queue collectors, direct FDE validation, Runtime parity, restore dry-run, and Current freshness were checked. Provider actions and fresh-session FDE discovery were intentionally not run.

## Inventory and Runtime Summary
Static inventory coverage is 100%. Portable/Live Skills are 310/310, Custom Agents are 16/15, Agent Skills are 11/11, and durable memory files are 240/246. Only FDE is missing from Live Custom Agents; six memory notes are Live-only.

## Remediation Plan
See REMEDIATION-PLAN.md. Only the exact FDE Portable-to-Live mirror is a mutable candidate in this transaction. Current, memory, project evidence, provider actions, and cleanup remain blocked or manual.

## Manual Checks and Approvals
The FDE Live mirror requires its immutable A2 phase slice plus host/platform permission. Current cannot be claimed under the current target contract. Memory union, restore readiness, project-evidence repair, and provider checks require separate bounded work.

## Artifact Paths
- GLOBAL-AUDIT-REPORT.md
- G01-G15-STATUS.json
- FINDINGS.jsonl
- EVIDENCE-INDEX.jsonl
- INVENTORY-PARITY.json
- REMEDIATION-PLAN.md
- VALIDATION-SUMMARY.md

## Memory and Evidence Sync
No Portable mutation, Live mirror, memory sync, Current rebuild, cleanup, provider action, or deletion was performed during this evidence-only audit.
