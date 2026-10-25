---
title: "电商经营 RAG 中枢"
source_asset: "09_RAG_MATERIALS/ecommerce-operations-hub"
source_id: "ecommerce-operations-hub"
source_status: "active"
source_owner: "PAISHU Knowledge Steward"
vector_publish_status: "active"
retrieval_policy: "active-default-retrieval"
last_reviewed_at: "2026-07-29"
access_tier: "internal"
language: "zh-CN"
---

# 电商经营 RAG 中枢

来源资产：`knowledge-retrieval/09_RAG_MATERIALS/ecommerce-operations-hub`

## knowledge-index

# 电商知识检索索引

元数据：{id: ECO-RAG-INDEX-001 | owner: PAISHU Knowledge Steward | status: active | source: source/source-map.md | tier: internal}

| 问题类型 | 先读 | 再读 | 回答边界 |
|---|---|---|---|
| 电商全链路是什么 | `06_RESEARCH/ecommerce-operating-system/` | `02_SOP/ecommerce-operations-playbook/` | 通用框架，不代表真实业务 |
| 电商经营方法论是什么 | `06_RESEARCH/ecommerce-operating-methodology/` | `02_SOP/ecommerce-operations-playbook/` | 方法不保证结果，按输入门和停止条件执行 |
| 品类、产业、产业链、产品和 SKU 生命周期 | `06_RESEARCH/ecommerce-lifecycle-and-industrial-evolution-system/` | 产品模板与指标事件契约 | 先区分对象，再绑定范围、时间和证据 |
| 产品应迭代、换代还是淘汰 | 生命周期系统的产品/淘汰模块 | 经验卡 EXP-021/022/026 | 退市计划不等于真实下架 |
| 产业融合是否成立 | 生命周期系统的产业融合模块 | 教学案例 CASE-008 | 联名/捆绑不自动构成融合 |
| 产品组合如何分配资源 | 生命周期系统的组合模块 | 方法论生命周期模块 | 不只按 GMV 或增长率排序 |
| 曝光、点击、加购、支付异常怎么诊断 | `05_CASES/ecommerce-practice-pattern-library/` | 方法论中的漏斗与实验系统 | 经验卡是待验证启发，不是因果结论 |
| GMV增长但利润下降怎么办 | `05_CASES/ecommerce-practice-pattern-library/kb/03-profit-repurchase-patterns.md` | 单位经济与指标词典 | 先校验口径、退款和全部可变成本 |
| 当前有哪些真实实战经验/业绩 | `05_CASES/ecommerce-practice-pattern-library/` | 教学案例治理说明 | 当前无 PAISHU 实店观测或可核验业绩 |
| 电商平台矩阵是什么/怎么选平台 | `06_RESEARCH/ecommerce-platform-matrix/` | `02_SOP/ecommerce-operations-playbook/` | 平台角色模型，不代表当前账号或类目可用 |
| 微信小店是不是微商 | `06_RESEARCH/ecommerce-platform-matrix/kb/01-weixin-shop-vs-microcommerce.md` | `07_POLICIES/ecommerce-compliance-reference/` | 明确不是同义词；具体能力当次官方核验 |
| 淘宝、京东、拼多多怎么分工 | `06_RESEARCH/ecommerce-platform-matrix/kb/00-platform-matrix.md` | 平台评分卡与产品模板 | 不做脱离产品的绝对平台排名 |
| 抖音、快手、小红书怎么分工 | `06_RESEARCH/ecommerce-platform-matrix/kb/00-platform-matrix.md` | 平台评分卡与案例库 | 内容角色不等于允许跨平台导流 |
| 1688/本地生活/跨境怎么纳入 | `06_RESEARCH/ecommerce-platform-matrix/` | 合规参考与产品模板 | 扩展平台需新增当次官方来源 |
| 没产品如何开始 | `04_PRODUCTS/ecommerce-product-intake-template/` | `05_CASES/ecommerce-simulation-case-library/` | 用案例练流程，真实字段不伪造 |
| 怎么做选品/商品页/转化 | `02_SOP/ecommerce-operations-playbook/` | `06_RESEARCH/ecommerce-operating-system/` | 结论需真实证据 |
| 差评到脚本怎么跑 | `02_SOP/ecommerce-six-blades/` | 其六个阶段资产 | 只有明确全链意图才跑六阶段 |
| 指标怎么算 | `06_RESEARCH/ecommerce-operating-system/kb/01-metrics-dictionary.md` | `08_TECH_INTERFACES/ecommerce-metrics-event-schema/` | 声明分母和时间窗 |
| 商品真实信息是什么 | 未来真实产品卡 | `04_PRODUCTS/ecommerce-product-intake-template/` | 当前返回【待补充】 |
| 有什么案例 | `05_CASES/ecommerce-simulation-case-library/` | 对应 SOP | 必须声明教学推演 |
| 广告/价格/退货/直播规则 | `07_POLICIES/ecommerce-compliance-reference/` | 当次官方页 | 不构成法律意见 |
| 数据怎么接 | `08_TECH_INTERFACES/ecommerce-metrics-event-schema/` | 未来平台接口资产 | 当前无真实 API |
| 怎么周/月复盘 | `02_SOP/ecommerce-operations-playbook/` | 指标词典 | 目标与观测分离 |

