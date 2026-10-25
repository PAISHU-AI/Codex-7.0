# Fresh pre-audit remediation plan

phase: EVIDENCE_ONLY
execution_status: not_executed_read_only_audit
audited_assets_modified: false

## G01-CEO-INTEGRITY-REGRESSION

Repair only frozen exact source targets; rerun failed tests and complete integrity validator.
Action: auto_fix_safe; owner: ceo-runtime-asset-governance; evidence: EV-FRESH-CEO-INTEGRITY

## G14-SOURCE-MANIFEST-DERIVATION

Reconcile the governed source-derivation contract then independently rebuild only authorized derivative manifest.
Action: approval_required; owner: rule-governor; evidence: EV-FRESH-restore-dry-run

## G15-CURRENT-PACKAGE-FRESHNESS

After accepted sources/Live/discovery and settlement, bind exactsix Current targets/A2/platform gate and rebuild once.
Action: approval_required; owner: runtime-owner; evidence: EV-FRESH-package-freshness

## G03-LEGACY-V7-CHECKER-DRIFT

Review exact checker semantics against CanonicalV7 and preserve meaningful negative/failure checks.
Action: auto_fix_safe; owner: rule-governor; evidence: EV-FRESH-project-rules, EV-FRESH-runtime-routing

## G06-LEGACY-SKILL-REF-EXTRACTION

Freeze minimal extractor correction and real positive/negative regressions; rerun native route check.
Action: auto_fix_safe; owner: rule-governor; evidence: EV-FRESH-skill-routes

## G07-LEGACY-BOOTSTRAP-CHECK

Update only governed checker to exact current compact/progressive contract, never waive mandatory paths or sensitive-read exclusions.
Action: auto_fix_safe; owner: rule-governor; evidence: EV-FRESH-memory-system

## G08-HOST-MEMORY-REPORT-ONLY

Retain current divergence report and supported-platform boundary; do not bulkcopy/overwrite.
Action: manual_only; owner: manual-user-action; evidence: EV-QUEUE-OBSERVATION

## G11-PROVIDER-E2E-MANUAL

Use scoped current safe probes or preserve manual_check until exact provider action authorization.
Action: manual_only; owner: manual-user-action; evidence: EV-FRESH-TOOLS

## G15-LICENSE-DISTRIBUTION-BOUNDARY

Bind distribution surface/recipients/payload to verified rights and preserve attribution; unresolved assets remain excluded/manual.
Action: manual_only; owner: rule-governor; evidence: EV-FRESH-LICENSE
