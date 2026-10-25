# 知识工程方法论底座 · KB Methodology

> 按需调取:E00 选型后、E01 摄入 / E02 建图时读。融合 `knowledge-alchemist` 蒸馏方法论 + 联网知识库/GraphRAG 工程方法论(信源见末,均近 6-12 月)。每条都映射到本技能的具体机制——不是学术综述,是建库时照着做。

---

## A. 知识蒸馏方法论(提炼自 knowledge-alchemist)

1. **双处理模式**(摄入决策):
   - **忠实还原**:源结构清晰、逻辑自洽(教材/SOP/有明确章节)→ 顺源切原子条目,保留骨架。
   - **认知重构**:论文/研报/白皮书/散乱笔记/多源混合(结构服务于学术而非检索)→ 打散,按"用户怎么查"重组成原子节点。
   - 映射:决定 E01 原子化是「顺源切」还是「重组切」。
2. **蒸馏纯度**:核心知识零遗漏(遗漏 >30% 即不合格);并**浮现源材料未显性化的关系**(隐性边)。
   - 映射:E02 不止照抄显性关系,要挖出隐含的 `causes` / `depends-on` / `contradicts`。
3. **自包含通俗化**:每个条目独立看懂、术语首现即给定义。
   - 映射:节点载荷的原子性与可独立加载(对应 AP-05)。

> **不照搬**:knowledge-alchemist 的「温度/读后感/案例故事化/金句」属**传播形态**;知识库是**参考检索资产**,不需要煽情。只借「案例」→ 落为 `example-of` 边 / case 节点。

---

## B. 知识库工程方法论(联网 · 2025-2026)

1. **浅层级 + 按用户心智组织**:层级 ≤ 3-4 级;按「用户怎么找」组织,不按内部部门切。(KB best practices 2025)
   - 映射:E00 genre 选型的受众层级 + 认知负荷护栏 ≤4 级。
2. **分层 / 父子检索 = 小块定位 + 大块理解**:小块找得准、父块够上下文,是 2025-2026 主导生产模式。
   - 映射:我们的「主索引(小)定位入口 + 边遍历拉父级/关联上下文」正是其**图实现**。(Atlan 2026 / firecrawl 2026)
3. **最大失败来自陈旧、失治的源数据,而非 chunk 大小;元数据治理可把准确率提升约 5 倍**。
   - 映射:印证 `source_ref` / `last_verified` / 治理层 + `aliases` / `keywords` 元数据的分量。(Atlan 2026)
4. **context cliff ~2,500 token**:上下文越长,检索表现越退化(多模型实测)。
   - 映射:**字数铁律的硬证据**——常驻载荷要瘦、节点要原子。(Chroma context-rot 2025 / 系统分析 2026)
5. **小而聚焦的库不必图谱化**:文档小且已贴合问题时,硬 chunking / 建图反伤检索。
   - 映射:AP-10 过度图谱化,退回扁平。(Masood 2025)

---

## C. 图谱构建方法论(GraphRAG 家族 · 2025-2026)

1. **GraphRAG 三相**:实体抽取 → 关系映射 → 社区聚类(Leiden)生成层级摘要,local-to-global。
   - 映射:E02 建节点/边;大库分域 = 轻量社区。(Microsoft GraphRAG, Edge et al. 2024)
2. **跨 chunk 的因果/对比/演化关系,若各 chunk 独立抽取会被切断**——这正是类型化边存在的**根本理由**。
   - 映射:`causes` / `contradicts` / `refines` / `temporal-next` + SAG 多跳的全部价值所在。(RAGA 2026)
3. **双层检索**:低层具体(实体) + 高层抽象(主题/社区摘要)。
   - 映射:RAG 0 跳(具体) vs SAG 多跳(关系);大库加「社区摘要节点」答全局问题。(LightRAG 2025)
4. **实体/关系去重 + 增量更新 + 动态本体演化**。
   - 映射:E05 治理的冲突去重 / 版本 / 生命周期。(iText2KG / SAGA)
5. **图层失败 → 优雅降级**到向量/0 跳结果。
   - 映射:我们的容错 + 遍历未命中回退 0 跳 / 报缺不编造。(fast-graphrag 2025)

---

## 大库社区摘要(>300 节点建议)

分域 namespace 时,每个子图(社区)写一个「**社区摘要节点**」(挂 `part-of` 到域根),支持「这个领域整体在讲什么」的全局问题——这是 GraphRAG「local-to-global」在纯原生环境下的轻量实现,无需社区检测算法,作者直接写。

---

## 信源(近 6-12 月,正向/现状结论依此)

- Atlan《Chunking Strategies for RAG》2026-05;firecrawl《Best Chunking Strategies 2026》2025-10
- Chroma context-rot research 2025-07;RAG stack review(arXiv)2026
- Microsoft GraphRAG(Edge et al. 2024);RAGA(arXiv)2026-05;LightRAG 2025;iText2KG / SAGA;fast-graphrag 2025
- KB best practices:mxchat / knowledge-base.software / guidejar 2025

> 信源时效铁律:以上为当前(近 6-12 月)结论;过期后重新联网核验,不拿陈旧数据硬凑。

---

## 📍 下一步

> 🧭 你在这:方法论底座 · references/kb-methodology.md
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 据双处理模式做原子化 | → `engines/e01-ingest-atomize.md` |
| 据 GraphRAG 三相建图 | → `engines/e02-graph-builder.md` |
| 看字数铁律 | → `references/length-discipline.md` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
