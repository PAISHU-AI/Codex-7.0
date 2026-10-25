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

