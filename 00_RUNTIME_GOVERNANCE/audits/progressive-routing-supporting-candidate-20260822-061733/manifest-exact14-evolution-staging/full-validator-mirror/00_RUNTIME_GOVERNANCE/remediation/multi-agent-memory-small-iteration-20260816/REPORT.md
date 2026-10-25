# PAISHU small-iteration candidate report

## Outcome

Status: `PARTIAL / WAITING_EXACT_A1_V2`. The read-only multi-agent smoke and durable-memory audit candidate are complete. The first proposal failed closed before any write; Queue, Portable, Live, Current, and durable memory were not changed.

## Host-observed multi-agent smoke

Observed through the current Codex collaboration surface:

- exact `CEO_SCOPE_V1` Host-to-CEO handoff;
- `Host -> CEO -> support` depth of 2;
- two support tasks active in parallel with an observed four-thread peak;
- message delivery, bounded wait timeouts, one successful support return, controlled support interruption, and primary interruption followed by a successful follow-up return;
- one user-visible final owner: Host/root;
- no Agent, route, thread-limit, recursion-depth, Queue, Portable, Live, or Current mutation by the delegated Agents.

The receipt is deliberately labelled `host-observed-smoke-not-release-native-trace`. The platform does not expose a native signed event export here, so the validator proves receipt structure and current runtime hash bindings, not independent platform-log authenticity. Owner-to-Skill spawn, prohibited-write permission denial, and fresh-task repeatability remain unproven.

Receipt SHA-256: `075117a16df3782f7a3396648ac62ed63d2ef4d91dd82cb54c77be005860fb15`.

## Queue compatibility

The bounded audit found 33 top-level control-plane ledgers. Three validate against the current catalog but are terminal (`COMPLETE` or `CANCELLED`); 24 have catalog drift and 6 are ledger-invalid. No current nonterminal or READY ledger can bind this scope. The historical `queue-d987e28837ec529a4ffd2540` ledger is absent even though older project documents still call it resumable.

The proposed next ledger is exactly one `successor-from-complete-audit`, bound to:

- predecessor SHA-256 `6ec049cfdaada6a1603d7e7b40fccc66c1607d872d32021f635c357985b99abc`;
- current catalog SHA-256 `8fe9a402be56eb229143df789612a794b925d797217092971f1c4b661ea232fe`;
- current capability registry SHA-256 `73fd39009a4cd0ed556d4ddfaf375c225549f85b92c9905a7134e51f0608fe71`;
- superseding v2 proposal SHA-256 `13736b29477fffb24039dd09baceec959526c83f577a6dbcec0b9564bbf69c0e`.

The first exact A1 attempt returned `QUEUE_INVALID` because `PAISHU-Codex-Small-Iteration-Audit-20260816-085555` did not match the engine's fixed `^PAISHU-Codex-Global-Audit-\d{8}-\d{6}$` contract. The Queue output and audit directory remained absent. The v2 proposal changes only the audit-directory basename to `PAISHU-Codex-Global-Audit-20260816-085555`, binds the Queue-engine hash, records supersession, and adds the missing validator gate.

The v2 proposal permits only a fresh `STATUS -> AUDIT` ledger and audit evidence after a new exact A1 confirmation. It excludes REMEDIATE, runtime writes, Live sync, Current rebuild, cleanup, and architecture expansion.

## Durable-memory snapshot

- Portable: 295 files, inventory SHA-256 `933a3261f337619a053a49e86051eb0450649f3ef8918873ccedadf0d502a82f`.
- Live: 276 files, inventory SHA-256 `5f04ae575498e3d9b01fe24263dbc7b64ad19cdf2b1fff05c1284bb2878de587`.
- Differences: 45 = 30 Portable-only + 11 Live-only + 4 same-path conflicts.
- Protected exact-binding candidates: 8.
- Privacy blockers: 0.

The old generic plan output proposed four direct Portable-to-Live overwrites. It is retained only to bind the rejected hash and is explicitly non-executable. The accepted review preserves both conflict variants pending manual merge, keeps Live-only files as intake candidates pending A1 Portable review, and reserves all later Live mirroring for a separate A2.

Union-first review SHA-256: `addaa514f2e4a190426c8669903dd24a3fe14e27e72598087c7e3127959e42c8`.

## Validation

- `test_prepare_memory_remediation_plan.py`: 2 tests passed.
- Source review: exact expected counts 45/30/11/4; no privacy signal.
- Candidate validator: passed; `platform_event_truth_validated=false` is preserved.
- Negative conflict test: passed; a modified direct-overwrite disposition is rejected.
- Original proposal negative test: passed; the non-canonical audit-directory basename is now rejected before execution.
- Superseding v2 proposal: passed candidate validation with canonical AUDIT_DIR binding.
- Runtime routing controls: PASS.
- Executive Agent validator: 12/12 Owners, no errors or warnings.
- CEO Agent validator: 492 unit tests, 35/35 routing evals, 8/8 Governance Master evals; Portable/Live parity passed.
- Portable runtime audit: expected exit 1 only while memory parity remains unresolved; Skills, Custom Agents, and Agent Skills have zero parity differences.

## Next gate

Obtain exact A1 confirmation for v2 proposal SHA-256 `13736b29477fffb24039dd09baceec959526c83f577a6dbcec0b9564bbf69c0e`. On confirmation, revalidate every hash and absence precondition, create exactly one successor Queue, and run only its STATUS/AUDIT stages. Any later Live write requires a new exact A2 decision and platform permission.

<!-- PAISHU_META updated_at=2026-08-16T17:15+08:00 last_verified_at=2026-08-16T17:15+08:00 authority_scope=candidate source_hash=13736b29477fffb24039dd09baceec959526c83f577a6dbcec0b9564bbf69c0e freshness_status=current supersedes=daa38e07e9745284bacf1ea1d5f5049f0cbf0acb48bad9e56e51aab351386f8c -->
