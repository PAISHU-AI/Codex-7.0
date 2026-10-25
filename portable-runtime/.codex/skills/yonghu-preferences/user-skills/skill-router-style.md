# Skill Router Style

| Field | Value |
|---|---|
| Status | Active |
| Version | 2.19 |
| Owner | 任务入口与路由专家刘亦菲 + 任务编排与交付专家彼得·德鲁克 |
| Last Updated | 2026-09-15 |

## Purpose

Route to professional skills without bloating the main prompt or preloading unnecessary skill bodies.

## Trigger Conditions

- Any task that may need professional skills.
- Code, UI, API, Tauri, database, backend, security, testing, deployment, debugging, prompt/skill governance, or project memory work.

## Core Rules

- Default behavior: do not load professional `SKILL.md` bodies at 任务入口与路由专家刘亦菲 stage.
- 任务入口与路由专家刘亦菲 recommends role chain and candidate skills only; 任务编排与交付专家彼得·德鲁克 narrows the set.
- The active execution role owns professional skill loading:
  - 系统架构专家马丁·福勒 loads architecture/spec/API/database/UI planning skills.
  - 软件实现专家林纳斯·托瓦兹 loads implementation, API, frontend, backend, database, Tauri, or test skills.
  - 故障诊断专家布兰登·格雷格 loads debugging and verification skills.
  - 项目知识与状态专家蒂亚戈·福特 loads project-memory/docs skills.
  - 运行时治理专家吉恩·金 loads prompt/skill governance skills.
- Select the smallest useful set: normally 1 main professional skill and up to 2 supporting skills.
- Assign exactly one user-facing final-delivery owner for each task phase. Supporting
  skills return bounded handoffs to that owner and do not emit competing final artifacts.
- Apply the lightweight human-voice gate from `communication-style.md` to every user-facing natural-language final. Load `human-voice-polisher` only when substantive rewriting or diagnosis is useful, and keep it support-only under the final artifact owner.
- Do not load same-layer duplicate skills unless the task explicitly needs comparison.
- Prefer specialized skills over broad senior-role skills for focused tasks.
- Use broad skills only for new projects, whole-codebase review, scaffolding, or cross-layer architecture.
- High-risk skills need explicit relevance and command review: deploy, shadcn CLI, screenshot, browser automation, remote package CLIs, eval scripts, destructive commands.
- Route generic outcomes to a PAISHU capability owner first. Vendor Agent Skills remain explicit execution adapters selected under `provider-adapter-style.md`; they are never new active routes and never self-select from generic intent.
- Route `multimodal-architecture-analyst` passively in either of two bounded cases: it is
  `PRIMARY` when the final deliverable centrally depends on unified/cascade/hybrid
  architecture comparison, cross-component information flow or fit, product-output
  evidence boundaries, conditional recovery analysis, or correction of those technical
  claims; it is `SUPPORT` when another primary artifact contains material architecture
  claims whose correctness, acceptance, or safe wording depends on specialist judgment.
  An explicit `$multimodal-architecture-analyst` call forces participation, not primary
  ownership; final-artifact intent still selects the single delivery owner.
- If a skill is useful but archived, mention the restore option instead of silently substituting a weaker workflow.
- Exception: when `final-output-rule.md` selects a user-facing PPTX / PPT / deck or slide-file delivery format, use the native presentation production chain in this order: `ppt-master` for narrative, page structure, page types, and pre-assembly beautification; `gpt-image-ppt-expert` for the visual system, realistic image asset plan, `paishu-image-job/v1` compilation, asset naming, and QA; `gpt-image-visual-engine` as the sole execution dependency for the system built-in image surface identified by `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image`; then the requested implementation owner. Use `presentations:Presentations` or an equivalent native PPTX implementation layer for original `.pptx` output, and use `paishu-ppt-skill` only for HTML/web deck rendering. If the handoff specifically requires converting an existing HTML/web deck into an editable native `.pptx`, append `html-to-editable-pptx` as the conditional exporter stage. This chain is an implementation detail under the final output rule; it does not decide output scope, does not replace the required design source file, and does not create a parallel file-output standard. Do not produce these deliverables with only one member of the required chain unless the user explicitly overrides the rule for that task.
- Exception: an explicit “电商六把刀”, “六刀闭环”, “从差评到口语脚本完整跑完”, or equivalent end-to-end request may load the six-stage ecommerce chain defined below. This is one bounded production chain under `PAISHU Source Route`, not a second startup router or a seventh business skill.

## Explicit 88-source Alias Lookup

When the user explicitly writes the exact form `source:<source_slug>`, read
`yonghu-preferences/references/paishu-source-capability-registry.json` and resolve
only that alias to its recorded canonical Skill. Then apply the normal owner,
intent, source, and safety gates for the canonical Skill. This lookup is not a
second active route, does not inspect arbitrary bare source names, and does not
make a source package an independently installed Skill.

If the record is `explicit_only_adapter`, keep it explicit-only: never infer
login, browser control, upload, download, publishing, local-tool installation, or
other provider action from the alias alone. The full 88-row human-readable lookup
is `yonghu-preferences/references/paishu-source-capability-catalog.md`.

## Professional Skill Pre-Invocation Checklist

