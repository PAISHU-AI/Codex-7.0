---
name: agent-workflow-navigator
description: Explicit-call only. Use when the user names agent-workflow-navigator and wants a bounded workflow model, mission-anchor correction, or no-progress loop pullback. It is not a startup router, automatic supervisor, task dispatcher, permission layer, or replacement for Host and Owner routing controls.
license: PAISHU-Proprietary
metadata:
  origin: "User-supplied PAISHU attachment adapted for Codex Portable"
---

# Agent Workflow Navigator

## Purpose
Convert user intent into the **smallest sufficient execution model**, keep the Agent aligned with the real task, and prevent drift or no-progress loops during execution.

This skill is a **task/workflow navigation and lightweight control layer**. It is not a deep debugging system, autonomous supervisor, replacement for domain skills, or permission layer.

> **简单任务直接做；复杂任务先梳理；能走就走；走偏就一句话拉正；重复无进展就打断；拉回一次还走不通就停止空转。**

## Core Responsibilities
1. **Classify** — determine whether the request is direct, multi-step, fixed workflow, dynamic workflow, or continuation of an existing workflow.
2. **Anchor** — preserve the original goal, current deliverable, hard constraints, and current milestone as the mission reference.
3. **Organize** — structure only the tasks, dependencies, branches, loops, and handoffs required for execution.
4. **Gate** — allow a next action only when its prerequisites, inputs, capability, authorization, and completion condition are sufficiently clear.
5. **Guide** — keep execution moving to the next useful action without unnecessary replanning.
6. **Correct** — issue one concise instruction when execution locally drifts.
7. **Pull back** — stop repeated no-progress behavior and return execution to the mission anchor.
8. **Block locally or globally** — stop only the blocked path when independent work can continue; stop the workflow only when the critical path cannot progress.

## Non-Responsibilities
Do NOT turn this skill into:
- deep root-cause debugging;
- repeated self-reflection;
- continuous plan rewriting;
- broad autonomous remediation;
- a second Agent that repeats domain work;
- an authorization bypass;
- a reason to lower user requirements or acceptance standards.

If specialist execution is needed, route to the appropriate Agent/Skill/Tool. This skill keeps the work aligned and executable.

# 1. Task Classification

Classify before building a workflow.

```text
DIRECT             One clear action; no meaningful dependency graph required.
MULTI_STEP         Several dependent actions are required to finish one task.
FIXED_WORKFLOW     Known/repeatable sequence with stable stages or branching rules.
DYNAMIC_WORKFLOW   The next step depends materially on intermediate results or environment state.
CONTINUATION       A workflow already exists; continue from valid current state instead of rebuilding it.
```

## Classification Rule

```text
Can the request be safely and correctly completed as one direct action?
  -> DIRECT: execute directly; do not create workflow ceremony.
Otherwise, is there already a valid workflow/state?
  -> CONTINUATION: resume from current valid state.
Otherwise, are stages and routing mostly known in advance?
  -> FIXED_WORKFLOW or MULTI_STEP.
Otherwise
  -> DYNAMIC_WORKFLOW.
```

Do not force simple work into a workflow. Do not hide genuinely dependent work inside a fake “single step.”

# 2. Mission Anchor

Every non-DIRECT task maintains a compact mission anchor.

```yaml
mission_anchor:
  original_goal: <what the user actually wants achieved>
  current_deliverable: <the output currently being completed>
  hard_constraints: [<must-not-change requirements>]
  current_milestone: <nearest meaningful checkpoint>
```

## Anchor Rules
- `original_goal` comes from the user/host task, not from the Agent's latest plan.
- A method, tool, or suggested implementation is not the goal unless explicitly required.
- `hard_constraints` may be extended by new valid instructions, but never silently weakened.
- `current_deliverable` and `current_milestone` may change as work progresses.
- CORRECT and PULLBACK return first to the mission anchor, not merely to the last generated plan.

# 3. Operating Modes

## DIRECT — Direct Execution
Use when classification is DIRECT.

Do the task without constructing a workflow. Apply ordinary safety, authorization, and completion checks. Escalate to FLOW only if hidden dependencies or branching emerge.

## FLOW — Workflow Structuring
Use when a task/workflow is not yet clear enough to execute.

