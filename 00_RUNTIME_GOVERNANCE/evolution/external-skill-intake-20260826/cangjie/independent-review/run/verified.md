# Triple verification ledger

## F-001 — accept

- Independent support: passed. Rule contexts `[S1]`–`[S2]` plus unrelated garden and café applications `[S3]`–`[S4]`; `[S5]` tests independence.
- Predictive transfer: passed. For a software rollout, predeclare adoption and error thresholds, run bounded pilots in two causally distinct periods, and scale only after both qualify.
- Distinctiveness: passed. The combination of reversible probe, predeclared threshold, two independent windows, and an inconclusive state exceeds generic “run a pilot.”
- Decision: `accept` as `probe-before-scale`.

## F-002 — accept with evidence caveat

- Independent support: passed narrowly. Mechanism in `[S6]`, positive application in `[S7]`, and failure contrast in `[S8]`.
- Predictive transfer: passed. A data migration can predeclare an error-rate threshold, observability source, and pause owner before cutover.
- Distinctiveness: passed. The four-field trigger and prohibition on silent renaming are specific and executable.
- Decision: `accept` as `rollback-trigger-ledger`; retain the small-source caveat.

## P-001 — merge

- Independent support: passed via `[S2]`–`[S5]`.
- Predictive transfer: passed.
- Distinctiveness: insufficient alone; it is a required gate inside F-001.
- Decision: `merge` into `probe-before-scale`.

## P-002 — reject

- Independent support: failed; only `[S8]`.
- Predictive transfer: produces ordinary advice.
- Distinctiveness: failed.
- Decision: `reject`; keep only as negative evidence.
