# 电商六把刀

Read When: 创建、修改、调用、安装、路由或打包“电商六把刀”任一 Skill 或完整闭环时。
Owner: PAISHU 内容能力负责人 + 规则师。
Update Trigger: 六刀职责、阶段顺序、交接协议、事实溯源或 Skill 包发生变化。
Validation: 原始来源哈希匹配；六个 Skill 独立验证通过；完整闭环 artifact 顺序与事实溯源通过；portable/live/route/release 检查通过。

## State

- 状态：`active`；跨阶段防篡改、上游完整性、当次规则复核、六个独立包与真实六阶段端到端链均已通过套件门禁。
- 类型：电商内容生产 SOP + 可执行 Skill 套件语义权威。
- 原始来源：`source/电商内容组合拳.md`，逐字保留，仅作来源证据。
- 当前语义权威：`kb/ecommerce-six-blades-spec.md`。
- 活动路由：仅 `PAISHU Source Route`。
- 兼容分组：`Content / Creative`，只用于平铺查询，不是第二条路由。
- 向量投影：`active`；由 `knowledge-retrieval/10_GOVERNANCE/vector-publish-manifest.yml` 管理，源资产仍是权威。

## Purpose

把用户提供的六套 Agent Prompt 原型编译为六个可独立触发、也能共享标准中间产物串联执行的 Codex Skills。完整闭环从真实差评与市场材料出发，经过痛点、切入口、内容空位、知识库、钩子脚本与口语化精修，交付可追溯的 spoken-script-batch。

## Canonical Skills

1. `extract-ecommerce-review-pains`：差评官。
2. `identify-ecommerce-niche-angles`：锐角切入官。
3. `map-ecommerce-content-whitespace`：空位测绘官。
4. `compile-ecommerce-knowledge-base`：总知识库编译官。
5. `forge-ecommerce-hook-scripts`：钩子脚本锻造官。
6. `rewrite-ecommerce-scripts-for-speech`：脚本口语化改写官。

## Independent And Orchestrated Use

- 独立模式：任一 Skill 接收自身所需原始材料，缺关键输入时返回 `needs-input`，不调用其他刀补造事实。
- 闭环模式：用户明确说“电商六把刀”“完整闭环”或等价请求时，全局路由按六刀固定顺序执行，并传递 `commerce-content-pipeline/v1` artifact。
- 不新增第七个业务 Skill；编排由全局路由、公共 artifact envelope 和每刀内置的 pipeline contract 完成。
- 阶段三必须验证阶段二的候选切入口，阶段四必须整合前三阶段证据，阶段五的每个事实必须回溯 `fact_id`，阶段六不得提高事实或合规风险。

## Compilation Boundary

原始 XML 式 Prompt 是来源原型，不直接进入运行时。编译时保留方法、门禁和验收，移除角色表演、隐藏思维链要求、静态“已合规”承诺、虚构体验与错误示例；详细结构下沉到各 Skill 的 references，SKILL.md 只保留触发、流程、输出和验证。

当前库只有六个职责节点，关系稀疏，按反过度图谱化规则采用扁平渐进加载，不强建多跳知识图谱。
