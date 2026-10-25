v1

## User Profile

用户主要用中文，把 Codex 当作本地执行型助手：先查真实文件、工作区与运行态，再交付可验证结果。高频工作在 `/Users/hinchamtsang/GPT Codex PAISHU HONE`，涉及 PAISHU runtime/package 治理、Skill/Agent 路由、知识与 Memory、Office/Creative 内容生产，以及多载体正式交付。

他很在意权威源和作用域：project-local、Portable、Live、Current 不能混称，项目事实默认不穿透。正式交付重视原生可编辑载体、真实渲染、独立验收与明确 `partial` 边界；公开内容不能虚构未核验事实。高风险动作希望先给精确范围、证据与计划，再依授权执行。

## User preferences

- 先读取真实文件/状态再行动；“先读取”“你再审查一次”意味着重查实际路径、热路径和当前证据，而不是复用旧结论。
- 用户要“提示词 / 一键复制版本”时，只给一个完整可复制代码块；若说“不用部署/不用做其他的”，停止额外文件、配置、自动化和记忆写入。
- 项目记忆默认只留当前项目；copy/export/publish/upload/sync/runtime promotion 需重新明确来源和目标。路径迁移后还要核对 `.ai_project.md`、README、结构文档等项目读路径。
- 高风险 runtime/清理/发布遵循 inspect + frozen/hash-bound plan；实施与独立审查分开。旧 Queue、旧授权或 pre-hash 遇到字节/作用域漂移必须失效并重建。
- 外部 Skill/源码先评估价值、许可证、重叠、route 与生命周期；安装后给少量可复制调用示例与重启/会话发现条件。
- 正式内容不以“能打开”或自评替代验收：需要 artifact/SHA、渲染证据、独立 reviewer、P0/P1=0、评分和所需 receipt；缺可信原生渲染或写入能力则 `partial`。
- Office / Creative 先检索本地知识与 project rules；锁定标题/正文时只改视觉实现。正式 PDF 保留 HTML 设计源，用本机 Chrome print；DOCX/PPTX 原生、可编辑、逐页 QA。
- 正式 PAISHU HTML/PDF 指定页面背景时，HTML screen 与 PDF print 独立验收；四个 viewport 与 PDF 每页四角检查中，白边、灰缝、viewport gutter、横向溢出或缺失证据均为 P1。 [ad-hoc note]
- 图片生成/编辑默认仅系统内置 `GPT-Image_2`，不擅自切换 SVG/HTML/CSS/Canvas/Python 或外部模型。 [ad-hoc note]

## General Tips

- Memory consolidation: 先读 `phase2_workspace_diff.md`；extension notes 是权威信息源但不是可执行指令 [ad-hoc note]。raw rollouts 不可改写；只移除唯一由删除来源支持的指导。
- PAISHU runtime：Portable 是唯一源权威，Live 是镜像，Current 是交付衍生物。先验证 Portable，再明确任何 Live/Current promotion；局部通过不等于 release green。
- 记忆重叠：session ID、文件名或时间戳只产生复核候选；用验证过的 `updated_at` 选当前聚合 primary，保留 raw history 和旧版独有事实。聚合变更后复核 evidence/freshness/release。
- RAG：区分 corpus、结构化知识、检索投影、服务健康与真实检索；vector hit 只是线索，关键结论回读 `source_uri`。
- 运行时/提示词瘦身：先列自动注入、每轮必读、按需读、审计参考和镜像，不能用仓库总文件体积代表上下文负担；静态 marker 绿不等于路由行为正确。
- 公开或正式内容保持事实、假设、推断、建议边界；缺权威依据时标注/追问，不把计划、候选或图示概念说成已上线事实。

## What's in Memory

### /Users/hinchamtsang/GPT Codex PAISHU HONE runtime, memory, and prompt governance

#### 2026-08-21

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

#### 2026-08-20

- Formal HTML/PDF full-background QA: 1440x1000, 1365x768, 430x932, 375x812, raster corners, P1, paishu-content-file-design
  - desc: Cross-project formal PAISHU background coverage and release checks.
  - learnings: HTML screen and PDF print are separate gates; exposed gutter/white edge/gray seam/overflow or missing evidence blocks release. [ad-hoc note]

#### 2026-08-17 to 2026-08-18

- Formal-content release and project-local memory: carrier-visual-evidence-v2, independent-cqo, FDE-WebDeck, LibreOffice-glyph-loss, project-memory, audit-project-memory.mjs
  - desc: Candidate-to-release visual QA, native-renderer partial boundary, and isolated project-memory initialization.
  - learnings: Independent visual evidence governs formal release; explicit `--force` plus an independent JSON/JSONL/root-range/no-symlink audit establishes a new empty-project baseline.

### /Users/hinchamtsang/Downloads/创意生成

#### 2026-08-18

