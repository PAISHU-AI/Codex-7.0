# Observability Checklist

## Pre-Launch Gate

- [ ] The feature has 2-4 written on-call questions.
- [ ] Success, expected failure, and unexpected failure paths emit telemetry.
- [ ] Logs are structured and queryable by event name.
- [ ] Correlation/request IDs connect logs, metrics exemplars, traces, and outbound calls where supported.
- [ ] Metrics use bounded labels only.
- [ ] Latency uses histograms or equivalent percentiles.
- [ ] No secrets, tokens, full request bodies, or unredacted PII are emitted.
- [ ] Alerts page only for user-visible symptoms that require action.
- [ ] Every alert has an owner and a runbook or first query.
- [ ] A staged failure was found using telemetry alone.

## Common Failure Signs

- Logs are string-interpolated sentences.
- Metrics include user IDs, emails, raw URLs, request IDs, or error messages as labels.
- Dashboards exist but do not answer a named operational question.
- Alerts fire often and are routinely ignored.
- The only way to diagnose a failure is to reproduce it locally and read source code.
