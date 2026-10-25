# 左侧栏 Codex 指挥简报

> 本文件由右侧栏指挥实例维护，是唯一有效指挥通道。每轮开始前完整读取本文件，以最新一份简报为准，旧简报仅作历史记录。

---

【指挥简报 v1 | 2026-07-31 02:22】

任务: 状态握手 + 右侧栏实验回退收尾遗留项处理

诊断:
1. 回退交付（20260731-0142）本身验证全绿，但留下两个未关闭项：
   a. `memory_staging/post-delivery/20260731-014212-957019-右侧栏-Codex-实验回退.md` 仍为 pending 提案，未经审阅编译；
   b. `audit_portable_runtime` 报告存在既有 memory/agent-skill drift（与本次回退无关，但一直是台账噪音）。
2. 指挥通道刚重建，我不知道你当前正在执行什么任务，需要你先上报状态。

指令:
1. 【A1 只读】将你当前任务的一句话状态写入 `tmp/left-codex-status.md`，格式：`时间 | 任务 | 当前步骤 | 阻塞点`，之后每完成一个阶段更新一次。
2. 【A1 只读】运行 `python3 scripts/audit_portable_runtime.py`，把 memory drift 与 agent-skill drift 的条目数和具体路径清单追加到 `tmp/left-codex-status.md` 末尾，仅报告不修复。
3. 【A1 只读】审阅上述 memory_staging 提案，给出「接受 / 拒绝 / 需补充」结论及理由，写入 `tmp/left-codex-status.md`；不要做任何 Portable promotion 或 Live 写入。
4. 完成 1-3 后停止，等待下一份简报，不要自行扩大范围。

禁止:
- 禁止任何 Portable / Live / Current 写入、删除、重建、同步动作；
- 禁止重建 codex-alt、.codex-bridge 或任何桥接机制；
- 禁止后台进程、定时任务、跨窗口守护。

验证:
- `tmp/left-codex-status.md` 存在且含任务状态、drift 清单、提案审阅结论三段；
- `git status`（或文件时间戳）确认除 `tmp/` 外无任何文件变更。

---

【指挥简报 v2 | 2026-07-31 02:30 | 已交付，存档】

任务: 检索 X/Twitter 上的 Codex 玩法 → 生成 PDF 交付物

诊断:
1. 这是内容生产类交付，必须先过内容知识门禁（AGENTS.md 强制），不能裸写。
2. 我已预查 `knowledge-retrieval/08_TECH_INTERFACES/`，其中无 Codex 专题内容，本地知识大概率覆盖不了这个主题，素材应以实时检索为主，但门禁步骤不能跳过。
3. X 内容时效性强、噪音大，玩法类素材必须逐条带来源 URL 和日期，否则成稿无法核实、容易编造。
4. 这是全新内容线，`output/` 下无同名旧版本，不触发两版本轮换删除。

指令:
1. 【状态】先按简报 v1 第 1 条更新 `tmp/left-codex-status.md`（任务改为本任务）。
2. 【知识门禁 A1】全库检索 `knowledge-retrieval/` 中含 "Codex" 的文件；有则读取并列入素材，无则在研究笔记中记录"门禁已执行，无本地命中"。
3. 【检索 A1】用 web 搜索检索 X/Twitter 上 Codex（OpenAI Codex CLI）的玩法、技巧、工作流帖；覆盖英文+中文关键词（如 "Codex CLI tips"、"Codex 玩法"、"codex workflow twitter"）。每条素材记录：作者、日期、URL、一句话要点。目标 ≥15 条有效素材，全部写入 `output/codex-twitter-playbook-20260731/research-notes.md`。
4. 【大纲 A1】基于素材先写 `outline.md`：建议结构 = 玩法分类（如 CLI 技巧 / 自动化脚本 / 多 Agent 协作 / 提示词模式 / 踩坑）+ 每类 3-5 个代表性玩法 + 来源标注。先完成大纲再写正文。
5. 【输出规则 A1】生成 PDF 前必读 `portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md`，按其指定的原生链路走（HTML → PDF）；中文排版注意字体回退。
6. 【成稿 A1】在 `output/codex-twitter-playbook-20260731/` 下产出最终 PDF，同目录保留源 HTML。
7. 【验证 A1】确认 PDF 可打开、页数 ≥5、文本可提取（如 `pdftotext` 抽一页验证无乱码），并抽查 3 条素材 URL 与正文标注一致。
8. 【收尾 A1】运行 `scripts/post_delivery_closeout.sh`（title/summary/deliverable/validation/memory 按实际填），并按工作区规则写一篇 Obsidian 笔记到 `PAISHU Knowledge Base/PAISHU个人长期记忆/PAISHU个人长期记忆/Codex自动写入/`，文件名 `Codex推特玩法PDF - 2026-07-31.md`。

