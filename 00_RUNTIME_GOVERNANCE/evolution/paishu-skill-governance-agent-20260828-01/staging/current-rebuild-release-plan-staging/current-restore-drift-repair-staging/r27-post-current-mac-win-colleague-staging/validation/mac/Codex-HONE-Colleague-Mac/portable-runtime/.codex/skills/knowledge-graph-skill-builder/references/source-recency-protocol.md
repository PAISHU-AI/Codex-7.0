# 信源与时效协议 · Source & Recency

> 按需:E02 建节点(挂信源)、E05 治理(管时效)时读。让产物的每个事实**可溯源、可判新鲜**。方法论参考 `kb-methodology.md` §B3(治理元数据提升检索 ~5x、最难失败来自陈旧源)。

---

## A. 信源分级(三级 · 标在节点 `source_tier`)

| 级 | 定义 | 例 | 可信 |
|----|------|----|------|
| **一手 T1** | 原始文档 / 官方发布 / 一手数据 / 亲历记录 | 官网定价页、原论文、内部 SOP、财报 | 最高 |
| **二手 T2** | 权威转述 / 综述 / 研报 / 教材 | 行业研报、综述论文、权威媒体 | 中 |
| **三手 T3** | 聚合 / 二次转载 / 论坛 / UGC | 聚合站、博客转载、问答社区 | 低,**须交叉验证** |

> 规则:同一事实有多源时,**优先引 T1**;只有 T3 时标注「待交叉验证」,不当定论。

---

## B. 时效分级(标在节点 `time_sensitive`)

| 类 | 判据 | 是否需 `last_verified` |
|----|------|------------------------|
| **静态 timeless** | 定义 / 原理 / 历史 / 已完成事件 | 否(`time_sensitive=false`) |
| **时效敏感 time-sensitive** | 价格 / 销量 / 排名 / 份额 / 政策 / 法规 / 版本 / 「最新·主流·现状」类结论 | **是,必填** |

---

## C. freshness 状态机(仅对时效敏感节点)

```
按 last_verified 对「今天」算龄:
  ≤ 6 月   → fresh   正常用
  6-12 月  → aging   可用,检索时附「verified {date}」
  > 12 月  → stale   标【待复核】,检索答案显式提示「此结论可能过期(verified {date})」
默认复核周期:6-12 月。
```

---

## D. 信源时效铁律(产物同守 · 跨模式全局)

> 正向 / 现状 / 时效类结论,**须有近 6-12 月的一手或二手信源**支撑。无新鲜源 → 标【待补充】并向用户索要材料,**不拿陈旧数据硬凑**。静态结论(定义/原理)豁免。

---

## E. 检索答案中的信源呈现

命中节点作答时,每个事实**挂 `source_ref`(+ tier)+ `last_verified`**:
- 时效敏感且 aging/stale → 显式提示「此结论 verified {date},可能已变化」。
- 只有 T3 源 → 提示「来源为三手,建议核实」。

---

## F. 冲突信源处理

两源结论冲突 → **建 `contradicts` 边显式呈现分歧**,标注各自 tier + 日期,**不静默取一方**。让检索能把分歧端给用户,由其判断(对应学界争议类知识)。

---

## G. 执行(validate_graph 自动)

```
python3 scripts/validate_graph.py --graph graph
```
- 时效敏感节点缺 `last_verified` → P1。
- 时效敏感节点 `last_verified` > 12 月(对今天算)→ P1 stale,提示复核。
- 缺 `source_ref` → P1(AP-06)。

---

## 📍 下一步

> 🧭 你在这:信源与时效协议 · references/source-recency-protocol.md
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 建节点挂信源/时效 | → `engines/e02-graph-builder.md` |
| 做时效治理 | → `engines/e05-governance.md` |
| 看字段 schema | → `schemas/node-schema.json` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
