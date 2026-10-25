# 知识库架构模板库 · Architecture Templates

> 按需:E00 选型后、E02 建图前读。**genre = 什么领域;模板 = 什么形状。** 认出 genre 后,从这 8 组里挑结构模板,直接套节点类型集 + 主力边 + 索引骨架,不从零想结构。

---

## 8 组结构模板

| 模板 | 形态 | 节点类型集 | 主力边 | 索引/骨架要点 |
|------|------|-----------|--------|---------------|
| **T-树形** Tree | 概念有上下位/分类 | concept / entity | `is-a` `part-of` | 多级父子(≤4 级),索引按树路径;根→枝→叶 |
| **T-卡片** Card | 平行原子条目 | entity / faq | 少量 `part-of` + 弱 `cross-ref` | 扁平,主索引(别名+倒排)为王;无深层级 |
| **T-SOP** Procedure | 步骤序列 | procedure | `temporal-next` `depends-on` | 链式,起止节点明确;每步一节点 |
| **T-QA** Q&A/FAQ | 问答对 | faq | `cross-ref` `part-of` | 问题即入口,关键词倒排最重;答案原子 |
| **T-目录** Entity-Catalog | 同类实体集(人/产品/案例/供应商) | entity | `is-a` `example-of` | 按实体属性分面索引;每实体一卡 |
| **T-矩阵** Decision-Matrix | 条件 → 选项/结论 | rule / concept | `depends-on` `contradicts` | 按条件维度建索引;选项间 contradicts |
| **T-时序** Temporal | 时间线/版本演进 | entity / concept | `temporal-next` `refines` | 按时间排序;新版 refines 旧版,不覆盖 |
| **T-混合** Mixed-Namespace | 多子图拼合 | 混合 | 各子图本地边 + 域根 `part-of` | >300 节点分域;SKILL.md 做域路由,每域独立 index + 社区摘要节点 |

---

## genre → 推荐模板(交叉映射)

| 知识库 genre | 首选模板 | 备选 |
|--------------|----------|------|
| 个人 PKM | T-卡片 | T-时序 |
| 企业 | T-树形 + T-QA | T-SOP |
| 项目 | T-时序 + T-SOP | T-矩阵 |
| 产品 | T-卡片 + T-目录 | T-QA |
| 专业技术 | T-树形 | T-SOP / T-卡片 |
| 研究/学术 | T-卡片 + T-时序 | T-矩阵 |
| 客户/销售 | T-目录 | T-卡片 |
| 法规/合规 | T-树形 + T-矩阵 | — |
| 教学/课程 | T-树形(前置图) | T-SOP |
| 案例/复盘 | T-卡片 + T-目录 | — |

> **混合库**:取主导 genre 的首选模板定主骨架,次类作为一个 namespace 子图(走 T-混合)挂入,边类型按子图各自侧重。

---

## 选模板流程(E00 之后,E02 之前)

```
1. genre 已定 → 查上表取首选模板
2. 关系形态核对:主要是分类(is-a)→T-树形;平行原子→T-卡片;步骤→T-SOP;问答→T-QA;
   同类实体→T-目录;条件分支→T-矩阵;时间演进→T-时序
3. 规模:>300 节点 → 主模板 + T-混合分域
4. 锁定 → E02 按该模板的「节点类型集 + 主力边」建图
```

---

## 📍 下一步

> 🧭 你在这:架构模板库 · references/architecture-templates.md
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 模板选定,建图 | → `engines/e02-graph-builder.md` |
| 回看 genre 谱系 | → `references/kb-genres.md` |
| 挂信源/时效 | → `references/source-recency-protocol.md` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
