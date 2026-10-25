# Agent Engineering Gates

Read this reference when the selected solution includes an Agent, model-driven tool
use, autonomous multi-step execution, or an evaluation program.

## 1. Agent Loop

- Define observation, decision, action, verification, and termination states.
- Bound turns, time, tokens, cost, retries, and tool calls.
- Prevent repeated no-progress loops with progress markers and circuit breakers.
- Specify when to complete, abstain, ask a human, retry, compensate, or fail.

## 2. Tool Calling

- Use typed inputs, outputs, errors, and explicit preconditions.
- Distinguish read-only, reversible, externally visible, and destructive actions.
- Enforce authorization at the tool boundary, not only in prompt text.
- Add idempotency keys, timeouts, retry policy, and postcondition verification.
- Return compact evidence the Agent can use to confirm the real result.

## 3. State Management

- Separate conversation context, workflow state, durable records, and audit events.
- Give every run and side effect stable identity and lifecycle status.
- Persist enough state to resume safely without replaying completed side effects.
- Version state schemas and define migration or compatibility behavior.

## 4. Async Work

- Model queued, running, waiting, succeeded, failed, cancelled, and expired states.
- Support deduplication, cancellation, retry, timeout, and orphan recovery.
- Expose progress and ownership without pretending uncertain completion.
- Reconcile callback, polling, and scheduler races deterministically.

## 5. Long-Chain Resilience

- Checkpoint after meaningful irreversible or expensive steps.
- Use compensating actions where atomic rollback is impossible.
- Detect stale state, duplicate execution, partial success, and dependency failure.
- Preserve a concise event trail for replay, diagnosis, and human takeover.

## 6. Context Organization

- Retrieve only evidence relevant to the current decision.
- Label source, freshness, authority, and confidence.
- Separate instructions, user data, retrieved evidence, tool output, and memory.
- Compress history into state facts without losing decisions or unresolved risks.
- Invalidate stale context when source data changes.

## 7. Hallucination Control

- Require evidence for externally verifiable claims and completed side effects.
- Prefer structured outputs and deterministic validation at critical boundaries.
- Define abstention and clarification behavior for missing or conflicting evidence.
- Prevent untrusted content from changing authority, policy, or tool permissions.
- Measure false-positive confidence, not only answer accuracy.

## 8. Evaluation System

- Build cases from real workflows, critical edge cases, incidents, and adversarial use.
- Maintain gold or rubric-based expected behavior with source and version metadata.
- Score task success, safety, tool correctness, evidence quality, latency, and cost.
- Test both final outcomes and intermediate decisions when failures are diagnosable.
- Keep train, tuning, regression, and held-out sets distinct when optimizing behavior.
- Gate releases on stable thresholds and investigate variance, not only averages.

## 9. Engineering Foundation

- Make local runs reproducible and fast enough for frequent feedback.
- Integrate prompt, tool-contract, and eval changes into code review and CI.
- Pin model and dependency assumptions where behavior depends on them.
- Capture traces with privacy-aware redaction and stable correlation identifiers.
- Provide runbooks for degraded models, unavailable tools, queue backlog, and cost spikes.

## 10. Capability Investment Review

For each proposed Agent capability, decide:

- what models can do reliably now under the actual constraints;
- where deterministic systems or humans remain stronger;
- whether the limitation is model, context, tool, data, evaluation, or product design;
- whether expected value justifies complexity, latency, cost, and operational risk;
- what evidence would cause investment to increase, pause, or stop.