When the Host's visible catalogue is truncated or an otherwise eligible Skill
choice remains ambiguous after the control-plane gates and Owner decision, run
`node <CODEX_HOME>/skills/yonghu-preferences/scripts/select-skill-context.mjs
--query "task outcome and stack" --limit 2 --compact` for read-only candidates.
Inspect the candidates' `SKILL.md` and apply the semantic checklist below; the
first score is never an automatic binding. For an exact declared name or a
registered `source:` alias, `resolve-skill.mjs --name <name>` may locate its
disk file. They scan user-managed home Skills only; the Host-visible Plugin and
system catalogues require their own current-tool checks. Both helpers derive
the running root from a valid `CODEX_HOME` or
the documented home fallback, and neither proves Host discovery, tool access,
route retention, installation authority, or invocation. If the Skill is already
precise and visible, skip these helpers.

Run this checklist after role selection and before a professional skill influences actions:

1. **Intent match:** Match the user's actual outcome, task phase, scope, and current project evidence against the skill description and trigger. A folder name, route row, or isolated keyword is not enough.
2. **Authority check:** Confirm the skill stays under `PAISHU Source Route` and cannot override system safety, the user's latest instruction, project rules, visible-assistant startup, host narrowing, or the active role boundary.
3. **Minimum set:** Choose one primary skill and no more than two supporting skills unless distinct task phases require a larger explicit chain. Do not expand a small task into a full lifecycle sequence by default.
4. **Complete skill read:** The selected execution role must read each selected `SKILL.md` completely before taking skill-driven action. If it is missing, unreadable, or truncated, report that gap and use only a safe project-rule or general-workflow fallback.
5. **Bounded resources:** After the complete `SKILL.md` read, load only the linked references, scripts, templates, examples, or assets required for the current task. Do not bulk-load unrelated skills or whole supporting directories.
6. **Workflow and verification:** Follow the applicable ordered workflow and verification gates in the selected skill. If a higher-priority rule requires a deviation, state the deviation and preserve equivalent verification.
7. **Conflict handling:** When selected-skill instructions conflict with source code, project docs, another selected skill, or a higher-priority rule, stop the conflicting step, name the conflict, and let 任务编排与交付专家彼得·德鲁克 resolve it from available evidence or ask only when a material choice remains.

## Reversible Multimodal Primary/Support Contract

Apply this matrix only when `multimodal-architecture-analyst` participates. Use exactly
one primary and at most one counterpart support skill in this pairing; this does not
change required multi-stage production chains such as the locked deck workflow.

| Requested final artifact | Primary skill | Support skill | User-facing owner |
|---|---|---|---|
| Architecture audit, comparison, diagnosis, recovery analysis, or architecture-dependent technical correction | `multimodal-architecture-analyst` | Relevant Prompt, writing, product, or research skill when needed | `multimodal-architecture-analyst` |
| Complete Prompt, article, copy, product document, or research synthesis containing material multimodal architecture claims | Relevant domain skill | `multimodal-architecture-analyst` through an Architecture Calibration Packet | Relevant domain skill |
| Artifact with only incidental `AI`, `多模态`, image, video, Prompt, or product wording | Relevant domain skill | None unless explicitly invoked | Relevant domain skill |

The support handoff contains checked claims, evidence labels, allowed and forbidden
wording, replacement text, unknowns, and integration constraints. The primary may adapt
structure and tone but cannot downgrade evidence labels or turn hypotheses into facts.
For `只要 Prompt`, `最终版`, or `一键复制`, the single owner outputs one complete code
block; support packets, audits, scores, and build logs stay internal.

## Ecommerce Six Blades Routing Contract

Route each narrow intent to one independent Skill. Do not expand an isolated review,
market, content, knowledge-base, script, or rewriting task into the full chain.

| User intent | Selected Skill | Owned artifact |
|---|---|---|
| Clean, deduplicate, cluster, count, and trace ecommerce review complaints | `extract-ecommerce-review-pains` | review-pain-map |
| Cross product, audience, pain, and competitor scenes to identify a bounded niche entry angle | `identify-ecommerce-niche-angles` | niche-entry-map |
| Verify competitor content saturation, real whitespace, and demand evidence | `map-ecommerce-content-whitespace` | content-whitespace-map |
| Compile product and market evidence into a traceable six-module ecommerce knowledge base | `compile-ecommerce-knowledge-base` | commerce-master-kb |
| Forge evidence-bound three-part hook scripts from a verified ecommerce knowledge base | `forge-ecommerce-hook-scripts` | hook-script-batch |
| Rewrite 1–15 existing ecommerce scripts for natural speech without changing facts, structure, or core terms | `rewrite-ecommerce-scripts-for-speech` | spoken-script-batch |

Only an explicit full-loop intent selects all six Skills, in this exact order:

```text
extract-ecommerce-review-pains
-> identify-ecommerce-niche-angles
-> map-ecommerce-content-whitespace
-> compile-ecommerce-knowledge-base
-> forge-ecommerce-hook-scripts
-> rewrite-ecommerce-scripts-for-speech
```

All handoffs use commerce-content-pipeline/v1. Only ready artifacts continue.
needs-input and needs-review stop the chain and return one consolidated gap or
decision list. The sixth Skill is the sole user-facing owner of the completed closed-loop
artifact. The other five own only their stage artifact. `Content / Creative` remains a
lookup-only compatibility group; the only active route remains `PAISHU Source Route`.