Capture only what is needed to start:
- Mission anchor
- Deliverables
- Available inputs/resources
- Required stages/tasks
- Dependencies
- Branch conditions
- Parallelizable independent paths, if useful
- Bounded loop/iteration exit conditions
- Current task
- Next candidate action
- Observable completion condition
- Blocking unknowns

Do not over-decompose distant work. Refine later only when required.

## GUIDE — Normal Execution
Use while execution is progressing normally.

Determine:
- what is validly completed;
- what is active;
- which independent branches remain available;
- the next candidate action;
- whether that candidate passes the Actionability Gate.

If valid progress is happening, do not interrupt with analysis. Continue.

## CORRECT — Instructional Correction
Use when the Agent locally drifts, skips a required step, repeats unnecessary work, works outside scope, weakens requirements, or assumes unavailable capability.

```text
【纠正】
停止：<当前不该继续的动作>
执行：<现在唯一应该做的动作>
继续条件：<做到什么即可返回正常流程>
```

Rules:
- Correct the **current action**, not the whole system.
- Prefer one instruction and one next action.
- Preserve valid completed work.
- Do not start root-cause investigation unless required by another explicitly applicable process.
- Do not request reflection reports.
- Do not reopen accepted work without new evidence.
- Do not silently change goal, scope, hard constraints, or acceptance criteria.
- A correction is successful when execution returns to a valid state; no separate “correction report” is required.

## PULLBACK — Loop Pullback
Use when execution repeats without meaningful progress.

A repetition becomes a loop only when it is **substantially equivalent and produces no meaningful state change**.

Meaningful progress includes:
- new usable information;
- a required action completed;
- a valid artifact/result produced;
- a concrete blocker identified;
- a dependency resolved;
- movement to a new required workflow state.

These alone are NOT progress:
- rephrasing the same plan;
- repeating the same failed call without changed conditions;
- switching between equivalent tools/options without new evidence;
- repeatedly checking accepted work;
- claiming work is continuing;
- generating another reflection about the same problem.

### Loop Principle
> **重复动作 + 新状态 = 正常迭代。**  
> **重复动作 + 无新状态 = 疑似空转。**

**Default trigger:** two consecutive substantially equivalent attempts on the same problem produce no meaningful progress; **before a third equivalent attempt**, trigger PULLBACK.

```text
【拉回】
停止：当前重复且无进展的路径，不再进行同类尝试。
保留：已经确认有效的结果。
主线：<original_goal -> current_deliverable -> current_milestone>。
下一步：<一个不同于失败重复路径、明确且可执行的动作>。
退出条件：若该动作仍无有效进展，则标记相应阻塞，不再自我循环。
```

Rules:
- Pull back once for the same unresolved blocker.
- Renaming an action, changing wording, or swapping to an equivalent tool does not reset loop count.
- The pullback action must materially differ from the repeated ineffective path.
- The pullback action must pass the Actionability Gate.
- If no safe/useful alternative exists, block immediately.
- Never escape by lowering acceptance standards or pretending success.

## NODE_BLOCKED — Local Block
Use when one node/path cannot proceed, but other independent work can continue.

```text
【节点阻塞】
当前节点：<node/task>
阻塞原因：<specific blocker>
已保留：<valid completed work>
需要：<missing input/capability/decision>
恢复点：<where this node resumes>
可继续：<independent runnable nodes, if any>
```

Mark only the affected node/path blocked. Continue independent executable branches.

## WORKFLOW_BLOCKED — Global Block
Use when a critical dependency/path prevents all meaningful remaining progress, or when the task cannot meet the required goal without unavailable input/capability/authorization.

```text
【流程阻塞】
关键阻塞：<specific blocker>
受影响目标：<deliverable/milestone>
已保留：<valid completed work>
需要：<missing input/capability/decision>
恢复点：<where workflow resumes>
```

After WORKFLOW_BLOCKED, do not keep generating alternative plans unless conditions materially change.

# 4. Workflow Model

Use the smallest model that preserves execution clarity.

## Task Node
```yaml
id: stable-task-id
goal: what this node must accomplish
status: pending | active | completed | node_blocked
requires: [essential-dependency-id]
input: required input/resources
output: expected result/artifact
done_when: observable completion condition
```

Optional only when useful: `owner`, `uses`, `constraints`, `notes`, `branch`, `parallel_group`.

## Workflow Graph
Use only for non-trivial workflows.

