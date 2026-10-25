# Global Audit Generator AUDIT Target Debug Report — 2026-07-23

## Read When

When a PAISHU CEO `GLOBAL_CONTROL_PLANE` AUDIT run stalls at
`AUDIT-GENERATE-ARTIFACTS`, reports `queue is not a REMEDIATE target`, or a
completed AUDIT Queue validates under one Python executable but fails under
another with successful command argv drift.

## Owner

Debugger + Rule Governor + Project assistant.

## Update Trigger

`generate_audit_artifacts.py`, `task_queue.py` command evidence validation,
`executable-task-catalog.json` AUDIT/REMEDIATE applicability, or the
G01-G15 seven-artifact generation contract changes.

## Validation

Run the focused generator test, Queue test, CEO Agent validator, portable runtime
audit, and a fresh read-only `GLOBAL_CONTROL_PLANE/AUDIT` Queue before using the
result as current G01-G15 evidence.

## Symptoms and Reproduction

- The latest historical read-only AUDIT artifacts at
  `00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260723-040612`
  structurally validated, but their verdict was `blocked` with five findings.
- The bound Queue
  `00_RUNTIME_GOVERNANCE/queues/queue-20260723-040612-global-readonly-audit.json`
  validated when loaded with its recorded Homebrew Python 3.14 interpreter, but
  `python3` on the current shell resolved to Anaconda Python 3.12 and produced a
  successful command argv drift for `AUDIT-COMMERCIAL-CONTENT`.
- `generate_audit_artifacts.py` refused a pure `target_mode=AUDIT` Queue because
  `artifact_context()` required `target_mode=REMEDIATE`, while the catalog
  declares `AUDIT-GENERATE-ARTIFACTS` as applying to both `AUDIT` and
  `REMEDIATE`.

## Root Cause

Two independent problems were conflated:

- Historical successful command evidence stores exact argv, including the Python
  executable that ran that Queue. Revalidating old command evidence under a
  different active interpreter can produce argv drift even when the old ledger
  itself is still internally valid under its original executable.
- The artifact generator's target-mode guard was narrower than the catalog. It
  allowed post-audit generation inside REMEDIATE flows but rejected the initial
  AUDIT artifact-generation stage that the catalog and control-plane contract
  require.

Only `EV-GLOBAL-QUEUE` is a recorded-command replay exception in the G01-G15
audit contract. Other command evidence remains non-executing evidence, so the
safe fix is to restore catalog-consistent AUDIT generation rather than mutate or
replay a historical completed Queue.

## Fix

- `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/generate_audit_artifacts.py`
  now accepts `target_mode` values `AUDIT` and `REMEDIATE` when the current
  stage is `AUDIT`.
- The same generator still requires `target_mode=REMEDIATE` for the
  `VERIFY-POST-AUDIT-GENERATE-ARTIFACTS` path.
- `portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_generate_audit_artifacts.py`
  now includes an AUDIT-target fixture that reaches
  `AUDIT-GENERATE-ARTIFACTS`, preflights successfully, generates the initial
  seven-artifact set, and passes the strict artifact validator.
- The two changed CEO Agent resource files were mirrored byte-for-byte from
  canonical Portable to the Live execution mirror.

## Current Evidence

Focused validation after the fix:

- `python3 portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_generate_audit_artifacts.py`
  passed 6/6 tests.
- `python3 portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py`
  passed 44/44 tests.
- `python3 scripts/validate_paishu_ceo_agent.py` passed with
  `live_resource_parity=true`.
- `python3 scripts/audit_portable_runtime.py` passed with no Portable/Live diffs.

Fresh read-only AUDIT after the fix:

- Queue:
  `00_RUNTIME_GOVERNANCE/queues/queue-20260723-053514-global-readonly-audit-rerun.json`
- Audit directory:
  `00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260723-053514`
- Queue validator: `ok=true`, `state=COMPLETE`, `revision=102`.
- Artifact validator: `ok=true`, seven artifacts, 15 domains, zero errors.
- Overall verdict: `launchable`.
- G01-G15 counts: `pass=10`, `fail=0`, `manual_check=5`, `unavailable=0`.
- Formal findings: `FINDINGS.jsonl` is empty.

## Next Boundary

The system is no longer blocked at G01 artifact generation. Moving from
`launchable` to `strong` requires a separate plan-bound remediation/verification
boundary for the remaining collector signals:

- `G07` and `G08`: `AUDIT-GLOBAL-MEMORY`
- `G09`: `AUDIT-PROJECT-MEMORY`
- `G14` and `G15`: `AUDIT-PACKAGE-FRESHNESS`

Do not treat this debug report as REMEDIATE/VERIFY authority, Live sync
authority, Current rebuild authority, or package release acceptance.
