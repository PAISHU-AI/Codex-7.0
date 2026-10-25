---
title: "Antigravity 角色编排框架研究卡"
source_asset: "06_RESEARCH/antigravity-role-orchestration-framework-review"
source_id: "RES-ROLE-ORCHESTRATION-001"
source_status: "review"
source_owner: "PAISHU Research Owner + Knowledge Base Architect"
vector_publish_status: "staged"
retrieval_policy: "non-retrievable-until-review"
last_reviewed_at: "2026-07-27"
access_tier: "confidential"
language: "zh-CN"
---

# Antigravity 角色编排框架研究卡

来源资产：`knowledge-retrieval/06_RESEARCH/antigravity-role-orchestration-framework-review`

## rag-cards

# RAG Cards

## Card 1: 角色编排框架的核心字段是什么？

核心字段是 Role、Task、Constraint、Tool/Skill 和 Output。Role 定职责边界，Task 定输入与完成标准，Constraint 定安全和事实边界，Tool/Skill 定可调用能力，Output 定交付与未验证项。

## Card 2: 这个研究卡能当成当前外部产品事实吗？

不能。来源上下文不完整，外部产品能力、API、角色模型和集成方式全部需要重新核验。本卡只保留抽象研究价值。

## Card 3: 多 Skill 调用的主要风险是什么？

主要风险是触发过宽、职责重叠、权威不清、provider adapter 占领通用意图，以及 Skill 越权修改 Runtime。

## role-orchestration-research

# Role Orchestration Framework Research

## 1. 研究定位

本研究卡记录一种“角色编排”视角：把复杂任务拆为角色、任务、约束、工具和输出契约，而不是只写一个长提示词。

来源上下文不完整，且标题涉及外部产品语境。所有外部能力声明均为 `待审核`。

## 2. 可复用抽象

### 2.1 Role

Role 描述执行者的职责边界，不是人格表演。应包含：

- 负责什么。
- 不负责什么。
- 能调用什么工具或下游能力。
- 输出由谁验收。
- 遇到缺资料时如何停下。

### 2.2 Task

Task 应明确：

- 输入材料。
- 完成标准。
- 步骤边界。
- 失败条件。
- 是否可拆分。

Task 不应隐含授权。写着“执行”不等于可以删除、发布、安装、登录或同步。

### 2.3 Constraint

Constraint 应覆盖：

- 安全边界。
- 事实核验。
- 平台权限。
- 数据脱敏。
- 知识库来源。
- 输出格式。

外部产品或 provider 的能力只能作为待核验变量。

### 2.4 Tool / Skill

多 Skill 调用应避免：

- 同一意图被多个 Skill 抢占。
- 上下游权威不清。
- Skill 直接越权修改 Runtime。
- provider adapter 占领通用意图。

PAISHU 中应优先使用当前 Custom Agent、owner 和 Skill 边界，而不是照搬外部产品的角色模型。

### 2.5 Output

输出应包含：

- 主要结论。
- 已使用来源。
- 未验证项。
- 下一步 handoff。
- 不允许自动执行的动作。

## 3. 待核验问题

- 外部产品是否真实支持该角色模型。
- 是否存在当前官方文档或 API 说明。
- 与 Codex Skill / Custom Agent / MCP / Plugin 边界是否等价。
- 是否需要 provider adapter，还是只吸收抽象工作流。
- 是否含登录、权限、远程执行或数据上传要求。

## 4. 复用建议

短期只作为研究卡读取。若未来要吸收，应优先沉淀为：

- role/task/constraint/output schema。
- 多 owner handoff checklist。
- external adapter review checklist。

不要直接创建 active Skill 或 Runtime 路由。
