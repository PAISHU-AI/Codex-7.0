phase: EVIDENCE_ONLY
execution_status: not_executed_read_only_audit
audited_assets_modified: false

# Fresh Remediation Plan

1. G06-ROUTING-BLOCKED-FALSE-REF
   - A3: change only canonical Portable routing-core.md wording from `returns `blocked`` to `returns status=blocked`.
   - A4: mirror only the corrected routing-core.md to Live.
   - Verify route audit, memory-system audit, byte parity, and Agent routing regressions.

2. G08-DURABLE-MEMORY-WRITEBACK
   - A4: use the plan-bound durable-memory executor for the six exact absent Live targets.
   - Verify 118/118 parity, privacy, and an already-applied preview.

3. G15-CURRENT-SOURCE-FRESHNESS
   - Do not create a dynamic mutation surface.
   - Use the fixed VERIFY build task after remediation, post-audit, fresh-session, project record, manifest, and closeout state are stable.

G14 remains verification-only because the current restore dry-run passes.
