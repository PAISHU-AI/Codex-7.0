# Rule Governor A3 Plan — Audit-to-Remediate Queue Continuation

Read When: Before changing the PAISHU CEO Agent queue engine so a completed AUDIT queue can continue to REMEDIATE without changing Queue ID or audit lineage.
Owner: Independent Rule Governor.
Update Trigger: Any bound target, pre-hash, queue anchor, catalog, registry, audit artifact, Finding snapshot, implementation scope, or validation requirement changes.
Validation: Recompute every bound hash, apply only after exact external A3 approval, run the focused and full validation set, and stop before Live sync, Current rebuild, or real-queue continuation.

## Plan Identity

- Plan ID: `A3-RULE-GOVERNOR-AUDIT-REMEDIATE-CONTINUATION-20260719-V1`
- Action class: `A3`
- State: `PLANNED_AWAITING_EXTERNAL_APPROVAL`
- Artifact type: external Rule Governor plan; not an Agent self-evolution ledger
- Mutation authority: `false`
- External side effect: `false`
- Data leaves device: `false`
- Canonical-first target: Portable PAISHU CEO Agent only

This plan does not claim `STAGED`, `SHADOW_PASS`, `WAITING_APPROVAL`, `PROMOTING`, or `VERIFYING`. The Agent self-evolution engine cannot represent these protected-surface changes. Only an explicit external A3 approval bound to this exact plan and the current target pre-hashes may authorize implementation.

## Blocking Case Anchors

- Queue ID: `queue-26d71614e010b8225b568f69`
- Run ID: `run-20260719-105818-cleaner-activation-stable-audit`
- Queue pre-hash: `sha256:57a962c3a6e11106de935783119e1ac1d0ad1cc8bb5162d4b7b4331bb0474784`
- Queue state: `COMPLETE`
- Queue target mode: `AUDIT`
- Queue revision: `102`
- Existing task records: `52`
- Existing event records: `103`
- Audit ID: `audit-20260719-105818-cleaner-activation-stable`
- Audit artifact-set SHA-256: `de49d52b90e498a04a46038a5d6a9325783dbec3f9c4adc4c3c7bd742b97e46c`
- Finding snapshot SHA-256: `cb2ba7e91a897db617296d9c56c336ead83a767e3ca8aadfe09a796dce0f037d`

The blocking Queue and its audit directory are read-only fixtures for this A3 transaction. This plan does not authorize continuing or modifying that Queue.

## Exact Portable Targets

| Order | Exact target | Current pre-hash | Allowed change |
|---:|---|---|---|
| 1 | `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/contracts/control-plane-contract.md` | `sha256:07b8eff652057addc94abfe25cac8c28b4f232733d3d37f55c15d816c4551fef` | Define the separately approved, ledger-only continuation boundary and preserve later remediation approval gates. |
| 2 | `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/contracts/status-audit-remediate-queue.md` | `sha256:f01559445030bdda1bc0927c859b571c0cfc02e806f202d9abd0e55883640dc0` | Define the only legal append-only `STATUS -> AUDIT -> CLOSEOUT -> REMEDIATE -> VERIFY -> CLOSEOUT` continuation path. |
| 3 | `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py` | `sha256:261feb465dcd26e36b7ed4506b78c274520ce0f2c3c62313b612f374c3fd82d7` | Add a fail-closed `continue-to-remediate` operation with atomic validation and append-only task/event updates. |
| 4 | `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_ceo_run.py` | `sha256:44bb51b23cb93d4972dffc9297f7b34a25b1611e23e0794ce5f2b23d1eb693ec` | Accept only a correctly marked and fully validated continuation history; reject arbitrary reopen histories. |
| 5 | `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py` | `sha256:f72161b68bf56664b1df2aa01dd6661a2a9fd156613c29c0a2124637b1a43911` | Add focused positive, idempotency, drift, path, authorization, task-set, and prefix-preservation tests. |
| 6 | `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_queue_e2e.py` | `sha256:180e45dc848372381391bd860ec7fb6466f293be916feca3180befeb456eef6b` | Add cloned-ledger end-to-end continuation tests without touching the real Queue. |
| 7 | `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_validate_ceo_run.py` | `sha256:5d24b4f798d06f3703ac1c363900da55e5188b0afac949d02ef945553c57eaf9` | Add strict stage-history acceptance and tamper-rejection tests. |

