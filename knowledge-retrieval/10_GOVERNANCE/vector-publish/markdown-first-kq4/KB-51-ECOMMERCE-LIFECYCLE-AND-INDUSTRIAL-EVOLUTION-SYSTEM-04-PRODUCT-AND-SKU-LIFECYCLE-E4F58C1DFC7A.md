---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-04-PRODUCT-AND-SKU-LIFECYCLE-E4F58C1DFC7A"
knowledge_id: "KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-04-PRODUCT-AND-SKU-LIFECYCLE-E4F58C1DFC7A"
title: "产品代际、产品线与 SKU 生命周期"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-register.md"
source_date: "2026-07-29"
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-21"
last_verified_at: "2026-09-21"
last_reviewed: "2026-09-21"
review_due_at: "2026-12-21"
effective_until: null
tags: ["生命周期", "品类演化", "产业链", "产品迭代", "SKU淘汰", "产业融合", "产品组合", "JD-51", "internal", "已核验"]
supersedes: null
superseded_by: null
rights_term_scope: "operational_consent"
---

# 产品代际、产品线与 SKU 生命周期

## Applicable scope

- Proposed mapping: `50-方法论与交付层/51-方法论与已验证规律/ecommerce-lifecycle-and-industrial-evolution-system`
- Source and applicability review completed by Codex evidence reviewer on 2026-09-21; internal use only.

## Core knowledge

# 产品代际、产品线与 SKU 生命周期

元数据：{id: ECO-LIFE-PRODUCT-001 | knowledge_type: method | owner: PAISHU Commerce Operations Owner | status: active | source: source/source-register.md | tier: internal}

## 一、四层产品对象

| 层级 | 定义 | 生命周期问题 |
|---|---|---|
| 产品代际 | 核心架构、能力或使用方式的一代解法 | 是否形成实质跃迁，何时替代前代 |
| 产品线 | 服务特定人群、场景或价格带的一组产品 | 是否扩展、收缩、拆分或合并 |
| 型号 | 一组稳定的功能和规格配置 | 是否继续销售、升级或换代 |
| SKU | 可库存、定价、交易的具体规格组合 | 是否试销、放量、维持、清仓或停用 |

## 二、产品生命周期

```text
机会假设 → 概念验证 → 样品/试销 → 正式上市
→ 成长 → 成熟/迭代 → 收割/迁移 → 退市/接替
```

每一阶段必须有退出条件：

- 概念验证：用户任务、价值主张和技术可行性不成立则停止。
- 试销：产品事实、履约、退货和单位经济不成立则修正或停止。
- 成长：供给、质量和客服无法支撑时暂停放大。
- 成熟：评估微创新、成本优化、细分和接替产品。
- 退市：冻结新增承诺，处理库存、售后、备件、客户迁移和知识转移。

## 三、迭代还是新一代

属于同代迭代的候选：

- 修复缺陷；
- 改进局部体验；
- 调整包装、规格或内容；
- 降低成本但不改变核心使用逻辑；
- 扩展兼容性而不改变主架构。

构成新代际的候选：

- 核心技术架构变化；
- 用户任务或使用方式显著改变；
- 性能、成本或体验跨过关键阈值；
- 价值链和售后模式发生实质变化；
- 对上一代形成明确替代或并存关系。

版本号和营销命名不能单独证明新代际。

## 四、SKU 生命周期

SKU 的状态可采用：

`draft` → `test_sale` → `scale` → `stable` → `harvest` → `clearance` → `inactive`。

SKU 保留至少看：

- 角色：引流、主销、利润、形象、复购、防御；
- 需求：真实购买与使用场景；
- 经济：贡献毛利、退款、库存和资金占用；
- 复杂度：采购、生产、库存、页面、客服和售后成本；
- 蚕食：是否只是把其他 SKU 销量搬过来；
- 战略：是否支持产品线、品牌或新代际接替。

## 五、退市不是删除

退市必须形成接替与善后记录：

```yaml
sunset_record:
  object_id: ""
  reason: ""
  last_order_date: ""
  last_service_date: ""
  inventory_disposition: ""
  customer_migration: ""
  warranty_and_spares: ""
  successor_ref: ""
  knowledge_transfer: []
  owner: ""
```

库存清理、历史页面、售后责任和客户权益必须遵守真实规则；本知识库不自动授权删除商品或终止服务。

## Evidence and source mapping

- Legacy KB: `kb/04-product-and-sku-lifecycle.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-register.md`
