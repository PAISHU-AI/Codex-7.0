# Post-Delivery Memory Proposal: skill-runtime-health-workbench exact8 Portable executor staging

Schema: `paishu/post-delivery-memory-proposal-v1`
Mutation Authority: `false`
Portable Promotion: pending separately compiled, exact-target, plan-bound A3
Live Mirror: pending later exact-target A4 from verified Portable

Read When: Before continuing or auditing this delivered work.
Owner: Project assistant.
Update Trigger: The deliverable changes, is superseded, moved, or invalidated.
Validation: Re-run or re-check the validation items below.

## Timestamp

20260828-122411-963460

## Summary

Built and froze the R2 exact8 Canonical Portable memory transaction executor. R1 failures were preserved and superseded. R2 passed two deterministic 20-case evaluations covering prehash, absent target, 0600 authorization, receipt tamper, no-follow, compensation and terminal commit settlement. No real authorization, receipt or target mutation was created.

## Deliverables

- 00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s4-memory-union-candidate-staging/portable-promotion-executor-staging/WAITING-APPROVAL-PORTABLE-EXACT8-APPLY.json

## Validation

- Executor sha256:c2e40db46c2350264a707fefcf9100c2f72f30a82f0de99ea5b211f7c730b6cd; R2 contract sha256:d2fc087cbaa13c8916ce08088973f65065f58b93ca5b83b871d9c760762cdd72 mode0600; two 20/20 evaluations identical; real inspect passed with seven files and one absent target; Portable/Live/Current writes=0.

## Durable Memory

Reusable transaction gate: perform all preflight before first write, compensate precommit replacements to exact bytes and modes, place the absent target last as terminal commit, and allow only parity settlement after that commit point.