No target may be added, removed, renamed, resolved through a symlink, or accepted with a different pre-hash under this plan.

## Required Byte-Identical Invariants

- `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json` must remain `sha256:c39fae2c9a11a9d9424ee5365784bed96ea305a3bd2bd7e1292458ce05dc6067`.
- `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/internal-capability-registry.json` must remain `sha256:baa70a8ff8e66018ca25d9c1885779779718056c4527831d483cf54596549708`.
- `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/agent-self-evolution-contract.md` must remain `sha256:816a1ebfd16ac612b3c7e1cc828ee8dab185d6e6fae87cd88410bd80c7657672`.
- `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/evolution_engine.py` must remain `sha256:228d2b4d158a827ace327edac93960e1368cb6de6cb67dc5445d6639c42b6e61`.
- Project validator `scripts/validate_paishu_ceo_agent.py` is validation-only and must remain `sha256:b67f2ab087a6db18567abcfb3fd5e4302c5acd924dc83049b5f9b9f259ce61f0`.
- The real Queue, its 103-event prefix, original audit directory, audit lineage, Findings snapshot, Live runtime, Current directory, Current ZIP, checksum, Cleaner assets, memories, routing files, and provider state must remain unchanged.

## Authorized Implementation Contract

The new `continue-to-remediate` operation may perform exactly one transition:

```text
COMPLETE AUDIT/CLOSEOUT
  -> independently approved ledger-only continuation
  -> RUNNING REMEDIATE
  -> next task REMEDIATE-INGEST-FINDINGS
```

It must:

1. Require an absolute existing Queue path, an absolute new and absent post-audit directory, the exact expected revision, and a separate hash-bound continuation authorization packet.
2. Require `target_mode=AUDIT`, `state=COMPLETE`, `current_stage=CLOSEOUT`, successful `AUDIT-VALIDATE-ARTIFACTS` and `AUDIT-CLOSEOUT`, no active lease, and no nonterminal or dynamic task.
3. Revalidate, while holding the Queue lock, Queue/Run ID, revision, catalog and registry hashes, audit lineage, all seven audit artifact hashes, Finding snapshot, task/event/stage prefix, and current engine identity.
4. Require the continuation authorization packet to state `remediation_authority=false` and bind the exact source/target modes, Queue/Run ID, revision, catalog, audit lineage, artifact set, Finding snapshot, Queue prefix digest, post-audit path, engine hash, expiry-on-drift rule, and one-time idempotency key.
5. Derive the missing REMEDIATE/VERIFY fixed tasks from the same unchanged catalog; for the current fixture this adds exactly 45 tasks while preserving all 52 existing task records, including the six terminal AUDIT closeout records referenced by history.
6. Reject every task ID/definition collision, missing expected task, unexpected fixed task, modified old task record, modified event/stage prefix, or catalog/registry drift before writing.
7. Atomically append exactly one continuation event, set `target_mode=REMEDIATE`, append stage `REMEDIATE`, bind the new post-audit directory, and leave `plan_digest`, `target_bindings_digest`, approval state, and `post_audit_lineage` empty.
8. Leave every A3/A4 Finding task unauthorized. It must not enqueue Findings, generate a remediation plan, migrate an old approval, claim a Finding, change a governed target, synchronize Live, rebuild Current, or create the post-audit directory itself.
9. Refuse repeat continuation, downgrade, arbitrary reopen, stale revision, wrong or reused authorization, and any continuation path other than the single marked `CLOSEOUT -> REMEDIATE` transition.
10. Preserve the existing remediation workflow: Finding ingest, plan generation, target bindings, a new current plan-bound A3 decision, pre-hash validation, per-Finding execution, independent post-audit, and separately approved A4 actions.

