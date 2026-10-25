---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-93-COMMERCIAL-MULTIMEDIA-SKILL-SYSTEM-REVIEW-COMMERCIAL-MULTIMEDIA-SKILL-SYSTEM-B48124AE166F"
knowledge_id: "KB-93-COMMERCIAL-MULTIMEDIA-SKILL-SYSTEM-REVIEW-COMMERCIAL-MULTIMEDIA-SKILL-SYSTEM-B48124AE166F"
title: "Commercial Multimedia Skill System Review"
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
supersedes: "10_知识文档_KB/commercial-multimedia-skill-system-b48124ae166f__20260930.md"
superseded_by: null
---

# Commercial Multimedia Skill System Review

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

## Evidence and source mapping

- Legacy KB: `kb/commercial-multimedia-skill-system.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but it remains review/pending_review/confidential and is local-only.

## Usage boundary

- Use only for authorized local review. Do not publish, retrieve as active, or send this confidential content to a provider/vector/runtime.

## Review record

- 2026-09-30：完成本地有界正文核查、已确认联系字段去标识及阅读权限边界修正；既有安全 hold 和对外再用限制保持。

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:e1414713c2fbed98c033940b1223e865ee5b517c6a54a2fec4e788e88812b024 freshness_status=pending_review supersedes=10_知识文档_KB/commercial-multimedia-skill-system-b48124ae166f__20260930.md superseded_by=none -->
