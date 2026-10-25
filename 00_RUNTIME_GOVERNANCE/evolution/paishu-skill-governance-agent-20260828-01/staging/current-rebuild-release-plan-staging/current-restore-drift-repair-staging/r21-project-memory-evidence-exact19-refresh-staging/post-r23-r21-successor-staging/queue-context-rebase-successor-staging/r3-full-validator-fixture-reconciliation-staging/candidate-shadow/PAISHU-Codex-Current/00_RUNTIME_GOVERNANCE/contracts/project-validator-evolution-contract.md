# Project Validator Evolution Contract

This contract defines a separate governance channel for project-root validators
that are intentionally outside `paishu-ceo-agent` self-evolution. It grants no
runtime mutation authority by itself.

A later transaction must bind one allowlisted project validator, an existing
test target, frozen evaluator cases, timeout receipt semantics and an
independent project-level promoter. It must reject target-root escape,
validator/promoter surface overlap, stale pre-hashes, replay, partial evidence
claimed as success, and any Portable, Live, Current, Queue, memory or cleanup
side effect outside a separately approved transaction.

The watchdog repair must remain fail-closed: only exit 0 plus a parsed count
meeting the declared floor is pass; nonzero and timeout are distinct failures.
A timeout receipt records the configured deadline, elapsed time, partial parsed
count when present, and redacted output hashes.