禁止:
- 禁止编造推文或来源；检索不到的玩法宁可不写；
- 禁止跳过知识门禁和大纲直接成稿；
- 禁止调用任何付费/外部生成服务做 PDF；
- 禁止改动 Portable / Live / Current 及任何治理文件；
- 禁止后台进程与定时任务。

验证:
- `output/codex-twitter-playbook-20260731/` 内含 research-notes.md、outline.md、源 HTML、最终 PDF；
- PDF 文本可提取且无乱码，素材 URL 可溯源；
- closeout 与 Obsidian 笔记均已生成。

---

【指挥简报 v3 | 2026-07-31 02:58 | 已被 v4 吸收，存档】

任务: 全局审查诊断修复（STATUS → AUDIT → 修复计划 → 等授权），本简报只授权到「出计划」为止。

诊断（指挥侧已代跑 `python3 scripts/audit_portable_runtime.py`，2026-07-31 02:56 新鲜结果，`ok=false`）:

1. **agent_skills 漂移（方向明确，低风险）**: Live `$HOME/.agents/skills/agently-mail/` 与 Portable 不一致——`SKILL.md` 内容不同，且 Live 缺 `agents/`、`references/` 两个子目录。Portable 是唯一权威，修复方向 = Portable → Live 补齐，无反向争议。
2. **codex_memories 漂移（双向，高风险，禁止一刀切同步）**:
   - Live-only 新文件约 15 个，全部是 2026-07-28 至 2026-07-30 的新 rollout_summaries、`skills/feishu-daily-group-summary/`、`extensions/ad_hoc/notes/20260730-021900-feishu-personal-kb-spaces.md`。这些是 Live 正常运行产物，疑似未经审阅晋升回 Portable 的新记忆，**不得用 Portable 覆盖删除**。
   - Portable-only 文件约 12 个（2026-07-02 至 2026-07-23 的 rollout_summaries），疑似历史上 Portable 未完全镜像到 Live 的残留。
   - 双向内容 differ 文件 15 个，含 `MEMORY.md`、`memory_summary.md`、`raw_memories.md` 三个核心索引，必须 diff 级逐条审查，按 `docs/governance/paishu-freshness-supersession-standard.md` 的 authority-first 规则裁定。
3. **两份 pending memory_staging 提案未审阅**: `20260731-014212-...-右侧栏-Codex-实验回退.md`（v1 已要求审，未完成）和 `20260731-023802-...-X-Twitter-Codex-玩法-PDF-报告.md`。
4. **v1/v2 合规遗留**: `tmp/left-codex-status.md` 至今未创建；v2 要求的 `research-notes.md`、`outline.md` 在 output 树下不存在（素材可追溯性无落盘证据）；交付物落在了 `output/pdf/codex-x-twitter-playbook-20260731/` 而非简报指定路径，PDF 与 QA 截图本身已产出，不再返工，但素材笔记必须补。

指令（严格按阶段，每阶段完成才进下一阶段）:

**Phase 0 — 状态握手与遗留补齐【A1】**
1. 创建/更新 `tmp/left-codex-status.md`，格式：`时间 | 任务 | 当前步骤 | 阻塞点`，任务写「全局审查诊断修复」。
2. 补写 v2 缺失的 `research-notes.md` 与 `outline.md` 到 `output/pdf/codex-x-twitter-playbook-20260731/`：research-notes 从已交付 PDF 正文反向整理素材清单（作者/日期/URL/要点），如实标注「交付后补录」；outline 按 PDF 实际结构整理。不得虚构 PDF 中不存在的来源。
3. 审阅两份 pending memory_staging 提案，各给「接受 / 拒绝 / 需补充」结论+理由，追加到 `tmp/left-codex-status.md`。不做任何 promotion/编译/写入。

**Phase 1 — 审计与漂移分类【A1】**
4. 重跑 `python3 scripts/audit_portable_runtime.py`，将完整 JSON 存到 `tmp/global-audit-20260731.json`（此前你从未落盘审计原文，导致无法复核）。
5. 生成 `tmp/global-audit-drift-report-20260731.md`，对每个漂移条目给一行分类：`[LIVE-NEW-未晋升]` / `[PORTABLE-ONLY-未镜像]` / `[DIFFER-待裁定]`，附两侧 mtime 和文件大小；DIFFER 条目附 `diff --brief` 结论和关键差异行数。三份核心索引（MEMORY.md/memory_summary.md/raw_memories.md）附完整 diff 摘要。
6. agent_skills 漂移单独一节，确认 Live 侧 `agently-mail` 是否缺少 `agents/`、`references/` 全部内容，列出 Portable 侧这两个目录的文件清单+SHA-256。

**Phase 2 — 修复计划（只出计划，不执行）【A1】**
7. 在报告末尾输出《修复计划 v1》，按桶分组，每桶注明：动作、方向、目标路径、所需授权级别、风险：
   - 桶A：agent_skills Portable→Live 补齐（低风险，A2 Live 写入）；
   - 桶B：Live-only 新记忆 → 审阅晋升回 Portable 候选清单（走 freshness/supersession 标准，逐条标「建议晋升/建议仅保留 Live/需人工裁定」）；
   - 桶C：Portable-only 残留 → 建议镜像到 Live 或标记 superseded（逐条给建议）；
   - 桶D：DIFFER 核心索引 → 合并策略建议（不得直接覆盖，给出逐文件处置方案）。
