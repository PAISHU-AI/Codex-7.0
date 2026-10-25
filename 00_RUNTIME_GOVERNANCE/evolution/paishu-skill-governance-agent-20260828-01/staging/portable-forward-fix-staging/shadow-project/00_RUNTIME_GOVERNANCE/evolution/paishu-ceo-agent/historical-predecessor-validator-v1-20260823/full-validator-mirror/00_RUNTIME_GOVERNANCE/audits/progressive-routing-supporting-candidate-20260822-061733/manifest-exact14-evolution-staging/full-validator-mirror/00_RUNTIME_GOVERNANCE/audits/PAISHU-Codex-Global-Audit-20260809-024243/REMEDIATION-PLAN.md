# Remediation Plan

phase: EVIDENCE_ONLY
execution_status: not_executed_read_only_audit
repair_execution_status: applied_a1_portable_only
audited_assets_modified: false

The required evidence-only markers describe creation of this isolated audit record only. The separately authorized A1 Queue-engine correction is recorded below; it did not alter a historical conversation, a Queue ledger, Live, Current, a provider, or any audit evidence source.

## Bound Finding

- Finding ID: `G01-QUEUE-NONZERO-PSEUDOSUCCESS-20260809`
- Scope: Canonical Portable Queue engine and its regression tests only.
- Triggering receipt: Queue `queue-9b21b25cc17397a880e2265b`, revision `2`, recorded `STATUS-AGENT-INTEGRITY` as `SUCCEEDED` although the stored redacted result says its allowlisted handler exited with code `1`.
- Historical preservation: the triggering Queue will not be edited, relabelled, deleted, moved, or overwritten. This record is a present correction, not a rewrite of its history.

## Exact Targets and Pre-hashes

| Target | SHA-256 before apply |
| --- | --- |
| `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py` | `17709efb08b6ab323bf0c8f1583db00a2db6476fbbe84913ac1a0a27120f90c0` |
| `portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py` | `94ce1ba956ce0f3b65a59727b7ea9318aea1228b724922837ac40d7f6a754488` |
| `portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_failure_governance.py` | `665d5a13767571bd881295a90a39ad1c93cf7f21e6943504a41d53e3c1d368c7` |

## A1 Repair

1. A collector returning an accepted non-zero code must persist `MANUAL_CHECK`, never `SUCCEEDED`.
2. Queue validation must reject a stored `SUCCEEDED` command receipt whose exit code is non-zero, and emit a stable redacted validation code.
3. Regression tests must prove the non-zero collector becomes `MANUAL_CHECK`, keeps a redacted receipt, permits the evidence/audit path to continue, and causes the old pseudo-success ledger to remain invalid rather than be silently rewritten.

## Exclusions and Compensation

- No Live mirror, Current package, provider, account, permission, history, archive, deletion, move, or remote action is in scope.
- If the scoped tests fail, stop before any additional target; reversal is the exact inverse of the three-file Portable-only patch, subject to a fresh pre-hash check.

## Verification Plan

1. Run the focused Queue-engine regression tests with the canonical Portable Python runtime.
2. Run the canonical catalog validation and the Queue-engine test module.
3. Revalidate the preserved triggering Queue; expected result is a specific non-success ledger diagnostic, not a green status.
4. Record only hashes and redacted statuses in the seven-artifact audit bundle.

## Plan Amendment: Redacted CLI Diagnostic

- Current pre-hash for the same Queue-engine target: `872d4aed66cc5759464e579b188d714d2ef4d68008c18b6ee29a536ab24fb50c`.
- Evidence: the corrected engine identifies the preserved Queue as `successful command has nonzero exit code`, while the public read-only `validate-queue` receipt still collapses that condition to `QUEUE_LEDGER_INVALID`.
- Minimal target: include `QUEUE_LEDGER_INVALID` in the existing read-only validation-error classifier so the CLI exposes `QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS` without exposing queue content.
- Queue-engine post-hash after that diagnostic change: `1c7b1169b33b4ff77c5d469b3830b2c3fb5622da39a70cc7f3708ce0b774304d`.
- Regression-test pre-hash for the CLI receipt assertion: `a8c509e2b631961d4894fde37bd2134c597d973efe3c3f0047fe5f4890cb1cf0`.
- Verification: rerun the preserved Queue's read-only validator and require the stable specific code; add a regression assertion for the public receipt classifier.

