# 案例字段与证据等级

## Evidence levels

| 等级 | 定义 | 允许用途 | 禁止用途 |
|---|---|---|---|
| E0 | 合成或教学情境 | 边界测试、模板演练 | 现实公司或行业事实 |
| E1 | 官方分类、登记或标准 | 名称、分类、登记状态 | 企业经营效果或因果 |
| E2 | 企业正式披露或监管平台中的企业文件 | 特定公司/业务线/地区/期间的经营形态画像 | 独立效果证明、盈利或因果 |
| E3 | 多源、多期、口径可比的公开证据 | 条件比较、趋势假设 | 自动最佳推荐或强因果 |
| E4 | 获授权的内部原始指标 | 内部条件决策与实验复盘 | 无权限使用、跨口径拼接、个人健康数据 |

证据等级不是“事实一定正确”的分数。E2 仍是公司自述；E3 必须保留来源差异；E4 仍需质量、权限和口径审查。

## Case schema

公开案例必须包含：

- `case_id`, `industry`, `subcategory`；
- `company`, `business_line`, `geography`, `period`；
- `source_id`, `source_type`, `url`, `publication_date`, `observation_date`；
- `evidence_level`, `format_profile`；
- `allowed_use`, `forbidden_inference`；
- `conflicts`, `unknowns`, `status`。

`format_profile` 至少覆盖已披露的客户、供给、经营责任、交易、履约与空间/渠道；未披露字段必须是 `unknown`，不得用行业常识补齐。

## Conflict protocol

同一业务线出现多份披露时，先按公司/业务线/地区/期间对齐。若口径、控制责任或收入确认不同，不合并为单一事实；分别登记并在 `conflicts` 描述。若事实只来自标题或二手摘要，状态为 `waiting_evidence`。

📍 Next: [大健康边界](03-healthcare-boundary.md)

↩ Back: [工作台方法](01-workbench-method.md)
