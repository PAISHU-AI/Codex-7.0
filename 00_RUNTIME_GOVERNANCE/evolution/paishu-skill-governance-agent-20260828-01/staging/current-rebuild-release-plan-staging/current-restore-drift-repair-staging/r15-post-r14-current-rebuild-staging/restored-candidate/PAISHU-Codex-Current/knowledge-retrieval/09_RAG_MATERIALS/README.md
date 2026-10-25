# 09 RAG MATERIALS

Read When: Preparing retrieval-ready source chunks, RAG Q&A packs, embeddings source material, or search indexes.
Owner: Knowledge Base Architect.
Update Trigger: Chunking rules, source corpus, metadata fields, or retrieval target changes.
Validation: Chunks are atomic, source-linked, deduplicated, and tagged with audience and review state.

## Available Knowledge Assets

| Asset | Status | Use |
|---|---|---|
| `ai-content-engineering-course/` | Review | AI 内容工程化课程的知识地图、RAG 父块、问答种子、术语卡片和执行 SOP。 |
| `aigc-visual-production/` | Active | AIGC 视觉生产、FPV 路径设计与视频提示词工作流知识。 |
| `paishu-memory/` | Active / public-authorized | 从原 IMA 资产中迁出的 PAISHU 记忆；已获公开授权并进入默认检索。 |
| `explicit-implicit-logic/` | Active / internal | 显式与隐性逻辑的实验性系统提示词，作为研究材料检索，运行时接入仍需安全审查。 |
| `writing-skills/` | Active / internal | 写作技能、训练与质量控制知识，作为默认检索参考。 |
| `self-media-writing-style/` | Active / internal | 自媒体作者写作风格与 Prompt 模板研究，公开分发前需权利核验。 |
| `personal-operating-growth-course/` | Active / internal | 《从能力到增长系统》完整清洗课件、增长系统知识地图、RAG 问答卡与 9 个待补字段治理。 |

## Retrieval Boundary

- 日常检索优先使用各资产的 `kb/`；`source/` 仅用于溯源和复审。
- `review` 或 `draft` 资产不得在未经复核时作为对外事实依据。
- 任何 prompt 晋级为 active skill 前，必须先检查触发范围、重复性、安全边界和维护价值。
- `paishu-memory/` 中的个人身份、经历、项目和偏好信息不得自动写入全局记忆、user-skills 或对外资料。

<!-- PAISHU_META updated_at=2026-08-10T04:05+08:00 last_verified_at=2026-08-10T04:05+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
