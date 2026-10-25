# Post-Delivery Memory Proposal: CEO validator watchdog fail-closed repair

Schema: `paishu/post-delivery-memory-proposal-v1`
Mutation Authority: `false`
Portable Promotion: pending separately compiled, exact-target, plan-bound A3
Live Mirror: pending later exact-target A4 from verified Portable

Read When: Before continuing or auditing this delivered work.
Owner: Project assistant.
Update Trigger: The deliverable changes, is superseded, moved, or invalidated.
Validation: Re-run or re-check the validation items below.

## Timestamp

20260820-230022-622746

## Summary

Raised the full discovery watchdog to 180 seconds and preserved typed timeout and launch-failure diagnostics without treating a timeout as success.

## Deliverables

- scripts/validate_paishu_ceo_agent.py
- tests/test_validate_paishu_ceo_agent_preservation.py

## Validation

- Focused regression 4/4; full CEO Agent discovery 714/714 in 131.369s; validate_paishu_ceo_agent.py --portable-only green with 714 unit tests and 35/35 eval.

## Durable Memory

When a governed aggregate validator times out, distinguish timeout from nonzero failure, retain safely parsed partial test count, and set the deadline from measured full-suite duration with margin; do not report timeout as success.
