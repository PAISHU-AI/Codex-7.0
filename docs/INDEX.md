# Docs Index

Read When: Before changing current runtime assets, project memory, knowledge governance, portable-runtime packaging, migration, or delivery workflow.
Owner: Project assistant + Rule Governor.
Update Trigger: A durable document, current operating contract, active package, portable authority, or runtime mirror changes.
Validation: Every durable file below exists; run the project-memory and evidence audits.

| Path | Purpose | Read When | Owner | Update Trigger | Validation |
|---|---|---|---|---|---|
| `START_HERE.md` | Workspace entry and current V7.0 task map | Before using, sharing, packing, restoring, auditing, or running closeout in this workspace. | Project assistant + Rule Governor. | Current prompt/runtime authority, restore flow, package boundary, or Cleaner-owned cleanup flow changes. | Confirm it points only to the V7.0 manual/prompt contract and exposes only the read-only closeout residue report. |
| `docs/CURRENT_OPERATING_STATE.md` | Current Operating State | Before changing runtime assets, building a personal, colleague, or daily package, deleting workspace material, or restoring a new computer. | Rule Governor + Project assistant. | Canonical Portable source, its Live execution-mirror parity, the Current delivery derivative, or cleanup policy changes. | Run the runtime audit, all current Custom-Agent validators, and `bash scripts/final_release_check.sh --package PAISHU-Codex-Current` before release acceptance. |
| `docs/V7.0_BILINGUAL_USER_MANUAL.md` | PAISHU Codex V7.0 Current User Manual | Before using, restoring, auditing, or distributing the current V7.0 PAISHU Codex runtime or package. | Rule Governor + Project assistant. | Canonical Portable authority, Live mirror, Current derivative, Cleaner P0-P4 contract, or release order changes. | Confirm the V7.0 runtime contract and all candidate/source, Agent, restore, package, and release gates pass in their governed order. |
| `docs/api/guanghe-super-agent-api-20260706.md` | 光核超级智体 Local Agent API Contract | Before changing the desktop software API, model gateway, local vector knowledge base, local Skill runtime, or frontend integration. | Runtime Agent Expert + API/interface design. | Endpoint path, request/response shape, error envelope, model gateway behavior, persistence model, or local runtime path changes. | Start `输出/开发原型/guanghe-super-agent-desktop-20260706/server.py`; verify `/api/health`, `/api/bootstrap`, `POST /api/knowledge/documents`, `POST /api/knowledge/import`, `POST /api/kn… |
| `docs/architecture/README.md` | Runtime Governance Architecture | Before changing authority boundaries, package dependency roots, the knowledge projection, or relationships across portable, live, service, and distribution layers. | Project assistant + Rule Governor + Runtime Agent Expert. | An authority layer, governed source root, derived projection, service boundary, or distribution profile changes. | Check `.ai_project.md`, `docs/CURRENT_OPERATING_STATE.md`, `scripts/current_package_contract.py`, `scripts/build_asset_pack.py`, and `scripts/build_daily_asset_pack.py` agree. |
| `docs/database/README.md` | Database Memory Entry | Before changing the PAISHU vector-service schema, migrations, PostgreSQL role setup, backup/recovery, or database credential handling. | Runtime Agent Expert + Database owner + Security Expert. | A migration, index, extension, role/permission boundary, backup policy, or database secret-transport path changes. | Use the service migration tests, localhost health, schema status, backup validation, and the static secret-argv checks; do not run a deployment without A2 authorization. |
| `docs/decisions/global-vector-knowledge-service.md` | ADR: Global Vector Knowledge Service | Changing the knowledge-service backend, service exposure, embeddings, schema, or Codex retrieval integration. | Runtime Agent Expert + Knowledge Base Architect + Rule Governor. | A new retrieval backend, embedding model, persistence layer, auth mechanism, or network boundary is selected. | Migrations, local health, source-backed search, access-tier filtering, and Codex skill checks pass. |
| `docs/decisions/portable-runtime-canonical-authority.md` | ADR: Portable Runtime Is the Canonical Skill Authority | Before changing skills, packaging, runtime audits, or migration architecture. | Rule Governor + Project assistant. | The authority layer, package format, or live/portable synchronization rule changes. | Live/portable parity is clean, portable route verification passes, profile package audits pass, and no active path references `output/source-model/`. |
| `docs/deployment/README.md` | Deployment And Distribution Entry | Before applying the vector-service installer, restoring a runtime, or changing Current, personal, colleague, or daily package dependency scope. | Automation Expert + Rule Governor + Project assistant. | Installer authority, ingestion behavior, governed package roots, profile exclusions, restore behavior, or validation commands change. | Run only focused dry-runs and source-contract checks during planning. Package builds, restore apply, deployment apply, and ingestion require their own explicit authorization. |
| `docs/desktop/guanghe-super-agent-desktop-20260706.md` | 光核超级智体 Desktop Prototype | Before running, packaging, replacing, or extending the 光核超级智体 local Agent software prototype. | Product + desktop/API implementation. | Desktop wrapper, local server startup, model gateway, local vector knowledge base, local Skill runtime, UI route, API base URL, or packaging path changes. | Run `./doctor.sh`, open the `.app`, verify `/api/health`, `/api/settings`, `/api/models`, `/api/media`, `/api/diagnostics`, local knowledge ingestion/upload/link/search, local Ski… |
| `docs/features/ip-agent-web-agent-demo-20260706.md` | 光核超级智能 Web Agent Demo | Before revising the public-facing 光核超级智能 web agent prototype. | Project assistant + frontend UI engineering. | Demo scope, page structure, Skill-package list, public-facing compliance boundary, or media-material workflow changes. | Open `输出/开发原型/ip-agent-web-agent-20260706/index.html`; verify sidebar view switching, AI generation-process display, queue task detail switching, knowledge detail switching, Skill … |
| `docs/governance/rights-source-selection.md` | Exact pending-rights source selection for Current | Before Current source selection or public-package readiness checks. | Root Rule Governor + CEO + CTO. | Root exclusion policy, raw inventories, selected projection or v4 bindings change. | Run rights-source-selection tests and fresh Queue/ZIP/restore release validation; retain actual raw parity and pending-rights boundaries. |
| `docs/governance/commercial-content-three-skill-chain.md` | Commercial Content Image Chain | Before creating, auditing, or revising commercial selling materials that need strategy analysis, ad copy, and image generation. | Office Expert + Content Expert + Multimedia Expert. | The commercial content workflow, platform selling workflow, vertical owner, or image execution route changes. | Check `image-generation-governance-style.md`, `skill-router-style.md`, and the generated image registry remain consistent. |
| `docs/governance/gpt-image-skill-system.md` | GPT-Image Skill System Governance | Before creating, routing, editing, validating, extending, installing, or packaging a PAISHU still-image Skill. | Rule Governor + Multimedia Expert + Project assistant. | The image engine, vertical manifest, contract, repetition threshold, CEO handoff, or still-image execution boundary changes. | Run `python3 scripts/validate_gpt_image_skill_system.py --run-tests`, then portable parity and final-release gates. |
| `docs/governance/content-office-p0-skills.md` | Content And Office P0 Skill Suite | Before changing, routing, testing, packaging, or extending the six P0 content and office workflow Skills promoted on 2026-07-18. | Rule Governor + Content Expert + Office Expert + Project assistant. | A Skill boundary, output contract, validator, route, execution policy, remote-action gate, or suite membership changes. | Run `python3 -B scripts/validate_content_office_p0_skills.py`, then the portable-runtime and final-release audits. |
| `docs/governance/content-office-p1-skills.md` | Content And Office P1 Skill Suite | Before changing, routing, testing, packaging, or extending the four P1 content and office workflow Skills promoted on 2026-07-18. | Rule Governor + Content Expert + Office Expert + Project assistant. | A Skill boundary, output contract, validator, route, execution policy, review gate, or suite membership changes. | Run `python3 -B scripts/validate_content_office_p1_skills.py`, then the portable-runtime and final-release audits. |
| `docs/governance/content-office-p2-skills.md` | Content And Office P2 Skill Suite | Before changing, routing, testing, packaging, or extending the three P2 content and office workflow Skills promoted on 2026-07-18. | Rule Governor + Content Expert + Office Expert + Project assistant. | A Skill boundary, output contract, validator, route, execution policy, destructive-action gate, provider-action gate, or suite membership changes. | Run `python3 -B scripts/validate_content_office_p2_skills.py`, then the portable-runtime and final-release audits. |
| `docs/governance/paishu-content-os.md` | PAISHU Content OS Governance | Before invoking, promoting, routing, validating, or packaging the PAISHU Content OS support engine. | Rule Governor + Project assistant. | The Content OS candidate tree, vertical registry, integration contract, A1/A2 state, or support-only boundary changes. | Run the Content OS validator and focused tests, integration-readiness tests, route/lifecycle audits, and the Portable/Live/Current gates required by the exact promotion plan. |
| `docs/governance/paishu-system-map.md` | PAISHU System Map | Before explaining, auditing, renaming, merging, deleting, or promoting PAISHU runtime systems, domain systems, support engines, production hooks, or cross-system governance documents. | Project assistant + Rule Governor. | A top-level PAISHU system, support-only domain system, hook, Skill suite, content-production boundary, image-generation boundary, runtime control plane, or package authority boundary changes. | Run `python3 -B scripts/audit_project_memory_evidence.py`, parse `docs/memory/retrieval-index.json`, and search for retired top-level labels. |
| `docs/governance/paishu-content-system.md` | PAISHU Content System | Before evolving, validating, promoting, routing, or packaging the PAISHU content ecosystem system, including its absorbed writing-stack / human-voice component and the content-file output rule boundary. | Rule Governor + Project assistant + Runtime Agent Expert. | The ecosystem registry, content-to-image handoff, Content OS boundary, writing stack, content/office suite membership, ecommerce pipeline boundary, final file-output rule, design-source contract, or GPT-Image integration boundary changes. | Run the content system validator under `portable-runtime/.codex/skills/paishu-content-system-engine/`, then focused suite validators before any A4 plan. |
| `docs/governance/paishu-global-review-diagnosis-system.md` | PAISHU Global Review Diagnosis System | When the user asks for 全局审查, 审查诊断, G01-G15, whole-system audit, or runtime readiness diagnosis. | `paishu-ceo-agent` for G01-G15, Rule Governor + Project assistant for score/report integration. | The global diagnosis trigger direction, G01-G15 coverage, score-review integration, Governance Master handoff, Cleaner handoff, or `scripts/global_review_diagnosis.py` changes. | Run `python3 -B scripts/global_review_diagnosis.py --format json` and `python3 -B -m unittest tests/test_global_review_diagnosis.py`; confirm standalone score review cannot trigger global diagnosis or G01-G15. |
| `docs/governance/paishu-score-review-system.md` | PAISHU Score Review System | Before scoring PAISHU runtime architecture, routing, control-plane readiness, release readiness, governance evidence, or content/IP/brand/commerce/value quality against a 150-point review. | Rule Governor + Project assistant. | The 150-point scoring dimensions, evidence-level rules, Finding schema, Governance Master boundary, Cleaner boundary, release gates, rating labels, or `scripts/score_review_system.py` executor change. | Run `python3 -B scripts/score_review_system.py --format json`; use current evidence only, because historical audits and prior hashes may explain context but cannot prove current state. |
| `docs/governance/paishu-runtime-health-dashboard.md` | PAISHU Runtime Health Dashboard | Before checking the current PAISHU runtime status, scoring the system, deciding whether release evidence is current, or preparing a Current/Portable/Live handoff. | Rule Governor + Project assistant + Runtime Agent Expert. | The health dashboard fields, parity surfaces, package evidence, queue summary, or release-gate boundary changes. | Run `python3 -B scripts/paishu_runtime_health.py --format json` and `python3 -B -m unittest tests/test_paishu_runtime_health.py`; treat release validators listed as not-run-by-design until separately executed. |
| `docs/governance/action-authority-levels.md` | PAISHU Action Authority Levels | Before asking the user for permission, classifying an action as automatic, continuing a frozen repair plan, or explaining historical A3/A4 evidence under the current V7.0 interaction model. | Host + Rule Governor + Project assistant. | The user-facing action levels, A2 continuation boundary, platform permission rules, or historical A3/A4 mapping changes. | Check this file agrees with `automation-boundary-style.md`, `docs/CURRENT_OPERATING_STATE.md`, `docs/release/V6.0_HARDENING.md`, and `AGENTS.md`; run the health dashboard and score review. |
| `docs/governance/paishu-freshness-supersession-standard.md` | PAISHU Freshness And Supersession Standard | Before merging, iterating, fusing, cleaning, integrating, superseding, or reconciling long memory, user preferences, project rules, user-skills, governance docs, Portable, Live, or Current runtime assets. | Rule Governor + Project assistant. | Freshness metadata, supersession policy, authority priority, memory evidence schema, or governed merge behavior changes. | Confirm temporal metadata, source hash or fingerprint evidence, authority scope, and supersession status are present; run focused memory/routing audits before release claims. |
| `docs/governance/app-delivery-runtime-contract.md` | PAISHU Application Delivery Runtime Contract | Before building, resuming, restoring, validating, or handing off a user-visible web, desktop, local-service, preview, or native application. | CTO + CQO, with CIO/CCO support when identity, tenancy, permission, or sensitive data is in scope. | Startup/recovery, participant surfaces, protected scaffold, source/build binding, browser/native render evidence, or source-change invalidation changes. | Run `python3 -B scripts/validate_app_delivery_contracts.py` and `python3 -B -m unittest tests/test_app_delivery_contracts.py`; validate real project-bound profile, evidence, and protected-assets instances before acceptance. |
| `docs/governance/runtime-routing-controls.md` | Runtime Routing Controls | Before claiming CEO_SCOPE_V1, CLEANER_SCOPE_V1, GOVERNANCE_MASTER_SCOPE_V1, or CONTENT_DESIGN_SCOPE_V1 routing is script-backed with positive and negative controls. | Runtime Agent Expert + Rule Governor + Project assistant. | CEO routing, Cleaner routing, Governance Master routing, Content Design routing, negative-control expectations, or the host gate order changes. | Run `python3 -B scripts/validate_runtime_routing_controls.py --format json` and `python3 -B -m unittest tests/test_validate_runtime_routing_controls.py`; deeper Agent validators remain release-grade route evidence. |
| `docs/governance/release-blocking-error-codes.md` | Release-Blocking Error Codes | Before interpreting Queue validation failures, restore retry failures, package/freshness blockers, permission denials, or release-critical runtime errors. | Runtime Agent Expert + Rule Governor + Project assistant. | The Queue engine, restore retry preflight, Current package contract, release freshness checks, or stable redacted error-code policy changes. | Run `python3 -B scripts/validate_release_error_codes.py --format json` and `python3 -B -m unittest tests/test_validate_release_error_codes.py`. |
| `docs/governance/prompt-slimming-contract.md` | Prompt Slimming Contract | Before changing the active runtime prompt, full prompt, project `AGENTS.md`, startup boot rules, or any machine-checkable runtime fact currently expressed as prose. | Rule Governor + Runtime Agent Expert + Project assistant. | The prompt size budget, active prompt files, runtime-version contract, machine-checkable facts, validators, or startup boot contract changes. | Run `python3 -B scripts/validate_prompt_slimming_contract.py --format json` and `python3 -B -m unittest tests/test_validate_prompt_slimming_contract.py`; actual prompt deletion or rewrite remains a separate governed change. |
| `docs/governance/agent-asset-create-only-promotion.md` | Root-owned Agent Asset Create-only Promotion | Before installing or validating the bounded three-asset post-failure acceptance bundle through the independent Root transaction. | Independent Root Rule Governor + CTO. | The create-only schema, exact target set, source binding, authorization binding, publication checks, or evidence checks change. | Run the frozen 36-case evaluation, module tests, unchanged legacy promoter tests, and the document's create-inspect/create-apply/create-verify sequence within its exact authorization boundary. |
| `docs/governance/derived-state-safe-fast-path.md` | Derived State Safe Fast Path | Before deleting, disabling, or deactivating machine-rebuildable derived runtime state. | Rule Governor + Project assistant + current domain owner. | Derived-state classification, proof requirements, backup requirements, exact target IDs, or cleanup continuation rules change. | Confirm source absence or supersession evidence, fresh backup, exact identifiers, and current A2/platform permission boundary before mutation. |
| `docs/governance/paishu-ceo-agent.md` | PAISHU CEO Custom Agent Governance | Before delegating to, changing, validating, installing, packaging, or extending the personal `paishu-ceo-agent` custom Agent. | Rule Governor + Runtime Agent Expert + Project assistant. | The custom-Agent TOML, CEO mode set, G01-G15 delegation, environment-capsule boundary, conversation archive policy, Skill-factory threshold, approval policy, or validator changes. | Run `python3 -B scripts/validate_paishu_ceo_agent.py`; verify catalog `1.4.0` with 104 canonical tasks, G01-G15, Live parity, legacy-Skill absence, local TOML, and the isolated-`CODEX_HOME` discovery probe before final-release and evidence-freshness gates. |
| `docs/governance/paishu-executive-agents.md` | PAISHU Executive Domain Owner Agents | Before creating, routing to, validating, installing, packaging, or changing PAISHU executive Domain Owner Custom Agents such as CTO, CFO, CIO, COO, CRO, CMO, CDO, CCO, CBO, CNO, CQO, or CGO. | Runtime Agent Expert + Rule Governor + Project assistant. | Executive Custom Agent TOML, authority registry, advisory Skill capability matrix, Skill dispatch boundary, CEO -> Owner -> Skill hierarchy, or Portable/Live/Current boundary changes. | Run `python3 -B scripts/validate_paishu_executive_agents.py --portable-only`; after authorized Live mirror, run it without `--portable-only`, then runtime audit and any separately authorized Current gates. |
| `docs/governance/governance-master-routing.md` | Governance Master Routing | Before classifying, planning, routing, or presenting a bounded multi-owner governance task after the CEO and Cleaner gates both miss. | Rule Governor + Runtime Agent Expert + Project assistant. | CEO/Cleaner gate order, governance domains, owner boundaries, route-plan schema, or mutation/dispatch boundary changes. | Run the Governance Master policy evaluations, `python3 -B scripts/validate_paishu_ceo_agent.py --portable-only`, the runtime-version audit, and project-memory evidence audit. |
| `docs/governance/paishu-cleaner-agent.md` | PAISHU Cleaner Custom Agent Governance | Before routing to, changing, validating, installing, packaging, or using `paishu-cleaner-agent`, including ordinary P0-P4 classification or high-risk governed-asset review. | Rule Governor + Runtime Agent Expert + Project assistant. | The Cleaner TOML, `CLEANER_SCOPE_V1`, P0-P4 priority-only matrix, `AUDIT_HIGH_RISK`, Chinese copyback schema, protected-path rules, plan binding, or Portable-source/Live-mirror/Current-derivative boundary changes. | Run the Portable-only validator and confirm `high_risk_review_only=true`; after authorized Live sync, run strict parity, Current package, release, and fresh-task discovery gates. |
| `docs/governance/paishu-content-design-agent.md` | PAISHU Content Design Custom Agent Governance | Before routing to, changing, validating, installing, packaging, or using `paishu-content-design-agent` for B+ content-production packages, and before auditing why a content task did or did not auto-trigger it. | Rule Governor + Runtime Agent Expert + Content Expert + Office Expert + Multimedia Expert + Project assistant. | The Content Design Agent TOML, B+ closed-loop contracts, CONTENT_DESIGN_SCOPE_V1, content brief, knowledge-gate receipt, owner handoff, artifact manifest, QA evidence, delivery package, routing evals, or Portable-source/Live-mirror/Current-derivative boundary changes. | Run `python3 -B scripts/validate_paishu_content_design_agent.py`, `python3 -B scripts/validate_runtime_routing_controls.py --format json`, the Agent unit tests, and routing evals; if checking a pre-mirror candidate, add `--portable-only`; fresh-session discovery, package freshness, restore, and full release gates remain separate. |
| `docs/governance/paishu-fde-agent.md` | PAISHU Forward Deployed Engineer Custom Agent Governance | Before invoking, changing, validating, synchronizing, packaging, or extending `paishu-fde-agent`, or before promoting field-delivery experience into reusable product capability. | PAISHU CTO + Runtime Agent Expert + Software Implementation Expert + Project assistant + Rule Governor. | The FDE TOML, explicit-only intake policy, delivery lifecycle, evidence receipts, E0-E3 productization gates, CTO ownership, side-effect boundary, or Portable/Live/Current state changes. | Run `python3 -B scripts/validate_paishu_fde_agent.py --portable-only`; after separately authorized Live synchronization run it without `--portable-only`, then require runtime parity, fresh-session discovery, Current rebuild, and full release gates. |
| `docs/governance/sop-runbook-builder.md` | SOP Runbook Builder Governance | Before changing, routing, testing, packaging, or using `sop-runbook-builder` to compile real operating evidence into an executable SOP/runbook packet. | Rule Governor + Office Expert + Coder + Project assistant. | The Skill boundary, packet schema, status gate, evidence rule, rollback/drill contract, route, or live-action boundary changes. | Run `python3 -B scripts/validate_sop_runbook_builder.py`, then the portable-runtime and final-release audits. |
| `docs/governance/external-skill-assetization-gate.md` | External Skill Assetization Gate | Before turning any external skill pack, prompt pack, script bundle, or reference repository into PAISHU runtime, source, colleague-pack, or commercial assets. | Rule Governor + Project assistant. | External intake policy, route governance, redistribution policy, source-review fields, or package validation changes. | Run `python3 scripts/generate_skill_source_review.py`, `python3 scripts/audit_skill_lifecycle.py`, `python3 scripts/audit_commercial_pack_content.py`, and `bash scripts/final_rele… |
| `docs/governance/skill-domain-system-boundary-plan.md` | Skill Domain System Boundary Plan | Before classifying, integrating, staging, or proposing domain-level systems for the 291 PAISHU Skills. | Rule Governor + Project assistant + Host. | The skill inventory, domain-system candidate list, owner boundary, support-only rule, or validation gate changes. | Keep this plan read-only until a separate frozen evaluation and A2 plan is approved; run `python3 scripts/audit_portable_runtime.py` after any later runtime-affecting change. |
| `docs/governance/skill-execution-tiers.md` | Skill Execution Tiers | Auditing runtime skill selection, importing external skills, or reviewing whether an asset may be activated automatically. | Rule Governor + Runtime Agent Expert. | The execution-tier policy, generated catalog, source-only inventory, or automatic-activation boundary changes. | Run `python3 scripts/audit_skill_execution_tiers.py` and `python3 scripts/audit_portable_runtime.py`. The generated catalog at `00_RUNTIME_GOVERNANCE/manifests/skill-execution-tie… |
| `docs/governance/skill-lifecycle-allowlist.json` | skill-lifecycle-allowlist.json | Before validating or changing this governed machine-readable record. | Project assistant + Rule Governor. | When its schema or governed records change. | Parse the file and validate referenced paths/fields. |
| `docs/governance/skill-lifecycle-audit.md` | Skill Lifecycle Audit | Before installing, adapting, publishing, or auditing local or external Codex skills. | Rule Governor. | Skill roots, route governance, suspicious-pattern policy, allowlist policy, or validation scripts change. | Run `python3 scripts/audit_skill_lifecycle.py` and `python3 scripts/audit_portable_runtime.py`. |
| `docs/knowledge/README.md` | Knowledge Docs | Before changing local knowledge-base workflow, category rules, or knowledge-skill compilation policy. | Project assistant + Knowledge Base Architect. | New knowledge workflow docs are added, moved, or superseded. | `.ai_project.md` and `docs/INDEX.md` point to active knowledge docs. This folder stores durable documentation for `knowledge-retrieval/` and related knowledge-base compilation wor… |
| `docs/knowledge/content-production-knowledge-gate.md` | Content Production Knowledge Gate | Before producing final or near-final Office / Creative content in this workspace. | Project assistant + Rule Governor + Office Expert + Content Expert. | Content-production policy, local knowledge categories, source-submission rules, or routing files change. | `content-knowledge-gate-style.md` exists in Canonical Portable and its authorized Live execution mirror, routing files mention it, and `bash scripts/final_release_check.sh` passes. |
| `docs/knowledge/markdown-first-knowledge-ingestion-standard.md` | Markdown-First Knowledge Ingestion Standard | Before landing or materially updating knowledge from PDF, Word, Excel, PowerPoint, Markdown, HTML, images, archives, exports, or another source format. | Information Systems / Data Governance Owner + Knowledge Base Architect + Project assistant. | Source-evidence layout, Markdown schema, naming, index, review, or validation rules change. | Run `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` and `python3 scripts/validate_knowledge_skill_closed_loop.py`. |
| `docs/knowledge/existing-knowledge-markdown-first-refresh-plan.md` | Existing Knowledge Markdown-First Refresh Plan | Before refreshing, migrating, reindexing, superseding, validating, or republishing an existing legacy knowledge asset. | CIO / Data Governance Owner + Knowledge Base Architect + Project assistant. | Legacy inventory, migration classes, source protection, vector dependencies, validator behavior, or an approved batch changes. | Refresh the 91-asset ledger, run source-only governance and closed-loop checks, then obtain exact batch authorization before mutation. |
| `docs/knowledge/evidence/knowledge-refresh-ledger__20260917.md` | Knowledge Refresh W0 Ledger | Before accepting inventory counts, pre-hashes, dependencies, JD proposals, or vector-manifest coverage for the existing 91-asset corpus. | CIO / Data Governance Owner + Knowledge Base Architect + Project assistant. | Any inventoried source, KB, metadata, consumer reference, or manifest row changes. | Regenerate with `scripts/build_knowledge_refresh_ledger.py`; require baseline reconciliation and explain any integrity finding instead of suppressing it. |
| `docs/knowledge/evidence/knowledge-refresh-pilot-preflight__20260917.md` | Three-Asset Knowledge Refresh Pilot Preflight | Before designing or authorizing the first Markdown-first refresh candidates. | PAISHU source owner + CIO / Data Governance Owner + Knowledge Base Architect. | A pilot pre-hash, semantic home, stable ID, target path, projection disposition, or cutover boundary changes. | Recompute the W0 ledger, match all three asset tree hashes, and keep `mutation_authority=false` until an exact A2 apply is accepted. |
| `docs/knowledge/evidence/knowledge-refresh-phase1-candidate-receipt__20260917.md` | Knowledge Refresh Phase 1 Candidate Receipt | Before reviewing or authorizing the isolated three-asset Markdown-first pilot candidates. | PAISHU source owner + CIO / Data Governance Owner + Knowledge Base Architect. | Candidate builder, mapping proposal, candidate tree, source/KB prestate, or validation result changes. | Run the 13 focused builder tests, compile the builder, rebuild to a new external temp directory, compare tree hashes, and run the Markdown-first validator. |
| `docs/knowledge/evidence/knowledge-refresh-phase2-landing-receipt__20260917.md` | Knowledge Refresh Phase 2 Landing Receipt | Before reviewing the landed pilot assets or authorizing owner acceptance, retrieval comparison, current-selection, or vector work. | PAISHU source owner + CIO / Data Governance Owner + Knowledge Base Architect. | Any landed source/document/index hash, legacy prehash, final ID, or landing/current-selection status changes. | Validate the registered Markdown-first assets, match three final target tree hashes and three legacy prehashes, confirm CURRENT_SELECTION is absent, and run knowledge/project evidence audits. |
| `docs/knowledge/ip-personal-knowledge-architecture-v2.md` | PAISHU IP Personal Knowledge Architecture v2 | Before classifying, creating, refreshing, linking, retrieving, or publishing PAISHU personal-IP knowledge and related business assets. | PAISHU source owner + CIO / Data Governance Owner + Knowledge Base Architect. | JD areas/categories, entry ledger, production lifecycle, relationship model, or migration mapping changes. | Verify one semantic home, stable IDs, state-as-metadata, Markdown-first physical zones, and no numeric auto-mapping from legacy paths or vector sequence numbers. |
| `docs/knowledge/ai-content-workshop-knowledge-base.md` | AI Content Workshop Course Knowledge Base | Before retrieving, extending, teaching, reviewing, or updating the AI内容工坊课程 and when separating original course content, owner-authored extension content, heuristics, platform rules, tool capabilities, case evidence and declared gaps. | Knowledge Base Architect + PAISHU Knowledge Steward + Course owner. | Course sources, Module C extension, case evidence, Day 3-4 delivery workflow, tool/platform heuristics, acceptance criteria, or vector projection changes. | Run the vector-publish builder, knowledge governance audit, vector health check, and smoke searches for Module C extension, original PPT/PDF boundary, Case-2 gap, platform-rule boundary, Weixin Shop/platform matrix, and lifecycle knowledge. |
| `docs/knowledge/ecommerce-platform-matrix-knowledge-base.md` | Ecommerce Lifecycle And Industrial Evolution Knowledge System | Before retrieving, extending, or validating ecommerce lifecycle objects, category/industry/value-chain evolution, product iteration or sunset, industrial convergence, methodology, practice patterns, platform matrix, or the transition from simulations to real observations. | Knowledge Base Architect + PAISHU Knowledge Steward. | Lifecycle objects/stages, evolution mechanisms, portfolio rules, ecommerce methods, practice patterns, platforms, products, cases, metrics, vector publish IDs, or source parity change. | Run the knowledge governance audit, closed-loop validator, ecommerce validator, vector health check, and source-backed object-difference, nested-lifecycle, iteration/elimination, industrial-convergence, portfolio, evidence-boundary, and simulation smoke searches. |
| `docs/knowledge/ecommerce-case-led-knowledge-base.md` | Superseded Case-Led Ecommerce Knowledge Pointer | Only when tracing the historical case-led ecommerce knowledge route that was replaced by the platform-matrix knowledge base. | Knowledge Base Architect + PAISHU Knowledge Steward. | Historical pointer, replacement authority, vector evidence, or supersession relation changes. | Confirm `docs/knowledge/ecommerce-platform-matrix-knowledge-base.md` remains the current authority and project-memory audit passes. |
| `docs/knowledge/global-vector-knowledge-service.md` | Global Vector Knowledge Service | Deploying, querying, ingesting, upgrading, or auditing the PAISHU global knowledge backend. | Runtime Agent Expert + Knowledge Base Architect + Rule Governor. | PostgreSQL schema, API contract, embedding model, launch-agent behavior, source-ingestion rules, or service boundary changes. | `paishu-kb health`, a source-backed `paishu-kb search`, schema migration status, and launch-agent status pass. |
| `docs/knowledge/graph-index.md` | Project Knowledge Graph Index | Before cross-layer impact analysis involving portable authority, the CEO control plane, vector knowledge, installer safety, secret transport, or distribution profiles. | Project assistant + Rule Governor. | `project-graph.json` changes, a graph evidence source changes, or a current relationship is invalidated. | Parse `project-graph.json`, check all node/edge IDs and evidence paths, and recompute every SHA-256 declared by the graph. |
| `docs/knowledge/graph-schema.md` | Project Knowledge Graph Schema | Before creating, updating, validating, or consuming nodes and edges in `project-graph.json`. | Project assistant + Rule Governor. | The graph node/edge schema, temporal rules, allowed relation vocabulary, or evidence-hash rule changes. | Run the project-memory audit and verify every graph `source_hash` against its sole `evidence` file. |
| `docs/knowledge/knowledge-skill-closed-loop-run-card.md` | Knowledge Skill Closed-Loop Run Card | Before deciding whether a knowledge task should stop at source landing, use structured extraction, publish to the current default text collection `paishu-global-v4-siliconflow-qwen3-text06b`, ground content production, or compile an installable `.skill`. | Project assistant + Knowledge Base Architect + Rule Governor. | The knowledge skill chain, vector projection policy, compiled-skill policy, or validation commands change. | Run `python3 scripts/validate_knowledge_skill_closed_loop.py` and `python3 scripts/audit_knowledge_governance.py`; when vector retrieval is part of the task, also run `paishu-kb health` and source-backed smoke searches. |
| `docs/knowledge/paishu-knowledge-os-2.0.md` | PAISHU Knowledge OS 2.0 | Before changing typed knowledge units, retrieval routing, context compilation, consumer handoff, or judging source-ready versus runtime-active state. | CDO + Knowledge Base Architect + Runtime Agent Expert + Project assistant. | Fact/judgment/action schema, retrieval channels, governance filters, context-pack contract, feedback loop, deployment state, or acceptance metrics change. | Run service unit tests, `python3 -B scripts/validate_knowledge_os_2.py`, the knowledge closed-loop validator, and the read-only knowledge governance audit. |
| `docs/knowledge/knowledge-os-2-legacy-coverage.md` | Knowledge OS 2.0 Legacy Coverage | Before planning manual typing, effective-time, or relationship review for pre-2.0 metadata. | PAISHU Knowledge Steward + Project assistant. | The governed metadata population or Knowledge OS 2.0 field contract changes. | Run `python3 -B scripts/audit_knowledge_os_2_legacy_coverage.py --check`; confirm the report and manual queue match and automatic backfill remains false. |
| `docs/knowledge/knowledge-os-2-production-benchmark.md` | Knowledge OS 2.0 Production Benchmark | Before labeling or executing the 30-question production retrieval benchmark. | PAISHU Knowledge Steward + Quality owner. | Retrieval categories, labels, corpus authority, provider boundary, or benchmark metrics change. | Run `python3 -B scripts/validate_knowledge_os_2_benchmark.py`; production metrics require a later source-labeled, provider-authorized runtime evaluation. |
| `docs/knowledge/local-knowledge-base-workflow.md` | Local Knowledge Base Workflow | Before ingesting FAQ, SOP, people, product, case, research, policy, technical interface, RAG material, or knowledge-governance content. | Project assistant + Knowledge Base Architect + Rule Governor. | Local knowledge category folders, routing policy, skill compilation rules, or migration package behavior changes. | `knowledge-retrieval/` exists at project root, category folders exist, routing files mention the workflow, and `bash scripts/final_release_check.sh` passes. |
| `docs/knowledge/project-graph.json` | project-graph.json | Before validating or changing this governed machine-readable record. | Project assistant + Rule Governor. | When its schema or governed records change. | Parse the file and validate referenced paths/fields. |
| `docs/maintenance/debug-reports/guanghe-super-agent-launcher-20260706.md` | 光核超级智体 Launcher Runtime Debug Report | Before changing the 光核超级智体 `.app` launcher, local server lifecycle, settings/diagnostics UI, or when the app appears to open and immediately die. | Debugger + desktop/API implementation. | `.app` executable, `launcher.sh`, `run.sh`, `server.py` startup behavior, port lifecycle, or local diagnostics behavior changes. | Run `./doctor.sh`, launch `光核超级智体.app` through macOS `open`, verify `/api/health`, `/api/settings`, `/api/diagnostics`, `lsof -iTCP:8765`, and screenshots. |
| `docs/maintenance/debug-reports/ecommerce-validator-pyyaml-independence-20260719.md` | Ecommerce Validator PyYAML Independence Debug Report | When the ecommerce six-blades or final release gate fails because the system quick validator cannot import PyYAML. | Debugger + Rule Governor. | The ecommerce validator, strict Skill frontmatter parser, or release Python runtime changes. | Run the ecommerce validator, strict frontmatter tests, and the full Current release gate. |
| `docs/maintenance/debug-reports/runtime-failure-governance-20260720.md` | Runtime Failure Governance Debug Report | When restore readiness, Current freshness, or the CEO Queue appears successful after a conflict, malformed package, failed command, missing dependency, or missing permission. | Debugger + Rule Governor + Project assistant. | Restore/verifier, Current contract/builder/auditor, or CEO Queue failure and pre-claim semantics change. | Run focused restore, Current, and Queue regressions; then run real-HOME restore, authorized Live parity, rebuilt Current/checksum, fresh-task discovery, project-memory evidence, and full release gates. |
| `docs/maintenance/debug-reports/current-package-freshness-contract-20260721.md` | Current Package Freshness Contract Repair | When `PAISHU-Codex-Current` freshness fails during governed queue progress, or before changing the Current source profile. | PAISHU runtime governance. | Current package source list, audit/transaction evidence layout, or release verification order changes. | Run `python3 -B tests/test_current_package_contract.py`, `python3 -B tests/test_audit_asset_pack_freshness.py`, then rebuild only through `VERIFY-BUILD-CURRENT-PACKAGE` and run release gates. |
| `docs/maintenance/debug-reports/global-audit-generator-audit-target-20260723.md` | Global Audit Generator AUDIT Target Debug Report | When a PAISHU CEO `GLOBAL_CONTROL_PLANE` AUDIT run stalls at `AUDIT-GENERATE-ARTIFACTS`, reports `queue is not a REMEDIATE target`, or a completed AUDIT Queue validates under one Python executable but fails under another with successful command argv drift. | Debugger + Rule Governor + Project assistant. | `generate_audit_artifacts.py`, `task_queue.py` command evidence validation, `executable-task-catalog.json` AUDIT/REMEDIATE applicability, or the G01-G15 seven-artifact generation contract changes. | Run the focused generator test, Queue test, CEO Agent validator, portable runtime audit, and a fresh read-only `GLOBAL_CONTROL_PLANE/AUDIT` Queue before using the result as current G01-G15 evidence. |
| `docs/maintenance/debug-reports/queue-supersede-source-replay-20260723.md` | Queue Supersede Source Replay Repair | When a PAISHU CEO durable Queue must be cancelled or superseded after stored REMEDIATE approvals were created by an older Queue engine, or after approved remediation targets have drifted and the Queue must not continue. | Debugger + Rule Governor + Runtime Agent Expert. | `task_queue.py`, Queue termination marker validation, supersede authorization binding, persisted plan-bundle validation, or terminal Queue replay semantics change. | Run the focused supersede replay regression, failure-governance suite, Queue E2E suite, CEO Agent validator, package freshness, checksum validation, and residue reporting; full release still requires real-HOME restore readiness and zero Portable/Live memory drift. |
| `docs/maintenance/workspace-health-upgrade-plan-20260731.md` | Workspace Health Upgrade Plan | Before executing the 2026-07-31 P0-P4 workspace health remediation plan or reporting its status. | Project assistant + Rule Governor. | Any P0-P4 item completes, a new health issue is found, or audit state changes. | P1 requires `python3 -m pytest tests/ -q`; P2 requires the global audit verdict to leave risky and status declarations to be updated. |
| `docs/memory/README.md` | Project Memory Evidence Layer | Before adding, retrieving, superseding, or validating durable project-memory evidence. | Project assistant + Rule Governor. | The retrieval index, evidence schema, invalidation path, current-only exception, or evidence validator changes. | Run `python3 scripts/audit_project_memory_evidence.py` and the project-memory audit. |
| `docs/memory/evidence/index.jsonl` | index.jsonl | Before validating or changing this governed machine-readable record. | Project assistant + Rule Governor. | When its schema or governed records change. | Parse the file and validate referenced paths/fields. |
| `docs/memory/evidence/audits/20260722-paishu-business-methodology-business-strategy-link.json` | PAISHU Business Methodology Strategy-Link Evidence | Before reviewing business-methodology knowledge linkage or vector parity evidence from 2026-07-22. | Project assistant + Knowledge governance owner. | The business-methodology source, vector projection, or evidence hash changes. | Parse the JSON and compare with the current knowledge governance audit before reuse. |
| `docs/memory/evidence/audits/20260722-paishu-business-methodology-vector-parity.json` | PAISHU Business Methodology Vector-Parity Evidence | Before reviewing business-methodology vector parity evidence from 2026-07-22. | Project assistant + Knowledge governance owner. | The business-methodology vector projection or evidence hash changes. | Parse the JSON and compare with the current knowledge governance audit before reuse. |
| `docs/memory/evidence/audits/20260722-paishu-personal-ip-vector-sync.json` | PAISHU Personal IP Vector Sync Evidence | Before reviewing personal-IP vector synchronization evidence from 2026-07-22. | Project assistant + Knowledge governance owner. | The personal-IP knowledge asset, vector projection, or sync evidence changes. | Parse the JSON and confirm the current knowledge governance audit remains clean before reuse. |
| `docs/memory/evidence/audits/20260802-paishu-personal-ip-commercial-loop-vector-sync.json` | PAISHU Personal IP Commercial Loop Vector Sync Evidence | Before reviewing the 起心动念-derived PAISHU personal-IP commercial-loop module, source boundary, vector sync, or remaining enabled-extra drift. | Project assistant + Knowledge governance owner + Knowledge Base Architect. | `knowledge-retrieval/03_PEOPLE/paishu-personal-ip/kb/ip-commercial-loop.md`, `31_PAISHU个人IP知识库.md`, vector projection, or evidence hash changes. | Parse the JSON, run `python3 scripts/audit_knowledge_governance.py`, and confirm `changed_documents=0`, `missing_documents=0`, with only the pre-existing `KG-VECTOR-ENABLED-EXTRA` drift unless separately remediated. |
| `docs/memory/evidence/audits/20260806-business-format-workbench-active-retrieval.json` | Business Format Workbench Active Retrieval Evidence | Before reviewing `business-format-strategy-workbench` fresh-session discovery, content-review approval, vector publish ID 87 active retrieval, or stable review IDs 88-89. | Project assistant + Knowledge governance owner + COO workbench owner. | The business-format workbench source asset, validator 输出/PPT与演示/outputs, vector publish projection, `paishu-global-v2` document status, or stable filename override changes. | Parse the JSON, run the asset/workbench validators, `python3 scripts/audit_knowledge_governance.py`, `paishu-kb health`, and a source-backed smoke search confirming ID 87 is active/default while IDs 88-89 remain review/disabled. |
| `docs/memory/evidence/audits/20260806-business-format-current-release-closure.json` | Business Format Current Release Closure Evidence | Before reviewing the Current package rebuild and release-gate closure after `business-format-strategy-workbench` active retrieval. | Project assistant + Rule Governor + Automation owner. | Current package source contract, release gate order, evidence inclusion, restore/freshness/checksum/final release result, or the bounded no-Live-sync/no-provider/no-cleanup boundary changes. | Parse the JSON, rebuild Current after source-included status/evidence edits, then run restored-runtime verification, package freshness, checksum/hygiene, delivery-surface validation, and `bash scripts/final_release_check.sh --package PAISHU-Codex-Current`. |
| `docs/memory/evidence/audits/20260728-ai-export-paishu-global-v2-sync.json` | AI Export paishu-global-v2 Sync Evidence | Before reviewing AIEXP-20260727 extracted asset vector synchronization, publish projection parity, or review/confidential retrieval boundaries. | Project assistant + Knowledge governance owner. | The AI export extracted assets, vector-publish manifest, paishu-global-v2 ingestion result, or sync evidence changes. | Parse the JSON, run `python3 scripts/audit_knowledge_governance.py`, and confirm `publish_records=69`, `changed_documents=0`, `missing_documents=0`, and `findings=[]`. |
| `docs/memory/evidence/audits/20260729-ecommerce-case-led-vector-sync.json` | Historical Case-Led Ecommerce Vector Sync Evidence | Before reviewing the first eight-asset ecommerce synchronization or the reversible duplicate-projection repair history. | Project assistant + Knowledge governance owner. | Historical evidence is superseded by the platform-matrix sync evidence. | Parse the JSON only as historical evidence; use the current platform-matrix evidence for present parity claims. |
| `docs/memory/evidence/audits/20260729-ecommerce-platform-matrix-vector-sync.json` | Historical Ecommerce Platform Matrix Vector Sync Evidence | Before reviewing the former nine-asset platform-matrix snapshot or stable publish ID 78 history. | Project assistant + Knowledge governance owner. | Historical evidence is superseded by the methodology-and-practice sync evidence. | Parse the JSON only as historical evidence; use the current methodology-and-practice evidence for present parity claims. |
| `docs/memory/evidence/audits/20260729-ecommerce-methodology-practice-vector-sync.json` | Historical Ecommerce Methodology And Practice Vector Sync Evidence | Before reviewing the former eleven-asset methodology/practice snapshot or stable publish IDs 79-80 history. | Project assistant + Knowledge governance owner. | Historical evidence is superseded by the lifecycle and industrial-evolution sync evidence. | Parse the JSON only as historical evidence; use the current lifecycle and industrial-evolution evidence for present parity claims. |
| `docs/memory/evidence/audits/20260729-ecommerce-lifecycle-industrial-evolution-vector-sync.json` | Historical Ecommerce Lifecycle And Industrial Evolution Vector Sync Evidence | Before reviewing the twelve-asset dynamic ecommerce knowledge system, stable publish ID 81, lifecycle object model, industrial convergence, or lifecycle smoke tests. | Project assistant + Knowledge governance owner. | Historical global vector parity is superseded by the knowledge-asset vector sync evidence; ecommerce lifecycle semantics remain current. | Parse the JSON for ecommerce lifecycle semantics and ID 81 history; use the current knowledge-asset vector sync evidence for present global parity claims. |
| `docs/memory/evidence/audits/20260729-knowledge-asset-vector-sync.json` | Historical Knowledge Asset Vector Sync Evidence | Before reviewing the initial 82-83 review-state ingestion or why Building a Second Brain and Knowledge Base Architecture first entered `paishu-global-v2` as staged assets. | Project assistant + Knowledge governance owner. | Current global vector parity is superseded by the knowledge-base-architecture active-promotion evidence. | Parse the JSON only for initial 82-83 staged-ingestion history; use the active-promotion evidence for present global parity claims. |
| `docs/memory/evidence/audits/20260729-knowledge-base-architecture-active-promotion.json` | Historical Knowledge Base Architecture Active Promotion Evidence | Before reviewing the ID 83 active-promotion event, stable ID 83 default retrieval, or ID 82 review/staged boundary. | Project assistant + Knowledge governance owner. | Current global vector health totals are superseded by the AI Content Workshop course expansion evidence; the ID 82/83 status decision remains current. | Parse the JSON for the promotion decision and ID status history; use the AI Content Workshop evidence for present chunk totals and current vector parity. |
| `docs/memory/evidence/audits/20260729-ai-content-workshop-knowledge-base-vector-sync.json` | Historical AI Content Workshop Knowledge Base Vector Sync Evidence | Before reviewing the first 227-page AI内容工坊 source expansion, stable course IDs 04-11, initial Module C/Case 2 gap boundary, or platform-heuristic retrieval boundary. | Project assistant + Knowledge governance owner + Course owner. | Historical course expansion evidence is superseded by the Module C extension sync evidence for current vector totals; source extraction history remains useful. | Parse the JSON only for historical course-expansion evidence; use the Module C extension evidence for present parity and chunk totals. |
| `docs/memory/evidence/audits/20260729-ai-content-workshop-module-c-extension-vector-sync.json` | AI Content Workshop Module C Extension Vector Sync Evidence | Before reviewing current `paishu-global-v2` parity, the owner-authored Module C extension, stable course IDs 04-11 plus new ID 84, original PPT/PDF boundary, platform-matrix and lifecycle retrieval. | Project assistant + Knowledge governance owner + Course owner. | Module C extension content, vector manifest, course document revisions, service totals, gap status, or smoke-search evidence changes. | Parse the JSON, run `python3 scripts/audit_knowledge_governance.py`, and confirm 84 source documents, 138 database documents, 51 default-retrievable documents, 54 disabled extras, 718 chunks, zero missing/changed/enabled-extra documents, and Module C extension/original-source-boundary/platform-matrix/lifecycle smoke searches pass. |
| `docs/memory/invalidations.jsonl` | invalidations.jsonl | Before validating or changing this governed machine-readable record. | Project assistant + Rule Governor. | When its schema or governed records change. | Parse the file and validate referenced paths/fields. |
| `docs/memory/project-evidence-ledger.md` | Project Evidence Ledger | Before adding durable evidence, source hashes, retrieval records, invalidations, or project-memory claims that should survive handoff. | Project assistant. | Evidence schema, source-hash policy, memory invalidation policy, or audit script changes. | Run `python3 scripts/audit_project_memory_evidence.py`. |
| `docs/memory/retrieval-index.json` | retrieval-index.json | Before validating or changing this governed machine-readable record. | Project assistant + Rule Governor. | When its schema or governed records change. | Parse the file and validate referenced paths/fields. |
| `docs/migration/portable-runtime-migration.md` | Portable Runtime Migration | Before packing `GPT Codex PAISHU HONE` for another computer, restoring Codex on another computer, or checking whether this project contains all reusable Codex assets. | Rule Governor + Project Assistant. | Runtime skills, user-skills, memory, Agent skills, prompt path constants, or portable asset locations change. | Run source/target diff checks, skill validation, route checks, and gpt-image model-scope checks after refresh or restore. |
| `docs/operations/obsidian-auto-write.md` | Local Obsidian Auto-Write | Before writing, saving, cleaning, polishing, or archiving Codex conversation-derived knowledge, and before finalizing content-generation tasks in this workspace. | Project assistant + Rule Governor. | The Obsidian app path, active vault path, auto-write folder, title format, trigger boundary, privacy boundary, or personal long-term memory workflow changes. | Confirm the vault contains `.obsidian/`, write Markdown files by filesystem path using `主题 - YYYY-MM-DD.md`, and avoid launching `/Applications/Obsidian.app/` unless the user explicitly asks. |
| `docs/operations/content-file-design-system.md` | PAISHU 内容文件设计规范系统 | Before generating, redesigning, QA-checking, or exporting formal PAISHU content files, including HTML documents, WeChat layout HTML, reports, SOPs, methodology documents, PPTX decks, Word / DOCX documents, designed PDFs, and Chrome-headless PDF sources. This is the only standard specification system, and `final-output-rule.md` is the single output-rule entry. | Office Expert + Content Expert + Design Expert + Rule Governor + Project assistant. | The PAISHU final output rule, content file design specification, A1-A24 document theme adapter, design-source contract, formal PDF route, native DOCX/PPTX route, PPTX standard layout gate, or content-output visual preflight gate changes. | Parse the system/theme catalogs, validate all 24 selectors, run `validate_document_visual_design_contract.py validate-spec`, `validate-design`, focused tests, carrier-specific all-page release QA, confirm every formal package has a design source, confirm PPTX requests include fixed 16:9 plus cover/TOC/section/body/closing layout rules, and confirm no legacy rule remains an active standard. |
| `docs/operations/content-document-theme-adapter.md` | PAISHU 内容文档主题适配器 | After `docs/operations/content-file-design-system.md` selects the content-file direction, and before implementing the HTML/CSS/PDF theme layer for HTML documents, WeChat article layout HTML, reports, SOPs, methodology documents, PPT/PPTX, Word / DOCX, or Chrome-headless PDF sources. | Office Expert + Content Expert + Design Expert + Project assistant. | The PAISHU A1-A24 document theme library, document theme adapter source, print route, visual contract, or content-generation default output workflow changes. | Run adapter syntax/catalog checks and the owned `validate-design` / `validate-release` gates; reject color-only themes, incomplete all-page evidence, continuity failures, and carrier scores below 85. |
| `docs/operations/wechat-article-typesetting-standard.md` | 微信公众号文章排版规范 | Before designing, copying, QA-checking, or publishing a WeChat Official Account article body from rendered HTML/rich text. | Content Expert + Design Expert + Project assistant. | The WeChat copy path, component library, compatibility evidence, visual baseline, or backend acceptance criteria changes. | Render the publish source, paste into the actual backend, save and reopen the draft, then check the editor and mobile previews. |
| `docs/operations/post-delivery-automation.md` | Post-Delivery Automation | Before finishing any project delivery in this workspace, especially PPT, toolkit, runtime, skill, migration, prompt, source, or packaged output work. | Project assistant + Rule Governor. | The closeout scripts, cleanup policy, memory update policy, or delivery folder structure changes. | Run `scripts/post_delivery_closeout.sh --help`; verify closeout is memory/report-only, rejects `--apply-clean`, and hands any cleanup continuation to a fresh bounded Cleaner workflow. |
| `docs/operations/using-agent-skills-compat-task.md` | using-agent-skills Compatibility Record | Before revisiting, extending, or trying to install `using-agent-skills` from `addyosmani/agent-skills`. | Rule Governor. | The PAISHU routing model changes, or the user explicitly asks to add a meta skill-discovery helper. | `node portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs` and `python3 scripts/audit_portable_runtime.py` pass. Status: Completed on 2026-07-17 from… |
| `docs/project-structure.md` | Current Project Structure | Before modifying the workspace layout or package boundary. | Project assistant. | A current root, distribution path, or validation script changes. | `docs/CURRENT_OPERATING_STATE.md` and `bash scripts/final_release_check.sh` agree. \| Path \| Role \| \|---\|---\| \| `portable-runtime/.codex/skills/` \| Current canonical skill … |
| `docs/release/V5.5_HARDENING.md` | PAISHU Codex V5.5 Hardening (Historical) | Only when reviewing the V5.5 release contract or its superseded release evidence. | Project assistant + Rule Governor. | Only to correct the historical V5.5 record or its supersession pointer. | Confirm `runtime-version.json` identifies V7.0 as current and `docs/release/V6.0_HARDENING.md` as historical before reusing any command. |
| `docs/release/V6.0_HARDENING.md` | PAISHU Codex V6.0 Hardening (Historical) | Only when reviewing the superseded V6.0 failure-governance and release-ordering contract. | Rule Governor + Runtime Agent Expert + Project assistant. | Only to correct historical V6.0 evidence or its supersession boundary. | Confirm `runtime-version.json`, the V7.0 prompt pair, current Queue evidence, restore, freshness and checksum before reusing any historical command. |
| `docs/release/commercial-pack-content-audit.md` | Commercial Pack Content Audit | Before sharing, selling, uploading, or rebuilding colleague/commercial runtime packs. | Rule Governor + Project assistant. | Personal marker policy, package contents, release scope, or privacy rules change. | Run `python3 scripts/audit_commercial_pack_content.py --root <pack-or-project>`. |
| `docs/release/commercial-pack-marker-policy.json` | commercial-pack-marker-policy.json | Before validating or changing this governed machine-readable record. | Project assistant + Rule Governor. | When its schema or governed records change. | Parse the file and validate referenced paths/fields. |
| `docs/release/guanghe-super-agent-dmg-audit-20260707.md` | 光核超级智体 DMG Audit 2026-07-07 | Before rebuilding, sharing, or diagnosing the `光核超级智体` desktop DMG. | Desktop/API implementation + release packaging. | Runtime files, bundled skills, app icons, package exclusions, launcher lifecycle, or DMG script changes. | Run `./doctor.sh`, API smoke tests, residue scans, `./package-dmg.sh`, `hdiutil verify`, and mounted-DMG source checks. |
| `docs/roadmap.md` | PAISHU Codex Project Roadmap | Before planning the next runtime-governance, knowledge-service, project-memory, or package-hardening change. | Project assistant + Rule Governor. | A current priority, accepted risk, package dependency boundary, project-memory contract, or validation gate changes. | Compare this roadmap with `.ai_project.md`, `docs/CURRENT_OPERATING_STATE.md`, and the focused validators named below. |
| `docs/superpowers/plans/2026-07-11-v5-4-runtime-upgrade.md` | V5.4 Runtime Upgrade Implementation Plan | Only when reviewing the historical V5.4 upgrade plan; V7.0 current-state documents and `runtime-version.json` are authoritative for present work. | Rule Governor + Project assistant. | Only to correct this historical record or its supersession pointer. | Confirm `00_RUNTIME_GOVERNANCE/state/runtime-version.json` and `docs/CURRENT_OPERATING_STATE.md` identify V7.0 as current before reusing any command from this plan. > **For agenti… |

## Supplemental Existing Evidence References

These links register existing artifacts for discovery only; they do not refresh historical facts or grant execution authority.

- `docs/knowledge/knowledge-os-2-legacy-review-queue.json`
- `docs/memory/evidence/audits/20260802-ai-monetization-minimum-loop-vector-sync.json`
- `docs/memory/evidence/audits/20260807-taoagou-creative-video-director.json`
- `docs/memory/evidence/audits/20260807-taoagou-modality-router-v2.json`
- `docs/memory/evidence/audits/20260811-knowledge-extraction-live-mirror.json`
- `docs/memory/evidence/audits/20260811-output-location-chinese-root-runtime-manifest.json`
- `docs/memory/evidence/audits/20260811-stale-cleanup-settlement.md`
- `docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/post-apply-audit-2026-08-02.json`
- `docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/post-apply-validation-summary-2026-08-02.json`
- `docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/skill-merge-apply-plan-2026-08-02.md`
- `docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/skill-merge-compare-2026-08-02.json`
- `docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/skill-merge-review-2026-08-02.md`

## Hash-Bound Historical Metadata Registry

This registry governs current retrieval only. Historical report authorship, validation claims and bytes remain unchanged. Unknown paths or hashes do not receive a metadata exemption.

```paishu-doc-metadata-v1
{
  "schema_version": "paishu/project-doc-metadata-registry-v1",
  "metadata_scope": "current-retrieval-only",
  "entries": [
    {
      "path": "docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/skill-merge-apply-plan-2026-08-02.md",
      "source_hash": "sha256:17337500f744958cee95d2511bba1462f22cbf8e595c10575e20976e2c662bae",
      "read_when": "Only when retrieving this exact historical 2026-08-02 report; revalidate before any present action.",
      "owner": "Project assistant + Rule Governor (current retrieval registration only).",
      "update_trigger": "The registered historical bytes or current retrieval conditions change.",
      "validation": "Verify the exact source_hash and current governing rules; this entry does not validate historical claims or authorize execution."
    },
    {
      "path": "docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/skill-merge-review-2026-08-02.md",
      "source_hash": "sha256:5b3db9b13ad1d9694ef3b2f491fa18162ae4002175f69ea1d2f1bd1c52dc4a12",
      "read_when": "Only when retrieving this exact historical 2026-08-02 report; revalidate before any present action.",
      "owner": "Project assistant + Rule Governor (current retrieval registration only).",
      "update_trigger": "The registered historical bytes or current retrieval conditions change.",
      "validation": "Verify the exact source_hash and current governing rules; this entry does not validate historical claims or authorize execution."
    },
    {
      "path": "docs/knowledge/evidence/ACTIVE80_DB_HISTORY_READONLY__20260929.md",
      "source_hash": "sha256:62339e74c0fb9c07b94fafbb345a8e77de96af3849aac36efcc93058b861fb61",
      "read_when": "复核《ACTIVE80 本地数据库历史修订与审计事件只读核验》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/README.md",
      "source_hash": "sha256:f93cb53fa1ca002be199b84c4aa9b4dc38171ccfed68c9e4ab45e0083e9fd174",
      "read_when": "检索只读知识库存、迁移台账或哈希快照的历史证据时。",
      "owner": "Project assistant + Rule Governor（治理证据目录维护）",
      "update_trigger": "治理证据目录用途或历史证据检索边界变化时。",
      "validation": "核对本目录是治理证据，排除正式KB、SOURCE和向量发布输入；不将生成台账当自身consumer。"
    },
    {
      "path": "docs/knowledge/evidence/basb-official-source-refresh__20260922.md",
      "source_hash": "sha256:00e7e9af93078e114aa00a48a58dbdccae4ba8681f84651bb33b73e4f1d5bea2",
      "read_when": "复核《Building a Second Brain 官方来源刷新证据》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。"
    },
    {
      "path": "docs/knowledge/evidence/business-format-workbench-official-source-refresh__20260922.md",
      "source_hash": "sha256:7386ab1b6c00a1c9bb3c9d0a6708a71f017d6f23baf103fca39a6727287589cc",
      "read_when": "复核《业态战略工作台官方来源刷新》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。"
    },
    {
      "path": "docs/knowledge/evidence/ecommerce-six-blades-compliance-refresh__20260922.md",
      "source_hash": "sha256:35fb72b30013cbb9e25b761538b8b8972038cb4ee4433e1a75de052d42a4fdde",
      "read_when": "复核《电商六把刀“发布前合规复核边界”官方来源刷新》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。"
    },
    {
      "path": "docs/knowledge/evidence/first-principles-p1-routing-review__20260922.md",
      "source_hash": "sha256:7bb0a95bec927cd4b70d12e78ea012e101dbc930a40d42aa9d05c29d989b8fce",
      "read_when": "复核《第一性原理知识体系 P1 路由复核（2026-09-22）》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/full-kb-verification-activation-closeout__20260922.md",
      "source_hash": "sha256:1b96820182b783003305609d9fc3be26a2674f6ced7fd36d4e76c3b1ba49ee61",
      "read_when": "复核《PAISHU 知识库全库核验激活收口报告（2026-09-22）》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/health-p1-residual-disposition__20260922.md",
      "source_hash": "sha256:562484a48d429943b7c4cae19431ad66a0b3517d8e20d54ab2818342b5ce2cae",
      "read_when": "复核《健康报告 P1 剩余三份处置结论（2026-09-22）》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/health-report-source-integrity__20260922.md",
      "source_hash": "sha256:d77e576ce67c31cadd054f33cf0ca7d835e0aa31c5352343738572a283629f94",
      "read_when": "复核《健康行业报告原件完整性核验（2026-09-22）》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-automatic-governance-closure-boundary-r02__20260921.md",
      "source_hash": "sha256:d70f81ec416a3925f74d3a3a75bee0a969424fa5ed6c86e0e727e864c0b1ead9",
      "read_when": "复核《知识库自动治理闭环边界 r02》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-automatic-governance-closure-boundary-r03__20260921.md",
      "source_hash": "sha256:234f9780f51b95b9470d7d053f8e2726903d58a56866a85b45256d34c674c2ec",
      "read_when": "复核《知识库自动治理闭环边界 r03》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-automatic-governance-closure-boundary__20260921.md",
      "source_hash": "sha256:a4b5345b594a8d7041e3eb1d6ab6cf0e3c7b04248875e0c35fc464188ef65122",
      "read_when": "复核《知识库自动治理闭环边界》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-core-pre-review-wave-1-receipt__20260920.md",
      "source_hash": "sha256:26fc9722f26da014a93f84b0972dbc97231304015af92cd9b5e5739816442755",
      "read_when": "复核《Knowledge Core Wave 1 AI Pre-Review Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-core-review-wave-1-closeout-receipt__20260920.md",
      "source_hash": "sha256:2d54e25666237ae352c50dfc0464e785fbe1815babec4437550d1c70e753334d",
      "read_when": "复核《Knowledge Core Review Wave 1 Conservative Closeout Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-core-review-wave-1-receipt__20260920.md",
      "source_hash": "sha256:9503879f9b5cec815f44efac0ebce572c6bbfa89e47127609ed8e1401de3cdb8",
      "read_when": "复核《Knowledge Core Review Wave 1 Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-core-wave-1-conservative-closeout__20260921.md",
      "source_hash": "sha256:6604a9bd07eebb6a906625450331e84e385906dddf584170e51e692067307d57",
      "read_when": "复核《核心知识 Wave 1 保守复核回执》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-full-corpus-execution-authorization-receipt__20260921.md",
      "source_hash": "sha256:181249f0904bd83fb3e11c7bca27c8936119dd74824859086fbd3891861d804a",
      "read_when": "复核《知识库全库核验激活执行授权凭证》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对报告记录的精确授权范围、计划绑定与排除项；历史授权不替代当前目标/prehash/平台权限。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-full-corpus-verification-activation-audit__20260921.md",
      "source_hash": "sha256:9a0c54a228a094191e7b4d419b5a252e3b94396e5abe130b8e7f0624824e4533",
      "read_when": "复核《知识库全库核验激活审计》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-global-review-governance-closeout__20260920.md",
      "source_hash": "sha256:421ba48784bf59fd7dc140172840fb93f00c98e29c98535ef4b16da8724bb89d",
      "read_when": "复核《Global Knowledge Review Governance Closeout》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-global-source-date-apply-rebuild-receipt__20260920.md",
      "source_hash": "sha256:df8a5fb5d292d84d992d9acc68ddcc5b599a239406c504defd5031e7c6bfa636",
      "read_when": "复核《Global Source-Date Apply And Derived Rebuild Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-global-source-date-remediation-receipt__20260920.md",
      "source_hash": "sha256:c081321bff1b4e8539b1238d15cf25a18c56f4e9506f65769485762e3c497d02",
      "read_when": "复核《Global Knowledge Source-Date Remediation Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-kq2-operational-consent-vector-closeout__20260921.md",
      "source_hash": "sha256:37df238762b3fc3f30492f694c433e610b858ff8521a17d2896be30c82af9580",
      "read_when": "复核《KQ2 运营同意语义知识激活与向量闭环回执》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-kq3-intentional-templates-vector-closeout__20260921.md",
      "source_hash": "sha256:4fa3885654eb50f277dad8836d007441a394da569aa48d16e76acafd3dc4fc4c",
      "read_when": "复核《KQ3 模板知识激活与向量闭环回执》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-kq3-market-method-vector-closeout__20260921.md",
      "source_hash": "sha256:7a8a9c6d90c5c3d262b582ee1e4b0789bf876052f5c93be3c4d48e9b7a76061c",
      "read_when": "复核《KQ3 市场方法知识激活与向量闭环回执》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-kq4-activation-and-vector-boundary__20260920.md",
      "source_hash": "sha256:aec37924ba4d51957bc9d5615230b1aca253f485c69eff34b72d4ad6a9b04c65",
      "read_when": "复核《KQ4 激活与向量授权边界回执》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-markdown-first-vector-33-closeout__20260921.md",
      "source_hash": "sha256:cf2650d7d9af814618fdedfa692d62ec5f727de1cfc78fa01b9a3f61972b54a7",
      "read_when": "复核《Markdown-first 向量发布 33 份闭环回执》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-markdown-first-vector-publish-closeout__20260921.md",
      "source_hash": "sha256:2994f7b62428d7f02cb369c744b1538b38e2f0eb651e12b92bfcaceeabdc4128",
      "read_when": "复核《Markdown-first 向量发布闭环回执》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-online-verification-activation-closeout__20260921.md",
      "source_hash": "sha256:a06569f4d7c9a6e5c539f92db07844c5957a2daa088df067ac635e8319b6fd92",
      "read_when": "复核《全库联网核验与激活闭环报告》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-paishu-personal-ip-vector-closeout__20260921.md",
      "source_hash": "sha256:9e9034d7386966e1ac94b415f184903a7b431a252529f3f026bddf0447aed032",
      "read_when": "复核《PAISHU 个人知识库向量发布闭环》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-current-readiness-receipt__20260917.md",
      "source_hash": "sha256:bff91571b40c03a4a7a70a08ee8d9284daf3bbb91ec2c1a4811b58d2340bf9ca",
      "read_when": "复核《Knowledge Refresh CURRENT And Projection Readiness Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-disposition-register__20260917.md",
      "source_hash": "sha256:38e8a7782feb027c449ccda0bd774c4f482ec906c25dfa652b89d8cc3e5e7a8c",
      "read_when": "复核《Knowledge Refresh Disposition Register》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-global-catalog-receipt__20260917.md",
      "source_hash": "sha256:f59d8901eb518c756bb38193966a08e9d322612a2c8db1c04a82aa3989b73e35",
      "read_when": "复核《Knowledge Refresh Global Catalog And Review Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-global-execution-ledger__20260917.md",
      "source_hash": "sha256:0b50a540d758ef27d130eed57db8f2702ca228eaee83d411acafd61e420c88f6",
      "read_when": "复核《Knowledge Refresh Global Execution Ledger》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-global-landing-receipt__20260917.md",
      "source_hash": "sha256:5acde3a6232dc31494fbd2d62434751d5066cf716522901f00061b64637bebc6",
      "read_when": "复核《Knowledge Refresh Global Landing Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-ledger__20260917.md",
      "source_hash": "sha256:2c24f80ff66bf0c498395ab358d9f844e4b55e8b5fcc1d251bf1599a4c843a40",
      "read_when": "复核《PAISHU Knowledge Refresh Ledger》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-owner-identity-receipt__20260917.md",
      "source_hash": "sha256:e7e65c6734475a40cc4e8bbebc66968f0531342b90cb8434c1566bc3adf0753c",
      "read_when": "复核《Knowledge Refresh Owner Identity Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-owner-role-separation-receipt__20260917.md",
      "source_hash": "sha256:4013cc6c20e91679761f4449e45b60ad6c623e2aeac4345bddfc04d93598fc31",
      "read_when": "复核《Knowledge Owner And Operational Role Separation Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-phase1-candidate-receipt__20260917.md",
      "source_hash": "sha256:761940fc4e4a5d8884aa9acf7b11025cc070bd9e82bde1d02449ff68842bb24b",
      "read_when": "复核《Knowledge Refresh Phase 1 Candidate Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-phase2-landing-receipt__20260917.md",
      "source_hash": "sha256:2183024cdc0a609e79bf6906b3b13402212afe9d7e7e8ba19f757408d5676833",
      "read_when": "复核《Knowledge Refresh Phase 2 Landing Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-pilot-preflight__20260917.md",
      "source_hash": "sha256:e20d087e9bbd6f20c9e2886533c7ecd8c088bb9fbe9317d532e14e8fe156b4b7",
      "read_when": "复核《Knowledge Refresh Three-Asset Pilot Preflight》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-pre-review-diagnostics-receipt__20260917.md",
      "source_hash": "sha256:d878e63e83d33e148953ea3d6530013b1e09ec88a3b358c21124da6cf8cd4219",
      "read_when": "复核《Knowledge Refresh Pre-Review Diagnostics Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-remediation-proposals-receipt__20260917.md",
      "source_hash": "sha256:f8dac4ec90b5dfaaee01513f7c5784a6fabfb6b5f7325e7a677cbfe258f4c41a",
      "read_when": "复核《Knowledge Refresh Remediation Proposals Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-review-readiness-receipt__20260917.md",
      "source_hash": "sha256:8a1cf6a500fbc9c3af82fdfee52a582bbf2e6cb5bff4cf04b321558ab05d5711",
      "read_when": "复核《Knowledge Refresh Review Readiness Receipt》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。"
    },
    {
      "path": "docs/knowledge/evidence/knowledge-refresh-review-receipt-contract__20260917.md",
      "source_hash": "sha256:22f159a81e5c8f15f07042160e233e72565a3319af4ed5c2ab4fbcbaa4345b50",
      "read_when": "复核《Knowledge Refresh Machine Review Receipt Contract》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。"
    },
    {
      "path": "docs/knowledge/evidence/phase2-local-activation-closeout__20260923.md",
      "source_hash": "sha256:e36cc131c7cef1741900130dd443d96e8ae3e0b3c11f82c80a0cbc1c34f696ad",
      "read_when": "复核《PAISHU 知识库第二阶段本地激活收口》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。"
    },
    {
      "path": "docs/knowledge/evidence/phase2-vector-publish-closeout__20260923.md",
      "source_hash": "sha256:70aeb8d89f7a06796aa9b89add3baa8a4210a476fa4407e3b89f8af9b769b0ba",
      "read_when": "复核《PAISHU 知识库第二阶段向量发布闭环》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/phase3-vector-publish-closeout__20260923.md",
      "source_hash": "sha256:978636db38f8ffc29f3b5a474792dbd46b5612d0277c85e913d9132b049fa92e",
      "read_when": "复核《PAISHU 知识库第三阶段向量发布闭环》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/phase4-vector-publish-closeout__20260923.md",
      "source_hash": "sha256:c53198adf5e72b11424db13edc0d73d1cb37bc26192fd8eef82a3533f824d838",
      "read_when": "复核《PAISHU 知识库第四阶段向量发布闭环》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/phase5-vector-publish-closeout__20260924.md",
      "source_hash": "sha256:600a1a012d4b281575d66a1aab4527907ed69ab2ac76fb8d01e8b8a93251d0a2",
      "read_when": "复核《PAISHU 知识库第五阶段向量发布闭环》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/phase6-local-activation-and-vector-plan__20260924.md",
      "source_hash": "sha256:6dbb81f20e6461baac64df36796f600178a2f4f0a5de7dc4d9eecd8e5ac429cc",
      "read_when": "复核《PAISHU 知识库第六阶段本地激活与向量计划》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/phase6-vector-prewrite-gate__20260924.md",
      "source_hash": "sha256:6a0afae41b191d9a749faaac16bc9557b6b04dcceffbddb0db1e717f835e6a3d",
      "read_when": "复核《阶段6向量发布：写入前权限门状态》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/phase6-vector-publish-closeout__20260924.md",
      "source_hash": "sha256:1f71bc8255b2a3d459aa93c351e3baa2989c4475618ce2088b8342f53cb0dc62",
      "read_when": "复核《PAISHU 知识库第六阶段向量发布闭环》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/phase7-source-reconciliation__20260924.md",
      "source_hash": "sha256:75e3657966c1e08da24791482f1f7af9ccecf273413dc5b05339548dc8271749",
      "read_when": "复核《PAISHU 知识库第七阶段来源对账与候选梳理》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。"
    },
    {
      "path": "docs/knowledge/evidence/vector-service-repair-audit__20260922.md",
      "source_hash": "sha256:dd7ee4a33c9fc94a981a8dfb31acb64f209c0caf72c2c8b6ef2e064e520bd820",
      "read_when": "复核《PAISHU 向量知识服务修复与 43 份文档核验（2026-09-22）》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。"
    },
    {
      "path": "docs/knowledge/evidence/waic-2026-p2-disposition__20260922.md",
      "source_hash": "sha256:412a8c78d54645c468f03116094e36e1b84282a464c3d0ac41d04e2e7ddc9775",
      "read_when": "复核《WAIC 2026 P2 第一方来源处置（2026-09-22）》记录的历史结果、来源依据及停止边界时。",
      "owner": "PAISHU（知识库责任）；Project assistant（历史证据检索登记）",
      "update_trigger": "该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。",
      "validation": "核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。"
    },
    {
      "path": "docs/knowledge/knowledge-os-2-legacy-coverage.md",
      "source_hash": "sha256:3dba232c591a8c79c8ca45f192b922046bae73e35a218bb6c0dd5664f017e2c9",
      "read_when": "规划 Knowledge OS 2.0 之前的知识元数据人工迁移时。",
      "owner": "PAISHU Knowledge Steward（运行维护）；PAISHU（知识库责任）",
      "update_trigger": "旧 metadata 文件或 Knowledge OS 2.0 schema 变化时。",
      "validation": "按原文 python3 -B scripts/audit_knowledge_os_2_legacy_coverage.py --check 核对覆盖；不自动回填旧字段。"
    },
    {
      "path": "docs/knowledge/knowledge-os-2-production-benchmark.md",
      "source_hash": "sha256:69bf0249e92f4e7df2f8d6a02c1b30c6c36d8320908c5dac35ad0be99e9ada1e",
      "read_when": "评估 Knowledge OS 2.0 检索质量或准备 provider 授权 benchmark 时。",
      "owner": "PAISHU Knowledge Steward + Quality owner（运行维护）；PAISHU（知识库责任）",
      "update_trigger": "检索模式、治理过滤、语料权威或 benchmark 标签变化时。",
      "validation": "按原文 python3 -B scripts/validate_knowledge_os_2_benchmark.py 核对离线结构；pending_human_label/not_run 不得改为生产通过。"
    },
    {
      "path": "docs/knowledge/templates/standard-knowledge-document.md",
      "source_hash": "sha256:af258449c42ef4102daee89444293710c56b0e33545e48211cdec0450e6c5fe5",
      "read_when": "创建或复核 知识主题 对应的知识载体/治理索引模板时。",
      "owner": "PAISHU（知识库责任）；Project assistant + Rule Governor（模板登记与规则维护）",
      "update_trigger": "Markdown-first 载体字段、治理索引结构或占位示例规范变化时。",
      "validation": "核对模板与 markdown-first-knowledge-ingestion-standard.md 一致；只验证模板结构，示例不作为正式知识或授权。"
    },
    {
      "path": "docs/knowledge/templates/standard-knowledge-indexes.md",
      "source_hash": "sha256:1d69daaf3aafc770831c436b2678aa8aa8c61b215fd78b979ec35019f4cec51a",
      "read_when": "创建或复核 Markdown-First Knowledge Index Templates 对应的知识载体/治理索引模板时。",
      "owner": "PAISHU（知识库责任）；Project assistant + Rule Governor（模板登记与规则维护）",
      "update_trigger": "Markdown-first 载体字段、治理索引结构或占位示例规范变化时。",
      "validation": "核对模板与 markdown-first-knowledge-ingestion-standard.md 一致；只验证模板结构，示例不作为正式知识或授权。"
    }
  ]
}
```

## Historical knowledge evidence retrieval registrations

These entries register retrieval conditions only. Historical source bodies remain byte-identical; source hash registration does not refresh the knowledge verification date or approve any historical conclusion.

| Path | Purpose | Read When | Owner | Update Trigger | Validation |
|---|---|---|---|---|---|
| `docs/knowledge/benchmarks/markdown-first-local-retrieval-benchmark.json` | 结构化治理证据：paishu/markdown-first-local-retrieval-benchmark-v1 | 核对 markdown-first-local-retrieval-benchmark 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/ACTIVE80_DB_HISTORY_READONLY__20260929.md` | ACTIVE80 本地数据库历史修订与审计事件只读核验（历史证据/载体说明，非当前授权） | 复核《ACTIVE80 本地数据库历史修订与审计事件只读核验》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/README.md` | Knowledge Governance Evidence（历史证据/载体说明，非当前授权） | 检索只读知识库存、迁移台账或哈希快照的历史证据时。 | Project assistant + Rule Governor（治理证据目录维护） | 治理证据目录用途或历史证据检索边界变化时。 | 核对本目录是治理证据，排除正式KB、SOURCE和向量发布输入；不将生成台账当自身consumer。 |
| `docs/knowledge/evidence/basb-official-source-refresh__20260922.md` | Building a Second Brain 官方来源刷新证据（历史证据/载体说明，非当前授权） | 复核《Building a Second Brain 官方来源刷新证据》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。 |
| `docs/knowledge/evidence/business-format-workbench-official-source-refresh__20260922.md` | 业态战略工作台官方来源刷新（历史证据/载体说明，非当前授权） | 复核《业态战略工作台官方来源刷新》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。 |
| `docs/knowledge/evidence/ecommerce-six-blades-compliance-refresh__20260922.md` | 电商六把刀“发布前合规复核边界”官方来源刷新（历史证据/载体说明，非当前授权） | 复核《电商六把刀“发布前合规复核边界”官方来源刷新》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。 |
| `docs/knowledge/evidence/first-principles-p1-routing-review__20260922.md` | 第一性原理知识体系 P1 路由复核（2026-09-22）（历史证据/载体说明，非当前授权） | 复核《第一性原理知识体系 P1 路由复核（2026-09-22）》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/full-kb-verification-activation-closeout__20260922.md` | PAISHU 知识库全库核验激活收口报告（2026-09-22）（历史证据/载体说明，非当前授权） | 复核《PAISHU 知识库全库核验激活收口报告（2026-09-22）》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/health-p1-residual-disposition__20260922.md` | 健康报告 P1 剩余三份处置结论（2026-09-22）（历史证据/载体说明，非当前授权） | 复核《健康报告 P1 剩余三份处置结论（2026-09-22）》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/health-report-source-integrity__20260922.md` | 健康行业报告原件完整性核验（2026-09-22）（历史证据/载体说明，非当前授权） | 复核《健康行业报告原件完整性核验（2026-09-22）》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-active-candidate-boilerplate-removal__20260921.json` | 结构化治理证据：paishu/active-candidate-boilerplate-removal-v1 | 核对 knowledge-active-candidate-boilerplate-removal__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-automatic-governance-closure-boundary-r02__20260921.md` | 知识库自动治理闭环边界 r02（历史证据/载体说明，非当前授权） | 复核《知识库自动治理闭环边界 r02》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-automatic-governance-closure-boundary-r03__20260921.md` | 知识库自动治理闭环边界 r03（历史证据/载体说明，非当前授权） | 复核《知识库自动治理闭环边界 r03》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-automatic-governance-closure-boundary__20260921.md` | 知识库自动治理闭环边界（历史证据/载体说明，非当前授权） | 复核《知识库自动治理闭环边界》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-core-pre-review-wave-1-receipt__20260920.md` | Knowledge Core Wave 1 AI Pre-Review Receipt（历史证据/载体说明，非当前授权） | 复核《Knowledge Core Wave 1 AI Pre-Review Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-core-review-wave-1-closeout-receipt__20260920.md` | Knowledge Core Review Wave 1 Conservative Closeout Receipt（历史证据/载体说明，非当前授权） | 复核《Knowledge Core Review Wave 1 Conservative Closeout Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-core-review-wave-1-receipt__20260920.md` | Knowledge Core Review Wave 1 Receipt（历史证据/载体说明，非当前授权） | 复核《Knowledge Core Review Wave 1 Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-core-wave-1-conservative-closeout__20260921.md` | 核心知识 Wave 1 保守复核回执（历史证据/载体说明，非当前授权） | 复核《核心知识 Wave 1 保守复核回执》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-ecommerce-platform-matrix-evidence-correction__20260921.json` | 结构化治理证据：paishu/ecommerce-platform-matrix-evidence-correction-v1 | 核对 knowledge-ecommerce-platform-matrix-evidence-correction__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-ecommerce-platform-matrix-web-activation__20260921.json` | 结构化治理证据：paishu/ecommerce-platform-matrix-web-activation-v1 | 核对 knowledge-ecommerce-platform-matrix-web-activation__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-full-corpus-execution-authorization-receipt__20260921.md` | 知识库全库核验激活执行授权凭证（历史证据/载体说明，非当前授权） | 复核《知识库全库核验激活执行授权凭证》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对报告记录的精确授权范围、计划绑定与排除项；历史授权不替代当前目标/prehash/平台权限。 |
| `docs/knowledge/evidence/knowledge-full-corpus-verification-activation-audit__20260921.md` | 知识库全库核验激活审计（历史证据/载体说明，非当前授权） | 复核《知识库全库核验激活审计》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-global-review-governance-closeout__20260920.md` | Global Knowledge Review Governance Closeout（历史证据/载体说明，非当前授权） | 复核《Global Knowledge Review Governance Closeout》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-global-source-date-apply-machine-receipt__20260920.json` | 结构化治理证据：paishu/global-source-date-apply-receipt-v1 | 核对 knowledge-global-source-date-apply-machine-receipt__20260920 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-global-source-date-apply-rebuild-receipt__20260920.md` | Global Source-Date Apply And Derived Rebuild Receipt（历史证据/载体说明，非当前授权） | 复核《Global Source-Date Apply And Derived Rebuild Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。 |
| `docs/knowledge/evidence/knowledge-global-source-date-remediation-receipt__20260920.md` | Global Knowledge Source-Date Remediation Receipt（历史证据/载体说明，非当前授权） | 复核《Global Knowledge Source-Date Remediation Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。 |
| `docs/knowledge/evidence/knowledge-kq2-identifier-false-positive-activation__20260921.json` | 结构化治理证据：paishu/kq2-identifier-false-positive-activation-v1 | 核对 knowledge-kq2-identifier-false-positive-activation__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-kq2-operational-consent-activation__20260921.json` | 结构化治理证据：paishu/kq2-operational-consent-activation-v1 | 核对 knowledge-kq2-operational-consent-activation__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-kq2-operational-consent-scope__20260921.json` | 结构化治理证据：paishu/kq2-operational-consent-scope-v1 | 核对 knowledge-kq2-operational-consent-scope__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-kq2-operational-consent-vector-closeout__20260921.md` | KQ2 运营同意语义知识激活与向量闭环回执（历史证据/载体说明，非当前授权） | 复核《KQ2 运营同意语义知识激活与向量闭环回执》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/knowledge-kq2-reviewed-template-control-activation__20260921.json` | 结构化治理证据：paishu/kq2-reviewed-template-control-activation-v1 | 核对 knowledge-kq2-reviewed-template-control-activation__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-kq3-intentional-template-activation__20260921.json` | 结构化治理证据：paishu/kq3-intentional-template-activation-v1 | 核对 knowledge-kq3-intentional-template-activation__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-kq3-intentional-templates-vector-closeout__20260921.md` | KQ3 模板知识激活与向量闭环回执（历史证据/载体说明，非当前授权） | 复核《KQ3 模板知识激活与向量闭环回执》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/knowledge-kq3-market-method-activation__20260921.json` | 结构化治理证据：paishu/kq3-market-method-activation-v1 | 核对 knowledge-kq3-market-method-activation__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-kq3-market-method-vector-closeout__20260921.md` | KQ3 市场方法知识激活与向量闭环回执（历史证据/载体说明，非当前授权） | 复核《KQ3 市场方法知识激活与向量闭环回执》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/knowledge-kq4-activation-and-vector-boundary__20260920.md` | KQ4 激活与向量授权边界回执（历史证据/载体说明，非当前授权） | 复核《KQ4 激活与向量授权边界回执》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/knowledge-kq4-activation-machine-receipt__20260920.json` | 结构化治理证据：paishu/markdown-first-kq4-activation-receipt-v1 | 核对 knowledge-kq4-activation-machine-receipt__20260920 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-markdown-first-vector-33-closeout__20260921.md` | Markdown-first 向量发布 33 份闭环回执（历史证据/载体说明，非当前授权） | 复核《Markdown-first 向量发布 33 份闭环回执》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/knowledge-markdown-first-vector-publish-closeout__20260921.md` | Markdown-first 向量发布闭环回执（历史证据/载体说明，非当前授权） | 复核《Markdown-first 向量发布闭环回执》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/knowledge-online-verification-activation-closeout__20260921.md` | 全库联网核验与激活闭环报告（历史证据/载体说明，非当前授权） | 复核《全库联网核验与激活闭环报告》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-online-verified-governance-wave__20260921.json` | 结构化治理证据：paishu/online-verified-governance-wave-v1 | 核对 knowledge-online-verified-governance-wave__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-paishu-personal-ip-internal-activation__20260921.json` | 结构化治理证据：paishu/personal-ip-internal-activation-v1 | 核对 knowledge-paishu-personal-ip-internal-activation__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-paishu-personal-ip-vector-closeout__20260921.md` | PAISHU 个人知识库向量发布闭环（历史证据/载体说明，非当前授权） | 复核《PAISHU 个人知识库向量发布闭环》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/knowledge-refresh-current-readiness-receipt__20260917.md` | Knowledge Refresh CURRENT And Projection Readiness Receipt（历史证据/载体说明，非当前授权） | 复核《Knowledge Refresh CURRENT And Projection Readiness Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。 |
| `docs/knowledge/evidence/knowledge-refresh-disposition-register__20260917.md` | Knowledge Refresh Disposition Register（历史证据/载体说明，非当前授权） | 复核《Knowledge Refresh Disposition Register》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-refresh-global-catalog-receipt__20260917.md` | Knowledge Refresh Global Catalog And Review Receipt（历史证据/载体说明，非当前授权） | 复核《Knowledge Refresh Global Catalog And Review Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。 |
| `docs/knowledge/evidence/knowledge-refresh-global-execution-ledger__20260917.md` | Knowledge Refresh Global Execution Ledger（历史证据/载体说明，非当前授权） | 复核《Knowledge Refresh Global Execution Ledger》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-refresh-global-landing-receipt__20260917.md` | Knowledge Refresh Global Landing Receipt（历史证据/载体说明，非当前授权） | 复核《Knowledge Refresh Global Landing Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/knowledge-refresh-global-semantic-mapping__20260917.json` | 结构化治理证据：paishu/global-knowledge-semantic-mapping-v1 | 核对 knowledge-refresh-global-semantic-mapping__20260917 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-refresh-owner-identity-machine-receipt__20260917.json` | 结构化治理证据：paishu/markdown-first-owner-normalization-receipt-v1 | 核对 knowledge-refresh-owner-identity-machine-receipt__20260917 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-refresh-owner-identity-receipt__20260917.md` | Knowledge Refresh Owner Identity Receipt（历史证据/载体说明，非当前授权） | 复核《Knowledge Refresh Owner Identity Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。 |
| `docs/knowledge/evidence/knowledge-refresh-owner-role-separation-receipt__20260917.md` | Knowledge Owner And Operational Role Separation Receipt（历史证据/载体说明，非当前授权） | 复核《Knowledge Owner And Operational Role Separation Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。 |
| `docs/knowledge/evidence/knowledge-refresh-pre-review-diagnostics-receipt__20260917.md` | Knowledge Refresh Pre-Review Diagnostics Receipt（历史证据/载体说明，非当前授权） | 复核《Knowledge Refresh Pre-Review Diagnostics Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。 |
| `docs/knowledge/evidence/knowledge-refresh-remediation-proposals-receipt__20260917.md` | Knowledge Refresh Remediation Proposals Receipt（历史证据/载体说明，非当前授权） | 复核《Knowledge Refresh Remediation Proposals Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。 |
| `docs/knowledge/evidence/knowledge-refresh-review-readiness-receipt__20260917.md` | Knowledge Refresh Review Readiness Receipt（历史证据/载体说明，非当前授权） | 复核《Knowledge Refresh Review Readiness Receipt》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。 |
| `docs/knowledge/evidence/knowledge-refresh-review-receipt-contract__20260917.md` | Knowledge Refresh Machine Review Receipt Contract（历史证据/载体说明，非当前授权） | 复核《Knowledge Refresh Machine Review Receipt Contract》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 对照该报告 Validation 段的核验依据与实际产物，保留原始未核验/权限边界；登记只核对源hash，不把历史结果作为当前通过。 |
| `docs/knowledge/evidence/knowledge-second-brain-core-concepts-web-activation__20260921.json` | 结构化治理证据：paishu/second-brain-core-concepts-web-activation-v1 | 核对 knowledge-second-brain-core-concepts-web-activation__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/knowledge-waic-2026-trend-map-activation__20260921.json` | 结构化治理证据：paishu/waic-2026-trend-map-activation-v1 | 核对 knowledge-waic-2026-trend-map-activation__20260921 所列历史目标、范围与结果字段时。 | PAISHU（知识库责任）；Project assistant（结构化证据检索） | 结构化证据原字节或其引用目标变化时。 | 解析 JSON，核对 source/pre/post hash、精确目标与边界字段；历史 ok/activated 不作为当前执行授权。 |
| `docs/knowledge/evidence/phase2-local-activation-closeout__20260923.md` | PAISHU 知识库第二阶段本地激活收口（历史证据/载体说明，非当前授权） | 复核《PAISHU 知识库第二阶段本地激活收口》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对该报告声明的范围、结果与证据引用，保留 keep_review/pending/manual/未执行状态；登记不重新批准或验证历史断言。 |
| `docs/knowledge/evidence/phase2-vector-publish-closeout__20260923.md` | PAISHU 知识库第二阶段向量发布闭环（历史证据/载体说明，非当前授权） | 复核《PAISHU 知识库第二阶段向量发布闭环》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/phase3-vector-publish-closeout__20260923.md` | PAISHU 知识库第三阶段向量发布闭环（历史证据/载体说明，非当前授权） | 复核《PAISHU 知识库第三阶段向量发布闭环》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/phase4-vector-publish-closeout__20260923.md` | PAISHU 知识库第四阶段向量发布闭环（历史证据/载体说明，非当前授权） | 复核《PAISHU 知识库第四阶段向量发布闭环》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/phase5-vector-publish-closeout__20260924.md` | PAISHU 知识库第五阶段向量发布闭环（历史证据/载体说明，非当前授权） | 复核《PAISHU 知识库第五阶段向量发布闭环》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/phase6-local-activation-and-vector-plan__20260924.md` | PAISHU 知识库第六阶段本地激活与向量计划（历史证据/载体说明，非当前授权） | 复核《PAISHU 知识库第六阶段本地激活与向量计划》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/phase6-vector-prewrite-gate__20260924.md` | 阶段6向量发布：写入前权限门状态（历史证据/载体说明，非当前授权） | 复核《阶段6向量发布：写入前权限门状态》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/phase6-vector-publish-closeout__20260924.md` | PAISHU 知识库第六阶段向量发布闭环（历史证据/载体说明，非当前授权） | 复核《PAISHU 知识库第六阶段向量发布闭环》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/phase7-source-reconciliation__20260924.md` | PAISHU 知识库第七阶段来源对账与候选梳理（历史证据/载体说明，非当前授权） | 复核《PAISHU 知识库第七阶段来源对账与候选梳理》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。 |
| `docs/knowledge/evidence/vector-service-repair-audit__20260922.md` | PAISHU 向量知识服务修复与 43 份文档核验（2026-09-22）（历史证据/载体说明，非当前授权） | 复核《PAISHU 向量知识服务修复与 43 份文档核验（2026-09-22）》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 逐项核对文内计划/集合/目标清单/哈希与历史验收引用；本登记不复验数据库或provider，不授予新的向量写入。 |
| `docs/knowledge/evidence/waic-2026-p2-disposition__20260922.md` | WAIC 2026 P2 第一方来源处置（2026-09-22）（历史证据/载体说明，非当前授权） | 复核《WAIC 2026 P2 第一方来源处置（2026-09-22）》记录的历史结果、来源依据及停止边界时。 | PAISHU（知识库责任）；Project assistant（历史证据检索登记） | 该历史文件原始字节、引用证据的可读性或当前检索条件发生变化时；登记不改写历史结果。 | 核对文内来源身份、日期、实际读取范围、指纹和未闭合项；来源刷新/恢复不能自动等同于知识激活或现时适用性。 |
| `docs/knowledge/templates/standard-knowledge-document.md` | 知识主题（历史证据/载体说明，非当前授权） | 创建或复核 知识主题 对应的知识载体/治理索引模板时。 | PAISHU（知识库责任）；Project assistant + Rule Governor（模板登记与规则维护） | Markdown-first 载体字段、治理索引结构或占位示例规范变化时。 | 核对模板与 markdown-first-knowledge-ingestion-standard.md 一致；只验证模板结构，示例不作为正式知识或授权。 |
| `docs/knowledge/templates/standard-knowledge-indexes.md` | Markdown-First Knowledge Index Templates（历史证据/载体说明，非当前授权） | 创建或复核 Markdown-First Knowledge Index Templates 对应的知识载体/治理索引模板时。 | PAISHU（知识库责任）；Project assistant + Rule Governor（模板登记与规则维护） | Markdown-first 载体字段、治理索引结构或占位示例规范变化时。 | 核对模板与 markdown-first-knowledge-ingestion-standard.md 一致；只验证模板结构，示例不作为正式知识或授权。 |

<!-- PAISHU_META updated_at=2026-09-30T13:05:13.929659+08:00 last_verified_at=2026-09-30T13:05:13.929659+08:00 authority_scope=project source_hash=sha256:a9adfb9bb0a6dd2ea31d60ef078138ed53384d244e1eb72e085743ac466cb612 freshness_status=current supersedes=docs-index-missing59metadata71paths superseded_by=none -->
