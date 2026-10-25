# G01-G15 Audit And Remediation Contract

`AUDIT` is evidence-only. `REMEDIATE` starts from a completed current audit,
applies only an authorized plan, and reruns all affected gates.

## Evidence-Only Hard Boundary

The first audit phase is governed by these invariant flags:

```text
AUDITED_ASSETS_READ_ONLY=true
AUDIT_ARTIFACT_WRITE=ISOLATED_OUTPUT_ONLY
REMEDIATION_FORBIDDEN_UNTIL_AUTHORIZED=true
NETWORK_SCANNER_FORBIDDEN=true
SOURCE_UPLOAD_FORBIDDEN=true
SECRET_DISCLOSURE_FORBIDDEN=true
```

During `EVIDENCE_ONLY`, do not run `final_release_check`, package/build commands,
Portable-to-Live sync, restore/apply, cleanup, formatters, migrations, registry
repair, App-state repair, or any other command that can mutate audited assets or
state. Audit artifacts may be written only to a new isolated approved output. Do
not run a network scanner, upload source/evidence, disclose secret values, or treat
an apparently harmless validation command as read-only without checking its write
behavior first.

| Domain | Required coverage |
|---|---|
| G01 Runtime and Paths | CODEX_HOME, project, Portable, Live, package, registry, symlinks, permissions, path drift. |
| G02 System Prompts | active prompt contract, version alignment, stale prompt references, hidden/preserved boundaries. |
| G03 Rules and AGENTS | precedence, discoverability, conflicts, stale rules, project/global scope. |
| G04 Roles and Display | role mesh, display identity source, minimal activation, version consistency. |
| G05 Skills Lifecycle | source, validation, ownership, overlap, explicit/implicit policy, install/discovery/retirement. |
| G06 Routing | sole active route, passive indexes, trigger conflicts, owner ambiguity, fallback behavior. |
| G07 User Preferences | authority source, consistency, privacy, portability, conflicting preferences. |
| G08 Global Memory | current/live/portable authority, durability, secret policy, parity, stale claims. |
| G09 Project Memory | `.ai_project.md`, L0-L3 sync, owners, read-when, update trigger, validation. |
| G10 Evidence / KG / Knowledge | current evidence, invalidation, KG consistency, knowledge gates, retrieval proof. |
| G11 Plugins / MCP / Apps / Tools | installed/available/enabled/visible/invocable/executable/E2E states, auth gaps. |
| G12 Automation and Scripts | ownership, dry-run, idempotency, failure behavior, schedulers, reproducibility. |
| G13 Security and Privacy | secrets, tokens, permissions, prompt injection, private data, export and archive boundaries. |
| G14 Install / Migration / Recovery | personal and colleague profiles, restore dry-run, reauth, current-only lifecycle. |
| G15 Sync and Deliverability | Portable/Live/package parity, hashes, freshness, discoverability, restart and delivery proof. |

## Evidence Rules

Every audit scores all ten maturity dimensions independently:

`authority_resolved`, `discoverable`, `loadable`, `routable`, `invocable`,
`executable`, `verifiable`, `reproducible`, `deliverable`, and `governed`.
Never collapse existence, installation, enablement, Runtime visibility, routing,
invocation, execution, or end-to-end delivery into one status.

All Skills, prompts, rules, roles, routes, Plugins, scripts, and knowledge assets
require 100% inventory and static validation. Dynamic validation is risk-tiered:

1. safe deterministic local read-only capabilities receive a success and reasonable
   failure-path smoke test;
2. credential-dependent capabilities receive only non-sensitive health/config
   checks and otherwise `manual_check`;
3. external-side-effect, destructive, broad-trigger, authentication, permission,
   and remote capabilities receive static/dry-run review only;
4. missing or protected evidence becomes `manual_check` or `unavailable`, never
   `pass`.

