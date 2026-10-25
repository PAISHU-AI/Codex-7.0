---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-74-ANTIGRAVITY-ROLE-ORCHESTRATION-FRAMEWORK-REVIEW-RAG-CARDS-21CDBE9F59DF"
knowledge_id: "KB-74-ANTIGRAVITY-ROLE-ORCHESTRATION-FRAMEWORK-REVIEW-RAG-CARDS-21CDBE9F59DF"
title: "RAG Cards"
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
supersedes: "10_知识文档_KB/rag-cards-21cdbe9f59df__20260930.md"
superseded_by: null
---

# RAG Cards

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


# RAG Cards

## Card 1: 角色编排框架的核心字段是什么？

核心字段是 Role、Task、Constraint、Tool/Skill 和 Output。Role 定职责边界，Task 定输入与完成标准，Constraint 定安全和事实边界，Tool/Skill 定可调用能力，Output 定交付与未验证项。

## Card 2: 这个研究卡能当成当前外部产品事实吗？

不能。来源上下文不完整，外部产品能力、API、角色模型和集成方式全部需要重新核验。本卡只保留抽象研究价值。

## Card 3: 多 Skill 调用的主要风险是什么？

主要风险是触发过宽、职责重叠、权威不清、provider adapter 占领通用意图，以及 Skill 越权修改 Runtime。

## Evidence and source mapping

- Legacy KB: `kb/rag-cards.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but it remains review/pending_review/confidential and is local-only.

## Usage boundary

- Use only for authorized local review. Do not publish, retrieve as active, or send this confidential content to a provider/vector/runtime.

## Review record

- 2026-09-30：完成本地有界正文核查、已确认联系字段去标识及阅读权限边界修正；既有安全 hold 和对外再用限制保持。

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:6b03fef75b4c92b2b583e39b870b78ac1faa562a7f1a55b45694a18f5435e86f freshness_status=pending_review supersedes=10_知识文档_KB/rag-cards-21cdbe9f59df__20260930.md superseded_by=none -->
