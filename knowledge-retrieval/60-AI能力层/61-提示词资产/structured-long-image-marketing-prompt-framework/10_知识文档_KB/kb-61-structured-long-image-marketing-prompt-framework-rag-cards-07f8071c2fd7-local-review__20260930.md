---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-61-STRUCTURED-LONG-IMAGE-MARKETING-PROMPT-FRAMEWORK-RAG-CARDS-07F8071C2FD7"
knowledge_id: "KB-61-STRUCTURED-LONG-IMAGE-MARKETING-PROMPT-FRAMEWORK-RAG-CARDS-07F8071C2FD7"
title: "结构化长图营销提示词 RAG 卡片"
version: "1.3"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["action", "judgment"]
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
tags: ["长图营销", "Segment", "结构化提示词", "视觉一致性", "内容生产SOP", "详情页", "JD-61", "confidential", "待复核"]
supersedes: "10_知识文档_KB/rag-cards-07f8071c2fd7__20260930.md"
superseded_by: null
---

# 结构化长图营销提示词 RAG 卡片

## Applicable scope

- Proposed mapping: `60-AI能力层/61-提示词资产/structured-long-image-marketing-prompt-framework`
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 当前访问级别为 `confidential`。机密资料仅按现有权限在本地管理，禁止由本条外层整理推定正文可外送。
- 来源日期当前为 `null`；空值保持未知，不用采集、转换、文件生成或修改日期补造来源日期。
- `review_due_at=2026-09-17` 仅为复核期限，到期表示待复核，不直接判为失效；`last_verified_at=null` 不因外层整理而刷新。
- 对正文的后续处理须依据该 ID 的既有风险、访问和来源证据；本条说明不放宽原有权限，不增加事实结论或授权。

## Core knowledge

### 本地有界审阅记录

长图先锁全局视觉再拆传播任务；段数和生成参数为方法建议，不构成当前模型能力。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


# 结构化长图营销提示词 RAG 卡片

## Read When

需要快速检索“长图 Segment 怎么拆、如何保持风格统一、如何写结构化提示词”时读取。

## Owner

PAISHU 内容生产负责人 + Knowledge Base Architect。

## Update Trigger

主 SOP、字段模板、验收标准或图片生成治理路径变化时更新。

## Validation

问答必须自包含，不引用原始对话正文。平台和模型能力相关内容默认 `待审核`。

---

Q：营销长图提示词应该先写什么？
A：先写全局视觉规则，包括主体、色彩、字体、构图、材质/光影和禁止项。没有全局视觉锁，后续 Segment 很容易风格漂移。
标签：长图, Segment, 视觉一致性
同义问法：长图怎么保持风格统一；详情页分段图怎么不跑偏；生成长图先锁什么
置信度：中
元数据：{id: SOP-LONG-IMAGE-PROMPT-QA-001 | owner: PAISHU | status: review | source: AIEXP-20260727-CONV-0211 | tier: confidential}

---

Q：长图 Segment 应该怎么拆？
A：每个 Segment 只承担一个传播任务。推荐顺序是封面钩子、痛点场景、方案机制、证据对比、细节步骤和 CTA 转化。通常控制在 4-8 段，超过 8 段应拆成两套长图。
标签：长图, 内容结构, 营销流程
同义问法：详情页应该拆几段；长图每屏写什么；营销长图顺序怎么排
置信度：中
元数据：{id: SOP-LONG-IMAGE-PROMPT-QA-002 | owner: PAISHU | status: review | source: AIEXP-20260727-CONV-0211 | tier: confidential}

---

Q：为什么不要把每个 Segment 写成完全独立的 prompt？
A：完全独立的 prompt 容易丢失上下文，导致主体、色彩、字体和画面边缘不一致。更稳的做法是在一个完整结构里写清所有 Segment、全局规则和连续性要求，执行时再逐段生成和回看修正。
标签：Segment, 连续生成, 拼接
同义问法：为什么分段 prompt 会跑偏；长图拼接为什么不一致；Segment 要不要分开写
置信度：中
元数据：{id: SOP-LONG-IMAGE-PROMPT-QA-003 | owner: PAISHU | status: review | source: AIEXP-20260727-CONV-0211 | tier: confidential}

---

Q：每个 Segment 必须包含哪些字段？
A：至少包含 segment_id、role、headline、copy_points、visual_subject、composition、background、style_lock、continuity_reference、text_area、cta 和 negative_constraints。字段越自包含，后续生成和人工复核越稳定。
标签：JSON, Segment字段, 提示词模板
同义问法：Segment JSON 要写哪些字段；长图提示词字段有哪些；详情页提示词模板怎么写
置信度：中
元数据：{id: SOP-LONG-IMAGE-PROMPT-QA-004 | owner: PAISHU | status: review | source: AIEXP-20260727-CONV-0211 | tier: confidential}

---

Q：结构化长图完成后怎么验收？
A：按 7 项检查：单段可读、整体连贯、视觉一致、拼接自然、文案克制、事实可证、合规可控。任何一项失败，都应回到对应 Segment 修复，而不是继续堆新画面。
标签：验收, 长图, 合规
同义问法：长图生成后怎么检查；详情页拼接怎么验收；营销长图合格标准
置信度：中
元数据：{id: SOP-LONG-IMAGE-PROMPT-QA-005 | owner: PAISHU | status: review | source: AIEXP-20260727-CONV-0211 | tier: confidential}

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

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:2f16abf6bcee778c269f288ca60d659427f97502a5a844fbb938cf10af8cdf69 freshness_status=pending_review supersedes=10_知识文档_KB/rag-cards-07f8071c2fd7__20260930.md superseded_by=none -->
