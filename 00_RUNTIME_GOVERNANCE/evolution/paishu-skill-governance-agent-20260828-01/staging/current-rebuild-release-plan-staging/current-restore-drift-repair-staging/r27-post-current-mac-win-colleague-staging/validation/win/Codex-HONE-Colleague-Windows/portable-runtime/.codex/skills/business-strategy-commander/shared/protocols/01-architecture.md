# 架构蓝图 · 完整版

> 经营战略总司令 Pro 版完整目录结构与层级说明。
> 主 SKILL.md 中呈现的是简图，此处是完整版。

## 三层架构蓝图

```text
business-strategy-commander/
├── SKILL.md (本文件)                        ← 主控：三层路由+协议+双质量门+初始化
├── README.md                                ← 快速导航
├── CHANGELOG.md                             ← 版本记录
│
├── doctrine/                                ← 【宗师法度层】★ v2.1 独立提层（终极核心·高阶武器）
│   │                                            地位：所有引擎之上的"道"——20板块完整方法论母体
│   │                                            作用：一切引擎的源头活水，每次重大决策最后都要回到这里验道
│   ├── m1/                                  ← 模块一·哲学经营（8个板块）
│   │   ├── 01-science-and-art.md            ← 经营是科学也是艺术
│   │   ├── 02-four-levels.md                ← 经营者的四个等级
│   │   ├── 03-enterprise-definition.md      ← 企业的真正定义
│   │   ├── 04-vertical-competition.md       ← 纵向竞争才是王道
│   │   ├── 05-philosophy-four-dims.md       ← 经营理念四维度
│   │   ├── 06-no1-or-only1.md               ← NO.1还是ONLY-1
│   │   ├── 07-long-strong-big.md            ← 久强大之道
│   │   └── 08-human-nature-capital.md       ← 人的本质与有灵魂的资本
│   ├── m2/                                  ← 模块二·全局经营（7个板块）
│   │   ├── 01-intention.md                  ← 起心动念
│   │   ├── 02-continuity.md                 ← 企业经营的继续性
│   │   ├── 03-modern-purpose.md             ← 现代经营的目的
│   │   ├── 04-social-nature.md              ← 企业社会性
│   │   ├── 05-five-lives.md                 ← 五种人生与幸福轨迹
│   │   ├── 06-policy-system.md              ← 经营的机能与政策的体系
│   │   └── 07-enterprise-business.md        ← 企业和事业
│   └── m3/                                  ← 模块三·战略经营（5个板块）
│       ├── 01-business-definition.md        ← 事业的定义和本质（C×F×M）
│       ├── 02-market-positioning.md         ← 市场战略的定位（S曲线+冰山）
│       ├── 03-altruism.md                   ← 天人合一的利他思想观
│       ├── 04-diversification.md            ← 多样化战略和多元化战略
│       └── 05-confucius-happiness.md        ← 孔子人生总结及幸福解析
│
├── engines/                                 ← 【三层指挥引擎】
│   ├── intel/                               ← 【第零层·情报侦察引擎】(6个) ★ v2.0新增
│   │   ├── i01-market-research.md           ← 市场调研（PESTEL/五力/价值链/生命周期/TAM测算/产业链）
│   │   ├── i02-competitive-analysis.md      ← 竞品分析（七层分析/护城河评估/战争博弈/功能对比/SWOT）
│   │   ├── i03-consumer-intelligence.md     ← 消费者洞察（JTBD/用户旅程/心智地图/画像3.0/需求金字塔）
│   │   ├── i04-strategy-synthesis.md        ← 战略综合（蓝海/Ansoff/增长飞轮/BCG/情景推演/进入壁垒）
│   │   ├── i05-trend-forecasting.md         ← 趋势预测（技术成熟度/S曲线/信号扫描/破坏性创新雷达）
│   │   └── i06-monitoring-system.md         ← 持续监测（竞品雷达/预警体系/周月季报/战情室/KPI仪表盘）
│   ├── core/                                ← 【第一层·哲学领航引擎】(5个)
│   │   ├── c01-diagnosis.md                 ← 经营诊断引擎（5层诊断链）
│   │   ├── c02-decision.md                  ← 战略决策引擎
│   │   ├── c03-teaching.md                  ← 方法论教学引擎
│   │   ├── c04-case-analysis.md             ← 案例解析引擎
│   │   └── c05-practice.md                  ← 实操落地引擎
│   └── arsenal/                             ← 【第二层·战略作战武器库】(18个)
│       ├── w01-lifecycle.md                 ← 事业生命周期武器（P1-P11+三大机能+Know-how五级）
│       ├── w02-structure.md                 ← 事业结构武器（四分类+资源配置+组合健康度）
│       ├── w03-model.md                     ← 商业模式武器（BMC+单位经济+护城河+MVP）
│       ├── w04-brand.md                     ← 品牌战略武器（品牌屋+超级符号+文化母体）
│       ├── w05-digital.md                   ← 数字化转型武器（成熟度+路线图+AI赋能）
│       ├── w06-bi.md                        ← 商业智能武器（指标体系+看板+AARRR）
│       ├── w07-first-principles.md          ← 第一性原理武器
│       ├── w08-pareto.md                    ← 帕累托武器（80/20+高杠杆）
│       ├── w09-solution.md                  ← 定制解决方案武器（五阶段闭环）
│       ├── w10-operations.md                ← 产品运营武器（AARRR+香火模式+活动策划）
│       ├── w11-marketing.md                 ← 营销管理武器（ROI+归因+内容工厂）
│       ├── w12-organization.md              ← 组织绩效武器（绩效体系+人才盘点+激励）
│       ├── w13-ux.md                        ← 用户体验武器（五要素+用户旅程）
│       ├── w14-upgrade.md                   ← 事业升级武器（升级/转型决策）
│       ├── w15-subtraction.md               ← 战略减法武器（2X/10X+不做清单+Who Not How）
│       ├── w16-negotiation.md               ← 商业博弈武器（BATNA+18博弈模型+纵横策略）
│       ├── w17-crisis.md                    ← 危机管理武器（分级+黄金24小时+声明起草）
│       └── w18-calibration.md               ← 情境校准武器（行业×阶段×文化校准）
│
├── shared/                                  ← 【配套资源层】工具 × 模板 × 工具箱 × 案例 × 反模式 × 质量门
│   ├── intel-kits/                          ← ★ v2.0新增：情报作战配套工具箱
│   │   ├── analytical-frameworks.md         ← 20+分析框架速查（PEST/五力/JTBD/蓝海/价值链/BCG…）
│   │   ├── research-toolkit.md              ← 调研工具箱（问卷题型/统计方法/执行清单/报告模板/数据源）
│   │   ├── competitive-toolkit.md           ← 竞品工具箱（数据获取/体验清单/监测模板/策略模板/案例分析）
│   │   ├── anti-patterns.md                 ← 情报反模式库（MI-01 至 MI-20）
│   │   └── web-research-protocol.md         ← 联网调研协议（数据源优先级/交叉验证/搜索策略）
│   ├── tools/                               ← 8大经营自查工具
│   │   ├── 01-leader-level-check.md         ← 经营者等级自查
│   │   ├── 02-business-structure-audit.md   ← 事业结构盘点
│   │   ├── 03-product-power-assessment.md   ← 商品力三层评估
│   │   ├── 04-iceberg-competitiveness.md    ← 冰山竞争力自评
│   │   ├── 05-customer-function-positioning.md ← 顾客机能定位
│   │   ├── 06-knowhow-level-check.md        ← Know-how水准评估
│   │   ├── 07-team-motivation-diagnosis.md  ← 团队动力诊断
│   │   └── 08-scurve-positioning.md         ← S曲线定位与策略
│   ├── templates/                           ← 7套战略作战模板
│   │   ├── t01-lifecycle-diagnosis.md       ← 事业生命周期诊断表
│   │   ├── t02-structure-portfolio.md       ← 事业组合健康度评估表
│   │   ├── t03-model-canvas.md              ← 商业模式画布填充表
│   │   ├── t04-pareto-action.md             ← 帕累托高杠杆行动表
│   │   ├── t05-negotiation-battlemap.md     ← 谈判作战地图
│   │   ├── t06-crisis-triage.md             ← 危机分诊清单
│   │   └── t07-subtraction-checklist.md     ← 战略减法不做清单
│   ├── cases/                               ← 实战案例库
│   │   └── enterprise-cases.md              ← 华为/乐视/阿里/京东/长和等案例
│   ├── delivery-protocol.md                 ← ★ v2.1新增：交付载体协议（PDF/HTML/PPT/DOCX/XLSX/MD 选型决策树）
│   ├── formula-index.md                     ← 核心公式×模型×决策树速查
│   ├── anti-patterns.md                     ← 反模式库（30项经营+12项战略红线+20项情报反模式速查）
│   ├── quotes.md                            ← 金句语录库（HRD/汇人达锚点）
│   ├── cognitive-bias-library.md            ← 认知偏误库（7大类30+偏误）
│   ├── output-templates.md                  ← 通用输出模板
│   └── quality-gates.md                     ← SQS+MIQ双评分+Blocker阻断+自检清单
│
├── references/
│   └── case-library-index.md                ← 案例库索引
│
└── scripts/
    └── package_skill.py                     ← .skill打包脚本
```

---

*架构蓝图 · Pro 版 · <UserName>*
