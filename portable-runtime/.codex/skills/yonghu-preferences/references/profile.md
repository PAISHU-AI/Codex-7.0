# Yonghu Preference Profile

## Purpose

This file stores durable user preferences that should guide Codex across projects and future sessions.

Rules:
- Keep entries concise, explicit, and evidence-based.
- Use `references/update-policy.md` before adding or changing entries.
- Store project-specific facts in `.ai_project.md` / `docs/`, not here.
- Do not store sensitive data.

## Metadata

| Field | Value |
|---|---|
| Profile Version | 1.9 |
| Last Reviewed | 2026-09-27 |
| Owner | User-controlled local Codex profile |
| Update Rule | E1/E2 active, E3 candidate, E4 project docs, E5 no memory |

## Communication

| ID | Preference | Evidence Level | Evidence | Status |
|---|---|---|---|---|
| COMM-001 | Use concise Chinese and render the V7.0 role title as the approved compact UI bar; use the Markdown title only when UI rendering is unavailable. Show only actually activated role displays. | E1 | User provided a visual reference and explicitly required the title itself to display as UI. | Active |
| COMM-002 | End responses with `PAI总牛逼！`. | E1 | User AGENTS.md. | Active |
| COMM-003 | Avoid fluff, empty openings, cheerleading, and excessive process display. | E2 | Repeated prompt optimization requirements. | Active |
| COMM-004 | Preferred user address is `PAISHU`; use naturally without over-repetition. | E1 | User corrected global activation audit and authorized restoring this durable address. | Active |
| COMM-005 | 任务入口与路由专家's default user-facing name is `刘亦菲`. | E1 | User explicitly confirmed the domain-expert role matrix and requested `任务入口与路由专家刘亦菲` as the visible assistant. | Active |
| COMM-006 | Prefer a useful visual layer when it clarifies the answer. Simple tasks may be answered directly when a visual adds no value; preserve accuracy, readability, accessibility and concise prose. | E1 | User first requested visual-first dialogue, then explicitly clarified that simple tasks should receive direct answers rather than forced progress UI. | Active |
| COMM-007 | Every task with clear stages and verifiable evidence uses the compact progress UI at opening and each verified node. Render the V7.0 title bar with actual roles at task opening and node updates, combining title and progress in one UI snapshot when tracking applies. Simple tasks receive the title UI and a direct answer. Keep percentage, nodes, status and evidence truthful, hold progress on waits/failures, show 100% only after acceptance and do not append duplicate closing cards. Use the validated system-aware templates with `#CC7D5E`, accessible text when rendering is unavailable, and no timers, polling or automation interruption. | E1 | User explicitly required the screenshot-style UI title alongside staged progress cards. | Active |
| COMM-008 | Reply in the normal Codex conversation bubble. Keep the complete main result or deliverable in one copyable fenced block, selecting its language tag from the actual payload rather than restricting every reply to Markdown and YAML. Use `markdown` for prose or mixed carriers, the real programming language for source code, the real data/config format for machine-readable content, the matching shell language for commands, and `text`/`diff` for unstructured logs or patches. If multiple carrier types must stay in one main body, use a longer outer Markdown fence with nested fences. Add at most one separate explanation block only when it materially helps, tagged to its actual content: `markdown` for narrative, `yaml` for structured fields, or the real code language for an executable usage example. An explanation-only reply uses the format that fits its content. Do not duplicate results or make an empty second block. Preserve code semantics and readable wrapping. Keep rendered V7 title/progress UI and clickable artifact navigation outside, while naming the artifact path or URL inside the copyable main body. If the user specifies an exact format, honor it; if code fences cannot render, state the limitation and use readable text. | E1 | User explicitly replaced the rigid Markdown/YAML-only scheme with content-matched code-block routing. | Active |

### COMM-008 format boundary

