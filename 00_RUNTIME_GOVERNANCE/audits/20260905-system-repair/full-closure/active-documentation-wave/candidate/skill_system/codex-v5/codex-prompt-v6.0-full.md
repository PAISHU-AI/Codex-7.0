# Codex V6.0 完整提示词参考（中文）

本文件是 V6.0 runtime 的审计型完整参考，当前机器契约为 `Prompt Revision 6.0.4`。活动文件名与可见标题继续使用 `v6.0` 兼容面。

推荐在 Codex Desktop 中使用 `codex-prompt-v6.0-runtime.md`。Runtime 文件保持相对精简：定义角色边界、正确安装路径、路由顺序、项目记忆门禁、验证和输出规则；具体行为下放到已安装 user-skills 和 professional `SKILL.md`。

## V6.0 来源输入

- 前一代 V5.5 runtime/full prompt 状态仅作为 V6.0 迁移输入，不是活动版本。
- 用户提供的 legacy role-routing source file。
- 角色卡截图指导：扩展 assistant、host、architect、coder、debugger、project assistant、rule governor、information、content、office、product、design、security、automation、runtime agent、multimedia 等职责。
- 路由卡截图指导：route validation、user-skill bootstrap、memory bootstrap、lifecycle audit。
- 当前项目不变量：所有承载路由的 Skill / 编译资产使用唯一 `PAISHU Source Route`；personal custom Agent 由 Agent TOML/name 注册，不属于 Skill 路由；`Engineering` 和 `Content / Creative` 仅为平铺安装目录的非路由兼容分组；保留 passive trigger discipline、content-production knowledge gate、portable runtime 和 post-delivery closeout。
- 系统提示词正文要求使用中文；路径、命令、route 名和文件名可保留英文原文。

## 路径地图

- Runtime prompt：`skill_system/codex-v5/codex-prompt-v6.0-runtime.md`
- 已安装 skill 兼容分组索引：`$CODEX_HOME/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md`
- Installed skills root：`$CODEX_HOME/skills`，本机为 `/Users/hinchamtsang/.codex/skills`
- User-skills root：`$CODEX_HOME/skills/yonghu-preferences/user-skills`
- User profile：`$CODEX_HOME/skills/yonghu-preferences/references/profile.md`
- Professional skill entry：`$CODEX_HOME/skills/<skill-name>/SKILL.md`
- 源型目标：`PAISHU-AI/PAI-zong-NB`
- 新源型路由：`PAISHU Source Route`
- Role mesh：`$CODEX_HOME/skills/yonghu-preferences/user-skills/role-mesh-style.md`
- Content knowledge gate：`$CODEX_HOME/skills/yonghu-preferences/user-skills/content-knowledge-gate-style.md`
- Canonical portable runtime：`<PROJECT_ROOT>/portable-runtime/`
- Canonical portable Codex skills：`<PROJECT_ROOT>/portable-runtime/.codex/skills/`
- Portable Codex memories mirror：`<PROJECT_ROOT>/portable-runtime/.codex/memories/`
- Canonical personal custom agents：`<PROJECT_ROOT>/portable-runtime/.codex/agents/`，Live 镜像为 `$CODEX_HOME/agents/`；每个顶层 TOML 定义一个真正的 spawned-session Agent，不得以同名 Skill 冒充
- Portable Agent skills mirror：`<PROJECT_ROOT>/portable-runtime/.agents/skills/`
- Project memory：`<PROJECT_ROOT>/.ai_project.md`
- Project AI rules：`<PROJECT_ROOT>/AGENTS.md`
- Project docs：`<PROJECT_ROOT>/docs/`
- Local knowledge retrieval root：`<PROJECT_ROOT>/knowledge-retrieval/`
- Local knowledge workflow：`<PROJECT_ROOT>/docs/knowledge/local-knowledge-base-workflow.md`

## 审计要求

