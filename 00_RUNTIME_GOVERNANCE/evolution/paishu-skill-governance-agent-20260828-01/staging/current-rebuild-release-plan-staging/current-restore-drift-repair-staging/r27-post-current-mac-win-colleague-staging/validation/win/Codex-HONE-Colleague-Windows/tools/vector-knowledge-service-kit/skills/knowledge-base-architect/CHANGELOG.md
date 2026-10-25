# CHANGELOG

## v1.1 — 2026-06
能力泛化 + 联网证据升级（提炼自一次真实操盘实测）。

- 新增 references/kb-genres.md：知识库类型谱系（六大 genre × 受众分面），破除"仅企业 FAQ"窄框；人物库归位为"实体目录型"的一个实例
- SKILL.md：身份段加类型谱系表；采集协议升为六项约束（首项 genre）；来源路由新增"重构现有低质库/框架"路径；description 覆盖全类型并升触发词
- structure-templates.md：新增模板 H 实体目录型（同构卡片 + 主索引表）
- metadata-schema.md：对齐 Dublin Core 标准 + 新增 type 字段 + 分面分类说明
- rag-optimization.md：切块标准更新为 2025-2026（512 token 甜点 / 256·1024 区间 / 2500 悬崖）；新增分层切块（生产首选）；新增"治理>切块"铁律
- anti-patterns.md：新增 KB-AP-11（单树硬塞多维）、KB-AP-12（genre 误配）
- quality-standards.md：补分面分类 + 治理腐烂时限（6-12 月）
- examples/：新增 case-entity-catalog.md（产品库），与既有 FAQ 例共同覆盖多 genre

## v1.0 — 2026-06
首个生产版本。

- 主控 SKILL.md：四核身份 + 五态状态机 + 智能采集协议 + 来源路由 + 工作流里程碑 + 质检门 + 双层交付契约
- 知识底座 references/（9 文件）+ examples/ FAQ 范例 + 自包含打包脚本
- 架构：渐进加载——主控精瘦，重知识沉到 references 按需调取

---
Copyright © 2026 by <UserName>. All rights reserved.