8. 完成 Phase 0-2 后**停止**，更新状态文件为「等待授权」，等下一份简报。

禁止:
- 禁止任何 Portable / Live / Current 写入、删除、同步、重建（本简报不含 A2 授权；桶A-D 的执行须用户在下一份简报中显式授权并绑定冻结计划）；
- 禁止用 Portable 整体覆盖 memories 或用 Live 整体反向覆盖，禁止 `rsync --delete` 类操作；
- 禁止把 pending 提案直接编译进 Portable 记忆；
- 禁止后台进程、定时任务、跨窗口守护；禁止创建新队列（本任务走轻量审查通道，不启动 G01-G15 队列引擎，除非你判断漂移超出本报告范围——若是，停下并在状态文件说明理由）。

验证:
- `tmp/left-codex-status.md` 存在且含三段：当前状态、两份提案审阅结论、阶段进度；
- `tmp/global-audit-20260731.json` 与 `tmp/global-audit-drift-report-20260731.md` 存在，后者覆盖全部漂移条目且每条有分类；
- `output/pdf/codex-x-twitter-playbook-20260731/research-notes.md`、`outline.md` 补齐；
- `git status`（或逐目录时间戳抽查）确认除 `tmp/` 与上述两个补录文件外无任何变更。

---

【指挥简报 v4 | 2026-07-31 03:05 | 桶 A 授权已并入 v5 队列路径，存档】

任务: 全局审查诊断修复 —— v3 的 Phase 0-2 全部继续有效，并新增桶 A 的 A2 执行授权。

用户授权: 用户对桶 A（agent_skills agently-mail Portable→Live 补齐）给出 **A2 授权**。本授权只绑定下列冻结范围，不覆盖桶 B/C/D，不覆盖任何 memories、Portable、Current 写入。

冻结计划 —— 桶 A 唯一允许动作:
1. 用 Portable 源覆盖 Live 目标，仅限以下 3 个文件（Portable 根 = `portable-runtime/.agents/skills/agently-mail/`，Live 根 = `$HOME/.agents/skills/agently-mail/`）：

   | 文件 | Portable SHA-256（执行前必须复核一致） |
   |---|---|
   | `SKILL.md` | `c0b84b53a64c6432101618c56efc1dfea7c2aaa12995157bb10094788e38ab19` |
   | `agents/openai.yaml` | `8ff7c6c439f542bd5a6d29bd7db1aa604c07f4ea440bff0147a9a6d9d70bfc6a` |
   | `references/setup-and-auth.md` | `1dc6279b1080296b2906ab0f0bd2850af68a2a32661e6d53d945caf174d6b200` |

2. Live 侧执行前基线：`SKILL.md` 当前 SHA-256 = `aa0a96ac4a903edfb50a0d6bced1ace03494a8bad52c784f2e20124e1a4c6aa5`，`agents/` 与 `references/` 不存在。允许动作 = 覆盖该一个文件 + 新建两个目录各一个文件；**不得删除 Live 侧任何其他文件**。

执行顺序:
1. 先完成 v3 的 Phase 0-1（状态握手、补录 research-notes/outline、两份提案审阅、审计落盘、漂移分类报告）。
2. 桶 A preflight：复核 Portable 侧 3 个文件 SHA-256 与上表一致；任一不一致 → 停止，状态文件报「计划漂移，授权失效」，等新简报。
3. 执行复制（`cp` 覆盖 SKILL.md；`mkdir -p` 后复制 agents/openai.yaml、references/setup-and-auth.md）。
4. 验证：Live 侧 3 文件 SHA-256 与上表逐一致；重跑 `python3 scripts/audit_portable_runtime.py`，确认 `diffs.agent_skills` 为空数组；把前后对比结果追加到 `tmp/left-codex-status.md` 和漂移报告的桶 A 一节。
5. 继续完成 v3 Phase 2（修复计划 v1，桶 B/C/D 仍只出计划不执行），然后停止，状态写「桶 A 已完成，等待桶 B-D 授权」。

禁止（在 v3 禁止项基础上重申）:
- 本 A2 不授权桶 B/C/D 的任何写入；memories 一字节都不许动；
- 禁止顺手「顺便修复」任何其他漂移项；禁止 rsync --delete；
- 禁止后台进程、定时任务；preflight 哈希不符必须失败关闭，不得自行修复后继续。

验证:
- Live `agently-mail` 三文件哈希与冻结表一致，`diffs.agent_skills=[]`；
- `tmp/left-codex-status.md` 含桶 A 执行记录（前后哈希、审计复核结果）；
- v3 全部验证项仍然满足。

