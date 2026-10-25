# Post-Delivery Memory Update: Portable runtime canonical authority migration

Read When: Before continuing or auditing this delivered work.
Owner: Project assistant.
Update Trigger: The deliverable changes, is superseded, moved, or invalidated.
Validation: Re-run or re-check the validation items below.

## Timestamp

20260710-055445

## Summary

Retired the source-model layer and made portable-runtime/.codex/skills the sole canonical skill authority for audits, package generation, and live synchronization.

## Deliverables

- portable-runtime/.codex/skills
- docs/decisions/portable-runtime-canonical-authority.md

## Validation

- 24 regression tests, route verification, lifecycle audit, commercial audit, evidence audit, profile package audits, and live/portable parity passed; the full release gate remains blocked only by the pre-existing missing runtime prompt markdown file.

## Durable Memory

This workspace now uses portable-runtime/.codex/skills as the sole canonical skill authority. Update portable first, verify route/lifecycle/parity, then mirror to live. Do not recreate output/source-model.
