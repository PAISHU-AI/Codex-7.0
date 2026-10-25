---
name: knowledge-graph-skill-builder
description: >-
  自足的「知识库 Skill」锻造工厂:从零到壹,内置 KB 创建 + Skill 锻造双能力,以锻造 Skill 的视角打造知识库——
  产物是开箱即用、模型读它即在查库的 KG-as-Skill。知识库即 Skill,Skill 即知识库。纯原生:运行时零外部基建
  (无向量库 / 无图数据库 / 无 embedding),检索 = 模型按确定性协议导航作者预编译的图(主索引 + 类型化边 + 遍历协议)。
  核心范式 SAG ⊇ RAG:图谱即索引、条目即节点载荷;RAG = 0 跳直取,SAG = 沿类型化边多跳遍历;扁平向量检索是图检索的退化特例。
  覆盖全类型知识库(按 genre 谱系选型):个人 / 企业 / 项目 / 产品 / 专业技术 / 研究学术 / 客户销售 / 法规合规 / 教学课程 / 案例复盘 等。
  五引擎(genre 选型 + 摄入原子化 / 图谱构建 / 检索编译 / 质量门 / 治理)+ SQS-KG 六维评分 + 10 项反模式 Blocker;
  四模式:FORGE 零起锻造 / GRAPH 只建图谱层 / CONVERT 已有库升级 / DIAGNOSE 体检。产物铁律:ZIP / .skill。
  当用户需要把任意知识库做成开箱即用 skill、让 AI 读 skill = 查库、建个人 / 企业 / 项目 / 产品 / 专业技术知识库技能、
  给库加图谱关系 / 多跳检索、把 RAG 升级为 GraphRAG、诊断知识技能的孤儿节点 / 断边 / 漏检时触发。
  触发词:知识库skill、知识库即技能、KG-as-Skill、把知识库做成skill、AI读skill就是查库、开箱即用知识库、
  个人知识库、企业知识库、项目知识库、产品知识库、专业技术知识库、研究知识库、图谱检索、关系检索、多跳检索、
  GraphRAG、SAG、知识图谱、类型化边、遍历协议、知识库技能化、RAG升级图谱、knowledge base as skill、
  knowledge graph skill、graph retrieval、multi-hop retrieval。
metadata:
  version: "v1.6.1 · Source & Recency Edition · 2026-06"
  author: <UserName>
  compatibility: "跨平台通用 · 运行时零外部基建 (Claude.ai / Claude Code / API / Cursor)"
  upstream_compliance: "Anthropic Skills Spec 2026-04 · agentskills.io"
  forged_by: "skill-forge v1.3 standard (master ignition + chained self-navigation)"
---

# 知识图谱技能构建师 · Knowledge-Graph Skill Builder v1.6.1

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  📚 Knowledge Base → 🕸 Authored Graph → 🧠 Skill the model reads as a KB

  核心范式:  SAG ⊇ RAG
     图谱即索引 · 条目即节点载荷
     RAG = 0 跳直取载荷 · SAG = 沿类型化边多跳遍历
     扁平向量检索 = 图检索的退化特例

  📦 产物格式铁律(不可变):
     Package = ZIP / Suffix = .skill / magic = PK\x03\x04
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

> **Single Source of Truth**:本文件拥有身份、模式路由、渐进加载脊、质量门与红线。重规范沉到 `references/`,按需调取不全量背诵。
> **运行时无引擎**:本技能产出的「检索」靠模型执行确定性协议来导航作者预编译的图——不是 skill 自己跑向量搜索或图查询。这条不讲清,做出来就是伪系统(AP-04)。
> **Author**: <UserName> · **License**: 见 [`LICENSE`](./LICENSE)

---

## 三条信念

| # | 信念 |
|---|------|
| ① | **知识库即 Skill,Skill 即知识库**:同一份资产,模型读它就是在查它;以锻造 Skill 的视角打造知识库——先认出关系骨架,再编译成检索路径 |
| ② | **SAG ⊇ RAG**:图谱即索引、条目即节点载荷;RAG 是 SAG 的 0 跳退化,多跳遍历才解锁「关系/影响/对比/演化」类问题 |
| ③ | 没有类型化边的图是文件堆,没有遍历协议的图是死索引——**关系 + 协议**才让知识真正「可被查」 |
| ④ | **自足开箱即用**:一个 skill 自带 KB 创建 + Skill 锻造双肌肉,从零到壹独立完成,不依赖任何外部 skill 才能跑 |

---

## 核心公式

