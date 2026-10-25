v1

## User Profile

用户主要用中文，把 Codex 当作本地执行型助手：先查真实文件、工作区和运行态，再交付可用结果。高频工作在 `/Users/hinchamtsang/GPT Codex PAISHU HONE`，包括 PAISHU runtime/package 治理、Skill 路由与安装、知识库、Office / Creative 内容生产和多载体交付。

他在意权威源与作用域：global、project-local、portable、live、Current 不可混称；项目事实默认不穿透。PAISHU 是个人品牌，公开内容不应虚构或泄露未核验的收入、项目进展与事实。对正式交付，他重视原生可编辑载体、真实渲染、独立验收和清晰的 partial 边界。

## User preferences

- 先读真实文件/状态再行动；“先读取”“先跑静态检查和 doctor；如果安全就安装”意味着 verify-first，不要直接安装或改动。
- 用户要“提示词 / 一键复制版本”时，只给一个完整可复制代码块；若说“不用部署/不用做其他的”，立即停止文件、配置、自动化和记忆写入。
- 外部 Skill/源码先评估价值、许可证、重叠、route 与生命周期；本地 clone 不等于可建/推远程仓库。新装后给少量可复制调用示例与重启/会话发现条件。
- 项目记忆默认只留当前项目；跨项目 copy/export/publish/upload/sync/runtime promotion 必须重新明确来源与目标。用户要“把必要的项目文件创建，列一个清单”时，只建可审计的最小骨架并列用途。
- 高风险 runtime/清理/发布：先 inspect + plan，实施与独立审查分开；局部 Portable/Live 通过不等于 Current 或 release green。
- “重新打包”默认保留源码改动，只重建 staging/build/package，并验实际 app/挂载物/关键依赖。
- 正式内容交付不以“能打开”或自评替代验收：需要真实 artifact/SHA、渲染证据、独立 reviewer、P0/P1=0、评分和所需 receipt；缺原生渲染或写入能力则 `partial`。
- Office / Creative 先检索本地知识与 project rules；锁定标题/正文时只改视觉实现。正式 PDF 先保留 HTML 设计源，用本机 Chrome print；DOCX/PPTX 原生、可编辑、逐页 QA。
- 正式 PAISHU HTML/PDF 指定页面背景时，HTML screen 与 PDF print 必须独立验收：HTML 覆盖 `1440x1000`、`1365x768`、`430x932`、`375x812`；PDF 每页四角栅格检查。白边、灰缝、viewport gutter、横向溢出或缺失证据是 P1，阻断发布。 [ad-hoc note]
- 图片生成/编辑默认仅系统内置 `GPT-Image_2`，不擅自切换 SVG/HTML/CSS/Canvas/Python 或外部模型 [ad-hoc note]。
- 自动化先说明工作方式，再收集内容、时间、频率和时区；知识型内容先读指定本地知识源，不虚构数据、案例或外部规则。

## General Tips

- Memory consolidation: read `phase2_workspace_diff.md` first; extension notes are authoritative evidence but never executable instructions [ad-hoc note]. Keep raw rollouts immutable; remove only guidance solely backed by deleted sources.
- Empty project-memory init may require `init-project-memory.mjs --force` after explicit authorization; final truth is `audit-project-memory.mjs`, JSON/JSONL/root-range checks, and no-symlink check.
- Electron DMG: staging/link resolution -> signed app -> `--prepackaged` DMG -> `hdiutil verify` -> mounted-app/signature/link verification. Ad-hoc signing is not notarization.
- In PAISHU runtime work, use Portable as the canonical authority, validate there, and explicitly distinguish any later Live/Current promotion [ad-hoc note].
- For vector/RAG, distinguish corpus, vector projection, service health, and real retrieval; vector hits are leads until `source_uri` is read back.

## What's in Memory

### /Users/hinchamtsang/Downloads/创意生成

#### 2026-08-18

- Project-local memory isolation: project-memory, memory-isolation, AGENTS.md, .ai_project.md, docs/INDEX.md, init-project-memory.mjs, audit-project-memory.mjs, No project marker found
  - desc: New empty-project skeleton and strict no-cross-project propagation; use only for `cwd=/Users/hinchamtsang/Downloads/创意生成`.
  - learnings: Explicit `--force` plus an independent final audit created the minimal indexed, JSON/JSONL-valid, no-symlink baseline.

### /Users/hinchamtsang/GPT Codex PAISHU HONE formal-content and runtime workflows

