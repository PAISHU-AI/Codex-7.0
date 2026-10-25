---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-93-COMMERCIAL-MULTIMEDIA-SKILL-SYSTEM-REVIEW-RAG-CARDS-EC158418F0B1"
knowledge_id: "KB-93-COMMERCIAL-MULTIMEDIA-SKILL-SYSTEM-REVIEW-RAG-CARDS-EC158418F0B1"
title: "RAG Cards"
version: "1.3"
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
tags: ["商业内容", "多媒体", "Skill治理", "GPT-Image-2", "provider-adapter", "合规边界", "JD-93", "confidential", "待复核"]
supersedes: "10_知识文档_KB/rag-cards-ec158418f0b1__20260930.md"
superseded_by: null
---

# RAG Cards

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/commercial-multimedia-skill-system-review`
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 当前访问级别为 `confidential`。机密资料仅按现有权限在本地管理，禁止由本条外层整理推定正文可外送。
- 来源日期当前为 `null`；空值保持未知，不用采集、转换、文件生成或修改日期补造来源日期。
- `review_due_at=2026-09-17` 仅为复核期限，到期表示待复核，不直接判为失效；`last_verified_at=null` 不因外层整理而刷新。
- 对正文的后续处理须依据该 ID 的既有风险、访问和来源证据；本条说明不放宽原有权限，不增加事实结论或授权。

## Core knowledge

### 本地有界审阅记录

策略、文案、视觉、视频、文件和Provider各有职责；旧工具参数不能当作当次事实。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


# RAG Cards

## Card 1: 商业多媒体 Skill 为什么不能做成一个万能 Skill？

因为商业内容涉及策略、文案、图片、视频、文件载体、provider 调用和合规边界。把全部职责塞进一个 Skill 会导致触发过宽、验证困难、责任边界不清，并可能覆盖现有 PAISHU 内容链路。

## Card 2: 旧 AI 导出的平台能力能直接复用吗？

不能。旧对话中的平台、模型、接口、价格、生成限制和登录方式都可能过期。它们只能作为历史语境，使用前必须重新核验。

## Card 3: 商业图片内容应走什么链路？

先做内容策略，再写文案，再选择匹配 GPT-Image-2 垂直 Skill，最后由 GPT-Image-2 visual engine 执行。旧 Skill 包不得绕过这条治理链路。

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

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:e1414713c2fbed98c033940b1223e865ee5b517c6a54a2fec4e788e88812b024 freshness_status=pending_review supersedes=10_知识文档_KB/rag-cards-ec158418f0b1__20260930.md superseded_by=none -->
