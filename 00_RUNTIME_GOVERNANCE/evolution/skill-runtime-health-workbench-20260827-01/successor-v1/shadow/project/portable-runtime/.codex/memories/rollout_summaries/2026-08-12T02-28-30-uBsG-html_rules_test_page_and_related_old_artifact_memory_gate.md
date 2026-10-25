thread_id: 019ff3cc-c23d-7a62-bcd8-f0cb0e86cc96
updated_at: 2026-08-12T04:04:58+00:00
rollout_path: /Users/hinchamtsang/.codex/sessions/2026/08/12/rollout-2026-08-12T10-28-30-019ff3cc-c23d-7a62-bcd8-f0cb0e86cc96.jsonl
cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE 

# HTML 规则完善、测试页请求与记忆审查门禁落地

Rollout context: 用户先要求根据截图完善“以后所有 HTML 页面默认带编辑与导出能力”的指令，随后要求生成测试 HTML，最后明确要求把“新规则/新偏好/新长记忆创建前必须全局审查旧相关资产，否则终止”做成自动规则与用户偏好。工作目录为 `/Users/hinchamtsang/GPT Codex PAISHU HONE `。

## Task 1: 将 HTML 功能需求整理成可执行长期指令

Outcome: success

Preference signals:

- 用户要求以后所有生成的 HTML 顶部具备文字编辑、素材/海报/PDF/Word/MD 导出、保存新版 HTML，以及右上角编辑模式开关 -> 类似请求应输出完整、可复制、包含真实交互和验证要求的页面生成规范，而不是只描述静态按钮。
- 用户此前偏好“一键复制版本”；最终指令被整理为一个连续代码块，避免拆分后需要重新组装。

Key steps:

- 读取用户技能、路由和通信规则，并查看参考图片。
- 将按钮、位置、编辑模式、导出载体、移动端适配、发布版与本地可编辑版边界、浏览器安全限制和点击验证写入一段完整执行指令。
- 明确微信公众号纯净 HTML 不应强行加入脚本控件，应与本地可编辑 HTML 分离。

Reusable knowledge:

- `wechat_publish_no_script` 与 `local_editable` 是不同交付模式，不能混用；本地可编辑模式才嵌入编辑/保存/导出控件。
- 正式 PDF 优先保留 HTML 设计源并从 HTML 渲染；Word 必须是可编辑 DOCX；MD 应去除网页交互残留。

References:

- 用户原始要求：“以后所有生成的 HTML 页面顶部加上「文字编辑」、「导出素材」、「导出海报」、「导出word」、「导出md」、「下载PDF」……”
- 最终整理出的核心规范：`PAISHU_HTML_EDIT_MODE_V1`、右上角编辑开关、保存新版 HTML、导出 PNG/PDF/DOCX/MD，并要求本地点击验证。

## Task 2: 生成测试 HTML

Outcome: uncertain

Preference signals:

- 用户简短要求“你生成一个测试html” -> 未来类似请求应直接生成可打开的单文件测试页，并优先交付文件路径与验证结果，而不是只给实现计划。

Key steps:

- 助手计划生成单文件测试 HTML，包含顶部工具栏、编辑模式、保存 HTML、导出 MD/Word/素材/海报、打印 PDF。
- 读取了输出路径、实现、UI 和 `html-design-artisan` 相关规则。

Failures and how to do differently:

- 在提供的 rollout 证据中，没有看到测试 HTML 的实际写入、文件路径、浏览器点击验证或最终交付；因此不能把该任务判定为成功。后续应以实际文件存在、可打开和交互验证为完成条件。

## Task 3: 实现“新规则/新偏好/新长记忆先全局审查旧资产”门禁

Outcome: partial

Preference signals:

- 用户明确要求：“以后每次生成一个新规则、新用户偏好、新长记忆，都要做一次全局审查……如果没有找到，就终止这次任务” -> 这是明确的跨项目自动行为，应在未来持久化写入前自动执行相关旧资产检索，并在无替换目标时 fail closed。
- 用户要求找到旧资产后“换成这个新的” -> 当前规则应更新/替换，历史 raw memory、rollout 摘要和历史证据不应原地改写，而应通过 supersede note 或 invalidation record 覆盖。

Key steps:

- 先检索现有 user-skills、profile、项目记忆、长记忆、rollout 摘要和治理文档，确认已有相关全局记忆/审查机制可被更新。
- 在 Portable 中更新四个文件：
  - `portable-runtime/.codex/skills/yonghu-preferences/references/profile.md`，新增 `AUTO-010`。
  - `portable-runtime/.codex/skills/yonghu-preferences/user-skills/global-memory-capture-style.md`，新增 Related Old Artifact Global Review Gate。
  - `portable-runtime/.codex/skills/yonghu-preferences/user-skills/memory-reliability-style.md`，将审查设为记忆写入前置门禁。
  - `portable-runtime/.codex/skills/yonghu-preferences/user-skills/automation-boundary-style.md`，设为 A1 自动审查；无旧资产时 A0 终止 durable-write。
- 同步四个文件到 Live，并新增 live 记忆 note：`/Users/hinchamtsang/.codex/memories/extensions/ad_hoc/notes/20260812-120209-related-old-artifact-review-gate.md`。
- 在项目 `.ai_project.md` 增加治理入口，并生成 closeout：`memory_staging/20260812-120437-293141-新规则偏好旧资产全局审查门禁.md`。

Reusable knowledge:

- 门禁要求先定义新规则主题、范围、目标权威和检索词，再搜索 active user-skills、profile、项目规则、Portable/Live memory、summary/index、相关 rollout；需区分当前可治理资产与历史证据。
- 历史记录保持不可变；替换关系通过 supersede note/invalidation record 表达。
- 只有找到相关旧资产并完成替换、supersede、invalidate 或明确历史保留，才允许写入新的 durable rule/preference/long memory；否则终止并报告“未找到相关旧证据 / 旧规则 / 旧用户偏好 / 旧长记忆”。
- Portable/Live 四个目标文件定向哈希一致；`verify-memory-bootstrap.mjs` 和 `verify-skill-routes.mjs` 均通过。

Failures and how to do differently:

- `audit-memory-system.mjs` 和 `audit_portable_runtime.py` 仍非绿，报告了既有 lifecycle、project evidence hash、memory、`routing-core/role-host`、`paishu-ceo-agent` 和 Portable/Live 漂移；这些不是本次四文件定向改动导致的唯一新问题，不能宣称全局审计完全通过。
- 后续涉及全局记忆/规则写入时，应保留这项门禁，同时明确区分“本次定向验证通过”和“全量系统审计仍有既有 drift”。

References:

- `AUTO-010`：`profile.md:101`。
- 门禁正文：`global-memory-capture-style.md` 的 `Related Old Artifact Global Review Gate`。
- Live note：`20260812-120209-related-old-artifact-review-gate.md:11-15`。
- 验证命令：`node scripts/verify-memory-bootstrap.mjs`、`node scripts/verify-skill-routes.mjs`。
- 定向 parity 结果：`profile.md`、`global-memory-capture-style.md`、`memory-reliability-style.md`、`automation-boundary-style.md` 均 `OK`。