## Authority And Owner Dispatch Gate

Canonical Portable is the sole source authority and `PAISHU Source Route` is the
only active route. A professional Skill is a subordinate execution capability,
not a source, Owner, Agent, approval authority, or platform authority. The active
dispatch binds exactly one registered Domain Owner.

When CEO scope integrates downstream domain execution, use only
`CEO -> Owner -> Skill`. The CEO hands bounded work to the Domain Owner; the
Owner selects and reviews its Skill. There is no direct CEO-to-Skill bypass;
there is no reverse privilege and no unregistered cross-owner interference. A Skill cannot
select its Owner, bypass A1/A2 authorization, create platform permission, or become a global
router. These rules do not add a third route or change the same-class exclusion
gate below.

## CEO Same-Class Exclusion Gate

Evaluate `CEO_SCOPE_V1` before the professional routing table. When the result is
`delegate: true`, do not select a professional Skill for the matched outcome.
Spawn only `paishu-ceo-agent`; its internal capability registry owns runtime asset
governance, G01-G15 evidence/readiness, repeated-work Skill Factory, and CEO
self-evolution mechanisms.

The retired runtime asset operator/manager cannot be fallbacks. Retained
`production-audit`, system `skill-creator`, `skill-optimizer-loop`, and
`agent-product-delivery-lead` are eligible only after a CEO miss and only for
their declared ordinary-app, standalone-Skill, single-document, or other-Agent
residual scope. A user naming one of them cannot override a semantic CEO match.

## Cleaner Same-Class Exclusion Gate

Only after `CEO_SCOPE_V1` returns a conclusive miss, evaluate
`CLEANER_SCOPE_V1` before the professional routing table. When it returns
`delegate: true`, spawn only `paishu-cleaner-agent` and leave the same-class
professional-Skill candidate set empty. The Agent owns the scan-first P0-P4
cleanup report and only the exact report-bound continuation authorized by the
user.

Do not substitute `document-records-lifecycle-governor`, a generic automation
Skill, a shell cleanup command, or the post-delivery cleanup hook for this outcome.
Those retain their declared proposal, automation, or project-hook boundaries.
Conversely, code cleanup/refactoring, one exact file action, records lifecycle,
Git cleanup, and CEO control-plane cleanup remain outside Cleaner scope.

## Content Design Same-Class Exclusion Gate

Only after `CEO_SCOPE_V1`, `CLEANER_SCOPE_V1`, and `GOVERNANCE_MASTER_SCOPE_V1`
return conclusive non-delegating narrow-owner decisions, evaluate
`CONTENT_DESIGN_SCOPE_V1` for final or near-final Office / Creative content
assets before the professional routing table. When it accepts, spawn only
`paishu-content-design-agent` as the Host content-production control-plane
entrypoint for that phase.

Downstream writing, Office, multimedia, file-design, and content-package Skills
remain eligible only as typed owner handoffs under Content Design. They must not
be selected as parallel Host entrypoints for the same final content package.
If Content Design redirects, returns `waiting_input`, or the current runtime
reports custom-Agent discovery `manual_check`, the Host may continue with the
narrow owner while preserving the content knowledge gate and reporting the
limitation.

Content Design is not a Skill, second CEO, remote publisher, provider adapter,
still-image executor, Office tool owner, or active route. It grants no approval,
platform permission, Live synchronization, Current rebuild, cleanup, deletion,
or Portable promotion authority.

## EXECUTIVE_OWNER_DISPATCH_V1 Gate

After every applicable control-plane gate resolves without retaining the task,
use this Host dispatch contract before the professional routing table when a
substantive task maps to a registered C-Level domain and needs Owner coordination
or professional Skills. It is not another active route.

Select exactly one primary Owner Agent from CTO, CFO, CIO, COO, CRO, CMO, CDO,
CCO, CBO, CNO, CQO, or CGO based on the final decision or artifact domain. The
legal paths are `paishu-ceo-agent -> Owner Agent -> professional Skill` or,
after a conclusive CEO miss and resolution of the other Host gates,
`Host -> Owner Agent -> Skill`. Cross-owner help uses bounded typed handoff;
Host, CEO, support Owners, and Skills may not bypass or replace the primary.

Only after the Owner is selected may it consult
`executive-skill-capability-map.json` for likely core, support,
provider-adapter, or handoff candidates. The map is advisory-only: it does not
change Skill files, bindings, frontmatter, triggers, routes, runtime logic, TOML
grants, authority, or permission. The Owner must still apply the pre-invocation
checklist and read each selected `SKILL.md` completely. If the target Agent is
not discovered, report `manual_check`; do not impersonate a spawned session.

## Professional Skill Routing

