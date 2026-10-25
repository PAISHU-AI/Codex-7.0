# 电商生命周期与产业演化知识体系

## Read When

需要检索、扩展、复核电商生命周期、品类与产业演化、产品迭代/淘汰、产业融合、经营方法论、经验模式、平台矩阵，或把教学推演迁移到真实产品与经营观测时。

## Owner

知识库负责人：PAISHU。
运营维护角色：Knowledge Base Architect + PAISHU Knowledge Steward。

## Update Trigger

新增真实产品、品类、产业、价值链、平台、经营数据、官方规则，或生命周期对象/阶段、演化机制、组合规则、经营方法、经验模式、资产路径、状态、指标口径和向量发布编号变化。

## Validation

运行：

```bash
python3 -B scripts/build_vector_publish_root.py
python3 -B scripts/audit_knowledge_governance.py
python3 -B scripts/validate_knowledge_skill_closed_loop.py
python3 -B scripts/validate_ecommerce_six_blades.py
```

并对注册知识根 marker 声明的唯一活动投影执行对象区分、成熟品类中新产品、迭代/淘汰、产业链传导、产业融合、产品组合、无产品阶段边界、经营方法论、平台矩阵和业绩证据边界等源支持检索烟测。当前活动投影为 `paishu-global-v4-siliconflow-qwen3-text06b`；未获 provider 授权时只记录 `projection_pending`，不执行检索或重建。

## 当前边界

- 当前没有 PAISHU 真实电商产品、店铺、账户、接口或经营结果。
- 真实字段统一由产品接入模板承接并保留【待补充】。
- 八个案例均为教学推演，Observation 为【未观测】，不得当作真实产业、产品、客户案例或业绩证据。
- 26 张经验模式卡均为 `practitioner_heuristic`，用于提出诊断顺序、最小动作和停止条件，不得写成 PAISHU 实店经验或“实战验证”。
- 知识采用平台地图、生命周期与产业演化、经营方法论、经验模式和真实业绩证据五层动态体系；当前真实产业阶段、实践观测与业绩证据仍【待补充】。
- 中国大陆通用法规使用官方来源；平台规则只保存官方入口和当次复核卡。
- `knowledge-retrieval/` 是权威源，marker 声明的 v4 collection 只是可重建的派生检索层；历史 v2 collection 不是活动默认值。
- 电商不等于淘宝；淘宝/天猫、京东、拼多多、抖音电商、快手电商、小红书电商、微信小店、1688、美团等按不同矩阵角色建模。
- 微信小店是微信生态内正式商品、店面与交易节点，不等同传统微商、朋友圈私聊卖货或个人代购。
- 平台矩阵不默认全平台开店，也不制造跨平台导流许可；每个平台优先建立原生交易闭环。

## 十二个知识资产

| 资产 | 作用 |
|---|---|
| `01_FAQ/ecommerce-operations-faq/` | 44 个高频问答，覆盖平台、方法、生命周期、融合、经验和证据边界 |
| `02_SOP/ecommerce-operations-playbook/` | 从生命周期定位、需求、商品、平台组合到履约、复购、接替和复盘的全链路 SOP |
| `04_PRODUCTS/ecommerce-product-intake-template/` | 未来真实品类、产业、产品代际、产品线、SKU、平台适配与退市 Schema |
| `05_CASES/ecommerce-simulation-case-library/` | 八类教学推演，新增成熟品类突破、产品换代/退市和产业融合 |
| `05_CASES/ecommerce-practice-pattern-library/` | 26 张流量、转化、商品、履约、利润、生命周期、淘汰和融合经验模式卡 |
| `06_RESEARCH/ecommerce-operating-system/` | 十一域经营总图、动态对象模型、决策门和指标词典 |
| `06_RESEARCH/ecommerce-lifecycle-and-industrial-evolution-system/` | 八类对象、七阶段、四种演化机制、组合管理、证据和决策门 |
| `06_RESEARCH/ecommerce-operating-methodology/` | “四层十二环”方法论及贯穿十二环的生命周期与组合方法 |
| `06_RESEARCH/ecommerce-platform-matrix/` | 供给、货架、内容、微信生态、本地生活与扩展平台的角色和协同系统 |
| `07_POLICIES/ecommerce-compliance-reference/` | 法规、直播、广告、价格、退货与平台复核边界 |
| `08_TECH_INTERFACES/ecommerce-metrics-event-schema/` | 平台中立事件、证据分级、平台原生口径和跨平台数据边界 |
| `09_RAG_MATERIALS/ecommerce-operations-hub/` | 方法论、经验模式、证据边界、平台矩阵的检索路由 |

既有 `02_SOP/ecommerce-six-blades/` 保留为“评论痛点到脚本交付”的专项链路，不替代完整经营知识库。

## 平台矩阵角色

| 节点 | 代表平台 | 角色 |
|---|---|---|
| 供给 | 1688 | 寻源、批发、代发或供应协同候选 |
| 综合货架 | 淘宝/天猫、京东、拼多多 | 搜索、类目浏览、商品比较与平台内交易 |
| 内容发现/成交 | 抖音电商、快手电商、小红书电商 | 短视频、直播、笔记等内容发现与平台内商品经营 |
| 微信生态交易 | 微信小店 | 微信生态内容、社交触点、标准化店面、交易与支付协同 |
| 本地生活 | 美团、抖音本地生活等 | 到店、到家、团购、即时履约或本地服务承接 |
| 扩展 | 闲置二手、跨境、垂直平台 | 按品类、地区或生命周期专项接入 |

