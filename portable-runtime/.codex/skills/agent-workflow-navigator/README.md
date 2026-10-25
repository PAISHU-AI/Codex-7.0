# agent-workflow-navigator

Agent 系统的轻量任务/工作流导航与防空转 Skill。

核心职责不是“大纠错”，而是：

- 判断任务是否需要工作流；
- 锁定原始目标与当前交付主线；
- 梳理任务、依赖、分支、并行与有限迭代；
- 确认下一步是否真的可执行；
- 正常则推进；
- 局部跑偏则用一句指令纠正；
- 重复无进展则拉回主线一次；
- 局部卡住只阻塞局部；关键路径整体无法推进才全局阻塞。

## Architecture

```text
User / Host Goal
       |
       v
+---------------------+
|   Task Classifier   |
| DIRECT / MULTI_STEP |
| FIXED / DYNAMIC /   |
| CONTINUATION        |
+----------+----------+
           |
   DIRECT  | non-DIRECT
      |    v
      |  +------------------+
      |  |  Mission Anchor  |
      |  | goal/deliverable |
      |  | constraints/mile |
      |  +--------+---------+
      |           |
      |           v
      |    +--------------+
      |    |     FLOW     |
      |    | workflow map |
      |    +------+-------+
      |           |
      +-----------+-------------------+
                                      v
                            +--------------------+
                            | Actionability Gate |
                            +---------+----------+
                                      |
                                      v
                                    GUIDE
                                      |
                   +------------------+------------------+
                   |                  |                  |
                progress            drift              loop
                   |                  |                  |
                   v                  v                  v
                 GUIDE             CORRECT           PULLBACK
                                                        |
                                               return to anchor
                                                        |
                                              one different action
                                                        |
                                          +-------------+-------------+
                                          |                           |
                                       progress                     stuck
                                          |                           |
                                          v                           v
                                        GUIDE                NODE_BLOCKED
                                                               or
                                                        WORKFLOW_BLOCKED
```

## Key Design Rules

1. **DIRECT first** — 简单任务不强行工作流化。
2. **Mission Anchor** — 拉回的是用户原始目标与当前交付物，不是 Agent 最近一次计划。
3. **Actionability Gate** — 输入、依赖、能力、授权、完成条件不满足时，不把动作伪装成“下一步可执行”。
4. **Instructional Correction** — 纠偏只处理当前动作，不自动开启深度诊断或反思链。
5. **Loop Breaker** — 同一问题两次等价尝试无有效状态推进，在第三次前拉回；同一阻塞只拉回一次。
6. **Scoped Blocking** — 支线阻塞不冻结独立工作；只有关键路径无法推进时才 WORKFLOW_BLOCKED。
7. **Host Boundary** — Skill 提供分类、流程、导航和纠正决策；宿主系统负责持久化、事件触发、权限、取消、超时和真实工具执行。

## Files

- `SKILL.md` — 可部署核心 Skill。
- `tests/scenarios.md` — 40 个行为回归场景。
- `README.md` — 架构与设计摘要。