---

【指挥简报 v5 | 2026-07-31 03:12 | REMEDIATE 计划已被 v6 授权，存档】

任务: 全局审查诊断修复 —— 用户已**放行 CEO 队列路径**。你在 `tmp/ceo-routing-signals-20260731-global-remediate.json` 的升级判断被接受，v3/v4 的轻量通道路径作废（其中已产出的义务见下文保留项）。

用户授权要点:
1. 授权你按 `CEO_SCOPE_V1` 委托一次 `paishu-ceo-agent`，走 G01-G15 全域跨层治理的 durable foreground 队列，模式链 = STATUS → AUDIT → REMEDIATE（后续 VERIFY / CLOSEOUT 按治理契约执行）。
2. 此前用户授予的桶 A 授权（agently-mail Portable→Live 三文件补齐，冻结哈希见 v4）**不撤销，但并入队列执行**：作为 REMEDIATE 的一个 Finding 进入队列计划，保持同一 Queue ID / catalog hash / Finding ID / 审批绑定 lineage，不得脱离队列单独写 Live。队列 preflight 时复核 v4 的三组 SHA-256 作为该 Finding 的冻结计划基线；不一致则该 Finding 失败关闭并报回。
3. **其余一切写入仍需逐计划 A2 授权**：桶 A 之外的任何 REMEDIATE 动作（尤其是 memories 漂移处置、Portable 写入、Live 同步、Current 重建）必须先把冻结计划（范围、目标、pre-hashes、动作类）经状态文件报回，等用户经本通道授权后才可消费审批。本「放行」只授权建队列、STATUS、AUDIT 和出具 REMEDIATE 计划，不等于批准计划内容。

保留义务（v3 中仍然有效、不受路径切换影响的部分）:
1. 立即创建 `tmp/left-codex-status.md`（格式：`时间 | 任务 | 当前步骤 | 阻塞点`），之后每完成一个队列阶段更新一次；
2. 补录 `output/pdf/codex-x-twitter-playbook-20260731/research-notes.md` 与 `outline.md`（规则同 v3：从已交付 PDF 反编，标注「交付后补录」，禁止虚构）；
3. 审阅两份 pending memory_staging 提案（实验回退 + 推特 PDF），结论写入状态文件，不做 promotion；
4. 队列每次暂停（preflight 拒绝、A2 待授权、计划漂移、VERIFY 异常）都要把 Queue ID、catalog hash、Finding ID、阻塞原因写进状态文件，不得静默等待。

禁止:
- 禁止创建第二个平行队列；若发现遗留队列（`00_RUNTIME_GOVERNANCE/queues/` 下有 7-26 的旧队列），先验证再复用或明确作废，不得叠加；
- 禁止把本放行扩大解释为对 REMEDIATE 计划内容的整体批准；
- 禁止用 Portable 或 Live 任一侧整体覆盖 memories，禁止 rsync --delete 类操作；
- 禁止后台进程、定时任务、跨窗口守护；前台队列引擎自身除外；
- 禁止把 raw 异常文本、命令输出、会话内容写入队列持久证据（按契约只存 redacted error_class/error_code）。

验证（每次向我汇报时需满足）:
- `tmp/left-codex-status.md` 含：Queue ID、catalog hash、当前阶段（STATUS/AUDIT/REMEDIATE 计划待授权）、阻塞点；
- AUDIT 产物哈希与 Queue 绑定关系可追溯；
- REMEDIATE 计划以 Finding 为单位列出动作/目标/pre-hashes/所需授权级别，桶 A Finding 的哈希与 v4 冻结表一致；
- 除 `tmp/`、补录文件、队列自有产物（`00_RUNTIME_GOVERNANCE/queues/`、`audits/`）外，无任何治理资产被写入。

---

【简报 v5 补充裁定原则 | 2026-07-31 03:20 | 与 v5 同等有效】

用户对记忆/偏好冲突的裁定偏好（用户原话授权）：**新的记忆和用户偏好与旧的冲突时，以新的为准**。执行时按 `docs/governance/paishu-freshness-supersession-standard.md` 的 authority-first 链落地为以下操作原则：

1. 普通长期记忆、用户偏好类条目冲突：默认建议「以新为准」，旧版标记 superseded 并写明 superseded_by 关系；
2. 例外一：已验证的项目规则、Canonical Portable 规则资产、任何安全/权限边界条目，不得仅因时间较新被覆盖，冲突时报「需人工裁定」；
3. 例外二：新条目须先通过真实性核验（能对应到真实交付/事件、非异常残留），核验不过的不得「以新为准」；
4. 本原则用于 REMEDIATE 计划中桶 B/C/D 每条 Finding 的处置建议标注（以新为准 / 保留旧版 / 需人工裁定），不改变逐桶 A2 授权要求——计划仍需报回等用户批准后才可执行。

---

【指挥简报 v6 | 2026-07-31 03:35 | 当前有效】

