# 电商平台矩阵官方网页核验记录

- 核验日期：2026-09-21
- 核验人：Codex evidence reviewer
- 知识库负责人：PAISHU
- 使用范围：internal
- 核验模式：audit
- 风险：medium

## 核验范围

本记录只核验下列平台的官方经营、开放或交易入口是否存在，以及“把不同平台作为不同经营节点”的内部角色模型是否仍有现实基础。它不证明任何具体账号、类目、城市、地区、价格、费用、流量、接口、资质、导流方式或经营能力在所有场景可用。

## 官方来源与读取结果

| S ID | 平台 | 官方来源 | 2026-09-21 读取结果 | 能支持的范围 |
|---|---|---|---|---|
| S1 | 淘宝/天猫 | https://www.tmall.com/wow/seller/act/guize | full_read | 官方规则入口存在，覆盖招商、商品、经营、营销等规则导航。 |
| S2 | 京东 | https://open.jd.com/ 与 https://opendj.jd.com/ | excerpt_read | 京东商家开放平台存在；京东秒送旧开放能力正在向 open.jd.com 迁移。 |
| S3 | 拼多多 | https://open.yangkeduo.com/ | full_read | 官方开放平台覆盖商品、订单、库存、采购、财务、交易、物流等经营能力。 |
| S4 | 抖音 | https://business.douyin.com/site/brand 与 https://partner.open-douyin.com/docs/resource/zh-CN/developer/join/qualification | excerpt_read | 抖音商家中心及电商、本地生活等经营入口存在；具体能力受资质和平台规则约束。 |
| S5 | 快手 | https://open.kwaixiaodian.com/ | excerpt_read | 官方电商开放平台及订单、商品、履约等接口入口存在；页面依赖 JavaScript，未将接口入口存在扩大解释为所有能力可用。 |
| S6 | 小红书 | https://ec.xiaohongshu.com/ | full_read | 官方电商入口支持笔记、直播、商品与店铺经营场景。 |
| S7 | 微信小店 | https://cloud.tencent.com/solution/mpshop 与 https://www.tencent.com/zh-cn/products/weixin-wechat/ | full_read | 微信小店商品展示、分类、详情、交易跳转及微信生态协同有官方产品材料支持。 |
| S8 | 1688 | https://aop.alibaba.com/ | full_read | 官方开放平台覆盖商品、订单、店铺、代发和下游分销等 B2B 场景。 |
| S9 | 美团 | https://openapi.meituan.com/ | full_read | 官方开放平台明确覆盖到店、到家和本地生活服务场景。 |

## 主张判定

| C ID | 规范化主张 | 判定 | 置信度 | 使用策略 |
|---|---|---|---|---|
| C1 | 九个平台/生态存在对应的官方经营、开放或交易入口。 | supported | high | usable，仅用于确认入口和经营节点存在。 |
| C2 | 不同平台可在内部规划中承担供给、货架、内容发现、交易、履约、关系经营或本地服务等不同角色。 | supported | medium | qualified；这是 PAISHU 内部经营模型，不是平台官方承诺。 |
| C3 | 任一具体账号、类目、城市、地区、接口、费用或导流方式当前一定可用。 | insufficient | not_assessed | hold；必须在实际执行时查询对应官方规则和账号条件。 |
| C4 | 《平台角色评分卡》中的空白权重和分值已经有真实业务数据。 | insufficient | not_assessed | hold；占位符必须保留，不能自动填分。 |

## 反证与限制

- 京东秒送旧开放平台存在迁移通知，因此旧入口和能力不能被当作长期不变事实。
- 部分平台页面依赖 JavaScript；能定位官方页面和接口入口，不等于读取了登录后全部规则。
- 官方页面能证明平台发布了相应产品或规则入口，不能单独证明经营效果、收益或适配度。
- 具体使用前仍须按当时账号、类目、主体、地区、资质、履约和合规条件重新核验。

## 安全使用表述

截至 2026-09-21，九个平台/生态均可定位到官方经营、开放或交易入口。PAISHU 可将其作为内部平台角色模型的候选节点；任何具体平台能力、账号条件、类目规则、地区可用性和经营结果必须在执行时重新核验。