| Task | Preferred Skills |
|---|---|
| Project context | `project-context`, `source-driven-development-pro`, `project-maintenance` |
| Project memory | `project-assistant`, `project-maintenance`, `project-sync-audit` |
| Project evolution | `project-evolution`, `documentation-and-adrs`, `production-readiness-pro` |
| Early idea refinement, concept narrowing, or one-page concept before spec/prototype | `idea-refine`, `human-ai-semantic-translator`, `planning-and-task-breakdown` |
| Requirement interview, missing context extraction, or one-question-at-a-time clarification | `interview-me`, `human-ai-semantic-translator`, `planning-and-task-breakdown` |
| Consequential plan/design/implementation challenge pass or hidden-assumption review | `doubt-driven-development`, `architecture-review-pro`, `security-review-pro` |
| Ambiguous Agent product need, end-to-end Agent delivery, Agent architecture/runtime, RAG/grounding, or evaluation flywheel | `agent-product-delivery-lead` |
| MCP server design, implementation, repair, tool/resource/prompt contracts, transport, host integration, security, or MCP evaluation | `mcp-server-builder`, `api-connector-builder`, `agent-product-delivery-lead` |
| MVP idea or source document to one eval-first vertical prototype slice | `mvp-slice-builder` |
| Human language to model-ready specification, AI/technical language to plain language, or bounded terminology completion | `human-ai-semantic-translator` |
| User-facing natural-language de-AI polishing, rhythm repair, spoken-language adaptation, or robotic-pattern diagnosis | `human-voice-polisher` as support to the current final-delivery owner |
| Chinese micro, short, or medium article of roughly 100-2500 characters | `compact-article-writer`, with `human-voice-polisher` as optional final-pass support |
| Chinese long-form article over roughly 2500 characters or requiring deep multi-section development | `master-voice-writer`, with `human-voice-polisher` as optional final-pass support |
| Durable brand voice contract, channel overlays, voice scorecard, holdout tests, or drift audit | `brand-voice-governor` |
| Claim ledger, source mapping, evidence freshness, or pre-release factual audit for public-facing content | `content-evidence-auditor` as support to the current final-delivery owner |
| Organic-search or generative-answer content audit, intent brief, content-gap map, page plan, or refresh plan | `search-content-optimizer`, with `content-evidence-auditor` as optional support for material claims |
| Editorial intake, version lock, review gates, approval, preview, provider-neutral publish packet, or post-publication verification | `editorial-publishing-workbench` |
| Scanned PDF or document image to editable, page-traceable DOCX/XLSX/searchable artifact with confidence and visual QA | `scanned-document-reconstructor` |
| Structured data plus a reusable template to a validated personalized document, PDF, label, certificate, or email batch | `document-automation-mail-merge` |
| Formal whitepaper, research report, or position paper requiring a bounded research question, evidence matrix, methods, figures, limitations, and named review gates | `research-whitepaper-writer`, with `content-evidence-auditor` as optional claim-level support |
| Customer, project, or implementation case study requiring verified baseline, intervention, outcome, attribution, consent, anonymization, and claim-locked variants | `case-study-proof-builder`, with `content-evidence-auditor` as optional claim-level support |
| Podcast series or episode planning requiring research, guest preparation, timed rundown, recording plan, show notes, chapters, clip map, rights, metadata, or release preflight | `podcast-production-studio`, with media tools selected only for authorized recording or editing actions |
| Public-facing cross-language transcreation requiring a locale brief, terminology lock, brand and claim preservation, cultural adaptation, back-translation, semantic-delta review, and native QA | `multilingual-transcreation-governor`, with `brand-voice-governor` and `content-evidence-auditor` as optional support |
| Complete fiction or nonfiction book manuscript requiring developmental structure, chapter map, continuity, author decisions, style sheet, permissions, proof, or production handoff | `book-manuscript-editor`, with writing, evidence, legal, and production owners only as bounded support or downstream handoffs |
| Document or records collection requiring naming/version governance, authoritative-copy decisions, duplicate review, permissions planning, retention, legal holds, archive/transfer, or deletion proposals | `document-records-lifecycle-governor`, with legal/compliance review and `enterprise-collaboration-workbench` only for separately authorized provider actions |
| Approved documents requiring signer roles and order, identity/consent methods, signature fields, provider preflight, exact confirmation, envelope monitoring, completion evidence, or audit trail | `e-signature-workflow-operator`, with a qualified legal owner and an explicitly authorized provider adapter for any remote action |
| Oral walkthrough, transcript, recording, screenshots, existing material, or observed real operation requiring a versioned executable SOP/runbook with roles, prerequisites, evidence-bearing steps, checkpoints, exception branches, rollback, approvals, and drill records | `sop-runbook-builder`, with `policy-drafting-expert` only for policy/legal rules, `knowledge-base-architect` only for downstream knowledge publishing, and `runtime-automation-scripting` only for separately authorized implementation |
| Unified/cascade/hybrid multimodal architecture claims, cross-component fit or information-flow diagnosis, product-output evidence boundaries, or correction of a technical Prompt where those claims are central | `multimodal-architecture-analyst` |
| Source-first implementation | `source-driven-development-pro`, `source-driven-development`, `incremental-implementation` |
| Specs/plans | `spec-driven-development`, `planning-and-task-breakdown` |
| Domain vocabulary, bounded contexts, or deep module boundaries | `domain-modeling-workbench` |
| Cloud foundation, landing zone, provider selection, identity/network foundation, workload placement, region/residency, quota, or cost architecture | `cloud-foundation-workbench` |
| Data platform, warehouse/lakehouse selection, analytical contract, semantic metrics, governed query, analytical AI/ML, lineage, or impact analysis | `data-platform-workbench` |
| Enterprise email, calendar, chat, documents, meetings, approvals, tasks, notes, workplace knowledge, or cross-provider collaboration | `enterprise-collaboration-workbench` |
| Seller, marketplace, store, product, advertising, inquiry, conversion, sourcing, logistics, transaction, catalog, or remote commerce operations | `commerce-operations-workbench` |
| Explicit complete ecommerce six-stage content loop from review evidence to spoken scripts | `extract-ecommerce-review-pains`, `identify-ecommerce-niche-angles`, `map-ecommerce-content-whitespace`, `compile-ecommerce-knowledge-base`, `forge-ecommerce-hook-scripts`, `rewrite-ecommerce-scripts-for-speech` |
| Architecture review/refactor | `architecture-review-pro`, `backend-design`, `code-simplification` |
| Code review | `code-review`, `architecture-review-pro`, `security-review-pro` |
| Docs/ADR | `docs-rules`, `documentation-and-adrs`, `docs-index-maintainer` |
| PAISHU content assets | `paishu-content-asset-guidelines` |
| Still-image generation, editing, localization, or variants | Read `image-generation-governance-style.md`; select one owner from `image-generation-registry/v1`, compile `paishu-image-job/v1`, then use `gpt-image-visual-engine` |
| Native PPTX / PPT file output | `ppt-master`, `gpt-image-ppt-expert` -> `gpt-image-visual-engine`, `presentations:Presentations` or equivalent native PPTX implementation |
| HTML/web deck or deck PDF output | `ppt-master`, `gpt-image-ppt-expert` -> `gpt-image-visual-engine`, `paishu-ppt-skill` |
| Existing HTML/web deck to editable `.pptx` | `ppt-master`, `gpt-image-ppt-expert` -> `gpt-image-visual-engine`, `paishu-ppt-skill`, `html-to-editable-pptx` |
| PPT strategy-only discussion with no output file | `ppt-master` |
| PPT visual asset package only with no deck output | `ppt-master`, `gpt-image-ppt-expert` -> `gpt-image-visual-engine` |
| Reference websites, screenshots, existing artifacts, or taste signals to a traceable cross-surface `DESIGN.md`, design decision record, and implementation handoff | `design-contract-workbench` |
| UI design | `frontend-design-pro`, `ui-taste-pro`, `anthropic-frontend-design` |
| UI implementation | `frontend`, `anthropic-frontend-design`, `frontend-design-pro` |
| UI polish | `ui-polish-pro`, `ui-taste-pro`, `design-review` |
| UI motion / React animation | `gsap-react`, `frontend`, `ui-polish-pro` |
| UI accessibility | `accessibility`, `web-design-guidelines`, `frontend-design-pro` |
| UI redesign | `redesign-existing-projects`, `ui-polish-pro`, `design-review` |
| Visual mockup/image-to-code | `gpt-image-frontend-web` or `gpt-image-frontend-mobile` -> `gpt-image-visual-engine`, then `image-to-code` |
| FPV / aerial path video from a still image | `fpv-camera-path-director`, `seedance-prompt` |
| shadcn/ui | `shadcn` |
| React/Next performance | `vercel-react-best-practices`, `performance` |
| Frontend engineering | `frontend`, `frontend-design-pro`, `data-fetching-state` |
| Web app | `web-app`, `auth-integration`, `data-fetching-state` |
| Desktop app | `desktop-app`, `tauri-pro`, `api-driven-app` |
| Figma usage | `figma-use`, `figma-to-code`, `figma-implement-design` |
| Figma design/library | `figma-generate-design`, `figma-generate-library`, `figma-create-design-system-rules` |
| Figma code connect | `figma-code-connect-components`, `figma-use` |
| API-driven app | `api-driven-app`, `data-fetching-state`, `error-handling` |
| NewAPI/media gateway | `newapi`, `api-integration-specialist`, `api-driven-app`, `api-client` |
| Third-party API/OAuth/webhook | `api-integration-specialist`, `api-driven-app`, `api-connector-builder`, `api-client` |
| API contract/interface | `api-and-interface-design`, `api-design`, `api-driven-app` |
| Auth/session | `auth-integration`, `security-review-pro`, `api-driven-app` |
| Data fetching/state | `data-fetching-state`, `frontend`, `api-driven-app` |
| Backend implementation | `backend`, `backend-design`, `senior-backend` |
| Backend architecture | `backend-design`, `senior-backend`, `architecture-review-pro` |
| Tauri | `tauri-pro`, `tauri`, `desktop-app` |
| Desktop native QA | `windows-desktop-e2e`, `tauri-pro`, `webapp-testing-pro` |
| Database/Postgres | `database-pro`, `postgresql-pro`, `supabase-postgres-best-practices` |
| Global vector knowledge retrieval / ingestion | `paishu-vector-knowledge-service`, `knowledge-base-architect` |
| Migration/deprecation | `migration-deprecation-pro`, `deprecation-and-migration`, `database-pro` |
| Security review | `security-review-pro`, `security-threat-model`, `security-best-practices` |
| Security scanning | `security-scan`, `security-bounty-hunter`, `security-review-pro` |
| Testing/TDD | `tdd-pro`, `testing`, `e2e-testing` |
| Debugging/error recovery | `diagnose-pro`, `debugging-and-error-recovery`, `error-handling` |
| Browser testing | `playwright`, `playwright-interactive`, `browser-testing-with-devtools` |
| UI/browser QA | `webapp-testing-pro`, `anthropic-webapp-testing`, `screenshot` |
| Performance | `performance`, `vercel-react-best-practices`, `latency-critical-systems` |
| CI/CD/deploy | `ci-cd-and-automation`, `devops`, `deployment-patterns` |
| Provider deploy | `cloudflare-deploy`, `vercel-deploy`, `netlify-deploy`, `render-deploy` |
| Release packaging | `release-packaging`, `ship-pro`, `production-readiness-pro` |
| Release QA | `qa-pro`, `production-readiness-pro`, `webapp-testing-pro` |
| Observability | `observability-and-instrumentation`, `sentry`, `production-readiness-pro` |
| Git workflow | `git-workflow-and-versioning`, `github-ops` |
| GitHub operations | `github-ops` |
| Structured text parsing | `regex-vs-llm-structured-text` |
| Prompt/skill governance | `skill-governance`, `professional-skill-factory`, `yonghu-preferences` |
| Large external Agent Skill catalogues, awesome lists, marketplace indexes, or link-only skill repositories | `agent-skill-catalog-intake`, `skill-governance` |
| Context engineering | `context-engineering-pro`, `yonghu-preferences`, `project-context` |

