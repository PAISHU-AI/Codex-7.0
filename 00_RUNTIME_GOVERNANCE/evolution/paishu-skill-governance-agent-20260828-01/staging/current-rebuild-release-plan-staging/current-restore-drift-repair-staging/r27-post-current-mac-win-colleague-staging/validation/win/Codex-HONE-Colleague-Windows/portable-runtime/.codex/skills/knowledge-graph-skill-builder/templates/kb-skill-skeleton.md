# KG-as-Skill 骨架模板

> FORGE/CONVERT 起手时复制此结构。占位符 `{...}` 由 E01~E05 填充。

---

## 目录

```
{kb-name}-kb/
├── SKILL.md
├── graph/{nodes.jsonl, edges.jsonl, index.md}
├── entries/{id}.md ...
├── references/traversal-protocol.md
├── scripts/{validate_graph.py, audit_next_read.py, check_length.py}
├── governance.md
├── README.md
└── LICENSE
```

---

## SKILL.md 骨架

```markdown
---
name: {kb-name}-kb
description: >-
  关于 {主题} 的知识库技能。模型读取本技能即在检索此库,运行时零外部基建。
  检索范式 SAG ⊇ RAG:主索引定位入口、沿类型化边多跳遍历。
  触发词:{主题词}, {核心实体名...}。
metadata:
  version: "v1.0 · {date}"
  author: <UserName>
  retrieval: "SAG (graph-augmented) · 零外部基建"
---

# {库名} 知识库技能

> 这是一个可被检索的知识库。收到查询 → 按下方协议导航 graph/ 与 entries/ 作答。

## 主索引(检索起点)
{节点<50:内联实体索引+高频别名+高频关键词;≥50:写"见 graph/index.md,检索第一步加载"}

## 检索协议(收到查询即执行)
1. 解析查询 → 实体+关键词+问题类型
2. 入口定位 → 查主索引:id→别名→关键词倒排
3. 加载 entries/{命中id}.md
4. 定义/单点事实 → 直接答(0跳),结束
5. 否则按问题类型选边:组成→part-of｜依赖→depends-on｜因果→causes｜
   对比→contradicts｜流程→temporal-next｜实例→example-of
6. 从入口沿选定边 BFS,depth≤{N}
7. 命中>{K} → 按 weight 取 Top-{K},提示缩小查询
8. 聚合载荷作答,每事实挂 source_ref + last_verified
9. 主索引零命中 → 报「库内无此条目」+ 最近邻,不编造

## 加载脊
常驻:本文件。按需:graph/edges.jsonl(遍历查)· entries/{id}.md(命中载)

## 链式自导航纪律
1. 点火:从本文件主索引起步检索。
2. 链式:每跳跟 📍 下一步 面包屑。
3. 重锚:连续跳 ≥3 文件 / 记不清在查什么 → 回本文件(主路由)重读主索引再继续。
> 出库前 / 改动后跑:`validate_graph.py --graph graph` · `audit_next_read.py --skill-dir .` · `check_length.py --skill-dir .`

## 📍 下一步
> 🧭 你在这:{库名} 主路由 · SKILL.md
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 处境 | 下一步 |
|------|--------|
| 查关系/多跳 | → graph/edges.jsonl |
| 看治理/时效 | → governance.md |

---
**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
```

---

## graph/index.md 骨架

```markdown
## 实体索引(id → file)
{id} → entries/{id}.md

## 别名表(alias → id)
{别名/英文/缩写} → {id}

## 关键词倒排(keyword → id[])
{关键词} → {id}, {id}
```

---

## 📍 下一步

> 🧭 你在这:产物骨架模板 · templates/kb-skill-skeleton.md
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 看填满的真实成品 | → `examples/case-product-kb.md` |
| 回检索编译规则 | → `engines/e03-retrieval-compiler.md` |
| 校验字段 | → `schemas/node-schema.json` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
