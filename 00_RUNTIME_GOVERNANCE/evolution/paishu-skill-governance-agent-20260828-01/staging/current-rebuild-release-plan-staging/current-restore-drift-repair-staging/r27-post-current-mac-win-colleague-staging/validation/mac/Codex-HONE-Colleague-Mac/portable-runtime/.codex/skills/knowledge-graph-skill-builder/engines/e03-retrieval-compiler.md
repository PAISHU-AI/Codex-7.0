# E03 · 检索协议编译 Retrieval Compiler ★

> 灵魂引擎。前面四个引擎把「图」备好,E03 把图**编译成一个模型读它即能查的技能**。
> 输出 = 产物的 `SKILL.md`(主控)+ 内联遍历协议 + 加载脊。这是 SAG 在运行时被执行的唯一载体。

---

## 编译产物 SKILL.md 的六块

按顺序写进产物 SKILL.md:

### ① Frontmatter
```yaml
name: {kb-name}-kb
description: >-
  {一句话定位:这是关于 X 的知识库技能,模型读它即在查库}
  触发词:{库主题相关词 + 实体名}。
metadata:
  version: "v1.0 · {date}"
  author: <UserName>
  retrieval: "SAG (graph-augmented) · 运行时零外部基建"
```

### ② 身份 + 检索范式声明
一句话讲清:这是知识库技能,检索靠主索引 + 边表 + 内联协议,RAG(0跳)与 SAG(多跳)双路径。

### ③ 主索引点火(常驻)
把 `graph/index.md` 的**摘要**直接写进 SKILL.md(实体索引 + 高频别名 + 高频关键词),或库大时写「主索引见 graph/index.md,检索第一步加载它」。这是检索起点,常驻不卸。

### ④ 内联遍历协议(精简 9 步)
把 `references/traversal-protocol.md` 的 9 步 + 问题→边类型路由表压缩内联,使产物自包含、脱离构建器也能跑。

### ⑤ 加载脊(渐进加载)
```
常驻:SKILL.md(身份+主索引摘要+内联协议)
按需:graph/edges.jsonl(遍历时查) · entries/{id}.md(命中时加载)
```

### ⑥ 链式自导航 + 重锚 footer
SKILL.md 与每个 .md 末尾加 📍 下一步(继承 skill-forge v1.3 标准)。**每个 footer 必含重锚行**:
```
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前模式/主索引 → 回主路由 SKILL.md 重新点火再继续。
```
并在产物 SKILL.md 写一条「链式自导航纪律」一级规则(点火 + 链式 + 重锚自判断三条),防主路由只点一次被遗忘。

> **footer 本地化铁律**:产物每个 .md 的 📍 footer 链接**只能指向产物内真实存在的本地目标**(SKILL.md / graph/ / entries/ / 产物自己的 references)。**严禁照搬本构建器的内部文档**(其 footer 指向 `engines/eXX`、`references/sag-architecture` 等产物里不存在的文件,直接造死链)。产物的 `references/traversal-protocol.md` 须**重新编写** footer 指回产物 SKILL.md,不可 copy 构建器原文。

### ⑦ 内置图谱 + 链路 + 字数自检
把 `scripts/validate_graph.py` + `audit_next_read.py` + `check_length.py`(本构建器同款)**复制进产物**,README 注明出库前跑:
```
python3 scripts/validate_graph.py  --graph graph      # 断边/孤儿/巨石/cross-ref/溯源
python3 scripts/audit_next_read.py --skill-dir .       # 死链/孤儿文档/缺footer/缺重锚
python3 scripts/check_length.py    --skill-dir .       # 字数铁律(graph/ 数据豁免)
```
**节点条目编译时即守字数铁律**:每个 entry 150-1,200 字符,超则拆分(AP-05),欠则补到自包含。

---

## 编译时的关键决策

| 决策 | 规则 |
|------|------|
| 主索引内联 vs 外置 | 节点 < 50:摘要内联 SKILL.md;≥50:外置 index.md,SKILL.md 指路 |
| 默认遍历深度 N | 关系密集库 N=2;稀疏库 N=1;小库可标 0(纯 RAG) |
| 收敛上限 K | 默认 8;大库可调高,但必须在 SKILL.md 显式写明 |
| 分域 | > 300 节点:按子领域拆 namespace,SKILL.md 做域路由,每域独立 index |

---

## 内联协议最小模板(写进产物 SKILL.md)

```markdown
## 检索协议(收到查询即执行)
1. 解析查询 → 实体 + 关键词 + 问题类型
2. 入口定位 → 查主索引:id→别名→关键词倒排
3. 加载入口节点 entries/{id}.md
4. 定义/单点事实? → 直接答(0跳/RAG),结束
5. 否则按问题类型选边:组成→part-of｜依赖→depends-on｜
   因果→causes｜对比→contradicts｜流程→temporal-next｜实例→example-of
6. 从入口沿选定边 BFS,depth≤N(本库 N={N})
7. 命中节点 >{K} → 按 weight 取 Top-{K},提示缩小查询
8. 聚合载荷作答,每事实挂 source_ref
9. 主索引零命中 → 报「库内无此条目」+ 最近邻,不编造
```

---

## 产出(交 E04)

完整产物目录(符合 `kb-as-skill-spec.md`):SKILL.md + graph/ + entries/ + references/traversal-protocol.md + scripts/{validate_graph.py, audit_next_read.py, check_length.py} + governance.md + README + LICENSE。

---

## 📍 下一步

> 🧭 你在这:E03 检索编译 · 产物 SKILL.md 已成,检索可跑
> 契约回执:产出完整产物目录 → 交 E04 质量门
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 过质量门 | → `engines/e04-quality-gate.md` |
| 补治理层 | → `engines/e05-governance.md` |
| 对照成品范例 | → `examples/case-product-kb.md` |
| 用骨架起手 | → `templates/kb-skill-skeleton.md` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