For a requested Skill artifact, `professional-skill-factory` is the production capability after the Host and primary Owner gates. Read `qixindongnian` only for an unresolved problem candidate and `human-ai-0to1-1to100` only for a real methodology gap. Long-source multi-Skill distillation, architecture selection, evaluation, and packaging are conditional methods inside the factory; they do not create competing routes.

## Forbidden Behaviors

- Do not call UI skills for non-UI tasks.
- Do not call `gsap-react` for ordinary static UI design; use it only for React/Next.js animation implementation, GSAP, ScrollTrigger, timeline animation, parallax, complex interaction motion, or animation cleanup/debugging.
- Do not call deployment skills unless the user requests deploy/hosting/publish/setup.
- Do not use user-skills as replacement for professional skills.
- Do not eagerly read professional skill bodies just because a task is broad; route first, load only after the active role is selected.
- Do not use a professional Skill as a Host entrypoint when
  `EXECUTIVE_OWNER_DISPATCH_V1` requires one registered primary Owner Agent, and
  do not treat the advisory capability map as a grant or router.
- Do not install or invoke a third-party meta-skill as a second startup router, global skill governor, or automatic full-lifecycle dispatcher.
- Do not route generic email, collaboration, cloud, Agent, commerce, data, or media intent directly to a vendor adapter; load the PAISHU owner first, then invoke the chosen adapter explicitly after capability and authority checks.
- Do not route to `multimodal-architecture-analyst` from isolated words such as `AI`, `多模态`, `图片`, `视频`, `Prompt`, or a product name. Generic Prompt polishing, media production, marketing copy, software architecture, and product complaints remain outside this skill unless the requested deliverable materially depends on its architecture/evidence judgment.
- Do not load the complete ecommerce six-stage chain from isolated words such as `电商`, `差评`, `内容`, `知识库`, `钩子`, or `脚本`; route only the narrow stage that owns the requested artifact.
- Do not introduce a seventh ecommerce orchestrator Skill. The global routing contract and commerce-content-pipeline/v1 artifacts perform orchestration.
- Do not route a generic article, report, testimonial, audio edit, literal translation, or software localization task to the P1 content suite from an isolated format word. `research-whitepaper-writer` requires a research contract; `case-study-proof-builder` requires case proof; `podcast-production-studio` requires an episode production packet; and `multilingual-transcreation-governor` requires cross-market intent adaptation.
- Do not route a generic long document, isolated `SOP` word, folder cleanup, contract review, PDF field edit, or email approval task to the P2 suite. `sop-runbook-builder` requires a real repeatable operating path and owns neither company policy nor knowledge-base organization; `book-manuscript-editor` requires book-scale editorial governance; `document-records-lifecycle-governor` remains proposal-only and never deletes or changes permissions; `e-signature-workflow-operator` requires an approved locked document and cannot perform a remote action without a real authorized provider and exact confirmation.
- Do not treat an explicit support-skill call as permission to create a second user-facing
  final artifact or to displace the skill that owns the requested final artifact.