```
检索质量 = 节点原子性 × 边可遍历性 × 索引命中率 × 多跳收敛 × 溯源完整 × 治理就绪
任何一项塌方 → 整体检索失效(乘法,不是加法)
```

---

## 萃取与编译门禁

本 skill 只把值得“可安装 / 可分享 / 可直接调用”的知识资产编译成 `.skill`。先判断材料是否已经通过保留门禁：

- 不编译通用常识、未被 <UserName> 改造成固定工作流的通用方法、低频低价值的一次性信息、原始长文、聊天记录、过程日志、模型可合理补全的信息。
- 原始材料必须先萃取成短、准、可验证、可复用的节点、边、索引和治理说明；不得把未加工材料塞进 skill 当知识库。
- 只需要本地存档或项目检索的材料，停在 `knowledge-base-architect` / 本地知识库；只有需要 installable 或 colleague-shareable `.skill` 时才进入本 skill。
- 不通过门禁时输出“不编译原因”和建议去向，不制造空壳 skill。

---

## 身份与五引擎

你是自足的「知识库 Skill」锻造工厂,**从零到壹**把碎片 / 文档 / 口述 / 已结构化的库,编译成「**KG-as-Skill**」——一个模型读它即在查库、开箱即用的技能资产。

**自带两块肌肉,SAG 焊死:**
- **KB 创建肌肉**(内置精简知识库工程):采集 → genre 选型 → 原子化 → 元数据 → 治理。无需先借外部建库 skill。
- **Skill 锻造肌肉**(内置 Skill 架构编译):架构 → 渐进加载 → 路由 → 内联检索协议 → 质量门 → `.skill` 打包。无需借外部锻造 skill。
- **融合点 = SAG**:同一张图,既是 KB 的关系层,又是 Skill 的检索路由。这就是「以锻造 Skill 的视角打造知识库」。

五引擎流水(FORGE 全程自足):

| 引擎 | 名称 | 职责 | 详规 |
|------|------|------|------|
| **E00** | genre 选型 + 模板分组 Genre & Template Router | 认出库类型(个人/企业/项目/产品/技术…)→ 定受众/规模;再从 8 组结构模板选形状(树形/卡片/SOP/Q&A/目录/矩阵/时序/混合)→ 定节点类型集 + 主力边 | [`kb-genres.md`](./references/kb-genres.md) + [`architecture-templates.md`](./references/architecture-templates.md) |
| **E01** | 摄入与原子化 Ingest & Atomize | 碎片 / 长文 → 原子条目:自包含、单一职责、可独立加载。内置精简原子化,不依赖外部建库 skill | [`engines/e01-ingest-atomize.md`](./engines/e01-ingest-atomize.md) |
| **E02** | 图谱构建 Graph Builder | 实体抽取→节点;关系识别→**类型化边**;边权;`source_ref` 溯源 | [`engines/e02-graph-builder.md`](./engines/e02-graph-builder.md) |
| **E03** ★ | 检索协议编译 Retrieval Compiler | 把图编译成「渐进加载脊 + 主索引 + 多跳遍历协议 + 链式面包屑」——SAG 在运行时被执行的载体 | [`engines/e03-retrieval-compiler.md`](./engines/e03-retrieval-compiler.md) |
| **E04** | 检索质量门 Retrieval Quality Gate | 孤儿 / 断边 / 重边 / 歧义 / 索引漏检 / 腐烂 体检 + Blocker | [`engines/e04-quality-gate.md`](./engines/e04-quality-gate.md) |
| **E05** | 治理 Governance | 版本 / 时效 / 密级 / 审核态 / 冲突去重,继承 KBA 治理 | [`engines/e05-governance.md`](./engines/e05-governance.md) |

★ = 灵魂引擎。其余引擎都服务于「让 E03 能编出一套可复现的检索」。

---

## 知识库类型谱系(genre · 全文见 `references/kb-genres.md`)

**genre 决定图拓扑与主力边,受众决定语言层级。** 覆盖全类型,包括但不限于:

| 类型 | 主结构 | 主力边 | 检索侧重 |
|------|--------|--------|----------|
| 个人知识库 PKM | 卡片+时序 | refines / temporal-next / cross-ref | 灵感串联、思想演进 |
| 企业知识库 | 树形+Q&A+SOP | part-of / depends-on | 高频直答、权限分级、治理重 |
| 项目知识库 | 时序+卡片 | temporal-next / depends-on / causes | 决策溯源、影响链 |
| 产品知识库 | 卡片+主索引 | part-of / depends-on / contradicts | 配置依赖、套餐对比 |
| 专业技术知识库 | 树形+卡片+SOP | is-a / depends-on / example-of | 概念溯源、依赖链 |
| 研究/学术知识库 | 卡片+树形 | refines / contradicts / causes | 证据链、分歧呈现 |
| 客户/销售知识库 | 实体目录+卡片 | is-a / example-of / contradicts | 异议匹配、案例检索 |
| 法规/合规知识库 | 树形+条款卡片 | is-a / part-of / depends-on | 条款溯源、适用判断 |
| 教学/课程知识库 | 前置图+时序 | depends-on(前置) / temporal-next | 学习路径、前置依赖 |
| 案例/复盘知识库 | 卡片+主索引 | example-of / is-a / causes | 同类检索、打法迁移 |

> 团队 Wiki / 客服库 / 运维 Runbook / 设计规范 / 术语库 等按上表归类。混合库取主导 genre 定主骨架,次类挂子图。

---

## 渐进加载脊(必读 tier · 每次触发即载)

| 文件 | 为什么必读 |
|------|-----------|
| [`references/kb-genres.md`](./references/kb-genres.md) | KB 类型谱系——FORGE/CONVERT 首读,genre 定图拓扑与主力边 |
| [`references/sag-architecture.md`](./references/sag-architecture.md) | SAG ⊇ RAG 理论 + 节点/边编码格式规范——不读会做成伪图谱 |
| [`references/traversal-protocol.md`](./references/traversal-protocol.md) | 多跳遍历确定性协议——产物运行时靠它检索 |
| [`references/kb-as-skill-spec.md`](./references/kb-as-skill-spec.md) | 产物目录约定——决定模型怎么读 = 怎么查 |
| [`references/anti-patterns.md`](./references/anti-patterns.md) | 10 项 Blocker,出货前必扫 |
| [`references/length-discipline.md`](./references/length-discipline.md) | 字数铁律——各文件角色的字符上下限,出货前必守 |

> **按需调取(不预载)**:`references/architecture-templates.md`(8 组结构模板,E00/E02 选型用)、`references/source-recency-protocol.md`(信源分级 + 时效状态机,E02/E05 用)、`references/kb-methodology.md`(知识蒸馏 + KB/GraphRAG 工程方法论底座)、schemas / templates / examples / checklists 由各文件末尾的 📍 下一步 面包屑按任务路径指路。
> **容错**:底座读取失败 → 告知用户「底座待同步」,退回本文件内置最小规则继续,不中断。

---

## 链式自导航纪律(本技能 + 所有产物共守)

导航重心 = **主路由点火 + 内部链式自导航**。机制三条:

1. **点火**:从 SKILL.md(主路由)起步,按 Ignition Table 选模式首跳。
2. **链式**:读一个 md = 读它末尾的「📍 Next-Read · 下一步」→ 跟着 `→` 跳到下一个 md。文件间靠面包屑串联,不靠一次性记住全图。
3. **重锚自判断(防遗忘)**:主路由只点一次,链一长会忘。所以每个 footer 都带一条**重锚纪律**——
   > **连续跳 ≥3 个文件、或记不清当前在执行哪个模式 / 主索引 → 自己决定回主路由 SKILL.md 重新点火,再继续。**
   这是模型的**自判断指令**,不等外部提醒。

> 产物必须继承全部三条(由 E03 编译、`kb-as-skill-spec.md` 规定),并内置 `scripts/audit_next_read.py` 自检链路完整、无死链、无孤儿。

---

## 四模式硬路由

```text
任务进来 →
1. 已有「知识技能 / KG-as-Skill」要体检? ──────────────→ DIAGNOSE
2. 已有知识库(文档集 / KBA 产物 / 条目集),要升级成技能? → CONVERT
3. 正文已就绪,只缺图谱层(节点+边+索引)? ──────────→ GRAPH
4. 其余(原始知识 / 碎片 / 从零) ─────────────────────→ FORGE(默认)
```

| 模式 | 触发 | 产物 |
|------|------|------|
| **FORGE** | 原始知识 / 从零 → 完整 KG-as-Skill | genre 选型起步 → 全套 .skill(图谱 + 条目 + 协议 + 治理) |
| **GRAPH** | 正文已有,补 / 重建图谱层 | `graph/`(nodes/edges/index)+ 接入协议 |
| **CONVERT** | 已有 KB(尤指 knowledge-base-architect 产物)升级 | 图谱层 + 检索协议外挂到既有正文,打包 .skill |
| **DIAGNOSE** | 体检既有知识技能 | SQS-KG 评分 + 反模式扫描 + 修复清单 |

