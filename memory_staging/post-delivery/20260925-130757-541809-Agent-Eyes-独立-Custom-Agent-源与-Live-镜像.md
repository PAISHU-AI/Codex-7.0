# Post-Delivery Memory Proposal: Agent Eyes 独立 Custom Agent 源与 Live 镜像

Schema: `paishu/post-delivery-memory-proposal-v1`
Mutation Authority: `false`
Portable Promotion: pending separately compiled, exact-target, plan-bound A3
Live Mirror: pending later exact-target A4 from verified Portable

Read When: Before continuing or auditing this delivered work.
Owner: Project assistant.
Update Trigger: The deliverable changes, is superseded, moved, or invalidated.
Validation: Re-run or re-check the validation items below.

## Timestamp

20260925-130757-541809

## Summary

新建只读 Custom Agent 与每轮轻量观察入口；四目标 Portable/Live 字节一致。当前 Host 未暴露新角色，真实派发保持 manual_check。

## Deliverables

- 00_RUNTIME_GOVERNANCE/audits/agent-eyes-agent-activation-20260925.md

## Validation

- validate_custom_agent_root Portable/Live 均 PASS 18 项；V7 manifest 和 prompt slimming PASS；四目标哈希一致；新会话未见 spawn 事件，直接 Host 调用 unknown agent_type，运行态未通过。

## Durable Memory

Custom Agent 安装验收须区分磁盘定义、Host 角色发现、真实 spawn 事件与独立子 Agent 回执；空目标 wait 和模型自述不可替代派发证据。