## Mandatory Positive Tests

- Preserve Queue/Run ID, catalog, audit lineage, Finding snapshot, all 52 old task records, and the exact 103-event prefix.
- Add exactly the missing 45 fixed tasks and one continuation event.
- Produce exactly one ready next task: `REMEDIATE-INGEST-FINDINGS`.
- Keep remediation authority false and all A3/A4 mutation tasks unauthorized.
- Require a fresh plan-bound remediation A3 after Finding ingest, plan, and target bindings.
- Complete a same-Queue-ID continuation E2E on a cloned Queue and isolated post-audit path.
- Accept the marked promoted stage history in `validate_ceo_run.py` without weakening the direct-path checks.

## Mandatory Negative And Adversarial Tests

- Reject non-AUDIT, non-COMPLETE, non-CLOSEOUT, cancelled, leased, dynamic, or nonterminal queues.
- Reject stale revision, duplicate/replayed authorization, second continuation, downgrade, skip-level transition, or arbitrary reopen.
- Reject catalog/registry, audit artifact, Finding snapshot, task/event/stage prefix, engine, or target pre-hash drift with zero ledger mutation.
- Reject a relative, existing, symlinked, source-equal, audit-equal, or noncanonical post-audit path.
- Reject task collision, altered old task record, missing expected task, or extra fixed task.
- Reject missing, false-bound, wrong-Queue, wrong-revision, wrong-mode, wrong-lineage, expired, or `remediation_authority=true` continuation authorization.
- Reject any attempt to carry an old remediation approval, set plan/binding digests, make A3/A4 tasks ready, enqueue Findings, or touch governed targets during continuation.
- Reject unmarked or repeated `CLOSEOUT -> REMEDIATE` history in both Queue validation and `validate_ceo_run.py`.

## Apply And Compensation Order

1. Recompute this plan file hash, all seven target pre-hashes, every invariant hash, and the blocking fixture anchors.
2. Verify an exact external A3 approval bound to the current plan SHA-256 and all normalized target realpaths/pre-hashes.
3. Create a short-lived bound preimage outside retained project assets; edit only the seven Portable targets in the listed order.
4. Run focused tests, full CEO Agent tests, catalog/registry validators, cloned-ledger E2E, and the unchanged project validator.
5. On any failure before verified Portable acceptance, restore only the seven bound preimages and remove temporary artifacts. Do not retain a rollback/archive line.
6. On success, delete the temporary preimage and publish exact post-hashes and validation evidence.
7. Stop. Do not sync Live, rebuild Current, or continue the real Queue. Those require later separate, newly bound approvals.

## Validation Set

- Focused unit tests for `test_task_queue.py` and `test_validate_ceo_run.py`.
- Full `paishu-ceo-agent/tests/` suite.
- Cloned-ledger continuation E2E in a fresh temporary directory.
- `task_queue.py validate-catalog` against the unchanged catalog.
- Internal capability registry validation against the unchanged registry.
- `python3 -B scripts/validate_paishu_ceo_agent.py` with the top-level validator hash unchanged.
- Read-only verification that the real Queue hash, original audit artifact set, Finding snapshot, Live, Current, memories, routing, and Cleaner assets did not change.

## Explicit Exclusions

- No edit to catalog, registry, Agent TOML, self-evolution engine/contract, top-level project validator, routing, prompts, memories, Cleaner assets, manifests, provider state, or packages.
- No Live synchronization, Current directory/ZIP/checksum rebuild, fresh-session discovery, target-machine restore, network action, credential read, or deletion.
- No modification or continuation of `queue-26d71614e010b8225b568f69` under this A3.
- No reuse of the earlier Cleaner remediation reply `1`; this protected-surface A3 requires a new exact approval.

## Approval Expiry

Approval expires before implementation if this plan file changes; any exact target, pre-hash, invariant hash, Queue anchor, catalog, registry, audit artifact, Finding snapshot, external-side-effect flag, validation set, exclusion, or compensation boundary drifts; or any unlisted target becomes necessary.
