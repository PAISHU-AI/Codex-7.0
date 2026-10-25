---
schema_version: paishu-memory/reviewed-rollout-candidate-v1
candidate_id: reviewed-rollout-01a024bb-a72e-7322-b61d-6d22317b3db1
thread_id: 01a024bb-a72e-7322-b61d-6d22317b3db1
created_at: 2026-08-22T15:39:46+08:00
updated_at: 2026-08-22T15:39:46+08:00
last_verified_at: 2026-08-22T15:39:46+08:00
source_hash: sha256:f8b5b634c2e2ab925dfc211b7b0069ea658c320444ac8293cb2bedc66b965ae3
source_authority: live-intake-not-authority
authority_scope: portable-candidate
freshness_status: intake-candidate
supersedes: none
superseded_by: none
content_class: redacted-rollout-summary
raw_live_copy: false
mutation_authority: false
---

# PAISHU Agent 经验复用与 Memory Hub 架构边界

## Scope and outcome

该记录解释 Skill、Wiki、CodeGraph、Chat Memory 与 Memory Hub 的分工和价值。它是只读架构判断，不证明真实 Memory Hub 已部署，也不授权实施、同步或写入知识资产。

## Reusable architecture

PAISHU 的可复用四层模型是：

1. 原始材料与权威源：真实文档、代码、数据和获准事实。
2. 结构化知识资产：经审核的 Wiki、SOP、术语和可复用规则。
3. 可重建检索投影：目录、关键词、全文、向量、混合检索和 CodeGraph。
4. 执行层：Agent、数字员工、工具、审批、审计和受控能力升级。

Skill 承载验证过的程序和检查；Wiki 承载团队规则和产品知识；CodeGraph 承载代码模块、依赖和调用链；Chat Memory 提供历史决策与偏好线索；Memory Hub 更适合作为审核、权限、版本、失效、检索和分发中枢，而不是无边界的单一事实数据库。

## Retrieval and authority gates

- 关键词检索应保留为基线；向量或混合检索按真实召回问题、规模和跨文档综合需求引入。
- 权限和 metadata filtering、reranking 不能替代 `source_uri` 回读；重要结论必须回到权威源。
- 检索投影是 derived state，不能反向覆盖事实源。
- 一次 Agent 行为或 Chat Memory 不能未经审核自动升级成 Skill、Wiki 事实或 Runtime authority。

## Decision boundary

长期项目、重复交付和多 Agent 协作更可能从该架构获益；一次性对话可能不值得承担建设成本。若要求落地，必须先盘点真实目录、数据源、权限、服务、版本和验证证据，不能从架构图推断系统已运行。

<!-- PAISHU_META updated_at=2026-08-22T15:39:46+08:00 last_verified_at=2026-08-22T15:39:46+08:00 authority_scope=portable-candidate source_hash=sha256:f8b5b634c2e2ab925dfc211b7b0069ea658c320444ac8293cb2bedc66b965ae3 freshness_status=intake-candidate supersedes=none -->