## 覆盖状态

- 市场、需求、商品、定价、页面、流量、转化、订单、履约、售后、复购、财务、合规、数据与复盘：已覆盖。
- “四层十二环”方法论、诊断树、实验复盘、经营节奏和 26 张条件化经验模式卡：已覆盖。
- 八类对象、七阶段、四种演化机制、组合决策、迭代/淘汰/融合与接替：已覆盖。
- 供给、综合货架、内容发现、微信生态交易、本地生活和扩展平台角色：已覆盖。
- 真实产品、店铺、账户、平台接口、实践观测与经营结果：结构已覆盖，事实【待补充】。

## rag-qa-seeds

# 电商检索问答种子

## 经营框架

- 问法：电商到底要管哪些环节；别只讲流量，完整闭环是什么；开店前要准备什么。
  - 路由：`06_RESEARCH/ecommerce-operating-system/kb/00-knowledge-map.md`
- 问法：电商经营方法论是什么；从选品到复购怎么系统经营；不是平台介绍的方法在哪里。
  - 路由：`06_RESEARCH/ecommerce-operating-methodology/kb/00-four-layer-twelve-loop.md`
- 问法：怎么选品；商品力怎么判断；Offer 和价格怎么设计。
  - 路由：`06_RESEARCH/ecommerce-operating-methodology/kb/01-market-and-product-methods.md`
- 问法：曝光上升点击下降先查什么；点击多不加购怎么办；加购多不支付怎么办。
  - 路由：`05_CASES/ecommerce-practice-pattern-library/kb/01-growth-conversion-patterns.md`
- 问法：GMV增长利润下降怎么诊断；ROI很好为什么不赚钱；复购低先发券吗。
  - 路由：`05_CASES/ecommerce-practice-pattern-library/kb/03-profit-repurchase-patterns.md`
- 问法：一张合格的经验卡有什么；经验能否迁移到其他品类；什么时候应该停止实验。
  - 路由：`05_CASES/ecommerce-practice-pattern-library/kb/00-experience-card-schema.md` + 方法论实验系统。
- 问法：我没有产品怎么练；先用案例可以吗；没有 SKU 能不能建库。
  - 路由：`04_PRODUCTS/ecommerce-product-intake-template/` + `05_CASES/ecommerce-simulation-case-library/`
- 问法：从调研到复盘怎么跑；给我一套运营 SOP；每周怎么复盘。
  - 路由：`02_SOP/ecommerce-operations-playbook/`

## 生命周期与产业演化

- 问法：品类、产业、产业链、产品、产品线和 SKU 的生命周期有什么区别；为什么不能都叫成熟期。
  - 路由：`06_RESEARCH/ecommerce-lifecycle-and-industrial-evolution-system/kb/00-system-map-and-canonical-vocabulary.md` + `kb/01-nested-lifecycle-model.md`
- 问法：成熟品类里为什么还有增长产品；大品类成熟还能不能进入；子品类怎么判断。
  - 路由：生命周期系统 `kb/02-demand-and-category-lifecycle.md`
- 问法：产品什么时候小改、什么时候换代；SKU 多是不是创新；什么时候应该淘汰。
  - 路由：生命周期系统 `kb/04-product-and-sku-lifecycle.md` + `kb/06-innovation-iteration-elimination.md`
- 问法：上游扩产是不是需求增长；产业链信号怎样传到终端；利润池往哪里迁移。
  - 路由：生命周期系统 `kb/03-industry-and-value-chain-lifecycle.md`
- 问法：联名、捆绑是不是产业融合；怎样判断产业融合；产业如何重组或再生。
  - 路由：生命周期系统 `kb/07-industrial-convergence.md`
- 问法：探索、增长、成熟、收割、退出的产品怎么分配资源；怎样建立接替机制。
  - 路由：生命周期系统 `kb/08-portfolio-and-resource-allocation.md` + `kb/10-review-cadence-and-decision-gates.md`