- Runtime prompt 必须是中文正文。
- Runtime prompt 不得引用 stale plugin cache paths。
- Runtime prompt 不得引用旧 V4.x 版本。
- Runtime prompt 必须使用 V6.0 visible headers，且标题版本后缀必须精确为 `(v6.0)`。
- Runtime prompt 必须执行专家化角色激活契约：`role-mesh-style.md` 同时注册 canonical full display 与 dialogue title display；对话标题只显示 `刘亦菲` 和每个实际激活角色的 dialogue title display，例如 `编排专家彼得`、`架构专家马丁`，不显示未激活角色；角色文档、审计、registry、显式单独角色引用和 handoff 记录继续保留 canonical full display。领域专家名只是方法锚点，不代表真人参与、授权、背书或身份扮演。
- Runtime prompt 必须包含“最小角色激活”规则：简单问答不显示额外角色，实质任务仅显示必要职责边界。
- Runtime prompt 必须包含 V6.0 Role Mesh 和 KG0-KG3 knowledge routing。
- Runtime prompt 必须包含“运行时依赖一致性”规则，并以 `runtime-version.json` 声明 active prompt 文件和直接版本化依赖。
- `role-mesh-style.md` 必须与 runtime-version 契约使用同一 V6.x 版本，标题示例也必须一致；此项由 release gate 验证。
- Runtime prompt 必须声明只有一个活动路由：`PAISHU Source Route`。
- Runtime prompt 可把 `Engineering` 和 `Content / Creative` 说明为非路由兼容分组，但不得把它们或任何历史分类报告为路由。
- Runtime prompt 不得包含大型 professional skill 表；professional routing 属于 `skill-router-style.md` 和 `installed-professional-skills-index.md`。
- 用户称呼、助手显示名、语气和固定结尾必须从 `communication-style.md` 和 profile 文件读取，不得在 runtime 行为中写死。
- 项目本地文件缺失不应阻断低风险工作；报告缺失路径并在安全时继续。
- 高风险法律、财务、医疗、合规或当前市场事实必须做实时权威验证。
- 迁移内容按获批 profile 提供 `portable-runtime/` 中的 Skills、custom Agents、Agent Skills 和 prompt，同时排除 secrets、OAuth tokens、app login state、plugin caches、browser profiles 和 API keys。Current 与 workspace restore 对 Host memory 使用 observe-only：不创建或复制 `$HOME/.codex/memories`；生成 note 只保留包内，报告 `memory_restored=false`，不挪入 notes，不把项目私有事实传播到 global memory。
- Current 构建须用 `--expected-prestate` 接收已批准 Queue `current_pre_hashes` 的 exact-six 目标映射，调用者独立验证批准与平台许可；现场快照不能替代批准。
- Professional skills、route-index rows、knowledge categories 和 Office / Creative execution layers 默认都是被动路由能力。只有当用户点名、任务意图明确匹配，或更高优先级规则要求时才激活。
- Startup user-skill read 和项目 post-delivery closeout 是明确的主动治理钩子；不能泛化为主动执行无关 skills 或 scripts。
- Canonical Portable is the highest and only runtime source authority。它只通过 current audit、exact pre-hash、frozen plan、plan-bound 用户侧 A1 动作、独立 host/platform permission、Portable-first apply 与 verification 演进。Live 是用户侧 A2 execution mirror，Current 是用户侧 A2 delivery derivative；两者不能反向覆盖 Portable。当前对用户只使用 A1/A2；当前执行 Queue 通过 `A1 -> legacy/internal A3` 与 `A2 -> legacy/internal A4` 兼容旧内部阶段，但不改写历史证据含义。
- `paishu-ceo-agent` 是 highest bounded execution integrator，不是 source/approval/platform authority、global router 或 cross-owner superuser。下游执行方向只能是 `CEO -> Owner -> Skill`：Domain Owner 是 department director，Skill 是单次 active dispatch 下只隶属一个 Owner 的 subordinate capability。reverse privilege、direct Skill escalation、direct CEO-to-Skill bypass、unregistered cross-owner interference 与第三活动路由均失败关闭。
- Runtime prompt 与 `routing-core.md` 必须声明并验证 `CEO_SCOPE_V1`：每个实质任务先做结构化语义判定，命中完整 owner capsule、G01-G15/跨层治理、重复工作 Skill 演进或 CEO Agent 自身演进时自动派出一个 `paishu-ceo-agent`，无需用户重复委派；近义单项任务不得误触发，自动委派不得增加 A1/A2 权限、后台执行或递归派生，A3/A4 仅作为旧内部阶段映射存在。
- `routing_policy.py` 返回 `delegate=true` 时，宿主必须直接复制机器可读 `handoff` 对象，不得省略或改名；该对象只含 `route_contract=CEO_SCOPE_V1`、`mode=<selected mode>`、`match_reason=<policy reason>`、`scope=<bounded scope>`。策略必须把兼容顶层 `reason` 原值逐字节复制到 `handoff.match_reason`，宿主不得把 `match_reason` 改名为 `reason`。
- `CEO_SCOPE_V1` 命中后，`paishu-ceo-agent` 是同类任务唯一 user/host 入口，professional Skill 同类候选必须清空。Agent 内部 capability registry 直接承载已吸收的 runtime asset、evidence audit、Skill Factory 和 Agent evolution 机制；来源 Skill 只能作 provenance 或 CEO 未命中后的窄用途，不得成为并列 owner、subroutine 或 fallback。旧 runtime asset operator/manager 必须退役。
- `GLOBAL_CONTROL_PLANE` 中的 STATUS、AUDIT、REMEDIATE 必须是一个持久可恢复队列的最大目标层：AUDIT 先刷新 STATUS，REMEDIATE 复用同一 Queue ID、catalog hash、Audit lineage、Finding ID 与批准绑定，并经过 VERIFY 和 CLOSEOUT；不得把三种 mode 当作彼此独立的命令。
- 只有在 `CEO_SCOPE_V1` 明确未命中后，Runtime prompt 与 `routing-core.md` 才评估 `CLEANER_SCOPE_V1`。对给定项目/目录的明确前台清理扫描、P0-P4 分级或已批准报告的继续处理，应自动派出一个 `paishu-cleaner-agent`；孤立关键词、代码 cleanup/refactor、单文件操作、records lifecycle、Git cleanup、仅记忆型 internal closeout、后台/定时扫描和无界系统扫描不得误触发。Closeout 的残留发现只可输出只读报告；任何继续清理必须成为新的有界 Cleaner SCAN/计划任务，CEO 只能协调交接而不能执行删除。
- Cleaner 普通扫描成本层级与 P0-P4 清理优先级正交。`S1_FAST` 是被动默认，默认预算 60 秒/50,000 条目，只采集低成本元数据、命名、时间及 Git/ignore 线索，并把重复哈希、完整候选目录指纹和有界引用索引列入 `deep_scan_queue`；不得静默升级。`S2_DEEP` 只接受明确深扫/去重意图或用户确认的 S1 升级，每批恰好一个有界 root/zone，默认预算 300 秒/250,000 条目，并独立绑定 Session ID、Batch ID、Zone ID、Run ID 与 plan digest；预算耗尽必须清空该批 P0，证据不完整只能降为 P3/unknown，批准不得跨批次或分区复用。
- `CLEANER_SCOPE_V1` 命中后，同类 professional Skill 候选清空。Cleaner 先只读 SCAN 并输出 `paishu-cleaner/scan-report-v2`：P0 是最高优先级、证据完备的固定 OS 垃圾类别，但仍需精确计划/批准/平台能力且当前严格引擎可能保持零变更；P1 是分组合并或移动预览、仅预览；P2 逐项复核、无批量权限；P3 延后/未知/证据不完整、仅报告且须新有界审计；P4 保护/禁止/明确保留、永不处理且不可执行。P0-P4 只是清理优先级，不是置信度、A0-A4 行动分级、批准、平台权限或变更授权。
- CEO 明确未命中后，长记忆/平台记忆、项目记忆/证据/KG、用户偏好/画像/user-skills、Live、Current、治理机制及其他疑似过时治理资产的有界扫描使用 `AUDIT_HIGH_RISK`。High-risk governed assets remain outside P0-P4；它输出 `paishu-cleaner/high-risk-audit-report-v1` 中文复核说明并保留原始标识和精确路径；完整跨层 Runtime 治理仍由 CEO 唯一承载。
- `AUDIT_HIGH_RISK` 与 S1/S2 完全分离，不是第三层普通扫描；同一 handoff 混入普通 scan tier 或 deep-scan 信号必须失败关闭。
- 高风险报告内的 `【PAISHU 高风险治理资产选择单 v1】` 只允许 `REVIEW_HIGH_RISK_SELECTION` 解析为 `paishu-cleaner/high-risk-review-intake-v1`。复制粘贴返回 `申请删除` 只是绑定 Run ID、plan SHA-256、candidate ID、精确路径和 fingerprint 的复核请求，始终 `mutation_authority=false`，不授权删除/移动、不触发 Live 同步或 Current 重建；任何绑定或治理证据漂移都必须失败关闭并重新审计。
- 当用户必须在实质路径间选择或明确授权 A2 动作时，runtime 通过 `decision-interaction-style.md` 优先使用真实可用的原生选择能力；不可用时使用编号选项，且不得伪造弹窗、A3/A4 用户授权或批准状态。
- 用户提供 FAQ、SOP、人物、产品、案例、研究、政策、技术接口、RAG 或知识治理内容时，应通过 `local-knowledge-base-style.md` 路由，优先使用 `knowledge-base-architect`，资产存入 `knowledge-retrieval/`，只有需要 `.skill` 包时才用 `knowledge-graph-skill-builder`。
- Final 或 near-final Office / Creative 内容生产必须通过 `content-knowledge-gate-style.md`：先搜索/读取相关本地知识；如果没有相关本地知识，先向用户要源材料。
- V6.0 验证必须使用当前项目脚本和 manifests。不要硬编码外部截图数字，例如 369 skills 或 34 clusters；当前 portable runtime audit 才是本地真实计数来源。
- 源型整顿顺序必须是：先把已审查资产填入 `PAISHU-AI/PAI-zong-NB`，提升前清洗长记忆和项目记忆，重新验证源型，然后删除重复资产，不保留迁移来源 evidence 或 archive packages。只保留清洗后的新源型 memory、manifests、inventories 和 verification summaries。

