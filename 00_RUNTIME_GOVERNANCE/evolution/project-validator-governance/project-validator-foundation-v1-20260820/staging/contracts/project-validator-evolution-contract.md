# Project Validator Evolution Contract — Staged Foundation

This staged contract defines a separate governance channel for project-root
validators that are intentionally outside `paishu-ceo-agent` self-evolution.
It is not active authority and cannot promote any file.

The later channel must bind a project validator, its existing test target,
frozen evaluator cases, timeout receipt semantics and an independent
project-level promoter. It must reject target-root escape, validator/promotion
surface overlap, stale pre-hashes, replay, partial evidence claimed as success,
and any Portable, Live, Current, Queue, memory or cleanup side effect outside a
separately approved transaction.

The watchdog repair must preserve a fail-closed result: exit 0 plus a parsed
count meeting the declared floor is pass; nonzero and timeout are distinct
failures. A timeout receipt records the configured deadline, elapsed time,
partial parsed count when present, and redacted output hashes.
