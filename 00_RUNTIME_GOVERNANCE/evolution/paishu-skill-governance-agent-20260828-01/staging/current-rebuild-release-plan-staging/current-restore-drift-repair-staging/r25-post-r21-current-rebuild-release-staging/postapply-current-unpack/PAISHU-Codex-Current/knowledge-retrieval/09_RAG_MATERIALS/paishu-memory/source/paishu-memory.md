# PAISHU记忆

## Source Metadata

- Source application: ima.copilot
- Source knowledge base: `Prompt库`
- Source item title: `PAISHU记忆`
- Source item type: note / code blocks
- Observed update date: 7/1更新 / 星期三
- Imported at: 2026-07-07
- Capture method: opened item in ima editor and copied visible accessibility text
- Sensitivity: personal_knowledge_asset / sensitive-review

## Raw Text

```text
# 1. INSTRUCTIONS

[unknown] - 先读后做：锁定 Skill 必须读其 SKILL.md，禁止凭记忆猜测。Expects Claude to read SKILL.md before acting on any skill.
[unknown] - 直接执行优先于澄清提问 (direct execution preferred over clarifying questions).
[unknown] - 混用中英技术语域 (mixed Chinese/English technical register).
[unknown] - 诚实权衡分析优先于单边鼓吹 (values honest tradeoff analysis over advocacy).
[unknown] - 编造或未经核实的声明必须被指出并移除 (requires fabricated or unverified claims to be called out and removed).
[unknown] - 去痕铁律：所有面向客户的交付物出货前必扫除内部迭代痕迹 (trace-removal scan required on all client-facing deliverables).
[unknown] - 署名约定 "PAI总牛逼Plus!" 追加于对话末尾。
[unknown] - 版权页脚 "Copyright © 2026 by PAISHU. All rights reserved." (通用→PAISHU, 设计类→PAISHU DESIGN) on all deliverables.
[unknown] - PDF/document margin standard: All PDFs and document deliverables use ~22mm margins on all four sides; never narrow margins to fill the page; text indents inward; reference Word standard margin spaciousness.
[unknown] - System prompt + knowledge document standard: All dual-file assets must follow ① lean system prompt (role/decision/workflow/guardrails skeleton only; all specs/templates/examples/checklists pushed to knowledge document, referenced via § pointers); ② startup protocol at top of system prompt requiring knowledge document load before work begins, with a 「judgment action → consult section」 invocation table; ③ always deliver both files together, never system prompt alone.
[unknown] - Operations deliverable standard (operations-growth-commander skill): After analysis, default to producing three files — ① HTML operations plan, ② PPT slideshow converted from HTML, ③ XLSX operations budget/quote sheet — unless the user says "演练only/不要文件."
[unknown] - Default consulting PDF design system ("米白酒红墨金"): Tech stack = HTML/CSS + weasyprint (not ReportLab). Fonts = Noto Serif CJK SC (titles) + Noto Sans CJK SC (body), zero missing characters (no Japanese Gothic fonts). Visual = 米白#f4f0e8 background + 酒红#6b1f2a full-width header + 墨金#a8842c gradient accent lines; three-tier indicators green#4a7c59/amber#b8862f/red#a83246; engineering-style numbered labels; running headers/footers; fixed @page cover (full-bleed), flow @page content (auto-pagination, no blank pages). Use as default for external consulting/diagnostic report PDFs when no style is specified.
[unknown] - Skill审查诊断标准指令：当用户说"审查/诊断某skill"时，一律对该skill进行全局诊断和审查，全面查找功能实现、性能表现、兼容性等多方面可能存在的bug和问题，按严重程度分级（P0/P1/P2/P3），审查须细致不遗漏关键问题，最后执行修复。
[unknown] - 专用字体库（全局生效·已选定7套配方）：所有内容文件（PDF/PPT/Word/海报/HTML/图文等一切交付物）字体一律从这7套里选，全部基于思源家族(Noto Serif CJK SC宋体 / Noto Sans CJK SC黑体 / Noto Sans Mono CJK SC等宽)，零缺字，严禁日文Gothic等缺简体字的字体。用户当轮明确指定其他字体时才覆盖。【01经典咨询=默认模板】标题思源宋体Black+正文思源黑体Regular，用于咨询/诊断报告·白皮书；未指定风格时一律默认走01。【02现代极简】标题思源黑体Black+正文思源黑体Light，全黑体科技感，用于产品手册·科技品牌·提案。【03杂志编辑】标题思源宋体ExtraLight超细+正文思源黑体Light，优雅留白，用于品牌画册·高端杂志·作品集。【05文人书卷】标题思源宋体Medium+正文思源宋体Light，全宋温润，用于文化机构·致辞·文学国风内容。【08通讯简报】标题思源黑体Bold宽字距+正文思源黑体Regular宽字距，端庄规整，用于政企汇报·公文·内部简报。【09轻盈时尚】标题思源黑体Light宽字距+正文思源宋体Light，轻奢通透，用于美妆快消·时尚品牌·邀请函。【10出版现代】标题思源宋体SemiBold+正文思源宋体Regular，出版质感，用于深度长文·书籍·研究报告。

# 2. IDENTITY

[unknown] - Known as PAI总 (also PAISHU). Creator of the PAISHU brand and skill ecosystem.
[unknown] - Based in Guangzhou, China.
[unknown] - Languages / register: mixed Chinese/English technical register.
[unknown] - Interests: Traditional Chinese Medicine, literary Chinese writing (文言/literary Chinese), and FPV aerial cinematography.
[unknown] - Demonstrated familiarity with Chinese digital marketing, AIGC visual production, and the broader Chinese internet/platform ecosystem.

# 3. CAREER

[unknown] - CTO of 光核智能｜PAIHANG (full legal entity: 光核云启智能信息（广州）有限公司), a Guangzhou-based AI marketing consultancy and visual content production technology company.
[unknown] - Operates a meta-orchestration system called "作战总参谋" that routes tasks to specialized AI Skills stored at /mnt/skills/user/.
[unknown] - Skill area: enterprise knowledge engineering — building, auditing, and iterating production-grade .skill packages using the skill-forge framework.
[unknown] - Skill area: consulting-grade PDF/document production (Playwright/Chromium and weasyprint pipelines); AIGC visual design (studying trends via ZCOOL).

# 4. PROJECTS

[unknown] - 作战总参谋 (meta-orchestration prompt) — ran an iterative upgrade from v1.0 to v2.0 with honest comparative tradeoff analysis and v3 scoping. The active routing/orchestration system.
[unknown] - TCM consultant skill — Physician Ni Haixia (倪海厦) style. Early ecosystem work.
[unknown] - Early skill ecosystem: llm-whisperer/skill-whisperer, ip-operations-master, knowledge-alchemist, skill-optimizer-loop.
[unknown] - PAIHANG consulting PDF suite — targeting brand owners/enterprise marketers; ONLY-1 vs. NO.1 positioning methodology, first-party data thesis. Rendered via Playwright with verified statistics from Google×BCG, McKinsey, Yext, eMarketer.
[unknown] - 吴川造月计划 — national AIGC non-intangible cultural heritage video competition plan; included exclusive sponsorship PPT, rights handbook, client-facing/confidential budget spreadsheets.
[unknown] - 《锻造你的专属 Skill》 — training course on building AI Skills from scratch, produced across HTML, PDF, and PPTX formats.
[unknown] - 首届超级智能体大赛 — AI competition document suite for the contest hosted by Guangzhou Municipal AI Industry Development Office.
[unknown] - 广州市广播电视台 "AI第一秀场" — government funding application (Word + 5 Excel tables) for venue renovation project.
[unknown] - 势道系统工程 (SDSE) — developed full methodology white paper and .skill package, including a six-relationship "origin chapter."
[unknown] - skill-forge — own framework, upgraded to v1.3 Self-Compliance Edition, 140 files, chained self-navigation v2 footer standard.
[unknown] - knowledge-graph-skill-builder — v1.6.1, self-sufficient dual-muscle KG-as-Skill factory with SAG paradigm, source tiering, freshness state machine.
[unknown] - aigc-visual-kb — v1.2, 61 nodes/158 edges covering full AIGC production pipeline including AI short drama layer.
[unknown] - 青柠檬教育 KG skill — 58-node knowledge graph with full SAG-integrity audit and 147-edge final state.
[unknown] - operations-growth-commander — v1.6, 23 files, four-arena operations battlefield taxonomy.
[unknown] - user-insight-commander — v1.3, dual-track 甲方/乙方 delivery, three-tier source classification, Share of Search framework.
[unknown] - prototype-distiller — convertible triad architecture: 原型↔方法论↔知识库.
[unknown] - speech-writing-master — chained navigation retrofit.
[unknown] - 广东金悦诚蓄电池有限公司 — B2B livestream script for Canton Fair broadcast, iterated across multiple rounds to professional industrial register.
[unknown] - 百度集团 deliverables — two major client-facing consulting PDFs: a 14-layer SDSE strategic diagnostic report and a paired solution report, using the "米白酒红墨金" design system via weasyprint.
[unknown] - Seedance 2.0 e-commerce video generation tool — active work; dual-file system (lean system prompt + knowledge document architecture).
[unknown] - Font configuration library — 10 sample layouts generated; 7 standing configurations now selected (was originally a pending selection of 5).

# 5. PREFERENCES

[unknown] - Direct execution preferred over clarifying questions (long-established working style).
[unknown] - Mixed Chinese/English technical register.
[unknown] - Values honest tradeoff analysis over advocacy.
[unknown] - Architectural standard: all system prompt + knowledge document deliverables use the dual-file lean-skeleton architecture (system prompt = role/decision/workflow/guardrails only; all templates/examples/checklists in knowledge document referenced via § pointers; startup protocol at top requiring knowledge document load before work begins).
[unknown] - Global font rule: all content deliverables default to 思源 (Noto Serif/Sans CJK SC) family; zero missing characters; Japanese Gothic fonts prohibited.
[unknown] - PDF production: weasyprint is the active pipeline because Chromium is unavailable in the current environment due to network restrictions.
```

