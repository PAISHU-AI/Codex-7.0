# Neutral Capability Runtime Candidate

## Boundary

This directory contains a project-level, standard-library-only runtime core. It is not a Skill, Agent, route, provider integration, installer, daemon, or release artifact. All external adapter interfaces are disabled by default. The implementation performs no network access, credential discovery, provider login, Canonical Portable write, Live synchronization, Current rebuild, cleanup, deletion, or package installation.

The sole PAISHU route remains `PAISHU Source Route`. Workflow ownership remains `CEO -> Owner -> Skill`. This runtime only provides neutral contracts and offline mechanisms used beneath those existing governance boundaries.

## Modules

- `neutral_runtime/contracts.py`: closed request/response envelopes, stable hashes, safe errors.
- `neutral_runtime/security.py`: trusted-principal verification, tenant/scope authorization, PII classification and egress decisions.
- `neutral_runtime/adapters.py`: disabled-by-default interfaces plus deterministic in-memory test adapters.
- `neutral_runtime/services.py`: three-dimension budgets, privacy-safe cache, localization registry, feature flags, and LLM evaluation design.
- `neutral_runtime/audit.py`: secret-free audit receipts and scope/precondition-bound recovery checks.
- `neutral_runtime/engine.py`: idempotent request orchestration, gateway sequencing, bounded adapter timeout, telemetry opt-in, and lifecycle responses.

## Dependency Direction

```text
capability registry -> runtime core -> host-injected adapters
```

Adapters cannot expand identity, authorization, scope, budget, privacy, or platform permission. A disabled adapter produces a deterministic `ADAPTER_DISABLED` boundary without a network attempt. Deterministic adapters exist only for local contract tests; they contain no vendor schema, external endpoint, or credential value.

Concurrent calls with the same request ID and bound input use one in-flight owner; followers wait for and replay the exact completed envelope. Adapter calls run behind a deadline-isolation boundary. A timeout cancels the cooperative token, quarantines any late result, and prevents late audit, budget, cache, or response settlement. Because Python cannot forcibly stop arbitrary already-running provider code, production adapters must honor the injected deadline and cancellation event and provide their own provider-side cancellation or idempotency key. Non-cooperative late completion is never accepted as governed state.

Rate limiting is enforced before adapters across subject, tenant, capability, and global windows. Circuit breakers are partitioned by adapter and tenant, with closed/open/half-open/recovery states. Platform permission is accepted only from a separately injected authority adapter bound to request, tenant, operation, scope, target, precondition, and expiry; a client request cannot assert it.

Every outbound field is classified as one strict egress object; client labels are accepted only as schema-constrained policy inputs and never grant authority. Telemetry metadata and body use the same gate and the same timeout/quarantine/circuit boundary as model calls. Retry is limited to explicit `RetryableAdapterError`, preserves one idempotency key and one logical budget/rate charge, uses at most three attempts inside one total deadline, and emits injected exponential backoff values. Authorization, validation, PII, budget, rate, circuit-open, and timeout failures are never retried.

## LLM Evaluation Boundary

Model evaluation remains a module under existing QA/CQO ownership. No new Skill is staged. `EvaluationHarness` emits a frozen-case/scorer/calibration design with `model_results=[]` and `gate_decision=not_run`; it never fabricates judge results. Actual model runs and human calibration remain separately authorized work.

## Status Semantics

- `implemented`: executable local mechanism exists.
- `tested`: deterministic local test passed.
- `specified`: contract or evaluation design exists but no external execution occurred.
- `manual_check`: an external adapter or independent semantic review is intentionally unresolved.

The 38-row map is registry and ownership coverage, not proof that this shared core executes 38 domain workflows. Only the shared mechanisms named in the implementation manifest are operationally claimed. Capability-specific success conditions remain owned by their mapped PAISHU Owner/Skill or are explicitly `specified`/`manual_check`.