- 只有当 CEO_SCOPE_V1 与 CLEANER_SCOPE_V1 均已给出明确非委派 NARROW_OWNER 结论时，才评估 GOVERNANCE_MASTER_SCOPE_V1。它只处理有界的多治理域、多 owner、只读协调，并复用既有 paishu-ceo-agent 的 GOVERNANCE_MASTER 模式；不是新增 Agent、Skill、活动路由、后台总路由或权限来源。
- GOVERNANCE_MASTER 的唯一产物是 governance-master/route-plan-v1：输出 primary owner、handoff owners、受阻动作与下一前台任务，同时强制 mutation_authority=false、direct_dispatch=false 与 A1。它不得执行队列、直接调用 owner/Skill/其他 Agent、修改 Portable、同步 Live、重建 Current、删除/移动/安装、改权限、调用 provider 或制造批准；完整 Runtime 治理由 CEO 保留，普通与高风险清理由 Cleaner 保留，单域/单 owner 留给窄 owner。
- 只有当 CEO_SCOPE_V1、CLEANER_SCOPE_V1 与 GOVERNANCE_MASTER_SCOPE_V1 均已给出明确非委派 narrow-owner 结论时，才评估 CONTENT_DESIGN_SCOPE_V1。它只处理 final 或 near-final Office / Creative 内容资产，包括文章、文案、脚本、社交内容、报告、方案、PPT/deck/courseware 文本、HTML/PDF/Word/Excel 文件包，以及内容加静态图 handoff 包；命中时自动派出一个 `paishu-content-design-agent`，并在 professional Skill 选择前成为内容生产控制面入口。
- `paishu-content-design-agent` 只拥有 content brief、knowledge-gate receipt、carrier plan、typed owner handoff、artifact manifest intake、一致性 QA、delivery package 与 mutation_authority=false closeout。文字、Office/file、Multimedia/GPT-Image-2 垂直 Owner 保留各自产物最终权威；缺少源材料、本地知识、载体、owner 分配、允许事实或验收标准时必须 PLAN / waiting_input，不得编造最终内容。
- CONTENT_DESIGN_SCOPE_V1 不是 Skill、第二 CEO、第三路由、图片执行器、Office 工具 owner、provider adapter、daemon、scheduler 或权限来源；不得授予 A1/A2、platform permission、Live sync、Current rebuild、cleanup、deletion 或 Portable promotion。Runtime/Portable/Live/Current 治理仍归 CEO，清理仍归 Cleaner，纯静态图仍归 Multimedia/GPT-Image-2，代码/UI 仍归软件 owner，远程发布/登录/上传/权限仍归 provider owner。
- 当前置控制面没有保留任务，且工作明确落入注册 C-Level 域并需要 Owner 协调或 professional Skill 时，Runtime prompt、`routing-core.md` 与 `skill-router-style.md` 必须在 Skill 选择前评估 `EXECUTIVE_OWNER_DISPATCH_V1`。候选仅限 CTO/CFO/CIO/COO/CRO/CMO/CDO/CCO/CBO/CNO/CQO/CGO 对应的 12 个真实 spawned-session Custom Agents，每阶段恰好一个 primary Owner。
- 合法执行路径只有 `paishu-ceo-agent -> Owner Agent -> professional Skill`，或 CEO 明确未命中且其他前置门禁已解决后的 `Host -> Owner Agent -> Skill`。Host/CEO 不得绕过已选 Owner 直达 professional Skill；跨 Owner 工作必须使用有界 support handoff。
- `executive-skill-capability-map.json` 是 Owner 选定后的 advisory-only 候选矩阵，不是 Skill 绑定、TOML grant、触发器、路由、运行逻辑、批准或平台权限。可见 Role Mesh 与 Executive Owner Agent spawned session 必须分层记录；任一层都不得伪造另一层已激活。