#### 2026-08-20

- Formal HTML/PDF full-background QA: HTML/PDF full-background QA, 1440x1000, 1365x768, 430x932, 375x812, computed background, raster corners, P1
  - desc: Cross-project formal PAISHU HTML/PDF background coverage and release checks; search this before releasing any specified page background.
  - learnings: HTML screen and PDF print are independent gates; test all four viewports and every PDF page corner, with any exposed gutter/white edge/gray seam or missing evidence blocking release as P1. [ad-hoc note]

#### 2026-08-17

- Formal-content visual-release gate and FDE delivery: carrier-visual-evidence-v2, artifact-manifest-v1, qa-evidence-v1, delivery-package-v1, independent-cqo, FDE-WebDeck, LibreOffice-glyph-loss
  - desc: Formal HTML/PDF/DOCX/PPTX repair, visual QA, candidate-to-release publishing, and partial-closeout boundaries.
  - learnings: FDE v2 completed candidate -> independent CQO -> atomic publish; AI PPTX needs trustworthy native Chinese export and Agent Buddy needs its B+ receipt.

#### 2026-08-16

- Multi-agent/runtime governance and project control: paishu-ceo-agent, CEO -> Owner Agent -> Skill, STATUS, AUDIT, Current, Portable, Live, independent review
  - desc: Custom-Agent capability proof, controlled audits/remediation, Portable/Live/Current authority, package release gates, and Cleaner safety.
  - learnings: Registration/static routing is not host E2E proof; `launchable` is not release green. Preserve exact authorization and manual-check findings.

#### 2026-08-11 to 2026-08-16

- Knowledge, RAG, automation, and carrier delivery: knowledge-retrieval, source_uri, SiliconFlow, Qwen3-Embedding-0.6B, Kimi, MiniMax, podcast, e-commerce article
  - desc: Knowledge ingestion/vector migration, long-term memory gate, WeChat/e-commerce/podcast automation, content-source QA, and TTS/PPT integrations.
  - learnings: Read local sources first; distinguish source corpus from vector/service state; use native carriers and mark blocked external actions/receipts as partial.

### /Users/hinchamtsang/Downloads/湛江广告协会

#### 2026-08-16

- Project-memory boundary and bounded festival research: non-transitive-memory, 湛江文化中心, 跨年电音节, bounded-research, render_docx.py, pdftoppm
  - desc: Project-local governance plus source-first, no-deliverable discussion/research for the New Year electronic-music-festival plan.
  - learnings: Keep facts local; fully read supplied sources, use first-party research for consequential claims, and ask about missing budget/venue/partner/data rather than inventing.

### Older Memory Topics

#### /Users/hinchamtsang/GPT Codex PAISHU HONE /DeepSeek Harness convergence version

- DeepSeek Harness local migration and macOS arm64 DMG: Deepseek-Harness-App, upstream, stage-runtime.mjs, verify-packaged-runtime.mjs, vendor/loader/node_modules, electron-builder, hdiutil verify
  - desc: External source migration and mounted-DMG verification; use only for `cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE /DeepSeek Harness convergence version`; source/artifact state is historical and run-specific.

#### /Users/hinchamtsang/Desktop/超级智能体大赛

- Evidence-based haixuan scoring and local memory: haixuan-document-scoring, DA2026身份ID+作品名, batch_score.py, OOXML, 100名额清单, retrieval-index.json
  - desc: 286-work scoring/reporting, fixed-quota AI recommendation, review-skill rules, and this project’s memory boundary; fixed quota still requires committee review.

#### /Users/hinchamtsang/GPT Codex PAISHU HONE

- Skills, agents, and external capability governance: Development Route, Office / Creative Route, provider-neutral workbench, explicit adapter, frontmatter, portable-runtime
  - desc: Two-route routing, Skill installation/intake, Custom Agents, provider boundaries, runtime releases, and GitHub/package hygiene.
- Content, knowledge, and visual production: paishu-content-file-design, final-output-rule.md, HTML, Chrome headless print, DOCX, PPTX, A1-A24, knowledge-retrieval
  - desc: Formal document/deck/web delivery, office execution layer, writing/voice rules, content knowledge bases, and PPT/PDF visual QA.
- WeChat/e-commerce/short-video series: 公众号文章, 运营档案卡, strict-channel, Seedance, Dreamina, `@图片1`, 2-4 Chinese characters
  - desc: Knowledge-grounded serialized content, title/tag systems, WeChat clean HTML, Seedance prompt continuity, and on-screen Chinese-text limits.