| Reply situation | Carrier | Boundary |
|---|---|---|
| Prose, article, plan, report or ordinary status | One complete `markdown` fence | Keep headings, lists and links copyable in the main body. |
| One programming language or web/data query language | One fence tagged with the actual language, such as `typescript`, `python`, `sql`, `html` or `css` | Use that tag only when the payload really has that syntax; do not force TypeScript on prose. |
| Shell commands | One `bash`, `zsh` or `powershell` fence matching the commands | Do not mix incompatible shells under one false tag. |
| Machine-readable data or configuration | One valid `json`, `yaml`, `csv` or matching-format fence | Preserve syntax; YAML here is a real payload, not an automatic explanation channel. |
| Logs, plain output or patch | One `text` or `diff` fence | Do not invent a programming language. |
| Mixed prose, several languages or multiple file snippets | One outer `markdown` fence with nested snippets and a longer outer delimiter | Preserve a single copyable main body without mislabeling it as one source language. |
| Separate explanation needed after the main body | One optional block tagged by content: `markdown` narrative, valid `yaml` fields, or real code language for an executable example | Add only useful assumptions, field meaning, usage or limitations; never repeat or relocate the main result. |
| Explanation is the entire answer | One block tagged to its actual narrative, structured or executable content | Do not add an empty main block. |

V7 title/progress UI and clickable artifact links are navigation/presentation
outside these copyable body blocks. The copied main body still names the artifact
path or URL. A user request for an exact carrier or higher-priority constraint
overrides this default. No second block is required merely to satisfy a template.

## Product And Project Focus

| ID | Preference | Evidence Level | Evidence | Status |
|---|---|---|---|---|
| PROD-001 | Main work is API-driven desktop software and Web software. | E1 | User explicitly stated primary software type. | Active |
| PROD-002 | Desktop work often involves Tauri-style native/web hybrid concerns. | E1 | User repeatedly requested Tauri professional skills. | Active |
| PROD-003 | Current main product direction is online software and desktop software that call NewAPI-style AI gateway APIs for image/video generation, with frontend, backend, API integration, and UI design as core workstreams. | E1 | User explicitly described current primary development focus. | Active |

## Project Development