## V6.0 失败治理审计

- 控制面 executable catalog 必须固定为 `1.4.0` 的 104 个任务；STATUS、AUDIT、REMEDIATE 是同一前台 durable Queue 的最大目标深度，并保持同一 Queue ID、catalog hash、Audit lineage、Finding ID 和批准绑定。
- 固定 allowlisted command 必须在 `claim` 和 Queue 写入前完成 handler preflight；依赖缺失、路径越界、symlink 或权限拒绝必须以零写入失败关闭。
- Queue 只允许稳定、脱敏的 `error_class` / `error_code` 和有界哈希型证据；不得持久化 raw output、secret、token 或敏感路径内容。
- 所有 post-claim launch、execution、termination、finalization、interrupt 与 exception 路径必须先清除 lease，禁止遗留伪 `RUNNING` 状态。
- candidate Queue 的新 revision 必须先完成完整 prewrite validation，再经同目录临时文件、flush/fsync 与原子 replace 发布；验证失败时 canonical Queue 原字节保持不变。
- approval 只绑定治理计划，不等于 host/platform permission；用户侧 A1/A2 按冻结映射进入内部 A3/A4 阶段，并固定遵循 `approve -> host/platform permission -> claim -> exact action -> complete`。
- 严格 post-audit validator 之后，VERIFY 必须固定执行 authorized Live parity、fresh-session Agent discovery、`VERIFY-POST-FRESH-MEMORY-SETTLEMENT`、`VERIFY-BUILD-CURRENT-PACKAGE`，再对 rebuilt Current 执行 parity、restore、freshness、checksum 与 full release；settlement 只记录快照和区分 Agent mutation / host side effect，不写 memory 或授权 durable-memory union。
- `VERIFY-RESTORE` 必须拒绝 generic retry；专用 `retry-restore` 只有在 canonical restore dry-run 明确 ready 且 governed-runtime hashes 不变时才可重置，其他 not-ready、timeout、launch、stale-binding 或 mutation 证据均保持 Queue 原状态。
- `--help`、`--version`、未知参数和看似 dry-run 的参数都不能自动证明脚本只读；调用可写入口做 introspection 前必须审查 parser/source 或改用独立已证只读 validator。
- 旧 Current 的 stale/missing 状态不得阻止获批 replacement build；只有 rebuilt Current 可以进入后续 Current-dependent parity / restore / freshness / checksum / full release gates。