- Do not produce PPT/PDF/HTML deck or slide file outputs with only `ppt-master`, only `paishu-ppt-skill`, only `presentations:Presentations`, or only `gpt-image-ppt-expert`. File outputs include `.ppt`, `.pptx`, `.pdf`, `.html`, browser decks, and deliverable slide packages. The required chain is `ppt-master` -> `gpt-image-ppt-expert` -> `gpt-image-visual-engine` -> requested implementation owner. Use `presentations:Presentations` or equivalent native PPTX implementation for original PPTX, `paishu-ppt-skill` for HTML/web decks, and append `html-to-editable-pptx` only when converting a completed HTML/web deck to an editable native `.pptx`.

## Acceptance Checks

- Selected skills are necessary and sufficient.
- High-risk skill use is gated.
- Missing skills are reported with fallback.
- Professional skill bodies were loaded only by the execution role that needed them.
- Every selected `SKILL.md` was read completely before skill-driven action, and linked resources were loaded only when required.
- Selection was based on task intent and project evidence rather than isolated keyword matching.
- Each task phase has exactly one user-facing final-delivery owner; supporting skills
  provide bounded handoffs and do not compete for final output.
- When the multimodal skill participates, its `PRIMARY`/`SUPPORT` role follows the
  requested final artifact, and Prompt-only output remains one complete code block.
