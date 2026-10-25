# 电商实验与复盘系统

元数据：{id: ECO-METHOD-EXPERIMENT-001 | knowledge_type: tool | owner: PAISHU Commerce Operations Owner | status: active | source: source/source-register.md | tier: internal}

## 一、实验卡

- `experiment_id`：【待补充】
- `business_problem`：【待补充】
- `baseline`：【待补充】
- `evidence`：【待补充】
- `primary_hypothesis`：【待补充】
- `single_changed_variable`：【待补充】
- `primary_metric`：【待补充】
- `guardrail_metrics`：退款、投诉、贡献毛利、履约等【待补充】
- `time_window`：【待补充】
- `sample_rule`：【待补充】
- `stop_condition`：【待补充】
- `observation`：【未观测】
- `decision`：continue / iterate / stop【待补充】

## 二、复盘五问

1. 原来想验证什么？
2. 实际发生了什么，口径是否一致？
3. 主要变化由什么证据支持？
4. 哪些结果仍无法解释？
5. 下一轮保留、停止或改变什么？

## 三、决策规则

- 目标达成但护栏恶化：不能判定成功。
- 主指标上涨但贡献毛利下降：进入利润诊断。
- 样本不足：保留方向，不做稳定结论。
- 多变量变化：不做单因果归因。
- 没有记录基线：只能做现状描述。
- 结果不可复现：降为一次性现象。

## 四、知识回流

```text
真实观测
-> 复盘结论
-> 方法/经验候选
-> 反例检查
-> 更新 FAQ、SOP、商品卡、经验卡或指标契约
```

一次结果不直接升级成“规律”。至少记录适用场景、条件、证据和反例。

