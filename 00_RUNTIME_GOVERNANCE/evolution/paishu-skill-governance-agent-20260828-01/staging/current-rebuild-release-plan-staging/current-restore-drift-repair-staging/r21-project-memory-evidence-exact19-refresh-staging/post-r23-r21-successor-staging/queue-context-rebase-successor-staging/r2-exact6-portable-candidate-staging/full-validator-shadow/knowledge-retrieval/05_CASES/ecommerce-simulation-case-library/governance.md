# 电商教学推演案例库治理说明

Read When: 创建、引用、改写或对外使用案例时。
Owner: PAISHU Knowledge Steward + Content owner。
Update Trigger: 案例、目标、假设、结果字段或来源边界变化。
Validation: 首屏声明保留；结果字段未伪造；对外使用时不写成客户案例、实测或业绩。

## 字段分离

- `KnownFact`：仅限真实来源；本批案例没有经营事实。
- `ScenarioAssumption`：为教学设置的条件。
- `Hypothesis`：待验证判断。
- `Target`：希望达到的阈值，不能写为结果。
- `Observation`：真实采集结果；本批统一为【未观测】。
- `Decision`：只有 Observation 足够时才能下。

## 与方法、经验和业绩的关系

- 教学案例：`teaching_simulation`，用于验证方法链是否完整。
- 经验模式：`practitioner_heuristic`，用于提出诊断顺序和最小动作；见 `05_CASES/ecommerce-practice-pattern-library/`。
- 真实实践观测：`observed_practice`，须有可定位的经营复盘来源。
- 真实业绩证据：`verified_operational_evidence`，须有主体权限、时间窗、指标口径、原始来源和哈希。
- 教学案例不能自动升级为经验观测，经验模式也不能自动升级为业绩证据。

## 对外限制

不得使用“我们做到”“客户提升”“实测有效”“销量增长”等表达。需要对外展示时，标题必须保留“教学推演/模拟演练”。
