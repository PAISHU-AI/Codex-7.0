# 元数据 Schema（治理的地基）

> 由 SKILL.md「条目生成」环节调取。**每个条目都必须挂元数据块。**
> 缺失企业专有值时标【待补充】，不留空、不编造。

| 字段 | 必填 | 说明 | 示例 |
|---|---|---|---|
| `id` | ✅ | 全局唯一编号，建议 `分类前缀-序号` | `FAQ-0042` |
| `title` | ✅ | 条目标题 | 退款时效说明 |
| `category` | ✅ | 所属分类路径 | 售后 / 退换货 |
| `owner` | ✅ | 内容负责人（谁对这条对错负责） | 【待补充】 |
| `status` | ✅ | `draft` / `review` / `active` / `deprecated` | active |
| `source_ref` | ✅ | 来源（文档名 / 访谈 / 原始知识点编号） | 《售后政策v3.docx》p4 |
| `version` | 开关 | 版本号，每次改动递增 | v1.2 |
| `last_reviewed` | 开关 | 最近复审日期 | 2026-06-21 |
| `access_tier` | 开关 | 密级：`public` / `internal` / `confidential` | internal |
| `tags` | 建议 | 检索标签，3-6 个 | 退款, 时效, 售后 |
| `confidence` | 开关 | 高 / 中 / 低（启用审核标记时） | 高 |
| `related` | 开关 | 关联条目 id（启用关联索引时） | FAQ-0043, KB-0011 |
| `schema_version` | 2.0 新条目必填 | 固定为 `paihang/knowledge-unit-v2` | paihang/knowledge-unit-v2 |
| `knowledge_types` | 2.0 新条目必填 | `fact` / `judgment` / `action`，可多选 | [fact, action] |
| `valid_from` | 建议 | 生效日期，ISO `YYYY-MM-DD` | 2026-01-01 |
| `valid_until` | 建议 | 失效日期；无依据时不虚构 | 2026-12-31 |
| `related_ids` | 建议 | 稳定知识 ID 数组，替代自由文本关联 | [FAQ-0043, SOP-0011] |
| `supersedes` | 建议 | 本条明确替代的知识 ID | FAQ-0031 |

Markdown 内联写法：
`元数据：{id: FAQ-0042 | owner: 【待补充】 | status: active | source: 售后政策v3 | tier: internal}`

JSON / YAML 场景：元数据作为对象字段与正文同级序列化，便于系统导入。

<UserName> Knowledge OS 2.0 的完整类型、检索和上下文契约见
[`knowledge-os-2-contract.md`](knowledge-os-2-contract.md)。旧条目可继续读取；
缺少类型或有效期时必须报告迁移缺口，不得靠模型批量猜测后标成已审核。


## 对齐公认标准 · Dublin Core

本 Schema 对齐 Dublin Core（DCMI，1995 起，2003 成 ISO 标准，Web 元数据最通用规范）。字段映射，便于跨系统互操作与导出：

| 本字段 | Dublin Core 对应 |
|---|---|
| id | Identifier |
| title | Title |
| owner | Creator / RightsHolder |
| source_ref | Source / Provenance（Qualified） |
| tags | Subject |
| access_tier | Rights / Audience（Qualified） |
| type | Type |
| last_reviewed | Date（Modified） |
| version | 自定义（Qualified 扩展） |

新增建议字段 `type`（Dublin Core Type）：标注内容形态（如 概念 / 流程 / 问答 / 实体 / 案例），是分面分类的关键维度之一。

> 同义词典走 W3C SKOS（Simple Knowledge Organization System），用于检索层同义问法的受控词表。

## 分面分类（多维过滤）

元数据不仅是字段，更是**分面过滤器**。常见分面：type / 受众 / 产品线 / 地区 / 时效。
让用户能按组合条件检索（如「产品X · 企业客户 · 华东 · troubleshooting」），而非只能逐级翻树。
经验证：元数据增强检索相比纯内容检索，AI 准确率可提升最高约 5 倍（RAG 实践基准 2025-2026）。

---
Copyright © 2026 by <UserName>. All rights reserved.