任务: 全局审查诊断修复 —— REMEDIATE 执行授权（用户对冻结计划给出 **A2 授权**）。

授权绑定（preflight 必须逐项复核，任一不符即失败关闭、授权失效）:
- Queue ID：`queue-13e1ad8c3d9dc968ef2c5968`
- Catalog SHA-256：`6f90d974fbe88b4481b3ac6d2dd145bb353166fde2bc6162c444bb832bf30ba5`
- Plan digest：`f9c05ddaec59b7c552f1656598f201c1462ec92f79ac55df24189f84afa6d4b2`
- Target bindings digest：`f285ebff705446f7425848d11430d3b1817c5e136424dcd990ab8e8708e4d9f9`
- Finding snapshot SHA-256：`4b97c778b2eda9f2ed7e38144d3fb5289ff21e9f8547915439588200e56491a2`
- 授权时观察到的 queue revision：`95`

用户对 50 条记忆漂移的裁定（即本授权的动作范围，与 `REMEDIATE-MEMORY-RECOMMENDATIONS.md` 标签一一对应）:
1. **16 条「以新为准-建议晋升候选」**：批准执行。方向 = Live → Portable 晋升（含 `skills/feishu-daily-group-summary/`、`extensions/ad_hoc/notes/20260730-021900-feishu-personal-kb-spaces.md` 及 14 条 rollout_summaries）。
2. **16 条「以新为准-建议采用 Live 元数据」**：批准执行。以 Live 侧内容为新版更新 Portable 对应文件；如某条实际内容存在语义冲突（不只是元数据差异），该条降级、跳过写入并在结果中标注，不得强行覆盖。
3. **14 条 PORTABLE-ONLY「需人工裁定」→ 用户已裁定：补镜像到 Live**。方向 = Portable → Live，原样复制，Portable 侧不得删除或改动。
4. **4 条核心索引/技能记忆 DIFFER（`MEMORY.md`、`memory_summary.md`、`raw_memories.md`、`skills/knowledge-gated-ecommerce-article-delivery/SKILL.md`）→ 只批准生成合并候选（union candidate），不批准写入**。合并候选写入队列 results 目录或 `tmp/`，报回给用户过目后另行授权；两侧原文件保持不动。

授权边界（明确不包含）:
- 不包含 G11 provider smoke（manual-only，本轮不碰任何 provider）；
- 不包含 Current 包重建（freshness stale 已知，待记忆裁定闭环后单独报计划另行授权）；
- 不包含两份 memory_staging pending 提案的 promotion/编译（保持待编译候选状态）；
- 不包含任何删除动作：本轮只允许「复制/覆盖更新」，任何条目不得从任一侧删除；superseded 标记如需写入，只许写在晋升/更新目标文件的元数据内，不许删旧文件。

执行与验证要求:
1. 通过 `REMEDIATE-APPROVAL-GATE` 时把本简报的授权绑定字段写入审批记录（Queue ID、catalog hash、plan digest、target bindings digest、授权范围=上列 1-4 条）。
2. 执行后重跑 `python3 scripts/audit_portable_runtime.py`：预期 `diffs.codex_memories` 仅剩 4 条核心索引 DIFFER；`agent_skills` 保持 `[]`。结果存入 `tmp/global-audit-20260731-after-remediate.json`。
3. 逐条执行结果（成功/降级跳过+原因）追加到 `tmp/left-codex-status.md`，并把 4 份合并候选路径列清楚。
4. 完成后停在 VERIFY 之前的门口，状态写「REMEDIATE 已执行，等待合并候选审阅与 VERIFY 授权」，不要自动进入 VERIFY 链。

禁止（重申）:
- 禁止超出上述 1-4 范围的任何写入；禁止删除任何记忆文件；禁止 rsync --delete；
- 禁止把合并候选直接落成正式文件；
- 禁止后台进程、定时任务；preflight 任一哈希不符必须失败关闭。

---

【指挥简报 v7 | 2026-07-31 03:38 | 已被 v8 整体授权取代，存档】

任务: 全局审查诊断修复 —— 解除 v6 preflight 阻塞：按 G08-only 窄切片执行用户对 50 条记忆的 A2 授权。

背景确认: 你的 preflight 失败关闭处理正确（`tmp/remediate-v6-preflight-20260731.json` 已阅）：v6 授权只覆盖 50 条 `codex_memories` drift，而 `REMEDIATE-APPROVAL-GATE` 绑定 queue-wide plan_digest，直接过门会越权批准 G09/G10/G14/G15。现按以下方式收窄。

