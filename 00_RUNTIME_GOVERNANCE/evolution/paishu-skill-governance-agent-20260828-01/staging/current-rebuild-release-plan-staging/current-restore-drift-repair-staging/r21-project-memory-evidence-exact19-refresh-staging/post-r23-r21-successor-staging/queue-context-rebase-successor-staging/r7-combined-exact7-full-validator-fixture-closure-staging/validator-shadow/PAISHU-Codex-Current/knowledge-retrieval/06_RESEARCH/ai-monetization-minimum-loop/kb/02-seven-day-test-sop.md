# 7 天 AI 变现最小测试 SOP

## Read When

需要把一个 AI 变现想法、产品、经验服务或资源连接机会压缩成一周内可验证的市场测试时。

## Owner

Knowledge Base Architect + PAISHU Knowledge Steward.

## Update Trigger

新增真实测试案例、对话记录、服务单样例、成交/拒绝数据或复盘标准时。

## Validation

检查每个测试是否包含明确起点、目标客户、服务单、公开表达、客户对话和复盘结论；不得把未发生的反馈写成事实。

## Preconditions

测试前必须确定：

- 起点类型：A 有产品 / B 有经验 / C 有资源。
- 一个切入口：只选一个产品、问题、轻服务或资源匹配方向。
- 三到五位目标客户：来自已有信任、已有客户或能真实触达的人群。
- 一个可交付结果：7 天内能完成，边界清楚，客户能判断是否有价值。

## Day 1-2: Prepare

### Tasks

1. 写一张资源对接卡。
2. 写一页服务单。
3. 锁定三到五位目标客户。
4. 选定两次公开表达的主题。

### Output

- `resource_card`: 我是谁、能提供什么、需要什么。
- `service_sheet`: 服务对象、真实问题、结果、交付方式、开始方式。
- `target_customer_list`: 姓名或代称、关系来源、可能问题、联系入口。

### Quality Gate

- 不做大而全。
- 不使用夸张承诺。
- 每个服务结果必须能在 7 天内被客户感知或验证。

## Day 3-5: Market Conversation

### Tasks

1. 发布两次真实表达。
2. 完成三次客户对话。
3. 记录客户原话、疑问、拒绝和愿意继续聊的原因。

### Conversation Capture

| Field | Prompt |
|---|---|
| customer_context | 客户处在什么场景？ |
| original_words | 客户原话是什么？ |
| current_pain | 现在最困扰客户的是什么？ |
| impact | 问题造成了哪些时间、成本、客户、团队或情绪影响？ |
| previous_attempts | 客户以前试过什么，为什么没解决？ |
| desired_state | 客户真正重视的变化是什么？ |
| minimum_next_step | 客户愿意尝试的最小下一步是什么？ |
| signal | 付费 / 拒绝 / 修改建议 / 继续聊 / 无反应。 |

## Day 6-7: Review

### Four Review Questions

1. 需求真实吗：客户讲的是具体场景里的真痛，还是客套话？
2. 表达清楚吗：客户能否复述你能帮他解决什么、下一步是什么？
3. 客户愿意付费吗：哪怕是小额，是否有人愿意为结果付钱？
4. 下一轮改什么：保留什么、修改什么、停止什么？

### Review Output

```yaml
test_result:
  demand_state: "true_pain | weak_signal | unclear"
  expression_state: "clear | needs_rewrite | unclear"
  payment_signal: "paid | willing_to_try | rejected | no_signal"
  delivery_feasibility: "feasible | too_large | unclear"
  keep:
    - ""
  change:
    - ""
  stop:
    - ""
  next_7_day_test:
    focus: ""
```

## Success Criteria

一次测试成功，不等于赚到很多钱，而是拿到真实市场答案：

- 至少一个目标客户能说清自己的问题。
- 至少一个目标客户愿意进入下一步。
- 你能判断服务边界是否过大或不清楚。
- 你能沉淀一条有效表达、一组客户原话或一个案例雏形。

## Failure Modes

| Failure | Symptom | Repair |
|---|---|---|
| 目标过大 | 想同时做课程、社群、咨询、产品矩阵。 | 缩小到一页服务单里的一个结果。 |
| 客户不清 | 内容发给所有人，没人知道和自己有什么关系。 | 回到 A/B/C 起点和三到五位目标客户。 |
| 只做内容 | 发了内容但没有对话。 | 每次公开表达都附带一个低风险下一步。 |
| 没有记录 | 聊过但没留下客户原话。 | 用对话 capture 表记录。 |
| 复盘空泛 | 只写“学到了很多”。 | 必须写做了什么、客户给了什么反馈、下一轮只保留哪个重点。 |

<!-- PAISHU_META updated_at=2026-08-02T18:37+08:00 last_verified_at=2026-08-02T18:37+08:00 authority_scope=project source_hash=sha256:93e4582bd45dd7bea1beda3c1e4a8cc7ba91efad4dc69b076b7866efde982f28 freshness_status=current supersedes=none -->