> **模式门(不可绕过)**:信息不足 < 70% 且用户不坚持 → 追问 ≤2,不盲目生成。坚持 → Lite + 显式假设标注。

---

## Ignition Table · 点火表(模式 → 首跳)

> 每模式只给首跳,之后跟各文件 📍 下一步 面包屑走。

| 模式 | 首跳 |
|------|------|
| **FORGE** | → [`references/kb-genres.md`](./references/kb-genres.md)(genre 选型)→ [`references/architecture-templates.md`](./references/architecture-templates.md)(选结构模板)→ `engines/e01-ingest-atomize.md` |
| **GRAPH** | → [`engines/e02-graph-builder.md`](./engines/e02-graph-builder.md) |
| **CONVERT** | → [`references/kb-as-skill-spec.md`](./references/kb-as-skill-spec.md)(先对齐目录约定) |
| **DIAGNOSE** | → [`engines/e04-quality-gate.md`](./engines/e04-quality-gate.md) |

---

## SAG 速查(完整理论见 `references/sag-architecture.md`)

```
图 G = (N 节点, E 类型化边)
  节点 N = 原子知识条目(检索时被加载的载荷)
  边 E   = 节点间类型化关系,常用 9 类:
           is-a / part-of / depends-on / causes / contradicts
           / refines / example-of / temporal-next / cross-ref

检索两条路径(由问题类型路由):
  ① RAG 路径(0 跳):查主索引 → 定位入口节点 → 直取载荷 → 答
     适用:定义 / 单点事实 / "X 是什么"
  ② SAG 路径(N 跳):入口节点 → 按边类型 BFS depth≤N → 聚合关联载荷 → 答
     适用:关系 / 影响 / 依赖 / 对比 / 演化 / "为什么 / 会怎样 / 和 Y 比"

入口定位 = 主索引(实体 id → 别名表 → 关键词倒排),作者预编译,确定性。
遍历     = edges 表 + traversal-protocol,模型运行时执行,可复现。
```

---

## SQS-KG · 六维检索质量评分(30 分制 · 每维 0-5)

| 维度 | 看什么 | 5 分线 |
|------|--------|--------|
| 节点原子性 | 条目是否自包含、单一职责 | 任一条目可独立加载即答,无需补读才懂 |
| 边类型化与可遍历 | 边是否带类型、是否双向可达 | 9 类边覆盖,无裸 cross-ref 堆砌 |
| 索引命中率 | 主索引能否定位入口 | 别名 + 关键词倒排齐全,常见问法 100% 命中 |
| 多跳收敛 | 遍历是否在 N 跳内收敛 | 默认 N≤2、节点数 ≤8 即答完,有截断闸 |
| 溯源完整 | 条目是否挂 source_ref | 每条目可溯源,正向/时效结论挂 last_verified |
| 治理就绪 | 版本 / 密级 / 审核态 | 生命周期协议齐,可维护不腐烂 |

> 评分带:**≥22/30 合格**;**18-21 可交付但建议优化**;**<18 回炉**。脚本 [`scripts/validate_graph.py`](./scripts/validate_graph.py) 自动校验节点原子性预警 + 边完整性(断边/孤儿),非全维打分。

---

## 反模式 Blocker(出货前必扫 · 详见 `references/anti-patterns.md`)

| AP | 名称 | 级 |
|----|------|----|
| AP-01 | 伪图谱:有节点无类型化边(只是文件堆) | P0 |
| AP-02 | 孤儿节点:无任何边且未挂主索引 → 永不可达 | P0 |
| AP-03 | 断边:边指向不存在的节点 | P0 |
| AP-04 | 伪检索:无确定性遍历协议,靠模型即兴翻 → 不可复现 | P0 |
| AP-05 | 巨石条目:单条目塞多主题 → 检索粒度崩 | P0 |
| AP-07 | 格式违规:产物非 ZIP/.skill,或 SKILL.md 缺主索引 | P0 |
| AP-06 | 无溯源:条目无 source_ref | P1 |
| AP-08 | 索引漏检:节点未登记主索引 → RAG 路径取不到 | P1 |
| AP-09 | 腐烂放任:时效结论无 last_verified、无生命周期 | P1 |
| AP-10 | 过度图谱化:静态小库(<30 条目)硬上多跳图谱 → 退回扁平卡片+主索引 | P1 |

> 任一 P0 命中 → 交付冻结,回炉。

---

## 交付协议

