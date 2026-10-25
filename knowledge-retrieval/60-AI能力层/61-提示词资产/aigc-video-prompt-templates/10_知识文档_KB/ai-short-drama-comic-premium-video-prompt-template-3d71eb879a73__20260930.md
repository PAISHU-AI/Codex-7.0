---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73"
knowledge_id: "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73"
title: "AI短剧漫剧精品剧视频生成专业提示词模板"
version: "1.3"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02", "SRC-20260917-001-03"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/ai-short-drama-comic-premium-video-prompt-template.docx"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: "2026-07-30"
review_due_at: "2026-09-17"
effective_until: null
tags: ["JD-61", "internal", "待复核"]
supersedes: "10_知识文档_KB/ai-short-drama-comic-premium-video-prompt-template-3d71eb879a73__20260929.md"
superseded_by: null
---

# AI短剧漫剧精品剧视频生成专业提示词模板

## Applicable scope

本卡只整理登记 DOCX 自述更新日期为 2026-07-27 的历史提示词模板编排，供内部审阅。它不提供现行模型选型、API 参数、生成效果或素材使用许可。完整旧模板保留在历史正式 MD；本卡不把旧文的内嵌状态标签当成当前审核结论。

## Core knowledge

登记 DOCX 把短剧、漫剧和精品剧的提示词工作分成以下不同模板族。以下均是文内作者当时的组织建议，不是已验证的制作效果。

| 模板族 | 历史模板保留的独特内容 | 原生 DOCX 定位 |
| --- | --- | --- |
| 剧本 A–C | 核心设定含人物、冲突、情感线与结局方向；分集大纲为每集记录主线和结尾悬念；小说改编模板要求把获权原作转为按镜头分行的剧本，并分列台词。 | 顶层段落 P19–P24；表 T8–T10 |
| 角色 D–E | 先建立角色定妆基准图，再为跨镜头重复角色外观与服装描述；双人场景另写明各角色参考图和相对位置。 | P25–P29；T11–T14 |
| 分镜 F–G | 分镜表按镜头序号、时长、景别、运镜、画面、人物动作、台词、旁白和情绪分列；约束每镜头聚焦一个主要动作、重复角色锚点、避免把关键文字交给画面生成；不同叙事功能分配不同景别与节奏。 | P30–P34；T15–T17 |
| 视频 H–J | 区分单张分镜图驱动的镜头动态化、多镜头时间线和多参考素材的历史示例类型；分别描述主体动作、背景变化、镜头切换及参考素材关系。 | P35–P39；T18–T20 |
| 剧类示例与流程 | 文内以古风逆袭、职场反转、电影感多镜头、漫剧日常和英文短剧五类场景示范模板结构；另按剧本、角色定妆、分镜图、视频、配音、后期六阶段编排工作。示例是虚构演练，不证明平台能力或成片质量。 | P41–P47、P60–P66；T22–T26 |

补充的历史撰写建议：先确定静态造型再描述动态，剧集内统一画风与光线；先审一集样片再决定批量；角色和镜头约束应随分镜重复。它们作为作者方法判断保留，不把旧文的“最佳时长”、一致性提升百分比或画质口号当成已证实规则。（DOCX 表 T29）

## Evidence and source mapping

- 直接来源：`SRC-20260917-001-01`，`00_知识源文件_SOURCE/SRC-20260917-001/ai-short-drama-comic-premium-video-prompt-template.docx`，真实 SHA-256 `8fd0ad50f10ec0de6cf2cac5d4163f711abb821dc3cbbd9cd074ecf4800ebeda`。上表 P/T 是该 DOCX 正文顶层段落／表格顺序，不是分页或外部网页定位。
- 同资产登记的 `SRC-20260917-001-02` 是电商模板 DOCX；`SRC-20260917-001-03` 是派生转换摘要。两者保留原来源关系，但不作为本卡短剧模板或模型效果的独立证明。
- 前版 `ai-short-drama-comic-premium-video-prompt-template-3d71eb879a73__20260928.md` 保留原字节，供逐字追溯旧模板和被隔离的历史能力表。原生文本映射检查只支持“来源确实含此结构”，不证明事实、权利或现时适用。

## Conflicts, uncertainty, and missing information

- 登记材料未提供可覆盖原著、角色形象、肖像、音乐、参考图与参考视频的具体再用许可；小说改编与多素材模板只能作为待审类型。
- 旧版内的模型版本、时长、分辨率、素材数量、提示词上限、API 字段、语言支持、成本或效果数字未作现时独立核验；本卡不继承为操作参数或性能承诺。
- 登记 DOCX 顶层段落 P7 自述“更新日期：2026-07-27”；这是来源自述更新日，不证明首次发表日、现行模型/API 能力、广告或生成效果，也不是独立核验日期。原发日期未确认，因此 `source_date` 保持 null；`last_verified_at` 仍为 null。
- 原生 DOCX 的可读结构已核；页面渲染和生成效果未测试，逾期 `review_due_at` 只表示待复核。

## Usage boundary

仅供 `review/internal` 的历史模板结构审查。实际使用前须按目标模型现行一方文档核参数和功能、逐项核素材权利与具体内容声明；不据本卡激活检索、调用 Provider、写向量或对外发布。

## Review record

- 2026-09-30：明确 DOCX 自述更新日与未知原发日的区别；保留现有待复核、权利与能力边界。

- 2026-09-29：从已登记 DOCX 提取有限模板结构，纠正前版在正式 `Core knowledge` 直贴旧 YAML 与未核能力表的呈现；旧版与原 SOURCE 留存。此次整理不是 PAISHU 对整文时效、权利或效果的正式接受。

<!-- PAISHU_META created_at=2026-09-29T22:16:05+08:00 updated_at=2026-09-30T07:54:43+08:00 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:8fd0ad50f10ec0de6cf2cac5d4163f711abb821dc3cbbd9cd074ecf4800ebeda freshness_status=pending_review supersedes=10_知识文档_KB/ai-short-drama-comic-premium-video-prompt-template-3d71eb879a73__20260929.md superseded_by=none -->