Continue all safe domains after any individual failure. Evidence records include
timestamp, source, SHA-256 when applicable, command, exit code, side-effect class,
and a redacted summary. `EV-GLOBAL-QUEUE` is the sole recorded-command replay
exception: its fixed six-token `task_queue.py validate-queue` command must bind
an absolute canonical non-symlink interpreter, Portable engine, and Queue path.
The interpreter must equal the canonical path of the validator's active
`sys.executable`; a literal `python3`, PATH lookup, symlink, or alternate Python
is invalid. The exact recorded argv replays read-only without a shell, matches
the recorded Queue SHA-256, and reproduces Exit Code `0`. Every other
recorded command remains non-executing evidence. Finding records additionally require an evidenced
`root_cause` or the literal value `unknown`.

The domain matrix contains exactly `G01` through `G15`. Allowed status values are
`pass`, `fail`, `not_applicable`, `manual_check`, `unavailable`, and
`out_of_scope`. Every status except pass/fail needs a reason. A pass needs current
observable evidence; directory presence alone is insufficient.

Findings require stable ID, domain, severity, status, scope, redacted evidence,
risk, root cause, recommended fix, action classification, owner, and verification. Keep
evidence summaries small; do not embed raw logs, protected prompts, credentials, or
private tool payloads.

## Required Audit Deliverable

Write only to a new isolated approved audit directory and generate exactly the
required seven contract files:

1. `GLOBAL-AUDIT-REPORT.md`
2. `G01-G15-STATUS.json`
3. `FINDINGS.jsonl`
4. `EVIDENCE-INDEX.jsonl`
5. `INVENTORY-PARITY.json`
6. `REMEDIATION-PLAN.md`
7. `VALIDATION-SUMMARY.md`

Run `scripts/validate_audit_artifacts.py --directory <absolute-audit-directory>`
before claiming completion. The machine gate requires G01-G15 15/15, all ten
maturity dimensions, nine separated authority layers, 100% static inventory,
fully accounted safe-runtime coverage, cross-referenced evidence, parseable
JSON/JSONL, the fixed report order, absence of secret/raw-session content, and
`memory_sync_status: not_updated_read_only_audit`.

The total verdict is `blocked` when an open blocker exists; `risky` when a domain
fails or an open high/medium finding remains; at most `launchable` when applicable
Runtime behavior remains manual/unavailable; and `strong` only when every
applicable domain passes. Audit failure does not mean coverage failure if all
fifteen domains have current evidence-backed statuses.

## Remediation Rules

1. Reproduce or re-observe each finding and bind a plan to exact targets and hashes.
2. Classify `auto_fix_safe`, `approval_required`, `manual_only`, or
   `accepted_risk` without weakening A3/A4 requirements.
3. Change canonical Portable before Live; preserve unrelated user work.
4. Do not move flat Live Skill folders unless nested discovery is independently
   proven and approved.
5. Do not change protected App state, credentials, permissions, remote resources,
   or provider state without target-bound approval and current platform permission.
6. Rerun the failed gate, affected tests, Portable/Live parity, registry discovery,
   and all applicable domains.
7. Current-only cleanup occurs only after verified replacement; active transaction
   recovery material is temporary.

A package is not current merely because a ZIP or checksum exists. G15 needs
content, freshness, profile, restore, registry, and deliverability evidence.

## Audit Artifact Machine Gate

Every completed evidence-only audit writes one new non-symlink directory named
`PAISHU-Codex-Global-Audit-YYYYMMDD-HHmmss`. It contains exactly these seven
regular UTF-8 files and no additional files or directories:

1. `GLOBAL-AUDIT-REPORT.md`
2. `G01-G15-STATUS.json`
3. `FINDINGS.jsonl`
4. `EVIDENCE-INDEX.jsonl`
5. `INVENTORY-PARITY.json`
6. `REMEDIATION-PLAN.md`
7. `VALIDATION-SUMMARY.md`

Validate the directory without executing evidence commands or modifying any file:

```bash
python3 -B scripts/validate_audit_artifacts.py \
  --directory "/absolute/path/PAISHU-Codex-Global-Audit-YYYYMMDD-HHmmss"
```

