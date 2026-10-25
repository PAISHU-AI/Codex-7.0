# Risk Gates

## R0

- local-only and disposable;
- fake or non-sensitive data;
- no external side effects;
- bounded inputs and visible errors;
- no credentials in browser or committed files.

## R1

- credentials stay server-side or in an approved gateway;
- validate input and outbound payloads;
- state data retention and sharing behavior;
- provide failure messages and a basic retry boundary;
- protect any public endpoint from unbounded use.

## R2

- authenticate and authorize every side effect;
- require explicit approval for high-impact actions;
- use idempotency/dedup, trace IDs, state transitions, timeout/retry/DLQ behavior;
- record audit evidence and distinguish ack from real downstream apply;
- define containment, kill switch, and rollback;
- test tenant isolation, stale policy/cache, schema drift, partial failure, and approval
  bypass.

An R2 prototype can be narrow, but it cannot pretend its trust boundary does not exist.