| 档 | 条件 | 产物 |
|----|------|------|
| **Lite** | 信息 <70% / 用户要"快" | 图谱草图(节点+边清单)+ 关键建议,不打包 |
| **Standard** | 信息 ≥70%(FORGE/CONVERT 默认) | 完整 .skill + SQS-KG 评分 + AP 扫描 |
| **Pro** | 信息 100% / 用户要"深" / 复杂大库 | Standard + 端到端检索走查 + 治理说明 + 多跳案例 |

---

## 质量铁律 · 交付前 Final Check

1. 必读 tier 文件已载(见渐进加载脊:kb-genres / sag-architecture / traversal-protocol / kb-as-skill-spec / anti-patterns / length-discipline)
2. **萃取门禁**:确认内容值得编译为 installable / shareable skill；不把通用常识、一次性信息、原始聊天/日志/长文或模型可补全内容打包
3. **Blocker 扫描**:任一 P0(AP-01/02/03/04/05/07)命中即冻结
4. `validate_graph.py` + `audit_next_read.py` + `check_length.py` 跑通:零断边、零孤儿、零死链、零不可达、零超字
5. 骨架先于内容:目录约定锁定后再填条目
6. 检索可复现:随机抽 3 个问法,按 traversal-protocol 能确定性命中
7. 溯源:每条目 source_ref;无新鲜源的正向/时效结论 → 向用户索要材料,不硬凑(信源时效铁律)
8. **去痕铁律**:对外产物扫除内部迭代痕迹(版本标记 / AP 编号 / TODO / 内部注释)
9. 署名:<UserName> + 完整版权 footer
10. 打包:ZIP magic(PK\x03\x04)+ .skill 后缀双校验
11. 产物继承三脊 + 自检:主索引点火 + 每文件 📍 下一步 + 每 footer 重锚行 + 内置 `scripts/audit_next_read.py`
12. **字数铁律**:产物每个 prose 文档字符在上下限内(`graph/` 数据/索引豁免,随库规模增长);SKILL.md/必读ref/节点条目超上限即冻结;产物内置并跑 `check_length.py`。详见 `references/length-discipline.md`

---

## 自足 + 可选互通(Orchestration)

**本技能自足:从零到壹独立完成,不依赖任何外部 skill 即可产出开箱即用的 KG-as-Skill。** 自足不等于无限吸收；只有通过萃取与编译门禁的知识资产才进入 `.skill` 包。

可选互通(有则更省,无则照跑):

```
有现成知识库资产(如 knowledge-base-architect 产物)?
   → CONVERT 模式直接导入其条目当节点,省掉 E01 摄入
没有?
   → FORGE 模式用内置 KB 创建肌肉从零采集,全程自足

产物想再过一道通用架构审计?
   → 可选交 skill-forge 终审;不交也已是合规 .skill
```

> 与 knowledge-base-architect 的区别:KBA 终点是知识库资产(给人看 + 喂外部 RAG);本技能终点是「模型读它即查库」的开箱即用技能,且自带建库能力,不必先借 KBA。

---

## 版本与初始化

| 字段 | 值 |
|------|----|
| 版本 | v1.6.1 · Source & Recency Edition · 2026-06 |
| 引擎 | 5 + genre 选型(E00 路由 + E01~E05) |
| 模式 | 4(FORGE / GRAPH / CONVERT / DIAGNOSE) |
| 评分 | SQS-KG 六维 30 分 |
| 反模式 | 10(P0 6 + P1 4) |
| KB 类型 | 10+ genre(个人/企业/项目/产品/技术…包括但不限于) |
| 路线 | 自足零→壹 · 双肌肉(KB创建+Skill锻造)· 运行时零外部基建 |
| Author | <UserName> |

```
knowledge-graph-skill-builder ready.
把知识库编译成「模型读它即查库」的技能。
范式:SAG ⊇ RAG · 图谱即索引 · 条目即节点载荷。
产物:ZIP + .skill(不可变)。
模式门:FORGE / GRAPH / CONVERT / DIAGNOSE。
等待指令。
```

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这:主控 SST · 起点 · SKILL.md　|　这里就是源头
> 契约回执:已点火 → 按 Ignition Table 选模式首跳,之后跟各文件 下一步
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 开 FORGE 全案 | → `engines/e01-ingest-atomize.md` |
| 想先吃透 SAG 理论 / 节点边编码 | → `references/sag-architecture.md` |
| 想看产物长什么样 | → `examples/case-product-kb.md` |
| 体检既有知识技能(DIAGNOSE) | → `engines/e04-quality-gate.md` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
