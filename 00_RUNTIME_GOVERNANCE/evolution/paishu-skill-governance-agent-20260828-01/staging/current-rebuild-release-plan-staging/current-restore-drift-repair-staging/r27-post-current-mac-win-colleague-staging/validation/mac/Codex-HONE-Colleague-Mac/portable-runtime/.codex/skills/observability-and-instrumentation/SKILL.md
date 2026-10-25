---
name: observability-and-instrumentation
description: Adds or reviews logs, metrics, traces, dashboards, and alerts so production behavior is visible. Use when building production features, external integrations, background jobs, retries, queues, or incident diagnosis follow-up.
---

# Observability and Instrumentation

## Purpose

Make production behavior answerable from telemetry. Instrumentation is part of feature work, not an afterthought after the first incident.

## When to Use

- Adding a service, endpoint, background job, queue, retry loop, recurring job, or external integration.
- Reviewing a PR that changes production I/O or failure behavior.
- An incident or bug was hard to diagnose because logs, metrics, traces, or alerts were missing.
- Defining launch monitoring, dashboards, or actionable alerts.

Use `debugging-and-error-recovery` for an active failure happening now, and `performance-optimization` for measured latency or resource optimization.

## Process

1. Define 2-4 on-call questions this feature must answer.
2. Map each question to a signal: structured log, metric, trace, dashboard, or alert.
3. Add bounded, structured fields with correlation IDs.
4. Keep metric labels low-cardinality.
5. Use OpenTelemetry or the project's existing telemetry stack when available.
6. Verify the telemetry by triggering success and failure paths.

For an active incident or telemetry investigation, use the bounded aggregate-to-exemplar
workflow in `references/incident-triage-checklist.md`. Keep provider access read-only
unless the user separately authorizes a mutation.

## Signal Rules

### Structured Logs

- Log events, not prose.
- Use stable event names and machine-readable fields.
- Include request/correlation IDs across inbound work, internal operations, and outbound calls.
- Never log secrets, tokens, passwords, full request bodies, or unredacted PII.

### Metrics

- For request paths, capture RED: rate, errors, duration.
- For resources, capture USE: utilization, saturation, errors.
- Use histograms for latency; avoid relying on averages.
- Labels must be small fixed sets such as route template, status class, dependency, operation, or queue name.
- Never use user IDs, emails, request IDs, raw URLs, or error text as labels.

### Traces

- Prefer vendor-neutral OpenTelemetry if the project does not already standardize elsewhere.
- Import tracing setup before instrumented modules.
- Add manual spans only around meaningful work units.
- Propagate context across HTTP, queues, and async boundaries.

### Alerts

- Alert on user-visible symptoms, not every possible cause.
- Every alert needs an owner, severity, threshold, duration, and runbook or first query.
- Page only for action-required user harm; use tickets for slower degradation.

## Verification

Before calling observability work done:

- [ ] On-call questions are written down.
- [ ] Each signal maps to at least one question.
- [ ] Logs are structured and include correlation IDs.
- [ ] No secrets, tokens, or unredacted PII appear in sampled logs.
- [ ] RED or USE metrics exist with bounded labels.
- [ ] p95/p99 latency is queryable where latency matters.
- [ ] A test request can be followed through traces when tracing is in scope.
- [ ] Alerts are actionable and have a runbook or first query.
- [ ] An induced failure can be located from telemetry without reading source first.

## Local Reference

See `references/observability-checklist.md` for the compact gate.
See `references/incident-triage-checklist.md` for provider-neutral incident analysis.

## Source

Adapted from `addyosmani/agent-skills` commit `c1974de476a39cb002a3b8e51e6a7e8e57b808c6`, MIT license. The upstream telemetry guidance was retained while removing assumptions about any specific vendor or remote runtime.

A second-pass review of the unlicensed provider-specific `datadog-logs`,
`langsmith-fetch`, and `sentry-triage` folders in
`composio-community/awesome-codex-skills` commit
`9c9da64cf1bbea611d43dd14a10788d55369b353` identified a missing incident-triage
contract. No source text, commands, scripts, examples, or provider schemas were retained;
the provider-neutral checklist is independently authored <UserName> material.