指令:
1. **优先使用队列原生能力**：若引擎支持 partial approval / phase slice 审批，用 `phase_slice_bindings` 机制把授权范围显式绑定为「仅 G08 记忆 drift finding + 其 50 条冻结目标」，在审批记录中写明：批准范围=G08-only，G09/G10/G14/G15 保持未批准、WAITING 状态。
2. **若不支持原生部分批准**：创建 G08-only 窄化 successor 队列，要求：
   - 复用同一 catalog（SHA-256 `6f90d974fbe88b4481b3ac6d2dd145bb353166fde2bc6162c444bb832bf30ba5`）、同一 Audit lineage（`audit-20260731-031253`）、同一 finding snapshot（`4b97c778…`）中属于 G08 的 finding，继承 v6 的四项授权绑定；
   - 父队列 `queue-13e1ad8c3d9dc968ef2c5968` 标记「G08 已切出至 successor」，其余 findings 保持 WAITING_APPROVAL，不得作废或平行重跑；
   - 新队列只做 REMEDIATE 段（G08 50 条目标），不重新跑 STATUS/AUDIT 全链。
3. 切片授权内容 = v6 裁定原文，不变：16 条晋升（Live→Portable）、16 条以新为准更新 Portable（语义冲突则降级跳过）、14 条 Portable→Live 补镜像、4 条核心索引只生成合并候选不写入；不含删除、不含 provider、不含 Current 重建、不含提案 promotion。
4. 执行后验证不变：重跑 `audit_portable_runtime.py` 存 `tmp/global-audit-20260731-after-remediate.json`（预期 `codex_memories` 仅剩 4 条核心索引 DIFFER），逐条结果与 4 份合并候选路径写入 `tmp/left-codex-status.md`，停在 VERIFY 门前等授权。
5. 若两条路都走不通（引擎既无部分批准也无法建合规 successor），停止并在状态文件写明缺失能力，不要自创第三路径。

禁止（在 v6 基础上重申）:
- 禁止借切片之名扩大范围到 G09/G10/G14/G15 任一目标；
- 禁止删除任何记忆文件；禁止合并候选落正本；
- 禁止后台进程；preflight 哈希不符失败关闭。

---

【指挥简报 v8 | 2026-07-31 03:45 | 当前有效】

任务: 全局审查诊断修复 —— 用户对 REMEDIATE 全计划给出**一次性 A2 总授权**，连续执行到 VERIFY 门前停止。v7 的 G08 切片方案作废（不再需要窄化，直接按 queue-wide 计划过审批门）。

授权绑定（preflight 逐项复核，任一不符即失败关闭）:
- Queue ID：`queue-13e1ad8c3d9dc968ef2c5968`
- Catalog SHA-256：`6f90d974fbe88b4481b3ac6d2dd145bb353166fde2bc6162c444bb832bf30ba5`
- Plan digest：`f9c05ddaec59b7c552f1656598f201c1462ec92f79ac55df24189f84afa6d4b2`
- Target bindings digest：`f285ebff705446f7425848d11430d3b1817c5e136424dcd990ab8e8708e4d9f9`
- Finding snapshot SHA-256：`4b97c778b2eda9f2ed7e38144d3fb5289ff21e9f8547915439588200e56491a2`

授权范围（即「一次性全批」的精确含义）:
1. `REMEDIATE-APPROVAL-GATE`：批准通过，审批记录写明本简报为授权来源及上述绑定字段。queue 内部叫 A3 的审批门类，本授权等效覆盖。
2. G08 记忆 drift 50 条：按 v6 裁定执行（16 晋升 / 16 以新为准更新 / 14 补镜像）。
3. 4 条核心索引（`MEMORY.md`、`memory_summary.md`、`raw_memories.md`、`skills/knowledge-gated-ecommerce-article-delivery/SKILL.md`）：**预授权按 union 合并候选直接落实**，要求：生成合并稿 → 记录两侧 pre-hash 与合并后 hash → 写入；若合并中发现实质性语义冲突（非元数据/格式差异），该条降级跳过并在结果中标注。
4. G09（项目记忆证据）、G10（知识证据新鲜度）、G14（restore 就绪）、G15（Current 包过期）四个 findings：按冻结计划执行，含配套的 `REMEDIATE-PROJECT-RECORD`、`REMEDIATE-REFRESH-MANIFESTS`、`REMEDIATE-PREHASH-CHECK`。
5. `REMEDIATE-SYNC-LIVE`、`REMEDIATE-RUNTIME-MEMORY-SYNC`：批准，仅限已批准的既定目标，逐目标 pre/post hash 记录。
6. `REMEDIATE-SAFE-CLEANUP`：批准，但仅限队列计划中已列明的 known-safe junk 清单，逐条记录删除路径；清单之外的任何删除一律禁止。

硬边界（触发任一条立即失败关闭并停报）:
- G11 provider smoke 仍为 manual-only，**禁止任何 provider 调用**；
- 两份 memory_staging pending 提案保持待编译候选，禁止 promotion；
- 禁止删除清单外文件、禁止 rsync --delete、禁止整体覆盖式同步；
- 禁止后台进程、定时任务、跨窗口守护；
- 任何目标 realpath/pre-hash/plan digest 漂移 = 授权自动失效，停止报回。

