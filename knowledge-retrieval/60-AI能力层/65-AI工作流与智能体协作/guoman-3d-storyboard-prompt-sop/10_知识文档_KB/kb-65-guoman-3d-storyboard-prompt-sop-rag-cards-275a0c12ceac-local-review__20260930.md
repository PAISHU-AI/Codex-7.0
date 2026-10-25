---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-65-GUOMAN-3D-STORYBOARD-PROMPT-SOP-RAG-CARDS-275A0C12CEAC"
knowledge_id: "KB-65-GUOMAN-3D-STORYBOARD-PROMPT-SOP-RAG-CARDS-275A0C12CEAC"
title: "RAG Cards"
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
tags: ["分镜", "视觉叙事", "提示词", "3D风格", "镜头语言", "JD-65", "confidential", "待复核"]
supersedes: "10_知识文档_KB/rag-cards-275a0c12ceac__20260930.md"
superseded_by: null
---

# RAG Cards

## Applicable scope

- Proposed mapping: `60-AI能力层/65-AI工作流与智能体协作/guoman-3d-storyboard-prompt-sop`
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 当前访问级别为 `confidential`。机密资料仅按现有权限在本地管理，禁止由本条外层整理推定正文可外送。
- 来源日期当前为 `null`；空值保持未知，不用采集、转换、文件生成或修改日期补造来源日期。
- `review_due_at=2026-09-17` 仅为复核期限，到期表示待复核，不直接判为失效；`last_verified_at=null` 不因外层整理而刷新。
- 对正文的后续处理须依据该 ID 的既有风险、访问和来源证据；本条说明不放宽原有权限，不增加事实结论或授权。

## Core knowledge

### 本地有界审阅记录

故事动作转为分镜字段及连续性检查；只提供提示词结构，不授予生成工具执行权限。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


# RAG Cards

## Card 1: 剧情怎么拆成分镜？

先提炼主体、动作、变化和情绪转折，再拆成 3 到 5 个镜头：建立场景、引入主体、动作推进、情绪定格、结果收束。每个镜头必须承担不同叙事功能。

## Card 2: 单个分镜 prompt 应包含什么？

单镜头 prompt 建议包含 Story beat、Subject、Character continuity、Action、Camera、Composition、Environment、Lighting、Mood、Style lock 和 Negative constraints。

## Card 3: 这个 SOP 能直接生成图片吗？

不能。它只产出提示词结构。静态图生成必须走当前 GPT-Image-2 still-image system；视频或外部平台能力必须另行核验。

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

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:aece06dbb366d8391b19dbf94121459c360d7461130d0583172356b4d4065da3 freshness_status=pending_review supersedes=10_知识文档_KB/rag-cards-275a0c12ceac__20260930.md superseded_by=none -->
