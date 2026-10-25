# CODE 工作流 SOP

## Read When

需要把书籍、网页、客户材料、会议记录或日常灵感变成可复用知识资产时。

## Owner

Knowledge Base Architect + PAISHU Knowledge Steward.

## Update Trigger

PAISHU 的 Obsidian、Codex 记忆、RAG 入库或内容生产流程变化时。

## Validation

SOP 必须包含触发条件、执行角色、步骤、检查点、异常处理和终止条件。

---
【BASB-SOP-001 · PAISHU 版 CODE 知识蒸馏流程】
- 触发条件：用户要求“蒸馏”“沉淀知识库”“整理成知识资产”“以后可复用”，或素材明显会支持未来内容/项目/决策。
- 执行角色：Knowledge Base Architect 主责；Project Assistant 维护项目索引；Rule Governor 审查 skill/runtime 边界。
- 前置条件 / 所需材料：
  - 主题或对象：例如一本书、一个方法论、一个课程资料包。
  - 可用来源：用户材料、公开来源、项目文件或已有知识库条目。
  - 使用边界：内部学习、公开内容、课程、RAG、skill 编译或项目执行。
- 步骤：
  1. Capture 捕捉：只保存对未来输出有用的信息，并记录 `source_ref`。
     - 检查点：每条来源都有路径或 URL；没有来源的推断标【待审核】。
  2. Organize 组织：按行动位置决定落点。
     - 检查点：项目内正式知识进入 `knowledge-retrieval/`；个人复习笔记进入 Obsidian；runtime 行为进入 Portable 需另走授权。
  3. Distill 蒸馏：把长材料压缩为概念卡、流程卡、术语表、RAG 问答卡和治理说明。
     - 检查点：每条知识自包含，有元数据、标签、状态和适用边界。
  4. Express 表达：把知识用于文章、报告、方案、SOP、课程、Agent/Skill 工作流或检索系统。
     - 检查点：输出前回读源资产；公开使用前做事实和版权核验。
  5. Review 复审：记录使用反馈、失败案例、遗漏和新证据。
     - 检查点：更新 `last_reviewed`、状态、关联条目或待办清单。
- 分支：
  - If 只有公开来源 Then 落为 `review`，不声称逐章完整。
  - If 用户提供自有笔记 Then 写入 `source/` 并把对应条目置信度提升。
  - If 要全局检索 Then 先确认 A2 授权，再走 `paishu-vector-knowledge-service`。
  - If 要变成 skill Then 先判断是否重复高频、是否比普通知识资产更适合安装调用。
- 异常处理：
  - 来源缺失：标【待补充】，不得编造。
  - 来源冲突：并列保留，标【待审核：来源冲突】。
  - 版权风险：只保留短引或转述；不保存长段原文。
  - skill 优化请求过宽：只做建议，不直接改 Portable/Live。
- 终止条件：
  - `README.md`、`metadata.yml`、`governance.md`、`source/`、`kb/` 齐备。
  - 至少有概念卡、SOP、适配规则、术语表和 RAG 问答卡。
  - 知识治理审计通过或明确列出阻塞项。
- 元数据：{id: BASB-SOP-001 | owner: PAISHU Knowledge Steward | status: review | source_ref: src-003, src-004, src-005, project-knowledge-workflow | version: 1.0 | last_reviewed: 2026-07-29 | access_tier: internal | tags: CODE, SOP, 知识蒸馏, PAISHU | confidence: 中}
---

## CODE 检查表

| 阶段 | 问题 | 不合格信号 | 修正 |
|---|---|---|---|
| Capture | 这条信息未来会用在哪里？ | 只是觉得有趣 | 放弃或暂存 inbox，不进入正式 KB。 |
| Organize | 它属于项目、领域、资源还是归档？ | 只按主题大类丢进去 | 改按行动状态放置。 |
| Distill | 未来 30 秒内能看懂重点吗？ | 长摘录无摘要 | 抽成标题、定义、示例、边界。 |
| Express | 它能支持什么输出？ | 无关联项目或场景 | 建关联：文章、SOP、方案、决策、RAG。 |
| Review | 使用后有什么反馈？ | 知识从不更新 | 写复盘和状态变化。 |

<!-- PAISHU_META updated_at=2026-07-29T17:00+08:00 last_verified_at=2026-07-29T17:00+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