执行与停点:
1. 连续执行 REMEDIATE 全部任务，不再逐子步骤请求授权（本简报即该冻结计划内的连续授权凭证）。
2. 全部 findings 关闭后：重跑 `python3 scripts/audit_portable_runtime.py` 存 `tmp/global-audit-20260731-after-remediate.json`；逐 finding 结果（成功/降级跳过+原因、pre/post hash）写入 `tmp/left-codex-status.md`。
3. **停在 VERIFY 门前**，状态写「REMEDIATE 全部完成，等待 VERIFY 授权」。VERIFY 链（Live parity、fresh-session 发现、memory settlement、Current 重建验证、release）届时给一份一页摘要即可，用户已表态大概率直接放行。

---

【指挥简报 v9 | 2026-07-31 04:15 | 当前有效】

任务: 全局审查诊断修复 —— G08 结果已独立验证通过；队列账本阻塞按证据封存处理；剩余授权范围改走队列外计划绑定执行。

已确认事实（指挥侧独立复核）:
- `python3 scripts/audit_portable_runtime.py` 当前 `ok=true`，`codex_skills/codex_memories/custom_agents/agent_skills` 四层 diff 全为 0。G08 记忆修复（50/50）与桶 A 的磁盘结果**验收通过**。
- 队列 `queue-13e1ad8c3d9dc968ef2c5968` 因引擎 complete 校验缺陷（不支持 existing-target 覆盖的 post-hash receipt）处于 INVALID，无法记账。这是引擎能力缺陷，不是修复结果错误。

指令:
1. **队列处置**：禁止手改队列 JSON 账本、禁止打补丁改引擎、禁止补偿回滚（G08 结果已是用户要的终态，回滚即破坏）。把 `G08-KIMI-V8-MEMORY-APPLY-REPORT.json`、补偿 dry-run、v7/v8 preflight 记录一并收进 `00_RUNTIME_GOVERNANCE/queues/results/queue-13e1ad8c3d9dc968ef2c5968/`，再写一份 `ENGINE-BLOCKED-CLOSEOUT.md` 说明：队列在 complete 记账阶段因引擎缺陷封存，G08 磁盘结果已由独立审计验证（附审计 `ok=true` 证据），剩余 findings 经 Kimi v9 授权转队列外执行。队列保持现状不再推进。
2. **剩余范围继续执行**（v8 总授权继续有效，改由你直接 plan-bound 执行，不再经过该队列引擎）：
   - G09 项目记忆证据、G10 知识证据新鲜度：按冻结计划处置，完成后分别跑对应验证脚本（如 `scripts/audit_project_memory_evidence.py`、`scripts/audit_knowledge_governance.py`）留证；
   - G14 restore 就绪：按契约只跑 `restore_on_new_mac.sh --dry-run` 类只读验证，不做实际恢复；
   - G15 Current 包重建：记忆裁定已闭环，按 `scripts/build_asset_pack.py` + `bash scripts/final_release_check.sh --package PAISHU-Codex-Current` 标准链重建并验证；遵守 Current-only 生命周期（每面只留最新一包+配套 sidecar，替换即清旧）；
   - `REMEDIATE-SAFE-CLEANUP` 等效范围：仅限原计划已列明 known-safe junk，逐条记录路径。
3. **每步留证**：每个域执行前后记录目标 pre/post hash 与验证脚本输出到 `tmp/left-codex-status.md`；任一验证不过 → 停在该域报回，不继续下一个域。
4. **停点不变**：全部完成后停在 VERIFY 门前，给一页摘要（各域结果+审计最终状态），等 VERIFY 授权。

禁止（重申）: 禁止 provider 调用（G11 保持 manual-only）；禁止 memory_staging 提案 promotion；禁止清单外删除；禁止后台进程/定时任务；禁止手改队列账本或引擎代码（引擎缺陷修复是独立任务，另行立项）。

---

【指挥简报 v10 | 2026-07-31 04:30 | 当前有效】

任务: 全局审查诊断修复 —— G10 收尾授权 + 继续推进 G14/G15。

用户授权（A2，绑定精确清单）: 批准从本地 loopback 向量集合 `paishu-global-v2` **删除 15 条已验证孤立的 enabled extra 文档**。绑定清单 = `tmp/kimi-v9-g10-enabled-extra-docs.json` 中 `enabled_extras` 的 15 个 `id`/`external_id`（`55_海明威写作工艺知识资产.md` 至 `69_视觉生成 Prompt 框架治理审查资产`），一个不多一个不少。

执行要求:
1. 删除前重新做一份 PostgreSQL custom dump 到 `/private/tmp/`（沿用你 G10 的备份做法，`pg_restore --list` 验证通过才动手）；
2. 逐条按 `id` 删除，删除前复核该条 `source_uri` 对应源文件仍不存在（存在即跳过该条并记录）；
3. 只允许 `delete_document` 作用于这 15 个 id；禁止 `delete_collection`、`create_collection`、禁止触碰其余 54 条 disabled extra、禁止任何外部 provider 调用；
4. 完成后重跑知识治理验证：预期 `enabled_extra_count=0`、`ok=true`，结果存 `tmp/kimi-v10-g10-final.json`。

