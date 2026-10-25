# SAG 架构 · 图谱即索引,条目即节点载荷

> 必读。不读这个,做出来的多半是「号称 GraphRAG、运行时跑不动」的伪系统。

---

## 0. 一句话定义

**SAG**(Structured/Semantic-graph Augmented Generation,本技能定义)= 把知识库建模为
**图 G = (N, E)**,检索时从查询实体定位入口节点、沿**类型化边**遍历、聚合关联节点载荷喂给生成。

- **节点 N** = 原子知识条目(检索时被加载的载荷本身)
- **边 E** = 节点间的**类型化关系**(带类型、可带权、可带注)

---

## 1. 为什么 SAG ⊇ RAG(架构上严格成立)

把检索看成「在图上取数据」:

| 路径 | 遍历深度 | 取什么 | 适用问题 |
|------|---------|--------|----------|
| **RAG** | 0 跳 | 只取入口节点载荷 | 定义 / 单点事实 /「X 是什么」 |
| **SAG** | N 跳(N≥1) | 入口节点 + 沿边 BFS 到 depth≤N 的关联节点 | 关系 / 影响 / 依赖 / 对比 / 演化 /「为什么 / 会怎样 / 和 Y 比」 |

> **结论**:扁平 chunk 检索(RAG)= 图检索在 N=0 时的退化特例。节点就是 chunk,chunk 库就是节点载荷集。
> 所以 RAG 是 SAG 的真子集——一套图谱同时承载两条检索路径,不需要两套系统。

**为什么扁平 RAG 解不了多跳问题**:向量相似度只能召回「字面/语义相近」的块,召不回「关系相关但措辞无关」的块。
例:问「A 方案有什么连带风险」——风险条目里可能根本不出现「A 方案」字样,纯向量召不到;但图里 `A --depends-on--> B`、`B --causes--> 风险R`,沿边两跳就到了。这就是图检索的增量价值。

---

## 2. 运行时无引擎——检索靠什么实现

本技能纯原生:产物是模型读的静态文件,**没有 live embedding、没有向量库、没有图数据库引擎在跑**。
那「检索」靠三样作者预编译的东西 + 模型执行的协议:

| 机制 | 取代了 | 实现 |
|------|--------|------|
| **主索引** index.md | 向量近邻召回 | 实体 id → 别名表 → 关键词倒排,确定性定位入口 |
| **类型化边** edges.jsonl | 图数据库的边存储 | 显式列出每条边,模型查表即得邻居 |
| **遍历协议** traversal-protocol | Cypher / 图查询引擎 | 模型按 SOP 一步步执行 BFS,可复现 |

> 关键认知:**渐进加载 + 主索引 + 边表 + 遍历协议 = 一套可在纯文本环境运行的图检索**。
> 它换来的是「零基建、可移植、可复现、可审计」;代价是图必须由作者**预编译好**(节点原子化、边显式化、索引齐全)。本技能的全部工程量,就是把这套预编译做扎实。

---

## 3. 节点编码格式(nodes.jsonl · 每行一节点)

```json
{
  "id": "plan-pro",
  "title": "Pro 套餐",
  "type": "entity",
  "aliases": ["专业版", "Pro plan", "高级套餐"],
  "keywords": ["价格", "席位", "并发", "SLA"],
  "file": "entries/plan-pro.md",
  "source_ref": "pricing-2026Q2.pdf §3",
  "last_verified": "2026-06-01"
}
```

| 字段 | 必填 | 作用 |
|------|------|------|
| `id` | ✓ | 全局唯一,边用它指向;kebab-case |
| `title` | ✓ | 人可读名 |
| `type` | ✓ | 节点类别(entity / concept / procedure / faq / case / rule …),决定结构模板 |
| `aliases` | ✓ | 别名 / 同义词 / 英文名 → 喂主索引,决定命中率 |
| `keywords` | ✓ | 关键词倒排种子 → 决定模糊问法能否命中 |
| `file` | ✓ | 载荷正文路径(entries/{id}.md) |
| `source_ref` | ✓ | 溯源,缺则触发 AP-06 |
| `last_verified` | 时效类必填 | 腐烂防线 |

---

## 4. 边编码格式(edges.jsonl · 每行一边)+ 9 类边语义

```json
{ "src": "plan-pro", "dst": "feature-sso", "type": "part-of", "weight": 1.0, "note": "Pro 起含 SSO" }
```

| 边类型 | 语义 | 典型遍历问题 |
|--------|------|-------------|
| `is-a` | 分类 / 继承 | 归类、上位概念 |
| `part-of` | 组成 / 包含 | 「X 包含哪些」 |
| `depends-on` | 依赖 / 前置 | 「X 需要什么前置」 |
| `causes` | 因果 / 导致 | 「为什么 / 会引发什么」 |
| `contradicts` | 冲突 / 互斥 | 「能不能同时」「冲突点」 |
| `refines` | 细化 / 修订 | 版本演进、细则 |
| `example-of` | 实例 / 案例 | 「举个例子」 |
| `temporal-next` | 时序 / 流程下一步 | SOP、演化路径 |
| `cross-ref` | 相关参见(兜底) | 弱关联;**不可滥用**(AP-01 警戒) |

> **边方向有意义**:`depends-on` 是有向的;遍历时区分出边/入边。
> **边权 weight**:0~1,聚合排序用;不确定填 1.0。
> **裸 cross-ref 堆砌 = 伪图谱信号**:若 80% 的边都是 cross-ref,说明没真正识别关系 → 触发 AP-01。

---

## 5. 主索引(index.md)三件套

```markdown
## 实体索引(id → file)
plan-pro → entries/plan-pro.md
feature-sso → entries/feature-sso.md

## 别名表(alias → id)
专业版 / Pro plan / 高级套餐 → plan-pro

## 关键词倒排(keyword → id[])
价格 → plan-pro, plan-team, plan-free
SSO / 单点登录 → feature-sso, plan-pro
```

> 主索引是 RAG 路径(0 跳)的全部依赖:命中靠它,漏登记 = AP-08 漏检。
> SKILL.md 主控**常驻**主索引摘要(或指向 index.md),节点正文按命中加载——这就是「skill 即库」。

---

## 6. 与 knowledge-base-architect 的分工

KBA 已经把「碎片 → 原子条目 + 元数据 + 治理」做好了。本技能**不重造**这层,直接拿 KBA 的条目当节点载荷,在其上加:① 类型化边(关系)② 主索引(可定位)③ 遍历协议(可多跳)④ 技能化打包。
若用户没有 KBA 产物,E01 摄入引擎内置一套精简原子化规则兜底。

---

## 📍 下一步

> 🧭 你在这:SAG 理论底座 · references/sag-architecture.md
> 契约回执:已掌握 图=(N,E) / RAG⊂SAG / 无引擎检索三机制 / 节点边编码
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 要把图编译成可运行检索 | → `engines/e03-retrieval-compiler.md` |
| 要写遍历执行 SOP | → `references/traversal-protocol.md` |
| 要建节点和边 | → `engines/e02-graph-builder.md` |
| 要校验 schema 字段 | → `schemas/node-schema.json` · `schemas/edge-schema.json` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
