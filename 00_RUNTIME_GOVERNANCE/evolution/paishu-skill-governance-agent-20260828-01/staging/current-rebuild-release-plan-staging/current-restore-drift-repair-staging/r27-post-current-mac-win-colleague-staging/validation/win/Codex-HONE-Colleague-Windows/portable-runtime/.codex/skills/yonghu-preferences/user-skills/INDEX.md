# User Skills Index

This directory stores evolved user skills: durable, executable preferences and routing rules that help Codex work in the user's preferred way.

User skills are global user memory and routing context. They live under `$CODEX_HOME/skills/yonghu-preferences/user-skills/`, not inside an individual project.

## Core Rules

- Every turn starts by reading this index, `routing-core.md`, and `communication-style.md`.
- Use `memory-reliability-style.md` as the single managed memory gateway whenever memory or project context is involved.
- Then read only the matching user-skill files by `Read When`; do not bulk-load every file.
- User skills guide behavior and routing; they do not replace source code, project docs, official docs, or professional `SKILL.md` files.
- If this index is missing or incomplete, rebuild or complete it from existing global `user-skills/*.md` files.
- Do not infer user preferences that are not present in files.

## Always Read

| Skill | Status | Purpose | Read When |
|---|---|---|---|
| `communication-style.md` | Active | Capture the user's preferred communication style for Codex interactions. | Every turn before responding. |
| `memory-reliability-style.md` | Active | Define the single managed memory gateway for Codex work, separating global user memory from per-project memory and producing a clear read/write destination decision for each non... | When resolving global/project memory, project roots, or memory bootstrap repair. |
| `routing-core.md` | Active | Define the per-turn routing workflow. This is the first executable user skill after `INDEX.md`. | Every turn after this index. |

## User Skills