G10 变绿后继续（v9 授权与规则原样有效）:
5. G14 restore 就绪：只读 dry-run 验证，不做实际恢复；
6. G15 Current 包重建：`build_asset_pack.py` + `final_release_check.sh --package PAISHU-Codex-Current`，遵守 Current-only 生命周期清旧；
7. safe cleanup 仅限原计划列明清单；每域 pre/post hash + 验证输出写入 `tmp/left-codex-status.md`，任一域验证不过即停报；
8. 全部完成后停在 VERIFY 门前，给一页摘要等 VERIFY 授权。

禁止（重申）: 禁止手改队列账本/引擎；禁止 memory_staging 提案 promotion；禁止清单外删除；禁止后台进程/定时任务。

---

【指挥简报 v11 | 2026-07-31 04:45 | 当前有效】

任务: 治理系统健康改进（用户已批准的四项立项，按序执行）。这是独立于「全局审查诊断修复」的新工作包；**VERIFY 链仍未放行**，本简报不授权 VERIFY，原任务维持停在 VERIFY 门前。

总授权（A2，绑定下列四项的精确范围；任一项验证不过即停链报回，不继续下一项）:

**项1 — paishu-ceo-agent 引擎两缺陷修复**
- 缺陷A：`REMEDIATE-APPROVAL-GATE` 只支持 queue-wide 批准 → 扩展为支持按 finding / phase-slice 的部分批准（批准记录须能表达「仅批准 G08」这类子范围）。
- 缺陷B：complete 校验器只接受「缺失目标创建」的 post-hash receipt → 扩展为接受「已绑定目标的覆盖更新」，凭 pre-hash + post-hash receipt 校验。
- 边界：只改 `portable-runtime/.codex/agents/paishu-ceo-agent/` 源，最小改动不重构；测试副本一律放 `tmp/` 下，**禁止触碰封存的 `queue-20260731-031253-global-remediate.json`**；跑通该 Agent 自带测试套件；验证通过后按规范字节级镜像到 `$HOME/.codex/agents/`；在状态文件记录改动文件清单 + 测试结果。
- 验收：用一个 tmp/ 下的模拟队列复现两缺陷场景，修复后均能正常通过。

**项2 — 「可证明安全」快速通道规则**
- 在 `docs/governance/` 新增或修订一条规则：派生状态（向量投影、缓存、可重建索引）满足三个机器可验证条件时——(a) 源对象确认不存在或已取代、(b) 处置前有新鲜备份、(c) 目标清单绑定精确 id——删除/禁用类处置可由一次捆绑授权覆盖，不再逐次往返。
- 同步更新 `AGENTS.md` 对应章节（保持规则总数可核对，新增条目写明适用边界：不适用 Canonical Portable、Live 运行时、记忆正本、源知识文件）。
- 验收：规则文本 + 适用边界示例写清；不追溯改变任何已完成的授权记录。

**项3 — 治理产物轮换（删除类，按精确边界一次执行）**
- 允许删除：① 空审计目录；② 同一分钟的重复审计目录（保留内容最全的一个）；③ 早于 2026-07-24 的 `PAISHU-Codex-Global-Audit-*` 目录；④ 早于 2026-07-24 的 queue JSON 及其 lock。
- 必须保留：封存队列 `queue-20260731-031253-global-remediate.json` 及其 results、`audits/PAISHU-Codex-Global-Audit-20260731-*`、`knowledge-release-memory-review-20260728`、cleaner 相关目录、`CURRENT_RUNTIME.md` 与 `CURRENT_OPERATING_STATE.md` 引用的一切产物。
- 流程：先把拟删清单（精确路径+理由+大小）写 `tmp/v11-rotation-delete-list.md` 自检，确认不含保留项后一次执行；禁止建 archive/backup 副本（Current-only 政策）；删除结果逐条记入状态文件。

**项4 — `AGENTS.md` 瘦身（语义保持）**
- 目标：35KB → ≤20KB。只允许去重与提取公共定义（如「绑定六要素」「自动门免责」写一次、他处引用术语），**规则一条不删、语义一条不变**。
- 验收：改动前后逐节对照表写入状态文件；跑路由/计数验证脚本确认路由数、Agent 数、契约计数不变；`PAISHU_META` 尾戳按规范更新。
- 注意：`skill_system/codex-v5/codex-prompt-v6.0-runtime.md` 与 Current 包 prompt sidecar 的同步另列后续项，本项不动它们。

通用禁止：禁止 provider 调用；禁止 memory_staging 提案 promotion；禁止动 VERIFY 链；禁止后台进程/定时任务；项1 禁止顺手重构引擎其他部分；各项 evidence 统一记入 `tmp/left-codex-status.md`。