## Current Correction Record and Remaining Boundaries

- `G01-QUEUE-NONZERO-PSEUDOSUCCESS-20260809`: applied in Canonical Portable and verified with focused tests; the triggering Queue is preserved and remains an invalid legacy record rather than being rewritten.
- `G01-LIVE-QUEUE-ENGINE-PARITY-20260809`: open. Live requires a separate A2 exact-target plan, current pre-hash, and platform permission.
- `G10-HISTORICAL-EVIDENCE-SCOPE-20260809`: manual_check. The present correction is to downgrade the screenshot categories to leads pending supported source review. It does not erase, alter, or claim complete coverage of historical conversations.

No provider, account, permission, package, restore, deletion, move, or synchronization action is authorized by this record.

## CLI Receipt Stabilization Amendment

- New pre-hash: Queue engine `1c7b1169b33b4ff77c5d469b3830b2c3fb5622da39a70cc7f3708ce0b774304d`; Queue test `304ab90a4748918bc9de2c7f750a23cf89b9bf08c04b6ac85ebc136f702e54fa`.
- Observed discrepancy: the public script invocation could surface `QUEUE_LEDGER_INVALID` even though the internal validator identified a non-zero pseudo-success.
- Minimal repair: make the public read-only Queue validator raise the specific stable code at the source of that condition, then assert the actual `QUEUE.main()` receipt for a temporary pseudo-success Queue.
- The preserved Queue remains read-only and unchanged.

## Relative-Path CLI Amendment

- New pre-hash: Queue engine `dd8a3f1607248b4601e66fe0e0237e935ececa209c6cd808abdee52e7caf3693`; Queue test `1b89111704360716ac5b7aca344880f3775849e63e4686df568009277ebc321b`.
- Root cause: the public relative-path invocation was rejected before Queue inspection because the low-level reader requires an absolute path; that generic input error concealed the already-preserved pseudo-success condition.
- Minimal A1 repair: at the read-only validator boundary, convert a relative path with `Path.absolute()` only. Do not resolve or follow symlinks; the existing regular non-symlink checks remain in force.
- Regression: invoke the public CLI with a relative temporary pseudo-success Queue; then validate the preserved Queue through both relative and absolute paths and require the same specific code.

## Standalone CLI Regression Amendment

- Test pre-hash: `9ed69ece6c46316bc892f402232acc78db235a7310ea176a876d3b482c008fe0`.
- Add a subprocess-level invocation of the Queue script with the same relative temporary Queue, not only an in-process `main()` assertion.
- Expected receipt: exit `2` with `QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS` and no Queue mutation.

## Standalone Fixture Correction

- Test pre-hash: `ad798997dcb69187aa8e6be7264996fbd798fb09a19493b2673ed0fcdbfd1906`.
- The first subprocess fixture used a mocked handler argv. A fresh process correctly rejected that unrelated argv drift before it could reach the pseudo-success check.
- Replace only that test fixture with a synthetic receipt whose argv is generated by the real handler builder; this isolates the intended non-zero pseudo-success condition without changing production behavior or the preserved Queue.

## Final CLI Evidence

- Queue-engine final hash: `6d8fab9fac6ccc7479a8defdab835e4793b7ac4d9c550436001f26263735a425`.
- Queue-test final hash: `089cdaa8cfe4652b505653d5861a90313067afbf8e6ea8d6db24960d6d325a24`.
- Actual public CLI evidence: the preserved Queue returned exit `2` and `QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS` through both the relative and canonical absolute path forms.

<!-- PAISHU_META updated_at=2026-08-09T02:42:43+08:00 last_verified_at=2026-08-09T02:42:43+08:00 authority_scope=isolated-audit source_hash=prehash-bound freshness_status=current supersedes=none -->
