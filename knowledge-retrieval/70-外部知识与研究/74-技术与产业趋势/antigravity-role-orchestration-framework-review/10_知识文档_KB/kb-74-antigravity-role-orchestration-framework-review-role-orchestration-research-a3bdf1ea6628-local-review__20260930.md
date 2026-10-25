---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-74-ANTIGRAVITY-ROLE-ORCHESTRATION-FRAMEWORK-REVIEW-ROLE-ORCHESTRATION-RESEARCH-A3BDF1EA6628"
knowledge_id: "KB-74-ANTIGRAVITY-ROLE-ORCHESTRATION-FRAMEWORK-REVIEW-ROLE-ORCHESTRATION-RESEARCH-A3BDF1EA6628"
title: "Role Orchestration Framework Research"
version: "1.3"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["fact", "judgment"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: "2026-07-27"
review_due_at: "2026-09-17"
effective_until: null
tags: ["角色编排", "workflow", "multi-skill", "external-framework", "待核验", "JD-74", "confidential", "待复核"]
supersedes: "10_知识文档_KB/role-orchestration-research-a3bdf1ea6628__20260930.md"
superseded_by: null
---

# Role Orchestration Framework Research

## Applicable scope

- Proposed mapping: `70-外部知识与研究/74-技术与产业趋势/antigravity-role-orchestration-framework-review`
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 当前访问级别为 `confidential`。机密资料仅按现有权限在本地管理，禁止由本条外层整理推定正文可外送。
- 来源日期当前为 `null`；空值保持未知，不用采集、转换、文件生成或修改日期补造来源日期。
- `review_due_at=2026-09-17` 仅为复核期限，到期表示待复核，不直接判为失效；`last_verified_at=null` 不因外层整理而刷新。
- 对正文的后续处理须依据该 ID 的既有风险、访问和来源证据；本条说明不放宽原有权限，不增加事实结论或授权。

## Core knowledge

### 本地有界审阅记录

角色任务约束工具输出为可抽象结构；外部产品能力仍未核验，Task措辞不提供权限。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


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

## Evidence and source mapping

- Legacy KB: `kb/role-orchestration-research.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but it remains review/pending_review/confidential and is local-only.

## Usage boundary

- Use only for authorized local review. Do not publish, retrieve as active, or send this confidential content to a provider/vector/runtime.

## Review record

- 2026-09-30：完成本地有界正文核查、已确认联系字段去标识及阅读权限边界修正；既有安全 hold 和对外再用限制保持。

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:6b03fef75b4c92b2b583e39b870b78ac1faa562a7f1a55b45694a18f5435e86f freshness_status=pending_review supersedes=10_知识文档_KB/role-orchestration-research-a3bdf1ea6628__20260930.md superseded_by=none -->