- After changing routes, `node scripts/verify-skill-routes.mjs` passes and every route target resolves to an active `SKILL.md` name.
- PPTX / PPT / deck file outputs confirm `final-output-rule.md` selected the deck delivery format first, a design source file was preserved, `pptx_visual_enrichment` was frozen for polished PPTX, then the native presentation chain was used in order: `ppt-master` -> `gpt-image-ppt-expert` -> `gpt-image-visual-engine` -> requested implementation owner. Original native PPTX uses `presentations:Presentations` or equivalent native PPTX implementation; HTML/web deck uses `paishu-ppt-skill`; HTML/web deck to editable `.pptx` additionally confirms `html-to-editable-pptx` was used.
- Ecommerce single-stage intents select exactly one of the six Skills; explicit full-loop intents select all six in fixed order, stop on non-ready status, and leave final delivery ownership with `rewrite-ecommerce-scripts-for-speech`.
- P1 content intents select only the matching whitepaper, case-study, podcast, or transcreation owner; optional evidence, brand, media, and domain reviewers remain bounded support or downstream implementation owners.
- P2 content and office intents select only the matching manuscript, records-lifecycle, electronic-signature, or real-operation SOP owner; policy drafting, knowledge publishing, automation activation, deletion, permission mutation, signing, provider setup, and remote actions remain separate responsibilities and require their own authority.
- Executive-domain Skill selection occurred only after exactly one registered
  primary Owner Agent was selected; support Owners used bounded handoff and the
  capability map remained advisory-only.

## Change Log