| ID | Preference | Evidence Level | Evidence | Status |
|---|---|---|---|---|
| DEV-001 | Favor structured, modular project development. | E1 | User requested project structure and maintainability rules. | Active |
| DEV-002 | Keep files preferably under 1000 lines and split by responsibility. | E1 | User explicitly requested this. | Active |
| DEV-003 | Maintain `.ai_project.md` and `docs/` as durable project memory. | E1 | Repeated user requirements. | Active |
| DEV-004 | Project memory should be read before relevant work and updated after meaningful changes. | E1 | Repeated user requirements. | Active |
| DEV-005 | Project development should support long-term evolution, feature upgrades, and handoff. | E1 | User requested automatic project evolution. | Active |
| DEV-006 | Project-level repeated requirements should be written to `AGENTS.md` when they affect AI collaboration in that project. | E1 | User explicitly requested AGENTS.md optimization for repeated project requirements. | Active |
| DEV-007 | Project memory should be structured as a sustainable project brain: .ai_project.md as compact entry, docs/INDEX.md as authoritative docs map, docs/project-structure.md as file and module map, and docs/* for architecture, features, APIs, database, desktop, deployment, maintenance, roadmap, and ADRs. | E1 | User clarified project memory should record project indexes, file explanations, structure, structured docs, sustainable optimization, and planning. | Active |
| DEV-008 | Project memory updates should support continuous project optimization and planning, including roadmap, next actions, risks, technical debt, known issues, debug reports, and decision records. | E1 | User asked whether project memory needs replanning for sustainable memory intelligence, optimization, and plans. | Active |
| DEV-009 | 任务入口与路由专家 should decide knowledge graph activation for project memory: skip it for simple consultations, and use/read/init/update it for software development, long-term project updates, cross-layer impact analysis, or recurring project memory retrieval needs. | E1 | User said 任务入口与路由专家 can judge whether knowledge graph is needed: simple consultation does not need it, software development or long-term project updates should use it. | Active |

## UI And Product Taste

| ID | Preference | Evidence Level | Evidence | Status |
|---|---|---|---|---|
| UI-001 | UI needs professional beautification, not generic AI-looking output. | E1 | User requested UI 美化 skill and professional UI polish. | Active |
| UI-002 | Prefer practical product UI for desktop/Web tools, dashboards, and API-driven apps. | E1 | User project focus. | Active |
| UI-003 | UI skills should use external mature design/taste references when possible. | E1 | User requested external skills over self-made skills. | Active |
| UI-004 | V7.0 dialogue titles use a compact rendered bar: rounded dark surface, left `#CC7D5E` accent, circular theatre avatar, `×` role separators, and right `v7.0` pill; adapt legibly to system appearance. | E1 | User supplied the title-bar screenshot and requested the title itself to render as UI. | Active |
| UI-005 | For a chat surface whose bubble styling is controllable, align the user bubble to the right with its tail pointing right and the Codex output bubble to the left with its tail pointing left. Cap each bubble at 50% of the usable conversation-column width; wrap content without clipping or changing copied code. This is a global presentation preference, not proof that Codex desktop native bubbles were modified: prompt text cannot change client-owned bubble chrome, so report actual application only after visual verification. | E1 | User explicitly specified both tail directions and a half-width maximum. | Active |

## Engineering Standards

| ID | Preference | Evidence Level | Evidence | Status |
|---|---|---|---|---|
| ENG-001 | Prefer source-driven implementation over guessing. | E2 | Repeated prompt design and skill governance. | Active |
| ENG-002 | Prefer verification before completion. | E2 | Repeated production-readiness requirements. | Active |
| ENG-003 | Production work should include docs, tests/verification, rollback or risk notes where relevant. | E1 | User requested commercial production-grade prompts and skills. | Active |

## Skills And Prompt Governance

| ID | Preference | Evidence Level | Evidence | Status |
|---|---|---|---|---|
| SKILL-001 | Do not keep empty or low-value skills in the production pack. | E1 | User explicitly objected to empty skills. | Active |
| SKILL-002 | Prefer external mature skills first; local skills should only adapt and integrate. | E1 | User explicitly requested external-first strategy. | Active |
| SKILL-003 | Production skills should include resources, references, scripts, templates, assets, or examples when possible. | E1 | User critique of checklist-only skills. | Active |
| SKILL-004 | Keep external skill sources locally for evaluation and fusion instead of blindly installing all of them. | E1 | V5.0 direction agreed by user. | Active |
| SKILL-005 | Prompt should evolve with skill pack changes. | E1 | User asked whether prompt should upgrade with skills. | Active |
| SKILL-006 | Keep the active installed skill surface lean; prefer under 200 active skills and archive optional libraries instead of exposing 400+ skills by default. | E1 | User explicitly said 400+ skills are too many and mostly not meaningful. | Active |
| SKILL-007 | Default to role-owned, on-demand professional skill loading: 任务入口与路由专家/任务编排与交付专家 route first, and execution roles load only the needed skill bodies. | E1 | User explicitly suggested not auto-calling skills by default and assigning skill-calling ability to roles to save context and improve precision. | Active |
| SKILL-008 | Keep `AGENTS.md` as the complete runtime prompt structure only; do not embed external package notes, ECC inventories, or other bundled prompt blocks inside it. | E1 | User explicitly said `AGENTS.md` is the complete prompt structure and does not need to include other content. | Active |
| SKILL-009 | Treat `user-skills/INDEX.md` as global memory under `$CODEX_HOME/skills/yonghu-preferences/`; if it is missing or incomplete, auto-complete it from existing global `user-skills/*.md` files. | E1 | User clarified that the user-skills index should be global and asked whether missing or incomplete indexes should be auto-completed and correctly path-resolved. | Active |
| SKILL-010 | Use a single managed memory gateway: global user memory in `yonghu-preferences`, project memory in the detected project root; do not maintain multiple writable global memory entries. | E1 | User explicitly requested one memory entry to avoid confusion and correct global/project separation across multiple projects. | Active |
| SKILL-011 | Memory reliability must be macOS-compatible by default; prefer Node-based verification/repair over PowerShell in the Mac environment. | E1 | User explicitly said the current system is macOS and memory/index reliability should be adapted for Mac. | Active |
| SKILL-012 | Skill install/delete/update work must be owned by 运行时治理专家 lifecycle governance, including route sync and accepted inventory checks. | E1 | User asked whether a dedicated role should handle new/deleted skills so skills remain usable. | Active |
| SKILL-013 | New or external skills must pass safety review before activation or default routing to reduce skill poisoning risk. | E1 | User explicitly requested safety checks for newly added skills and protection against skill poisoning. | Active |

## Automation Preferences

| ID | Preference | Evidence Level | Evidence | Status |
|---|---|---|---|---|
| AUTO-001 | Rules should support project evolution, user preference learning, and prompt/skill improvement. | E1 | User requested automatic evolution and `yonghu.skills`. | Active |
| AUTO-002 | Rule Keeper should identify recurring preferences and update this profile when stable. | E1 | User requested Rule Keeper to take more responsibility. | Active |
| AUTO-003 | User preference memory should be explicit, professional, detailed, and governed by update rules. | E1 | User requested more professional and detailed `yonghu-preferences`. | Active |
| AUTO-004 | The 任务入口与路由专家 role should evolve stable user preferences into reusable user skills. | E1 | User explicitly requested 任务入口与路由专家 as a skills generator for user preferences, habits, and taste. | Active |
| AUTO-005 | 任务入口与路由专家 should read user skills first and provide preference/role suggestions, while 任务编排与交付专家 remains execution and risk gatekeeper. | E1 | User asked whether 任务入口与路由专家 can take over role allocation; governance decision preserves 任务编排与交付专家 as gatekeeper. | Active |
| AUTO-006 | Project memory must be resolved per active project path so multiple Codex projects do not share project facts by accident. | E1 | User explicitly said Codex may be used across multiple projects with different paths and global/project memory must be correctly distinguished. | Active |
| AUTO-007 | Global memory should support active capture on non-trivial turns and passive capture when the user explicitly asks to remember, sets defaults, or corrects future behavior. | E1 | User said global memory cannot automatically or reactively remember and called it a serious defect. | Active |
| AUTO-008 | Explicit durable non-sensitive cross-project preferences should be written automatically through yonghu-preferences instead of waiting for a separate save-memory command. | E1 | User requested active/passive global memory behavior and described the missing automatic memory as a serious defect. | Active |
| AUTO-009 | Memory system v2.2 should use a file-first balanced-write closed loop with L0-L3 read stack, evidence-backed project memory, temporal KG invalidation, and script validation before reuse. | E1 | User requested implementing memory system v2.2 complete closed-loop upgrade. | Active |
| AUTO-010 | Before creating any new durable rule, user preference, or long-memory entry, run a related-old-artifact global review across current rules, user-skills, profile entries, project rules when in scope, and long-memory evidence. Replace or supersede related old evidence, old rules, old user preferences, and old long memories with the new rule. If no related old artifact is found, terminate the durable-write task and report that no replacement target was found instead of silently creating a new durable rule. | E1 | User explicitly required an auto-triggered rule and preference: every new rule, user preference, or long memory must first globally review related old evidence/rules/preferences/long memories, replace them with the new one, and terminate if none are found. | Active |

## Content Asset Production

| ID | Preference | Evidence Level | Evidence | Status |
|---|---|---|---|---|
| CONTENT-001 | PAISHU content file design rules must passively trigger for PDF, PPT, Word, HTML, poster, card, report, and other content file deliverables. | E1 | User provided `内容文件设计规范_AI执行指令.md` and requested installation plus automatic passive triggering for content assets. | Active |
| CONTENT-002 | PAISHU article/style writing rules must passively trigger for articles, plans, schemes, reports, speeches, scripts, PPT text, proposals, and other written content deliverables. | E1 | User provided `文章风格创作指南_AI执行指令.md` and requested installation plus long-memory activation. | Active |
| CONTENT-003 | Content asset production should apply these PAISHU rules without waiting for explicit reminders, while staying passive for non-content tasks. | E1 | User explicitly required passive triggering whenever generating documents, files, plans, or content assets. | Active |
| CONTENT-004 | Formal HTML/PDF/DOCX/PPTX packages must share one content source and one frozen visual/semantic contract, then generate each carrier natively: HTML for semantic mobile/web reading and optional PDF print source, PDF from validated HTML print source through local Chrome headless print, DOCX with native Word structures and extractable text, and PPTX as an independent editable deck. HTML must not be treated as the universal layout master for DOCX or PPTX, and theme skins must be selected dynamically rather than locked to guochao or any single historical style. | E1 | User explicitly confirmed the cross-format native-carrier rule on 2026-07-28 and asked to write it into global preferences, long memory, and contract protocols. Superseded by CONTENT-005, which absorbs legacy format rules and makes the final output rule unique. | Superseded |
| CONTENT-005 | Formal file output must use one unique final output rule: `paishu-content-file-design/references/final-output-rule.md`. It absorbs the old HTML design-source rule, PDF / Word default-layout rule, PPTX hook, cross-format visual methodology, and historical output-format memory notes. Output file formats mean the requested delivery-file set among HTML, PDF, Word/DOCX, PPTX, XLSX, or their combinations; this is not a default full bundle and not a forced single-file decision. Every formal package must keep a design source file, defaulting to HTML design source unless the final rule accepts a narrower source. Old rule files are removed from active readable paths and may only remain as historical evidence or invalidation records, never as annexes, implementation details, trigger checklists, or parallel standards. | E1 | User explicitly requested on 2026-07-28 that original PDF/Word/HTML/PPTX rules be absorbed into the current rule, current rule become the only output rule, other rules be cleaned, repeated rules removed, every package keep a design source, and delivery formats depend on user need as file-format combinations. | Active |
| CONTENT-006 | Future files and content should use data as proof for important judgments, not as decoration or page filler. Include necessary, argued data for problems, opportunities, comparisons, priorities, risks, assumptions, and expected effects when reliable sources exist; do not force data into every paragraph or create pages full of numbers. If reliable data is missing, mark `待补充数据` / `需核实来源` or frame the point as logic / experience rather than inventing metrics. | E1 | User explicitly said data is proof for a scheme and asked future files/content to include argued data, but not require data everywhere because that causes pages full of numbers. | Active |

| CONTENT-007 | For WeChat Official Account, Xiaohongshu, Douyin image-post, or Douyin-video content, request `short-video-title-lab` only when a platform-native title-and-tag package is needed after facts, claims, target channel, and content form are frozen. Keep it explicit-only and support-only: the selected content Owner retains final delivery and consistency QA; heat tags require platform, category, and time-bound verification; test one variable at a time. | E1 | User explicitly authorized formally connecting 全平台标题与标签实验室 to the content-production system and persisting this reusable default. | Active |

## Output Location Defaults

| ID | Preference | Evidence Level | Evidence | Status |
|---|---|---|---|---|
| OUTPUT-001 | Default all generated content production deliverables and user-facing output files to `/Users/hinchamtsang/Downloads/Codex-Agent/输出/` unless the user explicitly specifies another path or the active project declares its own Chinese output root. | E1 | User asked whether `/Users/hinchamtsang/Downloads/Codex-Agent/` was also an output port and corrected that future output folder names should be Chinese. | Active |
| OUTPUT-002 | Default development artifacts, exported demos, build/report outputs, screenshots, archives, rendered previews, and handoff files to `/Users/hinchamtsang/Downloads/Codex-Agent/输出/` when they are outputs rather than source files and no project-local output contract overrides it. | E1 | User corrected that future generated-output folder names should be Chinese. | Active |
| OUTPUT-003 | Keep project source files, configs, tests, memory docs, and framework-required generated files in their project paths; use the output root for exported copies and deliverables. | E1 | The requested mandatory output folder is interpreted as an artifact/output landing rule while preserving project correctness and tool constraints. | Active |
| OUTPUT-004 | Use Chinese output folder names by default, including the root `输出/`, category folders such as `内容成品`, `开发输出`, `媒体素材`, `归档压缩`, `临时草稿`, and task folders such as `2026-08-11_行业方案交付包`. Keep English only for controlled product names, package identifiers, API/tool identifiers, or tool-required ASCII paths. | E1 | User explicitly corrected that output folder names should be Chinese going forward. | Active |

## Candidate Preferences

Use this section for observations that may become stable rules after confirmation.

| ID | Candidate | Evidence Level | Evidence | Confirmation Needed |
|---|---|---|---|---|

## Superseded Preferences

Keep old rules here when replaced by newer explicit preferences.

| ID | Old Preference | Superseded By | Reason | Date |
|---|---|---|---|---|
| OUTPUT-OLD-20260707 | Use `/Users/paishu/Desktop/GUANGHE-PAISHU-Output/` as the generated-output root. | OUTPUT-001 / OUTPUT-002 / OUTPUT-004 | User corrected the output folder to `/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/`. | 2026-07-07 |
| OUTPUT-OLD-20260811 | Use `/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/` as the generated-output root. | OUTPUT-001 / OUTPUT-002 / OUTPUT-004 | User corrected that future output folders should use Chinese names; this legacy root remains historical output evidence unless a separate migration or cleanup is approved. | 2026-08-11 |

## Change Log

| Date | Change | Evidence |
|---|---|---|
| 2026-09-27 | Added screenshot-matched V7 role title UI for task opening and node updates, combined with progress when applicable. | User attached the exact title style and required UI rendering. |
| 2026-09-27 | Added COMM-008 for one-block copyable bodies and YAML explanations while preserving rendered V7 UI. | User explicitly requested an additional global output-format rule. |
| 2026-09-27 | Kept the two code blocks in the Codex conversation bubble and required safe readable line wrapping. | User clarified bubble presentation and automatic wrapping intent. |
| 2026-09-27 | Replaced TypeScript and other main-body tags with Markdown only; recorded the directional half-width chat-bubble UI preference. | User explicitly updated the global output and bubble requirements. |
| 2026-09-27 | Added an explicit three-case boundary for Markdown and YAML. | User asked where each remaining format is used. |
| 2026-09-27 | Replaced the two-format restriction with a content-matched code-block matrix. | User requested flexible format selection with explicit boundaries. |
| 2026-09-27 | Required progress UI for staged tasks with evidence, direct answers for simple tasks, and removal of local Stop Hook files and trust state. | User explicitly clarified the trigger and no-retention preference. |
| 2026-09-27 | Made COMM-007 cards conditional and removed the forced final-card Stop Hook behavior while preserving real V7 role titles. | User said the every-task ending card felt imposed. |
| 2026-09-27 | Added V7.0 title and real Role Mesh displays to task opening and every task-node update, with an initial card. | User explicitly expanded the global rule and preference. |
| 2026-09-25 | Bound COMM-007 to the approved reusable card template and synchronous renderer, plus a same-message acceptance check. | User explicitly required the confirmed UI to appear consistently on every task update. |
| 2026-09-25 | Strengthened COMM-007 to require actual rendered inline UI cards for node-completion updates when supported, with text fallback only for a stated rendering limitation. | User accepted the article-task rendered cards as the intended effect and requested global persistence and updated Markdown. |
| 2026-09-25 | Expanded COMM-007 to compact node-completion progress UI with system appearance, `#CC7D5E`, and no timer or automation interruption. | User reviewed the draft and interactive sample and explicitly approved writing the global rule and preference. |
| 2026-08-24 | Added COMM-007 mandatory progress-percentage reporting for every task stop, pause, permission wait, blocker, and completion. | User explicitly requested this recurring reporting behavior and authorized writing it to global long memory and global rules. |
| 2026-08-22 | Added COMM-006 visualization-first dialogue output as a durable cross-project communication preference. | User explicitly required all future dialogue outputs to become visualized. |
| 2026-08-07 | Added CONTENT-007: explicit, owner-selected platform-native title-and-tag support through `short-video-title-lab`. | User authorized the formal content-system connection and durable preference. |
| 2026-08-11 | Updated generated-output root and folder naming defaults to Chinese names. | User asked whether `/Users/hinchamtsang/Downloads/Codex-Agent/` was also an output port and corrected that future output folders should use Chinese names. |
| 2026-08-12 | Added AUTO-010 related-old-artifact global review gate before creating new durable rules, user preferences, or long-memory entries. | User explicitly requested this as an automatic rule and user preference. |
| 2026-08-04 | Updated the visible assistant preference from the old celebrity-style matrix to `任务入口与路由专家刘亦菲`. | User confirmed the 16-role domain-expert naming plan and authorized execution. |
| 2026-08-06 | Added content data-proof preference. | User asked to write into paishu-cdo-agent, long memory, and user preferences that future files/content should include argued data where useful, without filling everything with numbers. |
| 2026-05-13 | Created initial durable user profile. | User requested `yonghu.skills`. |
| 2026-05-13 | Upgraded profile to governed evidence-based structure. | User requested more professional and detailed update rules. |
| 2026-05-13 | Added `AGENTS.md` as destination for project-level repeated requirements. | User requested AGENTS.md optimization. |
| 2026-05-16 | Added user skill evolution preference. | User requested 任务入口与路由专家 to evolve preferences into user skills. |
| 2026-05-16 | Added preferred address and 任务入口与路由专家/任务编排与交付专家 boundary. | User requested more humanized 任务入口与路由专家 and role allocation discussion. |
| 2026-05-16 | Added default assistant display name `刘亦菲`. | User requested this default for downstream installs. |
| 2026-05-30 | Added active skill surface limit preference. | User requested duplicate skill cleanup and keeping active skills under 200. |
| 2026-05-30 | Added current NewAPI/media-generation desktop software product focus. | User stated current main development direction. |
| 2026-05-30 | Added role-owned deferred professional skill loading preference. | User requested skill calling be assigned to roles instead of automatic default loading. |
| 2026-05-30 | Added prompt-structure-only governance preference for `AGENTS.md`. | User said `AGENTS.md` should not include ECC or other external prompt content. |
| 2026-05-30 | Added global user-skills index and auto-completion preference. | User clarified global path and self-repair expectations for user-skills index. |
| 2026-05-30 | Added single memory gateway, macOS compatibility, and multi-project memory separation preferences. | User requested one memory entry and correct global/project memory distinction on Mac. |
| 2026-05-30 | Added skill lifecycle governance and poisoning-review preferences. | User requested dedicated handling for new/deleted skills and safe skill installation. |
| 2026-05-30 | Captured global memory preference. | User said global memory cannot automatically or reactively remember and called it a serious defect. |
| 2026-05-30 | Captured global memory preference. | User requested active/passive global memory behavior and described the missing automatic memory as a serious defect. |
| 2026-05-30 | Captured global memory preference. | User clarified project memory should record project indexes, file explanations, structure, structured docs, sustainable optimization, and planning. |
| 2026-05-30 | Captured global memory preference. | User asked whether project memory needs replanning for sustainable memory intelligence, optimization, and plans. |
| 2026-05-30 | Captured global memory preference. | User said 任务入口与路由专家 can judge whether knowledge graph is needed: simple consultation does not need it, software development or long-term project updates should use it. |
| 2026-05-30 | Captured global memory preference. | User requested implementing memory system v2.2 complete closed-loop upgrade. |
| 2026-07-07 | Added PAISHU content asset production preferences. | User provided two content execution instruction files and required automatic passive triggering for documents, files, plans, and related content assets. |
| 2026-07-07 | Added mandatory output landing-folder preferences. | User designated `/Users/paishu/Desktop/GUANGHE-PAISHU-Output/` as the future folder for all content production, development outputs, and generated files, and requested long-memory enforcement. |
| 2026-07-07 | Changed output landing-folder subdirectories to Chinese names. | User confirmed the output directory should use Chinese subfolders. |
| 2026-07-07 | Updated mandatory output landing-folder preferences. | User corrected the output folder to `/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/` and asked to write it into long memory. |
| 2026-07-28 | Captured global memory preference. | User explicitly confirmed the cross-format native-carrier rule on 2026-07-28 and asked to write it into global preferences, long memory, and contract protocols. |

<!-- PAISHU_META updated_at=2026-09-27T13:03:12+08:00 last_verified_at=2026-09-27T13:03:12+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=profile.md@sha256:7d79c091405de46bffb4006282b7de9848613e0d735457d6c1e05db2c1823682 superseded_by=none -->
