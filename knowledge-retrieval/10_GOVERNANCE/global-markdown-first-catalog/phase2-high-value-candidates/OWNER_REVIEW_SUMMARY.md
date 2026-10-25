# 第二阶段 Owner 复核与激活预案

- 批次：`KREV-PHASE2-20260922-001`
- 候选摘要：`eb13adda70f6efa7fa3fa893e7ecd12b3765b69458393c4c5dc167b1278f2e8f`
- 批次摘要：`60e6b80b20e088cf6fd22dab2086fdb9585c87109e1d51ebbfd62ae8725703d9`
- 激活计划摘要：`6e68d7a6e71bf53180f179b38a87ecf49f43f7a6f0fbcb3180508a0b54146af8`
- 知识负责人：PAISHU
- 当前权限：`mutation_authority=false`
- 当前状态：仅 Owner 建议；PAISHU reviewer receipt 尚未签发。

## 结果

- `accept_active`：13 份
- `keep_review`：7 份
- `request_source`：6 份
- `deprecate`：4 份

拟激活共 13 份：`internal` 9 份，`confidential` 4 份。两种访问级别必须分开处理；confidential 禁止进入 internal 向量集合。

## 逐项建议

| 排名 | Owner | 建议 | 访问级别 | 标题 |
|---:|---|---|---|---|
| 1 | COO | accept_active | internal | 应用 Playbook：经营诊断 SOP |
| 2 | COO | deprecate | confidential | AIGC Training Ops Message Template SOP |
| 3 | CTO | accept_active | confidential | 智能体系统提示词需求采集 SOP |
| 4 | CTO | accept_active | confidential | Content Prompt Framework Generalization SOP |
| 5 | CTO | accept_active | internal | AIGC 视觉工作流 |
| 6 | CTO | accept_active | internal | 电商六把刀执行规范 |
| 7 | COO | accept_active | internal | AI内容工程化执行 SOP |
| 8 | COO | request_source | confidential | AIGC Course And Cultural Video Lesson Design SOP |
| 9 | COO | request_source | confidential | AIGC Training Template Generalization SOP |
| 10 | COO | accept_active | confidential | 线上课程招生与助教运营 SOP |
| 11 | CTO | accept_active | internal | AIGC 视觉常见失败定位 |
| 12 | COO | deprecate | internal | 7 天 AI 变现最小测试 SOP |
| 13 | CTO | keep_review | confidential | 结构化长图营销提示词 SOP |
| 14 | CTO | keep_review | confidential | 视频生成提示词导演 SOP |
| 15 | CTO | keep_review | confidential | Storyboard Prompt SOP |
| 16 | COO | accept_active | internal | 经营哲学层 |
| 17 | CTO | keep_review | internal | SOP：公众号文章生产流程 |
| 18 | COO | accept_active | internal | 工作台方法与双模式门禁 |
| 19 | COO | keep_review | internal | 电商经营 FAQ |
| 20 | CTO | deprecate | internal | 显式与隐性逻辑系统提示词 |
| 21 | CMO | accept_active | internal | 获客文案脚本拆解完整方法论 |
| 22 | CBO | keep_review | confidential | Personal IP And Knowledge Agent Narrative Review |
| 23 | CMO | request_source | internal | 30 个可发布选题增强版 |
| 24 | CMO | request_source | internal | 海明威写作工艺方法图 |
| 25 | CMO | request_source | internal | 系列化内容栏目 |
| 26 | CMO | keep_review | internal | PAISHU 个人品牌表达角度 |
| 27 | CMO | request_source | internal | PAISHU 2026 AI 内容选题矩阵 |
| 28 | CMO | accept_active | confidential | AIGC Training Promotion Writing Case |
| 29 | CMO | accept_active | internal | 客户素材需求清单：结构化字段 |
| 30 | CMO | deprecate | internal | 写作技能知识库 |

## 激活边界

只有 PAISHU 对 13 个精确 knowledge_id 签发 reviewer receipt 且所有前置哈希未漂移，才允许修改正式知识元数据与四大治理索引。此预案不授权向量写入、数据库变更、集合变更或来源文件修改。

<!-- PAISHU_META updated_at=2026-09-23T00:12:27+08:00 last_verified_at=null authority_scope=knowledge-governance source_hash=6e68d7a6e71bf53180f179b38a87ecf49f43f7a6f0fbcb3180508a0b54146af8 freshness_status=review supersedes=none superseded_by=none -->
