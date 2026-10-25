# AIGC 视频提示词模板知识库治理说明

## Read When

- 修改本知识库正文、来源 DOCX、提示词模板结构或检索元数据时。
- 将短剧/漫剧/精品剧或电商 AI 视频提示词用于内容生产、课程、交付物或对外说明前。

## Owner

- PAISHU
- Knowledge Base Architect

## Update Trigger

- 用户提供新版 DOCX 或修订模板。
- AI 视频模型、平台工具、镜头语言、商品视频规范或提示词写法发生变化。
- 检索时发现表格错位、术语冲突、重复条目或过期平台说法。

## Validation

- `source/` 保留两份 DOCX 副本和 `validation-summary.json`。
- `kb/` 保留两份 Markdown 正文，正文按 DOCX body 顺序抽取段落和表格。
- 每个知识条目带 `source_sha256` 与 `source_text_sha256`。
- 未单独验证当前外部平台/API 能力，不把模板中的平台引用直接当作实时事实。

## 维护规则

- 提示词结构、镜头语言、画面风格和负面提示词：每 90 天复审。
- 平台、模型、API、价格、版权或商业承诺：对外使用前即时复核。
- 若新版 DOCX 到来，先保留来源哈希、做文本差异，再更新 `kb/` 与 `metadata.yml`。
- 不静默删除旧来源；若废弃，标记 deprecated/superseded 并从默认检索中停用。

## 当前待办

- 如需进入 `paishu-global-v2` 派生向量检索，需在当前服务可用时执行受治理同步并做检索冒烟验证。

Copyright © 2026 by PAISHU. All rights reserved.

<!-- PAISHU_META updated_at=2026-07-30T13:55:51+08:00 last_verified_at=2026-07-30T13:55:51+08:00 authority_scope=project source_hash=sha256:173c884ab7d1bfe66b73254bae843e639bca4282cc9993d4bf8d6b27313bafa8 freshness_status=current supersedes=none -->
