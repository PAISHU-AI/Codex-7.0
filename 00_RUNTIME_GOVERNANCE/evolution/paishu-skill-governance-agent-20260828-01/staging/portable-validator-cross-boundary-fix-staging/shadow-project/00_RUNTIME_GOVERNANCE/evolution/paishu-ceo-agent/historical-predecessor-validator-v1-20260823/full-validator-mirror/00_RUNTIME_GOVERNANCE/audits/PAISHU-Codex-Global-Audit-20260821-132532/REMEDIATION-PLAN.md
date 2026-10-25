# Remediation Plan
phase: EVIDENCE_ONLY
execution_status: not_executed_read_only_audit
audited_assets_modified: false
Active Findings:
- G01-LIVE-RUNTIME-PARITY-DRIFT: Re-audit and bind only the observed Portable/Live parity targets.
- G01-MANIFEST-RUNTIME-VERSION-DRIFT: Update the stale Manifest Runtime sentence and add focused consistency coverage.
- G08-DURABLE-MEMORY-PARITY: Bind reviewed memory paths, promote only approved Live-only candidates, then mirror Portable to Live.
- G09-PROJECT-EVIDENCE-HASH-MISMATCH: Append current replacement evidence and invalidations after planned document edits.
- G10-EVIDENCE-SOURCE-HASH-DRIFT: Refresh only the five stale evidence bindings; keep vector retrieval manual.
- G12-ISOLATED-IMPORT-ORDER-DEPENDENCY: Repair the isolated scripts import path and rerun isolated plus full gates.
- G15-CURRENT-PACKAGE-FRESHNESS: After parity and fresh discovery, bind and rebuild only the Current package targets.