| Date | Change | Evidence |
|---|---|---|
| 2026-08-04 | Added `EXECUTIVE_OWNER_DISPATCH_V1` before the professional routing table, with one primary C-Level Owner Agent and advisory-only capability-map use. | Runtime Prompt Revision 6.0.1 and executive Owner routing controls. |
| 2026-07-19 | Added the second Custom-Agent exclusion gate for `paishu-cleaner-agent` after CEO miss and before professional Skill routing. | User requested passive automatic cleanup routing without turning a Custom Agent into a Skill or new route. |
| 2026-07-18 | Added a bounded real-operation route for compiling oral walkthroughs, source materials, and observed work into evidence-backed SOP/runbook packets with exception, rollback, approval, and drill gates; policy, knowledge publishing, automation, and live actions remain separate owners. | User explicitly requested the supplemental `sop-runbook-builder` Skill and defined its distinction from policy drafting and knowledge-base organization. |
| 2026-07-18 | Added three bounded P2 routes for book-scale editorial governance, proposal-only document records lifecycle, and provider-neutral electronic-signature preparation/reconciliation with destructive and remote actions separately authorized. | User explicitly requested continuation of the third batch from the reviewed content and office capability-gap list. |
| 2026-07-18 | Added four bounded P1 content routes for evidence-led whitepapers, proof-led case studies, provider-neutral podcast production packets, and meaning-locked multilingual transcreation without displacing generic writing, media, i18n, or domain owners. | User approved execution of the second batch from the reviewed content and office capability-gap list. |
| 2026-07-18 | Added global lightweight human-voice support, a 100-2500-character compact-article owner, and a globally callable long-form owner with one final-delivery owner preserved. | User approved the writing-stack positioning and explicitly required the de-AI auxiliary capability to apply globally. |
| 2026-07-17 | Added six narrow ecommerce stage routes plus one explicit-only six-stage closed-loop contract using commerce-content-pipeline/v1, with no seventh business Skill or second active route. | User requested six independently usable Skills and one composable closed loop, followed by global installation and packaging. |
| 2026-07-17 | Added the reversible one-primary/one-support multimodal contract, material-claim support routing, explicit-participation-not-ownership rule, and a single user-facing final-delivery owner. | User requested a general-skill pairing that can work in either direction without responsibility pollution and asked for complete closure. |
| 2026-07-17 | Changed `multimodal-architecture-analyst` from explicit-only to a bounded dual trigger: explicit `$skill` override plus central-intent passive routing with negative controls. | User required the three explicit call patterns to remain available while equivalent execution tasks can trigger passively without contaminating generic Prompt, media, product, or software-architecture responsibilities. |
| 2026-07-17 | Added a narrow MCP server route owned by `mcp-server-builder`, with repository-native connectors and end-to-end Agent delivery as secondary handoffs. | Selectively adapted the only material capability gap from `composio-community/awesome-codex-skills` without importing its Rube/Composio provider catalogue. |
| 2026-07-17 | Added a PAISHU-owned pre-invocation checklist for intent matching, authority, minimum skill sets, complete selected-skill reads, bounded resource loading, conflict handling, and verification. | Selectively absorbed non-conflicting mechanisms from the addyosmani/agent-skills using-agent-skills source without installing its meta-router. |
| 2026-07-17 | Added a narrow passive route for turning reference evidence and ambiguous visual taste into a cross-surface design contract before implementation. | User requested selective absorption of `nexu-io/open-design`; 162 upstream entries were reviewed and distilled into one platform-neutral owner instead of bulk installation. |
| 2026-07-17 | Added PAISHU-owned collaboration and commerce routes; vendor Agent Skills are explicit-or-PAISHU-selected adapters rather than generic intent owners. | User required large-vendor Agent Skills to work for PAISHU and fill capability gaps without vendor lock-in. |
| 2026-07-17 | Replaced three Google-only routes with provider-neutral cloud/data workbenches and merged reusable Agent/RAG/evaluation mechanisms into `agent-product-delivery-lead`; provider adapters now load only after capability and authority checks. | User clarified that Codex Agent must retain useful local and platform-neutral behavior when Google CLIs/connectors are unavailable. |
| 2026-07-16 | Added three narrow, passive Google routes for governed cloud foundations, Gemini/Agent Platform, and data-platform workflows. | User requested continued selective absorption of `google/skills`; 78 upstream skills were reviewed and rewritten into three bounded PAISHU workbenches instead of being bulk-installed. |
| 2026-07-16 | Added a narrow intent route for domain vocabulary, bounded-context clarification, and deep module-boundary design through `domain-modeling-workbench`. | User approved automatic narrow routing after the reviewed PAISHU skill was promoted to portable/live runtime. |
| 2026-07-11 | Added conditional fourth exporter `html-to-editable-pptx` for existing HTML/web deck to editable `.pptx` conversion. | Owner full-runtime skill fusion found the package-only skill and installed it into portable/live runtime. |
| 2026-05-16 | Created V5.0 professional skill router. | User requested skills routing to move out of main prompt. |
| 2026-05-30 | Trimmed routing to canonical active skills after archiving optional and duplicate skills under the 200-skill target. | User requested cleanup because 400+ installed skills were too many and largely redundant. |
| 2026-05-30 | Added role-owned, on-demand professional skill loading and restored NewAPI/media-product production routes. | User requested default non-autoload skills and role-based precise calling for lower context cost. |
| 2026-05-30 | Routed away from archived duplicate and incompatible skills, preferring `*-pro` and PAISHU-NB core skills. | User approved cleanup to keep stronger usable skills as default routes. |
| 2026-05-30 | Added explicit UI implementation route to `anthropic-frontend-design` for generated web interfaces. | User asked whether UI generation can intelligently call UI skills. |
| 2026-05-30 | Filled specialist routing gaps for review, docs, accessibility, Figma, deploy providers, app state, release QA, migrations, and project context. | User requested all identified routing gaps be completed. |
| 2026-05-30 | Added reusable route-target validation as an acceptance check. | User requested all routing and skill usability gaps be fully closed. |
| 2026-05-31 | Added narrow `gsap-react` route for React/Next.js interaction animation without making ordinary UI design auto-load animation skills. | User installed GSAP React skill and requested role-trigger integration. |
| 2026-07-07 | Added PAISHU content asset route for documents, plans, reports, decks, articles, cards, posters, and other Office / Creative deliverables. | User requested content file design and article style instructions to be installed and passively triggered. |
| 2026-07-08 | Added locked PPT/PDF/HTML deck routing trio: `ppt-master` -> `gpt-image-ppt-expert` -> `paishu-ppt-skill`. | User approved merging the PPT Trio router snippet after installing ppt-trio-skill-pack-2026-07-08-v3. |
| 2026-07-15 | Added a narrow route for the local PostgreSQL + pgvector knowledge service. | User requested a complete global backend database-level vector knowledge base. |
| 2026-07-15 | Added `mvp-slice-builder` for narrow eval-first MVP slicing and prototype implementation, with production ownership remaining in `agent-product-delivery-lead`. | User approved rewriting two reviewed MVP packages into one safer canonical skill. |
| 2026-07-18 | Added the CEO same-class exclusion gate before professional Skill selection. | User required `paishu-ceo-agent` to be the sole entrypoint for equivalent runtime, Skill-factory, and CEO-evolution work. |
| 2026-07-18 | Replaced handwritten still-image model routes with one generated vertical registry and the thin GPT-Image visual engine. | User approved the canonical PAISHU image Skill system. |
| 2026-07-17 | Added `human-ai-semantic-translator` for bidirectional human/model semantic translation with labeled bounded completion and high-risk ask gates. | User requested a terminology translation skill that also completes incomplete expression across professional domains. |
| 2026-07-17 | Added four PAISHU adaptations from `addyosmani/agent-skills`: idea refinement, requirement interviewing, doubt-driven challenge review, and observability instrumentation. | User requested selective absorption, installation, creation, persistence, and cleanup for the upstream skill repository. |
| 2026-09-15 | Added optional read-only candidate and exact-name helpers after Host gates; disk results remain candidate evidence. | User approved functional absorption of the system-adapted framework. |
| 2026-09-25 | Made `professional-skill-factory` the sole general Skill production capability after retiring five overlapping installed entries. | User requested exact five-Skill retirement after capability migration. |

<!-- PAISHU_META updated_at=2026-09-25T15:30+08:00 last_verified_at=2026-09-25T15:30+08:00 authority_scope=portable source_hash=sha256:b33ef53ee1acca041ae9797e11f00ef3cfaad2d84f59089be05f92f9ef9f1db6 freshness_status=current supersedes=user-skills/skill-router-style.md@sha256:2ef32c9074c94fcb4fb1d2081b0409484c877f490299cbc8ed69f64493567837 -->
