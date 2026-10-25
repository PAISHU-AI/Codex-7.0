# Post-Delivery Memory Proposal: paishu-vector-knowledge-service Skill 打包

Schema: `paishu/post-delivery-memory-proposal-v1`
Mutation Authority: `false`
Portable Promotion: pending separately compiled, exact-target, plan-bound A3
Live Mirror: pending later exact-target A4 from verified Portable

Read When: Before continuing or auditing this delivered work.
Owner: Project assistant.
Update Trigger: The deliverable changes, is superseded, moved, or invalidated.
Validation: Re-run or re-check the validation items below.

## Timestamp

20260812-230129-867143

## Summary

从 canonical portable runtime 打包 paishu-vector-knowledge-service Skill，生成 zip-compatible .skill 与同内容 .zip，并写入 MANIFEST.json 和 SHA256SUMS.txt。

## Deliverables

- 输出/Skill包与插件包/generated-skills/20260812-paishu-vector-knowledge-service-skill/

## Validation

- unzip -t .skill/.zip OK；shasum -a 256 -c OK；frontmatter/source-review/execution-tier audits OK；包内 retired brand/private-secret scan 0 hits。

## Durable Memory

单 Skill 打包继续限定为 portable Skill-only 包；不包含服务源码、数据库、.env、token、Live mirror 或 Current rebuild。