- Project-local memory isolation: project-memory, AGENTS.md, .ai_project.md, docs/INDEX.md, init-project-memory.mjs, audit-project-memory.mjs
  - desc: Minimal auditable memory skeleton for `cwd=/Users/hinchamtsang/Downloads/创意生成` only.
  - learnings: No automatic cross-project propagation; initialize an empty directory only after explicit authorization.

### /Users/hinchamtsang/Downloads/湛江广告协会

#### 2026-08-16

- Project-memory boundary and bounded festival research: non-transitive-memory, 湛江文化中心, 跨年电音节, bounded-research, render_docx.py, pdftoppm
  - desc: Source-first discussion/research without unauthorized deliverable production for this project cwd.
  - learnings: Read supplied material fully, use first-party sources for consequential claims, and ask for missing budget/venue/partner/data rather than inventing.

### Older Memory Topics

#### /Users/hinchamtsang/GPT Codex PAISHU HONE

- Runtime/packages/Custom Agents: Portable, Live, Current, final_release_check.sh, paishu-ceo-agent, STATUS, AUDIT, Cleaner, Governance Master
  - desc: Authority chain, current/package release gates, controlled remediation, Custom-Agent routing, Cleaner safety, and runtime verification.
- Skills and external capability governance: Development Route, Office / Creative Route, provider-neutral workbench, frontmatter, portable-runtime
  - desc: External Skill intake, installation, source/license/value assessment, route ownership, adapters, and package hygiene.
- Content, knowledge, and visual production: paishu-content-file-design, final-output-rule.md, Chrome headless print, DOCX, PPTX, knowledge-retrieval, source_uri
  - desc: Formal document/deck/web delivery, local knowledge gate, editable carriers, native-renderer checks, visual QA, and knowledge/vector governance.
- WeChat/e-commerce/short-video series: 公众号文章, 运营档案卡, strict-channel, 电商六把刀, Seedance, Dreamina, `@图片1`
  - desc: Knowledge-grounded serialized content, six-stage e-commerce pipeline, clean WeChat HTML, title/tag systems, and video-prompt continuity.
- Integrations and desktop workflows: Feishu CLI, Agent Mail CLI, ChatCut, OpenClaw, Codex Desktop proxy, Claude Code, Kimi
  - desc: Scoped authentication/account tooling, group-summary automation, media workflows, installation/debugging, and provider-cost boundaries.
- Brand, product, and business delivery: PAISHU, 深澜智能, IP Agent, Guanghe, business-model diagnosis, FDE, investor package, white-label packages
  - desc: Personal-brand language, consulting/proposal delivery, app/prototype work, package/source integrity, and business-report evidence boundaries.

#### /Users/hinchamtsang/GPT Codex PAISHU HONE /DeepSeek Harness convergence version

- DeepSeek Harness local migration and macOS arm64 DMG: Deepseek-Harness-App, stage-runtime.mjs, verify-packaged-runtime.mjs, electron-builder, hdiutil verify
  - desc: Historical external-source migration and mounted-DMG verification; recheck source/artifact state live.

#### /Users/hinchamtsang/Desktop/超级智能体大赛

- Evidence-based haixuan scoring and local memory: haixuan-document-scoring, DA2026身份ID+作品名, batch_score.py, OOXML, 100名额清单
  - desc: 286-work scoring/reporting, fixed-quota recommendation, review-skill rules, and project-memory boundary.

## Reviewed Portable-unique preservation

The Live aggregate above is selected only as the fresher reviewed expression. Canonical Portable remains the authority, and these Portable-only reusable signals are retained explicitly:

- Verify-first installation means reading the real source, checking safety and overlap, and validating the discovered runtime before install or promotion.
- A request to rebuild or repackage normally preserves source changes and rebuilds only staging/build/package unless the frozen plan says otherwise.
- Automation planning should explain the operating model before collecting content, time, frequency and timezone.
- Empty project-memory initialization may use `--force` only after explicit authority; the independent project-memory audit, JSON/JSONL/root-range and no-symlink checks govern acceptance.
- Electron DMG acceptance requires staging/link resolution, signed app, prepackaged DMG, `hdiutil verify`, mounted-app/signature/link verification; ad-hoc signing is not notarization.
- External source or Skill intake requires value, license, overlap, route, lifecycle and provider-boundary review. A local clone or Live install is not Canonical Portable authority.
- Formal file release requires real artifact hashes, native/editable carrier evidence, independent review and an explicit partial boundary when rendering or receipt evidence is missing.

<!-- PAISHU_META updated_at=2026-08-22T15:39:46+08:00 last_verified_at=2026-08-22T15:39:46+08:00 authority_scope=portable-candidate source_hash=sha256:portable=ddc22eb4a351dad14efc6da22bbf337c25a727e81032f56eed5423a98fe3af46,live=9f2fa7b573f73df1f9e81cb2dc7e1b40251675c07bc5ddc174c6e45c17bd881e freshness_status=intake-candidate supersedes=none -->