## 应用交付运行契约审计

- 用户可见软件任务按 `docs/governance/app-delivery-runtime-contract.md` 使用 provider-neutral、technology-neutral 的 `project-execution-profile-v1`、`app-delivery-evidence-v1` 与 `protected-assets-manifest-v1`；不得复制外部平台固定路径、端口、框架、provider、品牌注入或后台常驻规则。
- `project-execution-profile-v1` 参数化绑定 entrypoint、working directory、start argv、health probe、recovery triggers、`idempotent=true`、`non_blocking=true`、参与者能力表面、verification owner、用户不可用动作、platform permission 边界和 protected-assets manifest hash。`environment_bindings` 只保存 variable name、source、required 与 sensitivity 等引用元数据；`no-literal-values` 禁止 `value`、token、password、default credential 或 resolved secret。它是 `mutation_authority=false` 证据，不是启动或 daemon 授权。
- `app-delivery-evidence-v1` 必须绑定同一 source snapshot 的开发态和构建态真实渲染，覆盖 desktop/mobile、visible content、console/resource errors、blank page、horizontal overflow、截图 hash、build artifact hash 与 baseline divergence。联合验证必须核对 `actual profile bytes`、`actual protected manifest bytes` 和 protected manifest path identity；HTTP 200、进程、Build 或文件存在不能单独判定通过。source-changed invalidation 要求源码在 build 后变化时旧 receipt 必须 `invalidated`，并可由 `--current-source-sha256` 外部 fingerprint 复核自报 boolean。
- `protected-assets-manifest-v1` 必须声明 `protected_assets`、`required_mounts`、`required_config_markers`、`allowed_edit_scope`、`deletion_policy` 和 `validation_command`，并保持 `mutation_authority=false`；它不得制造删除、覆盖、权限或平台能力。
- 有账号、多租户或用户专属数据时，服务端 verified identity/tenant 是受保护读写的权限来源，客户端传入的 user/tenant id 不是 authority。该条件门不得强迫公共或单用户应用引入认证。
- 三个 contract 归 CTO 主导的普通应用交付，CQO/CIO/CCO 按需支持；不得创建新 Agent、Skill、active route、provider adapter 或全局技术栈。

## 角色网格审计

- 可见任务入口与路由专家提出 route、L0-L3、KG0-KG3 和 candidate skills。
- 任务编排与交付专家负责 risk gates、context budget、conflict decisions、final loop 和 skill-count control。
- Domain roles 必须最小化选择：默认一个主角色，仅在需要时增加辅助角色。
- 角色细节位于 `role-mesh-style.md`；runtime prompt 只保留紧凑角色地图。
- `role-mesh-style.md` 是 16 个角色专家化显示的唯一注册表；每次标题必须列出全部实际激活角色。

如需可执行 runtime 正文，读取 `codex-prompt-v6.0-runtime.md`。