这些角色是内部经营模型；具体入口、类目、资格、费用、权限和规则必须在真实执行当次打开官方来源核验。

## 经营方法论与经验模式

“四层十二环”覆盖：

1. 事业与需求：事业定义、需求证据、市场竞争。
2. 商品与盈利：商品组合、Offer/定价、单位经济。
3. 增长与交付：平台角色、内容流量、转化交易、库存履约。
4. 学习与组织：服务复购、数据实验与组织节奏。

生命周期是贯穿十二环的横向判断维度：先区分对象、范围、阶段和证据，再选择探索、验证、建设、放大、防守、收割、退出或再生。

经验模式库用统一卡片记录触发信号、适用条件、常见误判、诊断顺序、最小动作、主指标、护栏、停止条件与反例。当前 26 张卡除原有流量、转化、商品、履约、利润、服务和复购外，还覆盖品类增长误判、成熟品类机会、产品阶段误判、SKU 膨胀、平台阶段不同步、上游产能传导、伪产业融合和沉没成本延迟退出。

方法论是决策框架，经验卡是待验证启发，教学案例是演练载体；只有主体权限、时间窗、指标口径、原始来源与哈希齐全的 `verified_operational_evidence` 才能支持真实业绩表述。

## 生命周期与产业演化核心

```text
八类对象：需求/场景、品类、产业、产业链/价值链、
产品代际/产品线/SKU、渠道平台、品牌客户、组织能力/知识

七阶段：潜伏/萌芽 → 验证 → 成长 → 规模化 → 成熟
→ 衰退/重构 → 退出/接替

四机制：迭代更新 / 替代淘汰 / 产业融合 / 重组再生
```

核心判断：

- 生命周期阶段不等于年龄，也不能只由销量曲线决定。
- 父子对象异步演化；产业成熟不代表所有品类、产品与 SKU 同时成熟。
- 产品换代必须体现核心架构、用户任务、使用方式、性能/成本阈值或价值链的实质变化。
- 退市必须包含接替、库存、客户、质保、售后和知识转移，不等于删除记录。
- 产业融合至少形成新客户任务、新接口/标准、新经济单元或新价值网络之一；联名和捆绑不自动构成融合。
- 没有真实产业与产品来源时，只能形成 E0/E1 阶段假设、证据清单和最小实验。

## 2026-07-29 生命周期升级历史验证快照

以下数字与 `paishu-global-v2` 名称仅记录当日历史证据，不代表当前活动投影、当前规模或可执行发布目标。

- 治理元数据：77/77 完整。
- 向量发布清单：81 份，其中默认启用 49、review 32。
- 当日 `paishu-global-v2`：源文档 81、数据库文档 135、缺失 0、内容漂移 0、启用态多余项 0。
- 历史停用项：54，其中 46 条为本次首次同步时识别并停用的编号漂移重复投影；源文档未删除。
- 发布编号：既有资产保持 01-80；生命周期与产业演化系统固定为 81。以后新增正式资产必须配置显式稳定编号。
- 本次增量同步：更新 9、增 1、跳过 71、失败 0；数据库备份已在本机知识服务备份目录创建并通过 `pg_restore --list` 验证，不写入仓库。
- 健康状态：启用文档 49、停用文档 54、向量分块 643。
- 七类生命周期检索烟测均返回 81 号主资产或其 FAQ、RAG、产品模板、经验卡联动入口。
- 2026-07-29 AI内容工坊 Module C 扩展版同步后，电商生命周期主资产仍固定为 81；当日全局 `paishu-global-v2` 为 84 份源文档、138 份数据库文档、缺失 0、内容漂移 0、启用态多余项 0、默认可检索文档 51、向量分块 718。82 当日仍为待审核资产，83 当日仍为知识库架构默认检索资产，84 为 AI内容工坊 C模块扩展版；这些是历史证据，不改写当前 v4 marker 与 OS 2.0 权威边界。

历史同步证据：`docs/memory/evidence/audits/20260729-ecommerce-case-led-vector-sync.json`。

当前平台矩阵同步证据：`docs/memory/evidence/audits/20260729-ecommerce-platform-matrix-vector-sync.json`。

当前完整经营知识同步证据：`docs/memory/evidence/audits/20260729-ecommerce-methodology-practice-vector-sync.json`。

当前生命周期与产业演化同步证据：`docs/memory/evidence/audits/20260729-ecommerce-lifecycle-industrial-evolution-vector-sync.json`。

当前全局知识资产补同步证据：`docs/memory/evidence/audits/20260729-knowledge-asset-vector-sync.json`。

当前知识库架构主动审核证据：`docs/memory/evidence/audits/20260729-knowledge-base-architecture-active-promotion.json`。

历史全局课程知识扩容证据：`docs/memory/evidence/audits/20260729-ai-content-workshop-knowledge-base-vector-sync.json`。

当前 AI内容工坊 C模块扩展版同步证据：`docs/memory/evidence/audits/20260729-ai-content-workshop-module-c-extension-vector-sync.json`。

<!-- PAISHU_META
created_at: 2026-07-29T14:21:49+08:00
updated_at: 2026-09-17T22:16:41+08:00
last_verified_at: 2026-08-13T01:40:00+08:00
source_hash: sha256:cac0f405850b5cabe1d2e4835925c66c12100a88bc743107b9064d5a0e4361f6
authority_scope: project
freshness_status: current
supersedes: [docs/knowledge/ecommerce-case-led-knowledge-base.md]
superseded_by: []
-->
