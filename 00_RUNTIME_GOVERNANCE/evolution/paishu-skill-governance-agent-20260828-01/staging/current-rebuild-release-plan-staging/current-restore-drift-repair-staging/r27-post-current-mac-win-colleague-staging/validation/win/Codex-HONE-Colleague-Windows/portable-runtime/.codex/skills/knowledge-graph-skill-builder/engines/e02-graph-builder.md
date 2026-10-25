# E02 · 图谱构建 Graph Builder

> GRAPH 首跳。把 E01 的原子节点织成图:补全节点元数据 + 识别类型化关系 + 喂主索引。
> 方法论底座:`references/kb-methodology.md` §C——**GraphRAG 三相**(实体抽取→关系映射→社区聚类)+ 跨 chunk 的因果/对比/演化关系若独立抽取会被切断,**这正是类型化边存在的根本理由**。

---

## 步骤

### 1. 补全节点(nodes.jsonl)
按 E00 选定的**结构模板**(`references/architecture-templates.md`)定节点类型集;为每个 E01 条目补全 schema 字段(见 `schemas/node-schema.json`),重点:
- **aliases**:把同义词 / 缩写 / 英文名 / 常见错写都列上 → 直接决定命中率
- **keywords**:用户会用什么词找它?列 3~8 个 → 喂关键词倒排
- **source_ref + source_tier**:溯源 + 信源分级(一手1/二手2/三手3,见 `references/source-recency-protocol.md` §A);只有三手 → 标待交叉验证
- **time_sensitive + last_verified**:时效敏感(价格/排名/政策/版本/"最新·主流·现状"类)= true 且必填 last_verified;静态(定义/原理/历史)= false(§B)

### 2. 识别关系 → 类型化边(edges.jsonl)
逐对扫描节点,问:它们之间是 9 类边的哪一类?

| 问 | 建边 |
|----|------|
| A 是 B 的一种吗? | `A is-a B` |
| A 是 B 的组成部分吗? | `A part-of B` |
| A 需要 B 才能成立吗? | `A depends-on B` |
| A 会导致 B 吗? | `A causes B` |
| A 和 B 互斥吗? | `A contradicts B` |
| A 是 B 的细化/新版吗? | `A refines B` |
| A 是 B 的例子吗? | `A example-of B` |
| 流程上 A 之后是 B 吗? | `A temporal-next B` |
| 只是相关、说不清类型? | `A cross-ref B`(**慎用**,滥用 → AP-01) |

> **宁缺毋滥但别漏主干**:核心实体间的强关系必须建;弱关联用 cross-ref 兜底但占比要低。

### 3. 边权 + 溯源
- weight:强关系/常走路径给高权(便于 S7 收敛排序);不确定填 1.0。
- 关系来源也尽量挂 note。

### 4. 喂主索引(index.md)
汇总所有 aliases → 别名表,所有 keywords → 倒排表,所有 id → 实体索引。

---

## 自检(交 E04 前)

```
□ 每个节点 ≥1 条边 或 已登记主索引(否则 AP-02 孤儿)
□ 每条边的 src/dst 都在 nodes 里(否则 AP-03 断边)
□ cross-ref 边占比 < 30%(否则 AP-01 伪图谱预警)
□ 别名表 / 倒排表覆盖常见问法
```

---

## 📍 下一步

> 🧭 你在这:E02 图谱构建 · 节点+边+索引就绪
> 契约回执:产出 nodes.jsonl + edges.jsonl + index.md → 交 E03 编译检索
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 图建好,编译成可运行检索 | → `engines/e03-retrieval-compiler.md` |
| 校验断边/孤儿 | → `scripts/validate_graph.py` |
| 边类型语义拿不准 | → `references/sag-architecture.md` §4 |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
