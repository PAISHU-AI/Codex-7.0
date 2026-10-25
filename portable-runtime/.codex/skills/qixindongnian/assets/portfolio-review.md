# 事业组合检查卡模板

仅多业务或明确要求组合检查时使用。下面槽位由AI从已授权材料提取；缺项写未知。金额和人数不能为了表格完整而捏造。

```text
《事业组合检查卡》
本次决策与人类目标：{{portfolio_question_goal}}
核算期间/币种/金额单位：{{period_currency_unit}}
现有现金、不可动用资金、保留底线及批准状态：{{cash_reserve}}

逐业务（每个单元一行，可多角色但只核算一次）：
业务ID/边界｜P阶段候选或UNKNOWN｜支持/反证｜角色｜收入/毛利/利润口径｜现金净流入或消耗｜MD/MK/MG瓶颈｜负责人｜下一里程碑
{{business_rows}}

资源接续：
期初可用现金｜本期外部流入｜经营流出｜维护/新投资｜偿债/其他不重叠义务｜期末现金｜与保留底线差额
{{cash_schedule}}
已抵销内部交易/转账与共享成本处理：{{eliminations}}
关键人员/渠道/工具带宽占用：{{capacity}}
主业可支撑窗口与发展业务里程碑间距：{{timing_gap}}
共同风险与协同证据：{{dependencies_synergies}}
不利情景及其参数来源：{{adverse_scenario}}

候选取舍及条件：{{maintain_sequence_resize_delay_partner_exit}}
当前最值得验证的假设：{{priority_test}}
需要人类裁决的资金/优先级/退出事项：{{human_gates}}
当前命题proposal_status与依据：{{proposal_decision}}
动作action_status及真实产物：{{action_state}}
```

“组合健康”不使用按数量/阶段机械评分。要明确谁贡献现金、谁消耗资源、何时出现缺口、哪些角色/风险仍未知。
