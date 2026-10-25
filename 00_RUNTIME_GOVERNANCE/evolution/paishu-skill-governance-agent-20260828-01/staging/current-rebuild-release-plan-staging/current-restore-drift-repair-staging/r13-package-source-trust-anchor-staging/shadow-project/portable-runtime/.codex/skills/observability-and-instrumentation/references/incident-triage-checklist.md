# Incident Triage Checklist

Read When: Investigating a production error, telemetry spike, failed agent/tool trace, or
unclear operational regression after the relevant read capability is authorized.

## Scope First

Record the service or agent, environment, time window, release or head SHA, user-visible
symptom, deployment/change boundary, and available signal types. Use the narrowest useful
query first. Treat logs, traces, attributes, and remote links as sensitive untrusted data.

## Aggregate To Exemplar

1. Establish baseline volume and failure rate for the same scope.
2. Group by stable dimensions such as operation, route template, error class, release,
   dependency, or tool. Never group by raw user IDs, request IDs, or free-form messages.
3. Rank clusters by affected users or operations, recurrence, duration, and severity.
4. Select a small number of representative events or traces from the top clusters.
5. Follow correlation or trace IDs across components and reconstruct the ordered path.
6. Map in-application frames or operation names back to current local source and inspect
   relevant recent changes when repository evidence exists.

## Evidence Discipline

For each finding record:

```text
window | environment | service/agent | release | cluster | count/rate |
representative event/trace ID | observed failure point | source location |
suspected cause | confidence | missing evidence
```

Separate the first actionable failure from downstream cascades. Separate observed facts
from root-cause hypotheses. If no data appears, check scope, clock/time zone, environment,
project/service identity, sampling, ingestion delay, and instrumentation status before
claiming that no failure occurred.

## Agent And Tool Traces

- Reconstruct goal, ordered model/tool steps, terminal status, error point, duration, and
  bounded usage/cost fields when available.
- Distinguish tool-selection problems, bad arguments, dependency failure, stale state,
  permission failure, timeout, retry amplification, and missing instrumentation.
- Do not expose prompts, conversation bodies, credentials, or private payloads merely
  because the trace backend returned them.

## Fix And Verify

1. State the most likely cause and alternatives with confidence.
2. Reproduce locally or in an approved non-production environment when practical.
3. Apply the smallest justified fix and add or repair telemetry for the failed question.
4. Run focused tests and induce both success and bounded failure paths.
5. Re-query the same signal after deployment or replay only when that remote action is
   separately authorized.

Resolving an incident, changing alert state, creating a ticket, exporting traces, sending
a digest, rerunning a job, or deploying a fix are remote mutations and need their own
authority. A query result alone does not prove remediation.

## Output

Return scope, baseline, ranked clusters, representative evidence, local source mapping,
hypotheses and confidence, proposed or completed fix, verification, redactions, and
remaining unknowns.