The gate is fail-closed. It rejects malformed JSON/JSONL, duplicate JSON keys,
blank JSONL rows, symlinks, extra or missing artifacts, secret-like values, raw
session sources/content, mutating or network audit commands, cross-file reference
drift, and any claim that audited state was updated.

### Status Contract

`G01-G15-STATUS.json` uses schema `paishu-global-audit/status-v1`, timezone
`Asia/Shanghai`, phase `EVIDENCE_ONLY`, and these immutable values:

```text
mutation_policy=AUDITED_ASSETS_READ_ONLY
artifact_write=ISOLATED_OUTPUT_ONLY
remediation=FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED
audited_assets_modified=false
state_sync_status=not_updated_read_only_audit
```

It contains:

- exactly 15 unique domain rows, `G01` through `G15`;
- exactly ten maturity rows: `authority_resolved`, `discoverable`, `loadable`,
  `routable`, `invocable`, `executable`, `verifiable`, `reproducible`,
  `deliverable`, and `governed`;
- exactly nine authority rows: `project`, `canonical_portable`, `live_runtime`,
  `system`, `plugin`, `overlay`, `package`, `registry`, and `app`;
- `g01_g15` coverage of `15/15` and `100` percent;
- Static Inventory totals where inventoried and statically validated assets both
  equal total assets and coverage is `100` percent;
- Safe Runtime totals where `tested + manual_check + unavailable == total` and
  coverage is `100` percent.

Every domain and maturity row carries a current summary and Evidence IDs. Status
values are the six values in this contract. Non-pass/non-fail rows require a
reason. Authority rows carry an authority description, location, evidence, and
one state: `current`, `stale`, `drift`, `missing`, or `ambiguous`.

### Evidence, Findings, And Inventory

Every `EVIDENCE-INDEX.jsonl` row contains a unique ID, `G01-G15` or `GLOBAL`
domain, Asia/Shanghai timestamp, source, SHA-256 or an explicit
`not_applicable`/`unavailable`, recorded command, Exit Code, command class, and a
short redacted summary. It must explicitly declare both
`sensitive_data_included: false` and `raw_session_content_included: false`.
Commands are records only except for the fixed `EV-GLOBAL-QUEUE` replay above;
the gate never executes any other recorded command. A command classified
`read_only` needs an integer Exit Code. An unexecuted manual/unavailable check
uses `command: not_run`, a null Exit Code, and a reason.

Each `FINDINGS.jsonl` row contains the complete Finding contract, including
`root_cause`, `owner`, `action_class`, and `severity`. `evidence` is a non-empty
list of IDs from `EVIDENCE-INDEX.jsonl`. Rows are ordered blocker, high, medium,
then low. A failed G-domain must have a Finding.

`INVENTORY-PARITY.json` uses schema `paishu-global-audit/inventory-v1`. It lists
every inventoried asset with a unique ID, one of the nine authority layers,
type, locator, state, terminal static-validation result, and Evidence IDs. Its
nine layer counts must derive exactly from the asset rows. Its asset count must
match the Status Static Inventory total; summaries without item-level inventory
cannot claim `100%` coverage.

### Verdict And Markdown Consistency

The only verdicts are `blocked`, `risky`, `launchable`, and `strong`:

- any open blocker requires `blocked`;
- a failed domain or open high Finding caps the result at `risky`;
- critical Runtime `manual_check` or `unavailable` evidence caps the result at
  `launchable`;
- `strong` requires every applicable domain to pass, all safe Runtime checks to
  be tested, and no open/manual-check Finding.

`GLOBAL-AUDIT-REPORT.md` follows the eleven-section order from the owner audit
contract and includes all seven artifact paths. `REMEDIATION-PLAN.md` declares
`not_executed_read_only_audit` and names every active Finding without applying
it. `VALIDATION-SUMMARY.md` repeats the verdict and exact coverage counts, reports
strict JSON/JSONL parsing as passed, and repeats
`not_updated_read_only_audit`. All three Markdown files declare
`audited_assets_modified: false`.