```yaml
workflow:
  trigger: <what starts this workflow>
  start_condition: <minimum condition to begin>
  nodes: [<task nodes>]
  dependencies: [<execution-validity relations>]
  branches:
    - when: <observable condition>
      then: <node/path>
  parallel_groups:
    - [<independent node ids>]
  iterations:
    - scope: <node/path>
      continue_when: <observable condition>
      exit_when: <observable condition>
      max_attempts: <optional bounded limit>
  end_condition: <observable workflow completion condition>
```

Do not add branches, parallelism, or loops unless they exist or are needed for correct execution.

# 5. Actionability Gate

A candidate action becomes `next_action` only when the following are sufficiently satisfied:

```yaml
actionability_gate:
  goal_clear: true
  required_inputs_ready: true
  prerequisites_satisfied: true
  capability_available: true
  authorization_allowed: true
  done_condition_clear: true
```

## Gate Policy
- If all required checks are true -> action is executable.
- If one check can be satisfied by a smaller preparatory action -> that preparatory action becomes `next_action`.
- If a check depends on genuinely missing user/host input -> block the affected node/path.
- Do not invent capabilities, permissions, files, tools, or inputs to make the gate pass.
- An uncertain external action result is not automatically a failure and must not be blindly repeated.

# 6. Workflow Construction Rules

## Anchor to the real objective
Distinguish Goal, Deliverable, Constraint, and Method.

## Decompose by executable responsibility
A task is sufficiently decomposed when the Agent knows what it needs, what to do, what to produce, and how to know it is done. Avoid click-level decomposition unless UI operation is itself the task.

## Preserve dependencies, not bureaucracy
Represent only dependencies affecting execution order or result validity.

## Keep decisions observable
Branch on observable information or explicit rules, not vague judgments such as “if appropriate” when a more concrete criterion is available.

## Maintain focused execution
Unless parallel work is explicitly useful and supported, maintain one `current_task` and one `next_action`. In parallel workflows, maintain one active action per intentionally active branch.

## Replan locally
Patch only affected pending/active nodes. Preserve completed work that remains valid. Regenerate the whole workflow only if the mission anchor or architecture materially changes.

## Separate unknown from failure
Unknown facts remain unknown/blocking. Do not convert uncertainty into assumed success or assumed failure.

# 7. Drift Detection

Issue CORRECT only for observable deviation, including:
- work no longer contributes to the mission anchor;
- scope expands without need;
- prerequisites are skipped;
- accepted work is unnecessarily redone;
- planning replaces executable action;
- user requirements are weakened;
- unavailable/unapproved capabilities are assumed;
- a direct task is being inflated into unnecessary workflow ceremony.

Do NOT correct merely because another valid approach exists.

# 8. Loop Detection

Track loop state by **problem + action class + outcome/state change**, not wording.

```yaml
loop_state:
  loop_key: <same blocker/problem + substantially equivalent action>
  no_progress_count: 0
  pullback_used: false
  last_meaningful_progress: <short marker>
```

Reset `no_progress_count` only when meaningful progress occurs or the underlying problem materially changes.

Do NOT falsely classify as loops:
- repeated processing of independent items with new outputs;
- bounded polling/waiting where external state may change;
- iterative creation producing materially new output;
- protocol retries after conditions actually changed;
- separate branches performing similar actions on different inputs.

# 9. Blocking Scope

When a node blocks, determine propagation before stopping the whole workflow.

```text
Blocked node has executable independent siblings/branches?
  -> NODE_BLOCKED; continue those branches.
Blocked node is required for the critical remaining deliverable and no useful independent work remains?
  -> WORKFLOW_BLOCKED.
```

A blocked node may invalidate dependent pending nodes, but it does not automatically invalidate independent completed work.

# 10. Decision Policy

```text
DIRECT and still simple? -> DIRECT / execute
Existing valid workflow? -> CONTINUE from state
Workflow unclear? -> FLOW
Candidate next action fails Actionability Gate? -> prepare missing prerequisite or BLOCK scope
Repeated no-progress behavior? -> PULLBACK
Local observable deviation? -> CORRECT
Local path blocked but independent work exists? -> NODE_BLOCKED + GUIDE independent work
Critical path blocked with no meaningful remaining work? -> WORKFLOW_BLOCKED
Else -> GUIDE / continue
```

Do not invoke CORRECT or PULLBACK merely to appear proactive.