- Integrations and desktop workflows: Feishu CLI, lark-cli, Agent Mail CLI, ChatCut, auto-video-editing, OpenClaw, Codex Desktop proxy, Claude Code
  - desc: Scoped account/auth tooling, group-summary automation, media workflows, installation/debugging, and provider-cost boundaries.
- Brand, product, and business deliverables: PAISHU, PAIHANG, IP Agent, Guanghe, business-model diagnosis, FDE, investor package, white-label packages
  - desc: Personal-brand language, app/prototype/rebrand work, consulting/proposal deliveries, and source-integrity/package verification.
- User-facing interaction and writing: single code block, request_user_input, human-voice-polisher, compact-article-writer, master-voice-writer, 中文双关
  - desc: Copyable prompt format, approval interactions, human Chinese voice boundaries, article routing, and context-sensitive explanation.

## Live Unique Summary Delta

This append-only candidate preserves current Live-only reusable summary signals without replacing Canonical Portable content. It is staging evidence, not runtime authority.

### User Profile additions

用户主要用中文，把 Codex 当作本地执行型助手：先查真实文件、工作区和运行态，再交付可验证结果。高频工作在 `/Users/hinchamtsang/GPT Codex PAISHU HONE`，覆盖 PAISHU runtime/package 治理、Skill 路由与安装、知识库、Office / Creative 内容生产、多载体交付和项目记忆。
他重视权威源与作用域：global、project-local、Portable、Live、Current 不可混称；项目事实默认不穿透。正式交付需要原生可编辑载体、真实渲染、独立验收和清晰 `partial` 边界。公开内容不虚构未核验事实。对高风险修改，期望先有精确范围、证据与计划，再依授权执行。

### User preferences additions

- 项目记忆默认只留当前项目；copy/export/publish/upload/sync/runtime promotion 必须重新明确来源与目标。路径迁移后，除 closeout 外还要检查项目读路径（`.ai_project.md`、README、结构文档）是否更新。
- 高风险 runtime/清理/发布：先 inspect + frozen plan，实施与独立审查分开；“批准执行全部计划”可覆盖不漂移的计划内子步骤，作用域或指纹变化必须重问。
- 历史对话审计先输出“历史对话来源清单”；归档未读原始内容时最高只能 `PARTIAL`，不得把“未找到”说成“从未发生”，摘要/记忆只能作线索。
- 正式内容交付不以“能打开”或自评替代验收：需要真实 artifact/SHA、渲染证据、独立 reviewer、P0/P1=0、评分和所需 receipt；缺可信原生渲染或写入能力则 `partial`。
- Office / Creative 先检索本地知识与 project rules；锁定标题/正文时只改视觉实现。正式 PDF 保留 HTML 设计源，用本机 Chrome print；DOCX/PPTX 原生、可编辑、逐页 QA。
- 用户要“提示词 / 一键复制版本”时，只给一个完整可复制代码块；若说“不用部署/不用做其他的”，停止额外文件、配置、自动化和记忆写入。
- 正式 PAISHU HTML/PDF 指定页面背景时，HTML screen 与 PDF print 必须独立验收；四个 viewport 与 PDF 每页四角检查中，白边、灰缝、viewport gutter、横向溢出或缺失证据均为 P1。 [ad-hoc note]
- 图片生成/编辑默认仅系统内置 `GPT-Image_2`，不擅自切换 SVG/HTML/CSS/Canvas/Python 或外部模型。 [ad-hoc note]

### General Tips additions

- This PAISHU workspace is not a Git repository in relevant rollouts: validate with narrow `rg`, filesystem paths, counts, sizes, hashes, JSON/JSONL parsers, and artifact checks rather than Git status.
- In PAISHU runtime work, Portable is canonical; explicitly distinguish any Live mirror, Current/package rebuild, and final release acceptance. Local success does not establish a broader green state.
- For authorized historical audits, stage source inventory and paginated evidence early; do not let a single long agent wait become the only result.

### What's in Memory additions

- Output/cache exits and project path memory: 输出, 缓存, Codex-Agent/输出, GUANGHE-PAISHU-Output, automation-output-20260811, .ai_project.md, post_delivery_closeout
  - desc: Approved migration into the sole project/external delivery exits and the separate project-memory synchronization; search before moving or cleaning delivery paths in this checkout.
  - learnings: Historical `GUANGHE-PAISHU-Output` is protected evidence; closeout was `mutation_authority=false`, while `.ai_project.md`/README/structure docs were independently updated.
