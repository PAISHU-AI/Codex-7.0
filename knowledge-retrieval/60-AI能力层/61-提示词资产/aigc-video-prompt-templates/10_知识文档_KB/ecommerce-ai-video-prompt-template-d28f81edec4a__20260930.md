---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A"
knowledge_id: "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A"
title: "电商AI视频生成专业提示词模板"
version: "1.3"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02", "SRC-20260917-001-03"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/ecommerce-ai-video-prompt-template.docx"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: "2026-07-30"
review_due_at: "2026-09-17"
effective_until: null
tags: ["JD-61", "internal", "待复核"]
supersedes: "10_知识文档_KB/ecommerce-ai-video-prompt-template-d28f81edec4a__20260929.md"
superseded_by: null
---

# 电商AI视频生成专业提示词模板

## Applicable scope

本卡只整理登记 DOCX 自述更新日期为 2026-07-27 的历史电商视频提示词结构，供内部审阅。它不验证实际商品属性、品牌许可、平台能力、广告效果或当前 API。完整旧模板保留在历史正式 MD。

## Core knowledge

登记 DOCX 用五类任务模板组织电商视频的提示字段，另按商品品类编排描述词与虚构示例。以下是文内作者当时的模板设计，不是已验证的商品或视频生成事实。

| 模板族 | 历史模板保留的独特内容 | 原生 DOCX 定位 |
| --- | --- | --- |
| A：产品展示 | 将主体的可见外观、动作、景别／运镜、光线、场景、氛围与风格拆成字段，用于从文字组织产品展示镜头。 | 顶层段落 P22–P28；表 T9 |
| B：商品图驱动 | 以已有商品图作为参考输入，在模板中分列商品主体变化与背景变化，并写入“外观保持一致”的目标约束；这不证明生成结果会实际一致。 | P22–P28；T10 |
| C：品牌多镜头 | 用连续镜头字段区分原料／工艺／场景、产品细节与成品展示。其镜头顺序只是历史示例，不代表广告主张已经举证。 | P22–P28；T11 |
| D：多参考素材 | 分开指定商品图、参考视频与背景音频在历史示例中的用途，并说明首尾参考画面的关系；素材许可与目标模型支持范围待核。 | P22–P28；T12 |
| E：服饰场景 | 依“主体—服装—环境”组织模特外观、服装材质及垂坠等可见属性、拍摄环境与动作。 | P22–P28；T13 |

文内词典按运镜、光影、氛围，以及美妆护肤、服饰、数码设备和食品等品类整理可见材质与动作词；六类虚构示例覆盖精华液、服装、手机、家居香薰、食品和果茶。词典和示例只作为历史提示字段索引，不保证商品真实属性、广告效果或第三方内容可复用。（DOCX P29–P47；T14–T25）

补充的历史撰写约束：以真实商品信息核对参考图与目标外观，在服装场景先写静态造型再写动态，并把布料物理属性作为单独字段；旧文还建议避免让生成画面承担精确文字。上述均为作者方法建议，不能替代商品证明、模型实测或人工成片检查。（DOCX P48–P56；T26–T28）

## Evidence and source mapping

- 直接来源：`SRC-20260917-001-02`，`00_知识源文件_SOURCE/SRC-20260917-001/ecommerce-ai-video-prompt-template.docx`，真实 SHA-256 `512e084f7827c7d610d67ca0fca795e862317400ee763d4410647f216814d1b0`。P/T 指 DOCX 正文顶层段落／表格顺序，不是页面定位。
- 同资产登记的 `SRC-20260917-001-01` 是短剧／漫剧模板 DOCX；`SRC-20260917-001-03` 是派生转换摘要。两者保持资产级登记关系，不为电商模板的模型或权利断言背书。
- 前版 `ecommerce-ai-video-prompt-template-d28f81edec4a__20260925.md` 保留原字节，供逐字追溯旧示例和被隔离的模型/API 表。原生文本映射检查只证明来源对应，不证明时效、许可或效果。

## Conflicts, uncertainty, and missing information

- 六类示例并无实际商品档案、素材来源、品牌授权或广告效果证据；不得把示例中的属性、包装、功效、视觉结果当成真实产品声明。
- 旧版的模型版本、素材上限、时长、分辨率、字数限制、API 路径与参数、语言支持和生成效果未获现时独立核验；本卡不继承为操作说明。
- 登记 DOCX 顶层段落 P7 自述“更新日期：2026-07-27”；这是来源自述更新日，不证明首次发表日、现行模型/API 能力、广告或生成效果，也不是独立核验日期。原发日期未确认，因此 `source_date` 保持 null；`last_verified_at` 仍为 null。
- 逾期 `review_due_at` 仅表示待复核；原生 DOCX 的可读结构不等于模型实测或权利审查。

## Usage boundary

仅供 `review/internal` 的历史模板结构审查。实际制作前须用已核商品事实、授权素材及目标模型现行一方说明重建提示词并检查成片；不据本卡激活检索、调用 Provider、写向量或对外发布。

## Review record

- 2026-09-30：明确 DOCX 自述更新日与未知原发日的区别；保留现有待复核、权利与能力边界。

- 2026-09-29：从已登记 DOCX 提取有限任务模板和品类约束，纠正前版正式 `Core knowledge` 中直贴旧 YAML 与未核模型/API 表的呈现；旧版及原 SOURCE 留存。本次整理不是整文时效、权利或效果的正式接受。

<!-- PAISHU_META created_at=2026-09-29T22:16:05+08:00 updated_at=2026-09-30T07:54:43+08:00 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:512e084f7827c7d610d67ca0fca795e862317400ee763d4410647f216814d1b0 freshness_status=pending_review supersedes=10_知识文档_KB/ecommerce-ai-video-prompt-template-d28f81edec4a__20260929.md superseded_by=none -->
