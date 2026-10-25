# 电商产品接入模板治理说明

Read When: 创建、审核、更新或废弃产品卡时。
Owner: PAISHU Product Owner + Knowledge Base Architect。
Update Trigger: 产品、来源、合规、定价、库存、内容素材或售后规则变化。
Validation: 必填字段无空白；未知项标【待补充】；每个事实带 `source_ref`；过期事实不得继续 `active`。

## 生命周期

`draft → review → active → deprecated`

- `draft`：正在采集，默认不用于事实性内容。
- `review`：来源已附但尚未完成产品、合规或经营者确认。
- `active`：事实、权限、资质和责任人均已确认。
- `deprecated`：停止使用，保留追溯，不进入默认检索。

## 禁止

- 不得用教学案例填充真实品牌、价格、销量、用户评价或功效。
- 不得把目标、推测、竞品信息写入 `ProductFact`。
- 不得删除限制、适用边界和售后条件来增强营销表达。

