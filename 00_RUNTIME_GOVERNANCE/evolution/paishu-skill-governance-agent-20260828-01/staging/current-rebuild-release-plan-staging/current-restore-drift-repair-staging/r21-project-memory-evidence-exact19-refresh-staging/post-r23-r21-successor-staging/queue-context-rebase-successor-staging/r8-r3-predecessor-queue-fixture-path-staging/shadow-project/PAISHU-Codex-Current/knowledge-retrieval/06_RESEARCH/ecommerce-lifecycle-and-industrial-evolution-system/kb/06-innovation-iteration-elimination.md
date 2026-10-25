# 创新、迭代、替代与淘汰

元数据：{id: ECO-LIFE-CHANGE-001 | knowledge_type: decision-method | owner: PAISHU Commerce Operations Owner | status: active | source: source/source-register.md | tier: internal}

## 一、四种动作不要混用

| 动作 | 定义 | 必须回答 |
|---|---|---|
| 优化 | 在现有模型内提高效率或体验 | 哪个变量变好，代价是什么 |
| 迭代 | 保持核心任务连续，形成可验证改进 | 改了什么，是否优于旧版本 |
| 替代 | 新解法完成相同任务，并使旧解法价值下降 | 替代对象、迁移证据和并存期 |
| 淘汰 | 对象不再值得继续投入或无法继续履行 | 原因、善后、接替和责任 |

## 二、迭代决策

迭代前先分类问题：

1. 产品缺陷：质量、功能、适配、耐用。
2. 预期错配：内容或页面承诺错误。
3. 选择复杂：型号、规格和价格带不清。
4. 交付问题：库存、包装、物流、安装。
5. 商业问题：成本、毛利、退货、资金占用。
6. 结构问题：旧架构无法继续解决新任务。

前五类未必需要新产品代际；结构问题才优先评估换代或替代。

## 三、淘汰决策门

淘汰不能只看销量下降。至少复核：

- 需求是否消失、迁移还是暂时波动；
- 产品是否被同系列或外部方案替代；
- 贡献毛利和现金占用是否持续恶化；
- 合规、质量、供应或售后是否不可维持；
- SKU 复杂度是否大于其组合价值；
- 是否有接替方案和客户迁移路径；
- 停止后会失去哪些能力、数据、品牌或渠道资产。

## 四、停止条件

当证据长期无法提升、单位经济不成立、关键风险不可控、组织能力无法补齐或更优替代已经稳定，应停止继续“加预算验证”。沉没成本不能成为延迟退出的理由。

## 五、演化事件

```yaml
evolution_event:
  event_id: ""
  event_type: iteration | substitution | elimination
  subject_refs: []
  affected_refs: []
  trigger_signals: []
  mechanism: ""
  expected_impact: []
  observed_impact: []
  evidence_level: E0 | E1 | E2 | E3 | E4
  evidence_refs: []
  reversibility: reversible | partly_reversible | irreversible
  status: hypothesis | observed | verified | rejected
  decision: ""
```

