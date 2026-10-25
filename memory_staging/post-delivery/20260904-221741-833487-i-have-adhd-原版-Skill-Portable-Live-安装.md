# Post-Delivery Memory Proposal: i-have-adhd 原版 Skill Portable/Live 安装

Schema: `paishu/post-delivery-memory-proposal-v1`
Mutation Authority: `false`
Portable Promotion: pending separately compiled, exact-target, plan-bound A3
Live Mirror: pending later exact-target A4 from verified Portable

Read When: Before continuing or auditing this delivered work.
Owner: Project assistant.
Update Trigger: The deliverable changes, is superseded, moved, or invalidated.
Validation: Re-run or re-check the validation items below.

## Timestamp

20260904-221741-833487

## Summary

从 ayghri/i-have-adhd 固定 commit 58494af 安装显式调用版，保留 MIT 来源；未导入 hooks/plugin/always-on，未重建 Current。

## Deliverables

- portable-runtime/.codex/skills/i-have-adhd

## Validation

- frontmatter 337/337、execution tiers 337、source review 337、route verification、lifecycle、focused 10-rule checks 与 Portable/Live exact parity 均通过；overall audit 仅受既有 memory drift 与 sensitive-name review hits 影响。

## Durable Memory

i-have-adhd 使用固定上游 commit，Codex 兼容仅移除不支持的 frontmatter key、改用 $i-have-adhd、加入单一路由与无持久化边界；显式调用，禁止 hooks/always-on。
