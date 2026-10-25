# 最小实验行动卡模板

结构受W06假设—测试—测量—判据启发，本模板为本包自行编写。`{{变量}}`填写当前实际信息；未给定项标未知/待指定；预设数量、预算与门槛只能明确为proposed，不可伪称用户批准。

```text
《实验行动卡》
命题/假设ID：{{hypothesis_id}}
要验证的主张：{{testable_claim}}
为何它会改变当前选择：{{decision_impact}}
支持证据、反证及来源：{{existing_evidence}}
对象/业务/时间范围：{{scope}}
实验动作与步骤：{{procedure}}
对照/原有替代（适用时）：{{comparison}}
应生成的记录或产物：{{artifact}}
负责人：{{owner_or_unassigned}}
资源：{{time_money_people_tools}}
可承受损失/停止边界：{{loss_limit}}
预算/阈值状态：{{proposed_or_approved}}
授权需求与当前状态：{{authorization}}
测量项、单位、来源、基线：{{measurement}}
事前通过判据：{{support_rule}}
事前反驳判据：{{refute_rule}}
无定论条件：{{inconclusive_rule}}
实验质量/安全停止条件：{{stop_rule}}

支持时下一步与proposal_status：{{if_supported}}
反驳时下一步与proposal_status：{{if_refuted}}
无定论时下一步与proposal_status：{{if_inconclusive}}
action_status：{{actual_action_state}}
实际结果及证据：{{actual_result_or_not_run}}
```

实验结果只能根据真实记录填写。访谈次数不是需求证明；态度不是付款；付款不是留存；交付成功不自动证明规模盈利。有限试验通过通常支持进入下一验证或0→1建模，不直接授权全面投入。

本轮工具只允许分析时，产物可以是现有数据复核、计算或实验草案；外部实验保持not_run/awaiting_authorization，而不是把“闭环”当成自动执行授权。