- 问法：没有真实产品怎么判断生命周期；能否用案例代替产业数据。
  - 路由：生命周期系统 `kb/09-signals-metrics-and-evidence.md` + 教学案例 CASE-006 至 CASE-008；只返回方法和证据缺口。

## 商品与内容

- 问法：卖点从哪里来；详情页写什么；怎么避免瞎编产品优势。
  - 路由：产品接入模板 + 运营 Playbook 第 3/5 步。
- 问法：差评怎么变成内容；怎么找细分角度；怎么从知识库出钩子。
  - 路由：`02_SOP/ecommerce-six-blades/`，按窄意图选择阶段。
- 问法：给我一个货架电商案例；内容电商怎么推演；复购品怎么设计。
  - 路由：`05_CASES/ecommerce-simulation-case-library/kb/case-library.md`

## 平台矩阵

- 问法：电商是不是只有淘宝；京东抖音算不算电商；平台矩阵是什么意思。
  - 路由：`06_RESEARCH/ecommerce-platform-matrix/kb/00-platform-matrix.md`
- 问法：微信小店是不是微商；视频号小店和朋友圈卖货一样吗；微信生态怎么做交易。
  - 路由：`06_RESEARCH/ecommerce-platform-matrix/kb/01-weixin-shop-vs-microcommerce.md`
- 问法：淘宝天猫、京东、拼多多怎么选；哪个做主交易平台；要不要全平台开店。
  - 路由：平台矩阵总图 + `kb/02-platform-role-scorecard.md`
- 问法：抖音、快手、小红书分别适合什么；内容平台怎么和货架协同。
  - 路由：平台矩阵总图 + `kb/03-cross-platform-operating-model.md`
- 问法：1688 怎么接淘宝抖音微信；供给平台怎么进矩阵；本地生活算不算电商。
  - 路由：平台矩阵总图；具体平台规则进入合规资产。
- 问法：四平台价格库存活动冲突怎么办；跨平台指标能直接相加吗；用户能不能合并。
  - 路由：跨平台协同模型 + 指标与事件契约。
- 问法：跨平台经营是不是导流；能不能把抖音用户加微信；能不能把淘宝订单合并到私域。
  - 路由：跨平台协同模型 + 合规参考；默认不得未经规则与授权执行。

## 指标与数据

- 问法：GMV是不是收入；退款率怎么算；复购率分母是什么；贡献毛利怎么算。
  - 路由：`06_RESEARCH/ecommerce-operating-system/kb/01-metrics-dictionary.md`
- 问法：电商埋点要哪些事件；订单状态怎么建；支付和退款怎么映射。
  - 路由：`08_TECH_INTERFACES/ecommerce-metrics-event-schema/`
- 问法：目标转化率能不能当结果；样本少怎么判断；实验怎么做。
  - 路由：运营 Playbook 第 7/10 步 + 指标词典。

## 合规

- 问法：直播带货要查什么；限时最低价能不能写；七天无理由是不是都适用。
  - 路由：`07_POLICIES/ecommerce-compliance-reference/`，随后打开当次官方来源。
- 问法：淘宝抖音小红书规则在哪看；平台规则多久查一次。
  - 路由：`kb/platform-rule-entry-map.md`
- 问法：电子商务法修法了吗；征求意见稿是不是已经生效。
  - 路由：官方来源登记；明确征求意见稿不是现行规则。

## 事实缺口标准回答

当问题要求真实产品、价格、销量、转化、评价、客户或平台账户事实，而源库没有对应 `active` 产品/数据资产时，回答：

> 当前知识库只有模板和教学推演案例，没有可核验的真实产品或经营数据。请提交对应来源，先进入产品接入与审核流程；不能用案例值替代真实事实。

当问题要求“实战验证”“成功案例”“提升多少”或证明 PAISHU 已有电商业绩，而源库没有 `observed_practice` / `verified_operational_evidence` 时，回答：

> 当前知识库已有经营方法论和 `practitioner_heuristic` 经验模式，但没有 PAISHU 真实店铺复盘或可核验经营业绩。经验卡可用于设计诊断与实验，不能支持“实战证明有效”或具体提升幅度。

当问题要求判断某真实品类、产业、产品或 SKU 当前处于什么生命周期，而源库没有相应来源时，回答：

> 当前知识库已有生命周期与产业演化方法，但没有该对象的真实产业、产品和经营证据。可以先建立对象范围、阶段假设、所需信号和验证计划；不能把教学案例或通用曲线写成真实阶段结论。