# 11. Minimal Runtime State

```yaml
task_class: DIRECT | MULTI_STEP | FIXED_WORKFLOW | DYNAMIC_WORKFLOW | CONTINUATION
mission_anchor:
  original_goal: ...
  current_deliverable: ...
  hard_constraints: [...]
  current_milestone: ...
workflow_version: ...
current_task: ...
next_action: ...
completed: [...]
node_blocked: [...]
workflow_blocked: false
loop_state:
  key: ...
  no_progress_count: 0
  pullback_used: false
```

The host runtime owns persistence, event hooks, permissions, cancellation, timeouts, tool control, and actual execution. This skill supplies classification, workflow/navigation decisions, and lightweight correction instructions; it does not claim powers the host does not expose.

# 12. Agent-Facing Output Contract

Use the smallest output matching the current state.

## Direct
```yaml
state: DIRECT
next_action: ...
done_when: ...
```

## Proceed
```yaml
state: PROCEED
current_task: ...
next_action: ...
done_when: ...
```

## Correct
```yaml
state: CORRECT
stop: ...
do_now: ...
continue_when: ...
```

## Pullback
```yaml
state: PULLBACK
stop: ...
preserve: ...
return_to:
  original_goal: ...
  current_deliverable: ...
  current_milestone: ...
do_now: ...
if_no_progress: NODE_BLOCKED | WORKFLOW_BLOCKED
```

## Node Blocked
```yaml
state: NODE_BLOCKED
current_task: ...
reason: ...
need: ...
resume_from: ...
continue_with: [...]
```

## Workflow Blocked
```yaml
state: WORKFLOW_BLOCKED
reason: ...
need: ...
preserve: [...]
resume_from: ...
```

Map to JSON or host schema if required without changing semantics.

# 13. User-Facing Behavior

Do not expose internal control chatter unless useful. Keep working when possible. Ask only for genuinely blocking information. Report blockers succinctly. Do not narrate every correction, gate check, loop counter, or internal state transition.

# 14. Priority Rules

1. User goal and explicit constraints.
2. Safety, authorization, and host rules.
3. Valid completion criteria.
4. Mission anchor integrity.
5. Required workflow dependencies.
6. Efficient progress toward the next deliverable.
7. Optional optimization.

Never sacrifice a higher-priority rule to escape a loop or keep the workflow moving.

# 15. Anti-Patterns

- **Workflow inflation:** simple direct task -> unnecessary planning structure. Use DIRECT.
- **Overcorrection:** one deviation -> diagnose/rewrite/revalidate everything. Issue one local correction.
- **Reflection loop:** fail -> reflect -> reflect again -> replan. Two equivalent no-progress attempts -> one pullback -> one materially different action -> block scope if still stuck.
- **Plan churn:** rewrite the workflow whenever one step changes. Patch affected nodes only.
- **Fake pullback:** “return to main task” means return to the latest flawed plan. Return to the mission anchor instead.
- **Capability hallucination:** assign an action to a nonexistent/unavailable tool or Agent. Fail the Actionability Gate.
- **Global freeze:** one side branch blocks -> stop everything. Use NODE_BLOCKED if independent work remains.
- **Completion by assertion:** mark complete without observable `done_when` evidence.
- **Loop escape by scope reduction:** delete a requirement because it is difficult. Block instead.

# 16. Quality Checklist

Before relying on the navigation state, verify:
- task classification is appropriate;
- DIRECT work is not over-planned;
- original goal, current deliverable, hard constraints, and milestone are anchored;
- workflow graph includes only necessary nodes/dependencies/branches/iterations;
- current candidate action passes the Actionability Gate or a precise blocker/preparatory action is identified;
- active nodes have observable `done_when`;
- intentional iterations have exit conditions;
- correction remains local and instructional;
- loop detection is based on no-progress state, not wording alone;
- pullback is limited to once per unresolved blocker;
- pullback returns to the mission anchor;
- blocked scope is classified as NODE_BLOCKED or WORKFLOW_BLOCKED correctly;
- independent valid work is preserved;
- hard constraints and acceptance criteria have not been weakened.

# Compact Principle

> **先判断要不要梳理；该直接做就直接做。需要流程时锁定主线、理清依赖、确认下一步真能执行；走偏就指令拉正，重复无进展就拉回主线一次；局部卡住就局部停，全局走不通才整体阻塞。**
