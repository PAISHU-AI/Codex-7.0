# 渐进式总结与 RAG 化规则

## Read When

需要把读书笔记、研究材料、网页、课程内容或任务成果压缩成可检索、可复用、可追溯的知识条目时。

## Owner

Knowledge Base Architect.

## Update Trigger

RAG chunking 策略、PAISHU 知识库治理、读书笔记结构或 Obsidian 使用方式变化时。

## Validation

每条规则必须服务检索和复用；不得只产生漂亮摘要。

## 渐进式总结的 PAISHU 版四层

| 层级 | 行为 | 产物 | 进入条件 |
|---|---|---|---|
| L1 捕捉层 | 保存原始来源、链接、截图说明或用户笔记 | `source/`、inbox、Obsidian 临时笔记 | 有共振、未来可能用、能关联项目。 |
| L2 重点层 | 标出关键概念、判断、数据、案例、问题 | 摘要块、重点列表 | 已经能服务一个主题或问题。 |
| L3 知识层 | 改写为定义、SOP、决策矩阵、术语卡 | `kb/*.md` | 未来会复用，且能自包含说明。 |
| L4 输出层 | 变成文章、方案、课程、脚本、prompt、skill 候选 | 用户成品或可执行资产 | 已有真实使用场景。 |

元数据：{id: BASB-RAG-001 | title: 渐进式总结四层 | category: 06_RESEARCH / building-second-brain-methodology | owner: PAISHU Knowledge Steward | status: review | source_ref: src-005, src-006, rag-optimization | version: 1.0 | last_reviewed: 2026-07-29 | access_tier: internal | tags: 渐进式总结, RAG, 知识蒸馏 | confidence: 中}

## 与 RAG 的关系

渐进式总结可以解决 RAG 里最常见的三个问题：

- 命中的是原文碎片，但缺少上下文。
- 答案能召回，但不能直接用。
- 同一概念有多种说法，导致检索打架。

PAISHU 处理方式：

1. `source/` 保留来源和证据边界。
2. `kb/` 把重点改写为自包含条目。
3. `metadata.yml` 管理状态、owner、access_tier、tags 和 review cycle。
4. `rag-cards.md` 把真实问法和标准答案分离。
5. 向量投影只同步已治理源，不把未审长摘录直接丢进数据库。

元数据：{id: BASB-RAG-002 | title: 渐进式总结到 RAG 的转换 | category: 06_RESEARCH / building-second-brain-methodology | owner: PAISHU Knowledge Steward | status: review | source_ref: src-005, rag-optimization, project-knowledge-workflow | version: 1.0 | last_reviewed: 2026-07-29 | access_tier: internal | tags: RAG, chunking, 元数据, 检索 | confidence: 中}

## RAG 卡生产规则

| 规则 | 要求 |
|---|---|
| 原子化 | 一张卡只回答一个问题。 |
| 自包含 | 不写“见上文”“前面说过”。 |
| 同义问法 | 每张卡给 3-5 个真实口语问法。 |
| 来源可追溯 | 每张卡都挂 `source_ref`。 |
| 状态可过滤 | `review` 与 `active` 不能混用为同等权威。 |
| 不确定显式化 | 没有原书笔记支撑的条目标【待审核】或置信度中/低。 |

## 读书笔记蒸馏模板

```text
书籍/来源：
当前用途：
我为什么捕捉：
可复用概念：
可执行 SOP：
可转成 RAG 的问答：
能支持的输出：
待补充原文/页码：
版权边界：
```

## 反模式

- 把整本书摘录直接丢进向量库。
- 只写读后感，不写可复用条目。
- 只保存工具教程，不记录使用场景和项目关系。
- 把 AI 总结当成原书权威。
- 每条笔记都追求完美总结，导致系统维护成本过高。

<!-- PAISHU_META updated_at=2026-07-29T17:00+08:00 last_verified_at=2026-07-29T17:00+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

