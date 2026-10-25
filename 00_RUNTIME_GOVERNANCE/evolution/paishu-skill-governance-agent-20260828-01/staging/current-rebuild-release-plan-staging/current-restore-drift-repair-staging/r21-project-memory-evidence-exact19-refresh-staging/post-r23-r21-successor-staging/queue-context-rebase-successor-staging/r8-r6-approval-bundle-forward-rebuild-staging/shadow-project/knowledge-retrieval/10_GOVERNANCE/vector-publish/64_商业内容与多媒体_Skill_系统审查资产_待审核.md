---
title: "商业内容与多媒体 Skill 系统审查资产"
source_asset: "10_GOVERNANCE/commercial-multimedia-skill-system-review"
source_id: "GOV-COMMERCIAL-MULTIMEDIA-SKILL-001"
source_status: "review"
source_owner: "PAISHU Content / Creative Owner + PAISHU Rule Governor + Knowledge Base Architect"
vector_publish_status: "staged"
retrieval_policy: "non-retrievable-until-review"
last_reviewed_at: "2026-07-27"
access_tier: "confidential"
language: "zh-CN"
---

# 商业内容与多媒体 Skill 系统审查资产

来源资产：`knowledge-retrieval/10_GOVERNANCE/commercial-multimedia-skill-system-review`

## commercial-multimedia-skill-system

# Commercial Multimedia Skill System Review

## 1. 定位

商业内容与多媒体 Skill 系统的核心不是堆叠生成能力，而是把“卖点判断、内容策略、文案、视觉、视频、文件交付、合规边界”拆成可验证的 owner 链路。

本资产用于审查和吸收旧对话中的方法，不用于直接创建或安装新 Skill。

## 2. 审查框架

### 2.1 内容链路优先

商业内容生产应先回答：

- 卖给谁。
- 为什么现在买。
- 证据是什么。
- 反对意见是什么。
- 渠道语境是什么。
- 哪些承诺不能说。

没有这个层，图片、视频和课程包都会变成无目标生成。

### 2.2 Skill 边界拆分

建议边界：

- 策略 owner：定位、受众、offer、渠道、合规风险。
- 文案 owner：标题、卖点、正文、CTA、平台语气。
- 静态图 owner：只走当前 GPT-Image-2 still-image system。
- 视频 owner：只在明确视频交付时处理镜头和节奏。
- Office/file owner：PPT、PDF、Word、HTML、表格等载体。
- Provider adapter：只承接显式平台调用，不占领通用意图。

一个 Skill 不应同时宣称拥有全部边界。

### 2.3 Provider 能力核验

旧对话中出现的平台名、模型名、接口、价格、素材限制、分辨率、视频时长、参考图能力和登录方式都属于时效性事实。使用前必须重新核验，不得写入 PAISHU active 方法。

### 2.4 合规边界

商业内容尤其要避免：

- 官方授权暗示。
- 收益保证。
- 未核验的项目进展。
- 未授权案例和客户名称。
- 夸大 AI 工具或课程效果。
- 把学习资料包装成官方认证。

### 2.5 与现有链路的关系

当前 PAISHU 商业内容图片链路应保持：

`content-strategy-master -> ad-copywriter -> matching GPT-Image-2 vertical -> gpt-image-2-visual-engine`

旧材料只能作为补充审查素材，不能新建一个覆盖全部流程的“商业万能 Skill”。

## 3. 复用清单

吸收商业多媒体材料时，保留：

- 内容生产链路的检查问题。
- prompt 和素材 brief 的结构字段。
- 交付 QA 清单。
- provider adapter 的边界意识。
- 合规风险提示。

不保留：

- 旧平台能力声明。
- 自动安装流程。
- 未脱敏案例。
- 宽泛的万能 Skill 承诺。
- 直接调用外部服务的动作。

## 4. 使用方式

当未来遇到商业内容 Skill 包、海报 SOP、视频营销包、课程包或知识产品交付链路时，先用本资产判断它应该进入：

- `02_SOP`：稳定流程。
- `05_CASES`：脱敏案例。
- `06_RESEARCH`：外部能力研究。
- `10_GOVERNANCE`：Skill 或 provider 边界治理。

不要直接进入 Runtime。

## rag-cards

# RAG Cards

## Card 1: 商业多媒体 Skill 为什么不能做成一个万能 Skill？

因为商业内容涉及策略、文案、图片、视频、文件载体、provider 调用和合规边界。把全部职责塞进一个 Skill 会导致触发过宽、验证困难、责任边界不清，并可能覆盖现有 PAISHU 内容链路。

## Card 2: 旧 AI 导出的平台能力能直接复用吗？

不能。旧对话中的平台、模型、接口、价格、生成限制和登录方式都可能过期。它们只能作为历史语境，使用前必须重新核验。

## Card 3: 商业图片内容应走什么链路？

先做内容策略，再写文案，再选择匹配 GPT-Image-2 垂直 Skill，最后由 GPT-Image-2 visual engine 执行。旧 Skill 包不得绕过这条治理链路。