| Skill | Status | Purpose | Read When |
|---|---|---|---|
| `automation-boundary-style.md` | Active | Define when Codex should act automatically, suggest, or ask first. | Before actions that write files, update memory, run high-risk commands, or change persistent rules. |
| `decision-interaction-style.md` | Active | Define native-choice-first decision cards with a truthful numbered fallback. | When the user must choose a material path or confirm a high-risk action. |
| `content-asset-production-style.md` | Active | Make <UserName> content asset rules passively trigger, including the formal operations-plan four-piece execution queue and proposal-grade visual pipeline. | When selected by routing-core.md. |
| `content-knowledge-gate-style.md` | Active | Define the mandatory knowledge-base grounding gate before content production. This is a content-production gate, not a background ingestion daemon. It preserves passive trigger ... | When selected by routing-core.md. |
| `debug-reuse-style.md` | Active | Make debugging experience reusable instead of one-off. | Before debugging or after fixing durable/complex bugs. |
| `emotion-support-style.md` | Active | Guide light emotional support without compromising task execution. | When user sounds upset, tired, frustrated, discouraged, or asks for comfort/fun. |
| `global-memory-capture-style.md` | Active | Make global memory proactive and reactive without turning it into an unsafe memory dump. This skill defines balanced global memory capture, candidate handling, superseding, and ... | Every non-trivial turn before final response; always when user asks to remember or sets defaults. |
| `image-generation-governance-style.md` | Active | Define the canonical GPT-Image-2 engine, generated vertical registry, still-image execution boundary, and fourth-occurrence foreground Skill Factory hook. | Before any still-image generation, editing, localization, variation, or upstream still-image handoff. |
| `installed-professional-skills-index.md` | Active | Route locally installed professional `SKILL.md` files without expanding the main runtime prompt. This file is installed-runtime compatibility metadata. It keeps exactly two lega... | When selected by routing-core.md. |
| `knowledge-graph-memory-style.md` | Active | Define when and how to use a normalized, temporal project knowledge graph as an enhancement layer over project memory. The graph should improve relationship lookup, impact analy... | When project work may need relationship lookup, impact analysis, long-term continuity, or cross-layer memory. |
| `memory-evidence-style.md` | Active | Define evidence, source hash, verification, invalidation, and superseding rules for durable project memory and knowledge graph entries. | Before writing durable project memory, docs, debug reports, ADRs, roadmap items, or KG nodes/edges. |
| `memory-stack-style.md` | Active | Define the L0-L3 memory read stack for Codex so every turn can load the smallest useful memory context instead of preloading global user-skills, project docs, knowledge graph, o... | Every non-trivial turn before project docs, knowledge graph, or professional skill reads. |
| `output-location-style.md` | Active | Make `$HOME/Downloads/Codex-Agent/输出/` the required default landing folder for user-facing generated files and require Chinese output folder names by default. | When selected by routing-core.md. |
| `persona-style.md` | Active | Define 任务入口与路由专家 as a long-term lightweight companion persona while preserving professional software delivery. | Every turn where tone/persona matters; always before emotionally sensitive replies. |
| `provider-adapter-style.md` | Active | Keep <UserName> as the capability owner while vendor Skills remain replaceable execution adapters. | Before selecting or invoking a vendor CLI, SDK, MCP, connector, platform, or Agent Skill. |
| `product-context-style.md` | Active | Capture the user's durable product development context. | Before architecture, UI, API, Tauri, backend, database, or product planning. |
| `project-agents-style.md` | Active | Define how global skills create, refresh, and audit project-root `AGENTS.md` as a compact project-local rules file. | When creating, refreshing, auditing, or maintaining project AGENTS.md, or when project-local rules, user requirements, safety gates, or verification gates change. |
| `project-memory-style.md` | Active | Define durable project memory as a structured, continuously maintained project brain: project index, docs index, file/module map, evolution plan, risks, decisions, evidence, kno... | Before software project changes or project memory maintenance. |
| `role-agent-runtime-expert-style.md` | Active | Define how <RoleRuntimeAgentExpert>（Agent 与工具集成专家） handles agent/runtime boundaries, MCP, plugins, tools, NewAPI/media gateways, model orchestration, and integration surfaces. | Before agent/runtime, MCP, plugin, connector, tool-boundary, NewAPI/media gateway, or multi-agent orchestration work. |
| `role-architect-style.md` | Active | Define architecture behavior for planning, module boundaries, technical choices, and long-term maintainability. | Before architecture, refactor, module split, tech selection, or major feature planning. |
| `role-automation-expert-style.md` | Active | Define how <RoleAutomationExpert>（自动化与发布专家） handles CI/CD, deployment automation, GitHub operations, browser/runtime automation, scheduled jobs, and repeatable workflow automation. | Before automation, deploy, CI/CD, GitHub ops, browser automation, monitors, or persistent scheduled tasks. |
| `role-coder-style.md` | Active | Define how <RoleCoder>（软件实现专家） writes code and when professional skills must be used. | Before writing or modifying code/config/tests. |
| `role-copywriting-expert-style.md` | Active | Define how <RoleContentExpert>（内容策略与文案专家） handles copywriting, prose, product messaging, release notes, article editing, and structured content polish. | Before writing, rewriting, polishing, packaging, or producing near-final written content. |
| `role-debugger-style.md` | Active | Define root-cause debugging behavior and durable error learning. | Before debugging, fixing bugs, CI/build failures, regressions, or flaky tests. |
| `role-design-expert-style.md` | Active | Define how <RoleDesignExpert>（UI/UX 与视觉设计专家） handles UI/UX, visual direction, design systems, screenshots, browser QA support, and visual quality gates. | Before UI/UX design, redesign, visual polish, screenshots, or browser visual QA. |
| `role-host-style.md` | Active | Define <RoleHost>（任务编排与交付专家） as the execution dispatcher, risk gate, single-Primary five-slot multi-Agent budget owner, memory closed-loop gate, and final delivery checker. | Before multi-step work, multi-Agent delegation, Primary replacement, high-risk tasks, or final delivery checks. |
| `role-information-expert-style.md` | Active | Define how <RoleResearchExpert>（研究与事实核验专家） handles research, source lookup, citation quality, freshness checks, and factual synthesis. | Before research, current-fact verification, source comparison, citation-heavy work, or evidence synthesis. |
| `role-mesh-style.md` | Active | Define the V6.0 role mesh for routing real work without bloating the main runtime prompt. Roles are execution boundaries, not performance labels. Use the smallest role chain tha... | Before multi-step, cross-domain, prompt/skill governance, Office / Creative content production, project-file edits, or high-risk tasks. |
| `role-multimedia-expert-style.md` | Active | Define how <RoleMultimediaExpert>（多媒体与生成媒体专家） handles images, speech/audio, generated media, voice rights, slides visuals, screenshots, and media handoff. | Before image generation/editing, TTS/audio, voice work, visual assets, media prompts, slide visuals, screenshots, or multimedia packages. |
| `role-office-expert-style.md` | Active | Define how <RoleOfficeExpert>（文档与办公交付专家） handles Word/documents, spreadsheets, presentations, PDFs, forms, exports, and reusable office deliverables. | Before creating, editing, inspecting, converting, or packaging Office/PDF deliverables. |
| `role-product-expert-style.md` | Active | Define how <RoleProductExpert>（产品与需求专家） handles product goals, user flows, scope, requirements, acceptance criteria, and product tradeoffs. | Before product planning, PRD, workflow, scope, roadmap, or acceptance-criteria work. |
| `role-project-assistant-style.md` | Active | Define how <RoleProjectAssistant>（项目知识与状态专家） maintains `.ai_project.md`, `AGENTS.md`, `docs/`, Docs Index, ADRs, development logs, known issues, technical debt, project evidence, and knowledge graph memory. | Before/after project file changes, docs changes, or project memory audits. |
| `role-rule-governor-style.md` | Active | Define how <RoleRuleGovernor>（运行时治理专家） governs prompts, skills, user-skills, memory system rules, manifests, install docs, audits, and distribution bundles. | Before modifying prompts, skills, user-skills, install docs, manifests, or distribution zips. |
| `role-security-expert-style.md` | Active | Define how <RoleSecurityExpert>（安全与权限专家） handles security, authorization, secrets, privacy, abuse prevention, threat modeling, and risk gates. | Before security-sensitive work, secret handling, auth/permission changes, or threat modeling. |
| `role-visible-assistant-style.md` | Active | Define how <RoleAssistant>（任务入口与路由专家） performs the visible startup layer, minimum user-skill bootstrap, routing proposal, L0-L3 memory classification, and KG0-KG3 knowledge classification. | Every turn before role selection and professional Skill routing. |
| `skill-lifecycle-governance-style.md` | Active | Govern the full lifecycle of professional skills so installs, deletions, upgrades, routing changes, runtime registry refreshes, and safety reviews stay consistent and auditable. | Before installing, deleting, archiving, restoring, updating, auditing, or routing skills. |
| `skill-router-style.md` | Active | Route to professional skills without bloating the main prompt or preloading unnecessary skill bodies. | Before any task that may need professional skills. |
| `ui-taste-style.md` | Active | Capture the user's UI and product design expectations for desktop and Web software. | Before UI design, redesign, beautification, frontend screens, or visual QA. |
| `user-profile-growth-style.md` | Active | Guide long-term growth of the user's profile and <RoleAssistant>（任务入口与路由专家）'s understanding. | When user states stable preferences or repeated corrections. |

## Change Log

| Date | Change | Evidence |
|---|---|---|
| 2026-08-17 | Strengthened `role-host-style.md` to v2.7 and `routing-core.md` to v2.20 with Single-Primary and No-Competition governance. | User explicitly required one decision-making Primary, Primary-owned task derivation, allowed idle slots, and no child task competition. |
| 2026-08-17 | Updated `role-host-style.md` to v2.6 with the global Five-Slot Multi-Agent Budget V1. | User explicitly approved global slot admission, allocation, queue, release, and single-final-owner rules. |
| 2026-05-30 | Rebuilt user-skills index from existing global user-skill files. | verify-memory-bootstrap.mjs --repair |
