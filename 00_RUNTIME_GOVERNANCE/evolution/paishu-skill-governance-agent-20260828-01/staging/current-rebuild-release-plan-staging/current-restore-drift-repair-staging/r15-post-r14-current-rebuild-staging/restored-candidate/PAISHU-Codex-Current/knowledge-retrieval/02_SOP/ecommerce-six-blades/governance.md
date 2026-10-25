# 电商六把刀治理说明

Read When: 修改源规格、六个 Skill、全局路由、compiled `.skill` 或用户交付包时。
Owner: PAISHU 内容能力负责人 + 规则师 + 项目助手。
Update Trigger: 来源、职责、数据契约、激活策略、安装状态或交付包哈希变化。
Validation: source hash、Skill validator、quick validation、route/lifecycle、portable/live parity、包哈希与 final release 全部通过。

## 权威层级

1. `source/电商内容组合拳.md`：用户原始材料，逐字保留，只作来源证据。
2. `kb/ecommerce-six-blades-spec.md`：当前语义、阶段与编排权威。
3. `portable-runtime/.codex/skills/<skill-name>/`：六个 canonical 执行层。
4. `knowledge-retrieval/99_COMPILED_SKILLS/*.skill`：可安装编译产物，不得反向覆盖语义权威。
5. live `$HOME/.codex/skills/<skill-name>/`：验证后同步的执行镜像，不是编辑源。

## 触发与路由

- 六刀都属于唯一 `PAISHU Source Route`；`Content / Creative` 只是兼容索引。
- 各 Skill 的窄意图允许独立路由。
- 完整六刀链只在明确全链意图下触发，不因孤立“电商”“内容”“脚本”关键词全量加载。
- 该编排是既有 `skill-router-style.md` 的一条领域链，不创建第二个 meta-router。

## 事实与合规边界

- 所有产品事实、数字、案例、评论原话和竞品判断必须挂 `source_ref`；脚本事实另挂 `fact_id`。
- 缺失标【待补充】，冲突或推断标【待审核】；不得以“更完整”为由补造。
- 平台规则、广告法和强监管行业要求具有时效性。Skill 只能做风险预筛，发布前须查当次官方/平台规则；不得输出“100%合规”结论。
- 移除来源原稿中无来源第一人称体验、无来源场景扩写及错误价格类比，不得作为正向示例进入运行时。

## 生命周期

- 当前状态：`active`。
- 终审发现的跨阶段防篡改、上游完整性与合规不变量已加固；旧的预发布包不构成验收证据。
- 六个独立 Skill、93 项逐刀测试、2 项六阶段端到端测试（完整正向链与整组数字篡改拒绝）、portable/live 同步与替换交付包均由 `scripts/validate_ecommerce_six_blades.py` 验收；项目 release gate 继续作为最终发布门禁。
- 当前用户交付包：`PAISHU-电商六把刀-6Skills-v1.0.0.zip`，SHA-256 `56054e7105a67a69fe40d0108886d0fbe2a36a614119fb9e5036c24adbc6b6e6`；三轮失效的预发布或语义规范陈旧目录、ZIP 与校验文件均已删除，canonical Skill 源仍可重建交付。
- 任一契约修改必须先更新本知识资产，再更新六个 Skill、重打 `.skill` 和组合包、重跑 release gate。
- 当前项目采用 current-only 生命周期，不保留 superseded Skill 包、旧 ZIP、备份或 staging。
