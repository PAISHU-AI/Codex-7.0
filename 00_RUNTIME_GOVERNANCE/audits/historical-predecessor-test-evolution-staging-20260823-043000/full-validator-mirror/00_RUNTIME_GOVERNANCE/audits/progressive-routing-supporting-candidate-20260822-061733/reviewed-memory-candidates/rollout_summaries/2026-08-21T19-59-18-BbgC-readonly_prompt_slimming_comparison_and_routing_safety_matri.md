---
schema_version: paishu-memory/reviewed-rollout-candidate-v1
candidate_id: reviewed-rollout-01a025e8-07b8-7420-aafa-7e40ab64332a
thread_id: 01a025e8-07b8-7420-aafa-7e40ab64332a
created_at: 2026-08-22T15:39:46+08:00
updated_at: 2026-08-22T15:39:46+08:00
last_verified_at: 2026-08-22T15:39:46+08:00
source_hash: sha256:162d02a25eab1f1e84cafd24eda0e3c6071b10766b8359c7df15f1167d422e5a
source_authority: live-intake-not-authority
authority_scope: portable-candidate
freshness_status: intake-candidate
supersedes: none
superseded_by: none
content_class: redacted-rollout-summary
raw_live_copy: false
mutation_authority: false
---

# PAISHU Prompt 热路径复审与路由安全瘦身基线

## Scope and outcome

该记录是 Prompt/路由治理的只读 baseline。它区分自动注入、每轮必读、按需读取、审计参考和镜像，提出安全瘦身方向，但没有修改 Runtime、Portable、Live、Current、路由脚本或 Memory。

## Reusable findings

- 计算上下文负担前必须先建立真实 load-path inventory。Runtime 与 Live `AGENTS.md` 的字节镜像不能算两份独立热路径；Full Prompt 是审计参考时也不能计作日常自动负担。
- 仓库总文件体积、静态 marker 通过和 Skill catalog 大小都不能直接代表当前单轮上下文成本。
- 主要结构问题是 Authority、CEO/Cleaner/Governance Master/Content Design/Executive Owner、A1/A2、Portable/Live/Current 与 Queue 边界在多层重复展开。
- 合理方向是薄 Runtime、单源镜像、索引式 Full、仅保留项目差异的 `AGENTS.md`，以及由机器 registry/contract/validator 驱动的按需读取；建议目标不是已实现状态。

## Frozen routing safety contract

必须保持 Gate 顺序：CEO → Cleaner → Governance Master → Content Design → Executive Owner → Skill。

- CEO 命中后是同类唯一入口；handoff 必须原样保留 `route_contract`、`mode`、`match_reason`、`scope`。
- Cleaner 只在 CEO miss 后评估；S1/S2 与 P0–P4 正交，高风险治理资产保持独立 review-only。
- Governance Master 仅在 CEO/Cleaner narrow-owner miss 后进行跨域只读协调，不直接 dispatch 或 mutation。
- Content Design 在前三个控制面未保留任务后处理 final/near-final 内容；缺源材料或知识时必须 waiting_input。
- Executive Owner 每阶段恰好一个 primary；Owner registry、Skill route 和权限模型不能因文字瘦身而改变。
- Portable 是唯一源权威；Live 和 Current 的同步、fresh-session discovery、checksum、restore、freshness 与 release 是独立后续门。

## Acceptance matrix

任何候选必须逐字段比较新旧 `delegate/accept`、scope、mode、reason、handoff、primary owner、blocked actions、`mutation_authority` 和 `direct_dispatch`。旧正例不再触发、旧反例从拒绝变默认继续、Gate 顺序变化、Owner 多主、Skill 缺失或权限扩大都应废弃候选。

既有 Portable/Live Memory 或敏感命名 Finding 必须与瘦身候选的增量回归分离，不能被候选“顺手修复”或误归因。

<!-- PAISHU_META updated_at=2026-08-22T15:39:46+08:00 last_verified_at=2026-08-22T15:39:46+08:00 authority_scope=portable-candidate source_hash=sha256:162d02a25eab1f1e84cafd24eda0e3c6071b10766b8359c7df15f1167d422e5a freshness_status=intake-candidate supersedes=none -->