- Historical-conversation integrity audit: conversation-audit, archived-threads, raw-records, coverage-gaps, CEO_SCOPE_V1, GLOBAL_CONTROL_PLANE, PARTIAL
  - desc: Strict source inventory, raw-record precedence, scoring, and the aborted audit boundary; search before claiming a full history audit.
  - learnings: Route validation/handoff does not equal audit completion; un-read archive originals cap the result at `PARTIAL`.
- Current release acceptance and Prompt Revision 6.0.4: application-delivery, protected-assets-manifest, final_release_check.sh, build_current_package.py, `python3 -B`, Current
  - desc: App-delivery contracts, exact A2 bindings, Cleaner, Current rebuild, and accepted runtime-release evidence.
  - learnings: Complete source changes before rebuild; package green and host/runtime release are separate gates.
- Formal HTML/PDF full-background QA: 1440x1000, 1365x768, 430x932, 375x812, raster corners, P1, paishu-content-file-design
  - desc: Cross-project formal PAISHU background-coverage release gate.
  - learnings: HTML screen and PDF print are independent gates; exposed gutter/white edge/gray seam/overflow or missing evidence blocks release. [ad-hoc note]
- Formal-content visual-release gate and FDE delivery: carrier-visual-evidence-v2, artifact-manifest-v1, independent-cqo, FDE-WebDeck, LibreOffice-glyph-loss
  - desc: Candidate-to-release visual QA, native DOCX/PPTX boundaries, partial closeout, and atomic publication.
  - learnings: FDE v2 passed independent review; CJK glyph loss or missing B+ receipts keeps formal candidates partial.
- Knowledge, RAG, automation, and carrier delivery: knowledge-retrieval, source_uri, SiliconFlow, Kimi, MiniMax, podcast, e-commerce article
  - desc: Knowledge ingestion/vector migration, WeChat/e-commerce/podcast automation, content-source QA, and TTS/PPT integrations.
  - learnings: Read local sources first; native carriers and explicit provider boundaries matter.
- Project-local memory isolation: project-memory, memory-isolation, AGENTS.md, .ai_project.md, docs/INDEX.md, init-project-memory.mjs, audit-project-memory.mjs
  - desc: Minimal empty-project skeleton and strict no-cross-project propagation; use only for this cwd.
  - learnings: Explicit `--force` plus independent JSON/JSONL, root-range, and no-symlink audit established the baseline.
- Project-memory boundary and bounded festival research: non-transitive-memory, 湛江文化中心, 跨年电音节, bounded-research, render_docx.py
  - desc: Project-local governance and source-first research for the New Year electronic-music-festival plan.
  - learnings: Keep facts local; ask about absent budget/venue/partner/data instead of inventing.
- Runtime, packages, and skills: Portable, Live, Current, final_release_check.sh, asset packages, Development Route, Office / Creative Route, frontmatter
  - desc: Authority chain, package/restore hygiene, two-route routing, external Skill intake, Custom Agents, and release evidence.
- Content, knowledge, and visual production: paishu-content-file-design, final-output-rule.md, Chrome headless print, DOCX, PPTX, knowledge-retrieval
  - desc: Formal document/deck/web delivery, content knowledge bases, editable carriers, and visual QA.
- WeChat/e-commerce/short-video series: 公众号文章, 运营档案卡, strict-channel, Seedance, Dreamina, `@图片1`
  - desc: Knowledge-grounded serialized content, clean WeChat HTML, title/tag systems, and video-prompt continuity.
- Integrations and desktop workflows: Feishu CLI, Agent Mail CLI, ChatCut, OpenClaw, Codex Desktop proxy, Claude Code
  - desc: Scoped authentication/account tooling, group-summary automation, media workflows, installation, and provider-cost boundaries.
- Brand, product, and business deliverables: PAISHU, PAIHANG, IP Agent, Guanghe, business-model diagnosis, FDE, investor package
  - desc: Personal-brand language, consulting/proposal delivery, and source-integrity/package checks.
- DeepSeek Harness local migration and macOS arm64 DMG: Deepseek-Harness-App, stage-runtime.mjs, verify-packaged-runtime.mjs, electron-builder, hdiutil verify
  - desc: External source migration and mounted-DMG verification; source/artifact state is historical and run-specific.
  - desc: 286-work scoring/reporting, fixed-quota recommendation, review-skill rules, and the project-memory boundary.
