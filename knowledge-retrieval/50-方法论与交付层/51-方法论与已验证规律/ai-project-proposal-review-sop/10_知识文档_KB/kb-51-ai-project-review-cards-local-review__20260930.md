---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-AI-PROJECT-REVIEW-CARDS"
knowledge_id: "KB-51-AI-PROJECT-REVIEW-CARDS"
title: "AI 项目执行方案审查检索卡片"
version: "1.1"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment", "action"]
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
tags: ["AI项目", "方案审查", "检索卡片", "人机协作"]
supersedes: "10_知识文档_KB/AI项目执行方案审查检索卡片__20260917.md"
superseded_by: null
---

# AI 项目执行方案审查检索卡片

## Applicable scope

- Accepted semantic home: `50-方法论与交付层/51-方法论与已验证规律/ai-project-proposal-review-sop`
- Semantic home and stable ID: `accepted_for_landing`; content applicability review and freshness verification remain pending.

## Core knowledge

### 本地有界审阅记录

AI项目方案按文档类型、目标、交付边界和验收审查；方法问题可整理，具体项目事实不自动公开。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


# AI 项目执行方案审查 RAG 卡片

## Card 1：什么时候使用 AI 项目方案审查 SOP？

Q：什么时候用 AI 项目方案审查 SOP？  
A：当用户需要判断一个 AI 项目方案是否可执行、是否需要收缩 MVP、是否缺少成本/风险/验收、是否要改成更落地的新版本时使用。它适用于 AI 自动化、内容生产系统、智能体、客户交付方案和内部工具方案。  
同义问法：这份 AI 方案有没有问题？项目方案怎么审？怎么把 AI 项目方案改得更落地？  
元数据：{id: SOP-AI-PROPOSAL-RAG-001 | owner: PAISHU | status: review | source: SOP-AI-PROPOSAL-REVIEW-001 | tier: confidential}

## Card 2：AI 项目方案最先审什么？

Q：AI 项目方案第一步审什么？  
A：先判断文档类型：概念方案、销售方案、技术方案、执行方案或混合方案。不同类型的缺口不同。概念方案要收缩成可验证目标；销售方案要补交付边界；技术方案要补业务场景和验收；执行方案要补责任、时间、风险和成本。  
同义问法：方案审查从哪里开始？怎么判断方案是概念还是执行？方案包装好但不落地怎么办？  
元数据：{id: SOP-AI-PROPOSAL-RAG-002 | owner: PAISHU | status: review | source: SOP-AI-PROPOSAL-REVIEW-001 | tier: confidential}

## Card 3：什么是 AI 项目七维审查？

Q：AI 项目方案要按哪些维度审？  
A：按目标、范围、人机协作、技术依赖、时间线、成本、风险验收七个维度审查。目标看是否解决真实问题；范围看是否有 MVP；人机协作看人和 AI 的职责边界；技术依赖看 API、数据和降级方案；时间线看是否现实；成本看是否完整；风险验收看是否可控可测。  
同义问法：AI 项目方案审查维度有哪些？怎么检查项目是否可执行？AI 方案落地要看哪些点？  
元数据：{id: SOP-AI-PROPOSAL-RAG-003 | owner: PAISHU | status: review | source: SOP-AI-PROPOSAL-REVIEW-001 | tier: confidential}

## Card 4：人决策 + AI 输出怎么写进方案？

Q：AI 项目里人和 AI 怎么分工？  
A：人负责方向判断、客户沟通、最终审核、风险判断和交付承诺；AI 负责初稿生成、结构化输出、批量处理、版本对比和辅助检索。方案不能写成 AI 全自动负责一切，应该写成“人决策 + AI 输出 + 人复核”。  
同义问法：AI 项目人机协作怎么设计？AI 能不能全自动交付？什么工作必须人负责？  
元数据：{id: SOP-AI-PROPOSAL-RAG-004 | owner: PAISHU | status: review | source: SOP-AI-PROPOSAL-REVIEW-001 | tier: confidential}

## Card 5：方案升级建议怎么输出？

Q：审查后怎么给方案修改建议？  
A：按 P0-P3 输出。P0 是不改就无法执行的问题，P1 是影响客户理解或交付质量的问题，P2 是表达清晰度问题，P3 是可延后优化的问题。每条建议写成“问题 -> 影响 -> 修改动作 -> 验收标准”，避免只给泛泛意见。  
同义问法：方案审查意见怎么写？怎么给项目方案排优先级？怎么输出可执行修改清单？  
元数据：{id: SOP-AI-PROPOSAL-RAG-005 | owner: PAISHU | status: review | source: SOP-AI-PROPOSAL-REVIEW-001 | tier: confidential}

## Evidence and source mapping

- Legacy KB: `kb/rag-cards.md`
- Registered source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is a landed non-current review document. Semantic home and stable ID are `accepted_for_landing`; content applicability review, freshness verification, and current selection remain pending.

## Usage boundary

- Do not treat this landed review document as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- 2026-09-30：完成本地有界正文核查、已确认联系字段去标识及阅读权限边界修正；既有安全 hold 和对外再用限制保持。

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.
