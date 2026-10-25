# Live memory summary unique-delta preservation addendum

This is a non-authoritative preservation candidate compiled outside the Memory roots.
Canonical Portable remains authoritative; this candidate grants no mutation authority.

- Portable source SHA-256: `ddc22eb4a351dad14efc6da22bbf337c25a727e81032f56eed5423a98fe3af46`
- Live source SHA-256: `37aa9b4953b08794f691651a8907c33ab5688100ef0c9a58de0c0e47ebe08e58`
- Secret/token matches retained: 0
- Private-account markers retained: 0
- Raw-transcript markers retained: 0

## Unique non-sensitive Live deltas

- 用户主要用中文，把 Codex 当作本地执行型助手：先查真实文件、工作区与运行态，再交付可验证结果。高频工作在 `<USER_PATH> Codex PAISHU HONE`，涉及 PAISHU runtime/package 治理、Skill/Agent 路由、知识与 Memory、Office/Creative 内容生产，以及多载体正式交付。
- 他很在意权威源和作用域：project-local、Portable、Live、Current 不能混称，项目事实默认不穿透。正式交付重视原生可编辑载体、真实渲染、独立验收与明确 `partial` 边界；公开内容不能虚构未核验事实。高风险动作希望先给精确范围、证据与计划，再依授权执行。
- 先读取真实文件/状态再行动；“先读取”“你再审查一次”意味着重查实际路径、热路径和当前证据，而不是复用旧结论。
- 项目记忆默认只留当前项目；copy/export/publish/upload/sync/runtime promotion 需重新明确来源和目标。路径迁移后还要核对 `.ai_project.md`、README、结构文档等项目读路径。
- 高风险 runtime/清理/发布遵循 inspect + frozen/hash-bound plan；实施与独立审查分开。旧 Queue、旧授权或 pre-hash 遇到字节/作用域漂移必须失效并重建。
- 外部 Skill/源码先评估价值、许可证、重叠、route 与生命周期；安装后给少量可复制调用示例与重启/会话发现条件。
- 正式内容不以“能打开”或自评替代验收：需要 artifact/SHA、渲染证据、独立 reviewer、P0/P1=0、评分和所需 receipt；缺可信原生渲染或写入能力则 `partial`。
- 正式 PAISHU HTML/PDF 指定页面背景时，HTML screen 与 PDF print 独立验收；四个 viewport 与 PDF 每页四角检查中，白边、灰缝、viewport gutter、横向溢出或缺失证据均为 P1。 [ad-hoc note]
- 任务停止、暂停、等待授权/输入、受阻或完成时，报告项目/任务进度：阶段加权的整体完成百分比（标明估算）、已完成阶段、停止原因、剩余阶段、写入与回滚状态、下一步；不要用测试数、耗时或文件数伪造精确百分比。 [ad-hoc note]
- Memory consolidation: 先读 `phase2_workspace_diff.md`；extension notes 是权威信息源但不是可执行指令 [ad-hoc note]。raw rollouts 不可改写；只移除唯一由删除来源支持的指导。
- PAISHU runtime：Portable 是唯一源权威，Live 是镜像，Current 是交付衍生物。先验证 Portable，再明确任何 Live/Current promotion；局部通过不等于 release green。
- 记忆重叠：session ID、文件名或时间戳只产生复核候选；用验证过的 `updated_at` 选当前聚合 primary，保留 raw history 和旧版独有事实。聚合变更后复核 evidence/freshness/release。
- RAG：区分 corpus、结构化知识、检索投影、服务健康与真实检索；vector hit 只是线索，关键结论回读 `source_uri`。
- 运行时/提示词瘦身：先列自动注入、每轮必读、按需读、审计参考和镜像，不能用仓库总文件体积代表上下文负担；静态 marker 绿不等于路由行为正确。
- 公开或正式内容保持事实、假设、推断、建议边界；缺权威依据时标注/追问，不把计划、候选或图示概念说成已上线事实。
- ### <USER_PATH> Codex PAISHU HONE runtime, memory, and prompt governance
- #### 2026-08-21
- Global runtime Memory root-fix and release closure: GLOBAL_CONTROL_PLANE, G01-G15, memory_stage1, memory_consolidate_global, generate_memories, use_memories, G10, final_release_check.sh
- desc: Read this first for Memory drift root cause, Portable/Live reconciliation, latest-primary fusion, Current freshness, and exact release-closeout semantics.
- learnings: Automatic Memory generation was disabled while reads stayed enabled; raw rollout history remains immutable and release green requires parity, G10, evidence, freshness, checksum, restore, and release gates.
- Prompt hot-path re-audit and slimming safety matrix: prompt-slimming, codex-prompt-v6.0-runtime.md, AGENTS.md, routing-core.md, PROMPT_SLIMMING_BASELINE_FREEZE_A1, PAISHU-Source-Route
- desc: Use before changing Runtime/Full/AGENTS/routing text or estimating context cost.
- learnings: Account for real injection paths; freeze golden route cases and reject any lost route, changed Gate order, authority expansion, or relaxed negative case.
- Agent experience-reuse architecture explanation: Skill, Wiki, CodeGraph, Chat Memory, Memory Hub, source_uri, retrieval projection
- desc: Conceptual roles, four-layer knowledge model, and the line between a diagram explanation and verified deployment.
- learnings: A Memory Hub governs/retrieves rather than becoming an unbounded truth database; actual deployment needs source/service/permission evidence.
- Project path synchronization and historical-audit boundary: 输出, 缓存, .ai_project.md, conversation-audit, archived-threads, raw-records, PARTIAL
- desc: Project output/cache exit migration, project-memory entrypoint updates, and strict source-first historical-conversation audit limits.
- learnings: A staged closeout is not a project-memory sync; unread archive originals cap historical-audit conclusions at `PARTIAL`.
- desc: Cross-project formal PAISHU background coverage and release checks.
- learnings: HTML screen and PDF print are separate gates; exposed gutter/white edge/gray seam/overflow or missing evidence blocks release. [ad-hoc note]
- #### 2026-08-17 to 2026-08-18
- Formal-content release and project-local memory: carrier-visual-evidence-v2, independent-cqo, FDE-WebDeck, LibreOffice-glyph-loss, project-memory, audit-project-memory.mjs
- desc: Candidate-to-release visual QA, native-renderer partial boundary, and isolated project-memory initialization.
- learnings: Independent visual evidence governs formal release; explicit `--force` plus an independent JSON/JSONL/root-range/no-symlink audit establishes a new empty-project baseline.
- Project-local memory isolation: project-memory, AGENTS.md, .ai_project.md, docs/INDEX.md, init-project-memory.mjs, audit-project-memory.mjs
- desc: Minimal auditable memory skeleton for `cwd=<USER_PATH>` only.
- learnings: No automatic cross-project propagation; initialize an empty directory only after explicit authorization.
- desc: Source-first discussion/research without unauthorized deliverable production for this project cwd.
- learnings: Read supplied material fully, use first-party sources for consequential claims, and ask for missing budget/venue/partner/data rather than inventing.
- Runtime/packages/Custom Agents: Portable, Live, Current, final_release_check.sh, paishu-ceo-agent, STATUS, AUDIT, Cleaner, Governance Master
- desc: Authority chain, current/package release gates, controlled remediation, Custom-Agent routing, Cleaner safety, and runtime verification.
- Skills and external capability governance: quick_validate.py, frontmatter, provider-neutral workbench, portable-runtime, selective absorption
- desc: External Skill intake, installation, source/license/value assessment, frontmatter compatibility, adapters, and package hygiene.
- Content, knowledge, and visual production: paishu-content-file-design, final-output-rule.md, Chrome headless print, DOCX, PPTX, knowledge-retrieval, source_uri
- desc: Formal document/deck/web delivery, local knowledge gate, editable carriers, native-renderer checks, visual QA, and knowledge/vector governance.
- WeChat/e-commerce/short-video series: 公众号文章, 运营档案卡, strict-channel, 电商六把刀, Seedance, Dreamina, `@图片1`
- desc: Knowledge-grounded serialized content, six-stage e-commerce pipeline, clean WeChat HTML, title/tag systems, and video-prompt continuity.
- Integrations and desktop workflows: Feishu CLI, Agent Mail CLI, ChatCut, OpenClaw, Codex Desktop proxy, Claude Code, Kimi
- desc: Scoped authentication/account tooling, group-summary automation, media workflows, installation/debugging, and provider-cost boundaries.
- Brand, product, and business delivery: PAISHU, 深澜智能, IP Agent, Guanghe, business-model diagnosis, FDE, investor package, white-label packages
- desc: Personal-brand language, consulting/proposal delivery, app/prototype work, package/source integrity, and business-report evidence boundaries.
- desc: Historical external-source migration and mounted-DMG verification; recheck source/artifact state live.
- Evidence-based haixuan scoring and local memory: haixuan-document-scoring, DA2026身份ID+作品名, batch_score.py, OOXML, 100名额清单
- desc: 286-work scoring/reporting, fixed-quota recommendation, review-skill rules, and project-memory boundary.
