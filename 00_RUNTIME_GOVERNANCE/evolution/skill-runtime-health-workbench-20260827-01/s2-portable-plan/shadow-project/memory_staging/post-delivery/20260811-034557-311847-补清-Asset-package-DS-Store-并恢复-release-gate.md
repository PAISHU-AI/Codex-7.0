# Post-Delivery Memory Proposal: 补清 Asset package .DS_Store 并恢复 release gate

Schema: `paishu/post-delivery-memory-proposal-v1`
Mutation Authority: `false`
Portable Promotion: pending separately compiled, exact-target, plan-bound A3
Live Mirror: pending later exact-target A4 from verified Portable

Read When: Before continuing or auditing this delivered work.
Owner: Project assistant.
Update Trigger: The deliverable changes, is superseded, moved, or invalidated.
Validation: Re-run or re-check the validation items below.

## Timestamp

20260811-034557-311847

## Summary

删除晚生成的 Asset package ZIP/.DS_Store 与根目录 .DS_Store，恢复 cleanup_targets=0，并重跑 PAISHU-Codex-Current final release gate 通过。

## Deliverables

- Asset package ZIP/Current/PAISHU-Codex-Current.zip

## Validation

- final_release_check.sh --package PAISHU-Codex-Current PASS; cleanup_targets=0; package_freshness_ok=1

## Durable Memory

macOS 可能在长验证期间重新写入 .DS_Store；若 release gate 只剩 .DS_Store residue，应固定精确路径，删除后立刻复跑 final_release_check。
