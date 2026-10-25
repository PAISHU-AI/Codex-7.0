# 起心动念卡模板

使用说明：以下`{{英文变量}}`为可替换槽位，填写可读取内容；缺失写“未知”，不适用字段删除。不是要求用户先填问卷。一般念头只用基础区，商业场景才加业务区。默认先用三句话概括判断、依据和下一步。

```text
《起心动念卡》
命题ID/版本：{{candidate_id_version}}
原始念头：{{raw_intent}}
起念源：{{trigger_signal_meaning_intent}}
人类目标与非目标：{{goals_and_non_goals}}
方案偏好（不等于问题）：{{preferred_solution}}

成分拆解：
  已观察事实及来源：{{observations}}
  用户陈述、未核验：{{user_stated}}
  解释/判断：{{interpretations}}
  愿望/目标：{{desired_outcomes}}
  情绪（仅有自述时）：{{stated_emotions}}
  资源与约束：{{means_and_constraints}}

主驱动及依据：{{drivers}}
可能偏差：{{evidence_risk_test}}
去方案后的问题/机会候选：{{problem_candidate}}
对象、情境、现状成本或未实现价值：{{value_context}}
现有替代与改变理由：{{alternatives}}
关键假设（critical/material/secondary）：{{assumptions}}
压力测试与反例：{{stress_tests}}
念头谱系（有可见依据才保留）：{{lineage}}
最大未知及其影响：{{key_unknown}}

业务区（适用时）：
  思想意志虑行缘果：{{eight_node_summary}}
  分析对象/业务边界/期间/口径：{{business_scope}}
  模型、阶段候选或UNKNOWN：{{lifecycle}}
  阶段支持与冲突证据：{{stage_evidence}}
  MD/MK/MG证据与瓶颈：{{capability}}
  战略取舍/组合角色（适用时）：{{strategy_portfolio}}
  现金/资源/义务及来源：{{resource_constraints}}
  下一里程碑及失败条件：{{next_milestone}}

proposal_status：{{one_of_DROP_PARK_VERIFY_PROMOTE}}
状态依据：{{decision_basis}}
人类选择（与建议不同则分别记录）：{{human_choice}}
下一步、升/降级或重新激活条件：{{next_action_conditions}}
需人类裁决：{{human_decisions}}
动作及action_status：{{action_status_and_evidence}}
```

变量含义由字段名称给出。`proposal_status`只填写四态之一；`action_status`只为具体动作填写not_run/completed/blocked_input/blocked_tools/awaiting_authorization。引用尽量贴在主张旁，不把“来源若干”堆到末尾冒充证据关联。

只要存在可交接的问题证据与边界，即可PROMOTE进入0→1；未批准预算仍保留，不能据此发起支出。
