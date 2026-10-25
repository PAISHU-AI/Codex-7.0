# AIGC 视频提示词模板知识库

## Read When

- 需要生成、改写、审查或复用 AI 视频提示词模板时。
- 需要为短剧、漫剧、精品剧、电商商品视频建立镜头、分镜、画面、节奏、平台适配或负面提示词框架时。
- 需要把用户提供的两套 DOCX 模板作为本地知识库来源进行检索时。

## Owner

- PAISHU
- Knowledge Base Architect

## Scope

本资产把两套用户提供的 DOCX 提示词模板按原文与表格顺序抽取为 Markdown 知识库正文，并保留 DOCX 原件副本用于溯源。

## Knowledge Files

| ID | 知识库正文 | 来源 |
|---|---|---|
| `aigc-video-prompt-short-drama-comic-premium` | `kb/ai-short-drama-comic-premium-video-prompt-template.md` | `source/ai-short-drama-comic-premium-video-prompt-template.docx` |
| `aigc-video-prompt-ecommerce` | `kb/ecommerce-ai-video-prompt-template.md` | `source/ecommerce-ai-video-prompt-template.docx` |

## Validation

- DOCX 段落与表格按 Word body 顺序抽取。
- Markdown 正文保留原文字段、表格单元格文本和参考链接；知识库只增加 frontmatter 元数据。
- 来源文件 SHA-256、抽取文本 SHA-256 和计数记录在 `source/validation-summary.json`。

Copyright © 2026 by PAISHU. All rights reserved.

<!-- PAISHU_META updated_at=2026-07-30T13:55:51+08:00 last_verified_at=2026-07-30T13:55:51+08:00 authority_scope=project source_hash=sha256:05405c8d2348146bf53db7d4799b7127cb4586a6e972741d37168d5543b464b4 freshness_status=current supersedes=none -->
