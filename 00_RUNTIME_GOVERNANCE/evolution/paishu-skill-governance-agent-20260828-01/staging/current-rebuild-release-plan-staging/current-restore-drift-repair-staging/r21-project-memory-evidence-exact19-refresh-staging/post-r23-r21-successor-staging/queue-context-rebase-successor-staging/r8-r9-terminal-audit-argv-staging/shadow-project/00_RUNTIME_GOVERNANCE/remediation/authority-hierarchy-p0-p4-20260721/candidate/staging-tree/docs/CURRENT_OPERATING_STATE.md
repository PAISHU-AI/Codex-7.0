# Current Operating State

## Read When

Before changing runtime assets, building a personal, colleague, or daily package, deleting workspace material, or restoring a new computer.

## Owner

Rule Governor + Project assistant.

## Update Trigger

Canonical Portable source, its Live execution-mirror parity, the Current delivery
derivative, or cleanup policy changes.

## Validation

Run `python3 scripts/audit_portable_runtime.py`, both Custom-Agent validators, build requested profiles with `scripts/build_asset_pack.py`, and run `bash scripts/final_release_check.sh --package PAISHU-Codex-Current` before accepting a distributable release.

## L3 V6.0 Active Source State — 2026-07-20

- Canonical Portable is the sole source authority under audited A3 Portable-first
  promotion. Live/Current are A4-derived surfaces. CEO is only the bounded
  execution integrator; Domain Owners direct subordinate Skills through the
  one-way `CEO -> Owner -> Skill` chain with no reverse or cross-owner privilege.
- V6.0 is active in canonical Portable source under the prompt and dependency
  names declared by `runtime-version.json`. Catalog `1.4.0` contains 104 fixed
  tasks and adds validate-before-publish, zero-claim dependency/permission/fixed-
  handler preflight, stable redacted failures, and lease-safe interruption and
  finalization.
- VERIFY now runs strict post-audit validation and then enforces authorized Live
  parity, fresh-session registry discovery,
  `VERIFY-POST-FRESH-MEMORY-SETTLEMENT`, replacement Current build,
  Current-dependent parity, full restored-runtime, package freshness, checksum,
  and full release in that order. Settlement distinguishes zero Agent mutation
  from host-observed state change through before/after Portable/Live digests and
  diff count; it does not write memory or authorize union. A missing old Current
  cannot block the build that replaces it, and post-discovery drift cannot be
  packaged silently.
- `VERIFY-RESTORE` cannot use generic retry. Dedicated `retry-restore` resets it
  only after canonical dry-run readiness and unchanged governed runtime hashes;
  every not-ready, timeout, launch, stale-binding, or mutation outcome preserves
  the Queue revision, attempt, task state, and prior result.
- Portable A3 source activation is not A4 execution evidence. Live writes,
  `$HOME/.codex/AGENTS.md`, Current directory/ZIP/checksum replacement, and other
  exact A4 targets require both plan-bound governance approval and the platform's
  filesystem/tool permission. Fresh-session discovery and the final Queue
  CLOSEOUT remain separate machine gates.
- Until one fresh catalog-bound Queue records A3, A4, VERIFY, final status, and
  CLOSEOUT successfully, the truthful state is `REMEDIATION_IN_PROGRESS`, not
  `GLOBAL_CLOSED`. Historical V5.5 acceptance below remains immutable evidence
  and cannot prove V6.0 freshness.

## Historical V5.5 Global Release-Closure Acceptance Record — 2026-07-20

- The only resumable foreground queue is `queue-d987e28837ec529a4ffd2540`; prior queues remain immutable superseded evidence. Its EVOLVE_AGENT state-machine repair, exact-target executors, G06 routing repair, G08 no-delete memory union, independent post-audit, and fresh-session routing repair are complete.
- The historical Canonical Portable inventory and its Live execution mirror match at 290 Skills, two personal Custom Agents, 11 Agent Skills, and zero controlled drift. Their pre-closeout memory checkpoint is 118/118; terminal closeout may add one synchronized durable note, so the accepted final memory count comes from the post-closeout parity audits rather than this document.
- Portable/Live `routing-core.md` SHA-256 is `b9b15070c51cbb134d946cdb6a590f1dabbc47c256f9573db192925ea196ce77`. When policy delegates, the Host copies the machine-readable handoff object verbatim; it contains exactly `route_contract`, `mode`, `match_reason`, and `scope`, with `match_reason` byte-identical to the compatible top-level policy `reason`.
- The historical closure validators passed their then-bound suites. Current focused test/evaluation totals are discovered from the two Custom-Agent validators and must not be copied from this record. Fresh Cleaner discovery, isolated cleanup non-delegation, cross-layer cleanup conflict routing to CEO, and post-fix anonymous CEO automatic delegation passed without runtime mutation. Project evidence passed at the pre-document checkpoint and is refreshed after these source hashes change.
- The post-remediation seven-artifact audit validates structurally. Its `risky` verdict is a retained intermediate pre-build G15 result, not a final release verdict. Queue evidence remains excluded from Current source authority at exactly `00_RUNTIME_GOVERNANCE/queues/**`, while any queue residue inside the package is rejected.
- **Activation rule:** the operating state becomes `GLOBAL_CLOSED` only after this same Queue ID successfully records the A4 Current directory/ZIP/checksum build, package freshness, checksum, restored-runtime, final-release, final-status, and terminal CLOSEOUT. Until then, this is a closure-ready source record and no older Current artifact is represented as fresh. `PAISHU-Codex-Current.SHA256.txt` is the final checksum authority; no checksum value or queue revision is predicted here.

## Authority

- Skill authority: `portable-runtime/.codex/skills/`.
- Personal custom Agent authority: `portable-runtime/.codex/agents/`; Live execution mirror: `$HOME/.codex/agents/`.
- Active route: `PAISHU Source Route`.
- Runtime parity: after an authorized A4 sync, the Live `$HOME/.codex` execution mirror must match the approved Canonical Portable targets; parity does not create a second authority.
- Role activation: the 16-role registry in `role-mesh-style.md` is canonical; titles show every actually activated role by `姓名（职责）`.
- Runtime version: `00_RUNTIME_GOVERNANCE/state/runtime-version.json` is the single version contract. V6.0 requires minimal role activation, skill-execution tiers, failure-governance contracts, and active dependency-version parity between the prompt pair and role mesh.
- Personal distribution: complete full-owner Codex migration install package under `output/asset-packs/personal/<date>/`.
- Colleague distribution: depersonalized and commercial-sensitive-redacted shareable Codex installation asset package under `output/asset-packs/colleague/<date>/`.
- Daily distribution: complete governed-asset change set since the previous accepted snapshot under `output/asset-packs/daily/<date>/<sequence>/`.
- Daily accepted state: `00_RUNTIME_GOVERNANCE/state/daily-asset-pack-state.json`; first create it with explicit full-inventory `--bootstrap-state`, then advance it atomically only after the daily profile audit reconstructs the declared result fingerprint.
- Daily audit continuity: each new daily payload includes `BASE-STATE.json` and a stable `merge_plan_id`; use `scripts/plan_daily_merge.py` for a no-write three-way target-drift plan before any separately approved merge.
- Daily secret boundary: only a final filename exactly equal to `.env.example` is admitted as a governed template; `.env` and every other `.env.*` variant remain blocked.
- Package memory: only the latest durable current-state note is distributed; historical platform long-memory is not packaged.
- Runtime-asset and global-audit governance has one entry: `paishu-ceo-agent`. Its internal registry owns personal/colleague/daily profiles, fusion, restore, freshness, G01-G15 evidence, Skill Factory, and CEO evolution mechanisms without dispatching source Skills.
- Package dependency scope: owner Current, personal, and daily governed roots include project `services`; colleague does not include project service source and removes the source-bound `paishu-vector-knowledge-service` Skill.

## Current-Only Rule

The workspace does not support rollback. After replacement validation, delete the superseded package, archive, backup, staging directory, obsolete report, and historical delivery note. Do not retain legacy artifacts as provenance or potential recovery material.

## Accepted PAISHU Cleaner Custom Agent Carrier — 2026-07-20

- Canonical Portable defines the second personal Custom Agent `paishu-cleaner-agent` and the host-side `CLEANER_SCOPE_V1` gate; an authorized Live carrier is its byte-identical execution mirror. The fixed order is safety/permission checks, `CEO_SCOPE_V1`, `CLEANER_SCOPE_V1`, then the remaining narrow owner or professional-Skill route. Ordinary cleanup has an independent two-tier cost contract: `S1_FAST` is the passive 60-second/50,000-entry default, while `S2_DEEP` needs explicit deep/deduplication intent or a confirmed S1 escalation and runs one bounded root/zone per independently bound batch.
- The Agent is foreground-only and strict scan-first. Current focused test, route, and negative-control totals are discovered from `scripts/validate_paishu_cleaner_agent.py`; this operating document does not freeze them. Each S2 batch binds Session/Batch/Zone/Run IDs and `paishu-cleaner/p0-plan-v2`; duplicate work uses size/edge filtering before exact SHA-256, and reference evidence is capped at 64 MiB source text/2,048 candidates with overflow left unknown for smaller zones. Budget exhaustion clears the batch P0 plan. P0 verifies one plan-bound whole-batch approval but always returns `blocked`, zero writes, and zero released bytes because conditional inode deletion is unavailable; P1 is grouped consolidation or move preview only, P2 requires per-item owner review with no batch authority, P3 is incomplete-evidence report-only work, and P4 is protected/prohibited/preserve and never actionable. P0-P4 are priorities, not A0-A4 authority or permission.
- A separate high-risk review surface adds `AUDIT_HIGH_RISK` and `REVIEW_HIGH_RISK_SELECTION` for seven governed categories: long/platform memory, project memory/evidence/KG, user preferences/profile/user-skills, Live runtime, Current package artifacts, governance mechanisms, and other governed assets that may be stale. These candidates remain outside P0-P4. The report explains evidence in Chinese while preserving exact original identifiers and paths; its copyback block is bound to the Run ID, plan hash, stable candidate IDs, and fingerprints and produces only a deletion-review intake with `mutation_authority=false`.
- High-risk review fails closed unless current authority is superseded, a replacement is verified, references are affirmatively absent, freshness is proved stale, hashes are verified, and unique-memory/hold/secret checks are cleared. A carrier difference alone does not prove staleness. Complete cross-layer Runtime governance remains CEO-owned, and no high-risk copyback can invoke the strict zero-mutation cleanup engine as a deletion path.
- Fresh-session Cleaner automatic discovery passes with no writes. Canonical Portable defines two personal Custom Agents, its authorized Live execution mirror has parity, and Current accepts the Cleaner carrier only through the activation-rule derivative build and release gates.

## Accepted Governance Master Route — 2026-07-20

- Canonical Portable defines GOVERNANCE_MASTER_SCOPE_V1 and its authorized Live execution mirror carries the same bytes as the third and final
  Host routing decision after CEO_SCOPE_V1 and CLEANER_SCOPE_V1 each return a
  conclusive non-delegating narrow-owner result. It reuses the existing
  paishu-ceo-agent rather than adding a new Agent or Skill.
- The seventh CEO mode is read-only and route-plan-only. It can coordinate
  multi-owner governance across runtime, lifecycle, Agents, memory, knowledge,
  migration, prompts, providers, and security when at least two domains and two
  owners are involved. Its packet forces mutation_authority=false,
  direct_dispatch=false, A1 authorization, no queue task, and no direct owner
  execution.
- Complete G01-G15/cross-layer Runtime work remains CEO-owned; ordinary P0-P4 and
  high-risk governed-asset review remain Cleaner-owned; single-domain requests
  remain narrow-owner work. The route does not authorize Portable edits,
  Live sync, Current rebuild, deletion, installation, permission changes, or
  provider actions.
- Portable/Live validation and 8/8 frozen Governance Master cases pass. Current
  inclusion remains subject to the activation-rule A4 build and release gates.

## Current PAI-zong-NB Owner Intake — 2026-07-19

- The user's current owner assertion authorizes local runtime installation and bounded fusion from the unchanged 364-Skill `/Users/hinchamtsang/Desktop/PAI-zong-NB/` snapshot. Its normalized 1,182-file hash remains `56b4ef88a35271dcfae145479982136dfcd5b09842ae6f37d69a73b6f2771f63`; public redistribution remains a separate gate.
- Canonical Portable now contains **290 Skills**. The exhaustive ledger derives all 364 decisions directly: `131` already-installed/no-op, `49` absorbed into existing owners, `1` governed-knowledge fusion, `26` owner-authorized installs, and `157` rejects. Three newly completed explicit-only owners are `llm-training-workbench`, `structured-output-workbench`, and `vector-retrieval-workbench`; the other 23 installed owners and all selected absorptions remain recorded row by row.
- Frontmatter is 290/290 valid, lifecycle has zero blocking findings, source review is current at 290, execution tiers report 28 explicit-only, route coverage is complete under exactly one `PAISHU Source Route`, and the refreshed vendor-routing evaluation is 100/100 with no stale source hash.
- Historical checkpoint: the hash-bound 14-directory A4 plan in `00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_LIVE_SYNC_MANIFEST.json` was applied and verified at 290 Skills and 110 memories. It does not supersede the 2026-07-20 two-Agent closure record or prove current package freshness.

## Current Repair Source State — 2026-07-17

- Vector-service direct and migration-kit installers default to a zero-write dry-run; apply and bootstrap ingestion are separate explicit operations.
- PostgreSQL role password setup and New API token execution keep secret values out of process arguments.
- Current/personal/daily package source contracts include `services`; colleague omits service source and removes the source-bound vector Skill.
- Source repair and local runtime reconciliation are complete: active and historical auth files are `0600`; canonical portable contains no `.system`; live Codex-managed `.system` is unchanged; Skills are `240/240`, Agent Skills are `11/11`, and non-`.git` Memory content is `95/95` with zero diff after synchronized closeout. Stale Vibe Island hooks and ten dead trust entries were removed.
- No credential content was read, no credential was rotated or deleted, and no provider login, deployment, or ingestion was performed. The unapproved partial Current rebuild at `2026-07-17T20:22:56+08:00` remains rejected. On `2026-07-18`, union-first reconciliation retained durable files unique to both roots and restored then-current parity. The later 287-, 264-, 263-, 262-, and 260-Skill Current states are superseded. The 2026-07-19 Canonical Portable inventory, Live execution-mirror parity, and Current derivative were verified at 290/290/290 and passed checksum, restore dry-run, evidence/package freshness, cleanup, and the full release gate.

## Current V6.0 Prompt State — 2026-07-20

- V6.0 uses schema 2 in `runtime-version.json`; it declares the active runtime/full prompt pair, the versioned role-mesh dependency, and the failure-governance release contracts.
- Audit, restore verification, manifest generation, and `PAISHU-Codex-Current` build derive prompt filenames from that contract instead of hardcoding V5.4 names.
- The canonical Portable role mesh declares V6.0 and `(v6.0)`. Live and Current parity are accepted only after the separately authorized A4 sync/build and their downstream gates; any version drift blocks release before package freshness is accepted.

## Current GPT-Image-2 Skill System — 2026-07-18

- `gpt-image-2-visual-engine` is the sole direct owner of the system built-in GPT-Image-2 surface. Twelve registered vertical Skills own domain intent, compile `paishu-image-job/v1`, consume `paishu-image-result/v1`, and perform declared exact-glyph/domain QA; the generated registry, not the engine, owns vertical discovery.
- External still-image models, provider APIs, Gamma image generation, and code-rendered fallbacks are excluded. Retired duplicate image Skills are absent, while video-only models remain isolated from still-image routing.
- One redacted occurrence may be recorded per supported completed user task. At the first eligible completion after one semantic demand exceeds three occurrences across at least two independent run IDs, the host emits one foreground `CEO_SCOPE_V1` / `SKILL_FACTORY` packet to `paishu-ceo-agent`, preferring `extend-existing` before `new-skill`. Candidate generation and frozen evaluation may be automatic; promotion, Live sync, deletion, installation, and Current replacement remain separately authorized.
- `scripts/validate_gpt_image_2_skill_system.py` enforces registry determinism, owner uniqueness, engine/vertical boundaries, 21 frozen routing cases, privacy-preserving repetition behavior, and focused unit tests. The full release gate invokes it permanently.

## Current Content And Office P0 Skill Promotion — 2026-07-18

- Six PAISHU-owned intent-routed Skills now cover distinct workflow gaps: `brand-voice-governor` owns durable voice contracts and drift audits; `content-evidence-auditor` owns support-only claim/source calibration; `search-content-optimizer` owns organic and generative search-content briefs; `editorial-publishing-workbench` owns versioned editorial release packets; `scanned-document-reconstructor` owns page-traceable scan reconstruction; and `document-automation-mail-merge` owns validated local merge batches and remote-delivery handoffs.
- All six remain under the sole `PAISHU Source Route` and the lookup-only `Content / Creative` compatibility group. They are bounded intent routes, not startup hooks or global mandatory passes. Remote publishing and remote email require separate explicit authority and provider verification; no Skill bundles login state, a provider client, or an OCR engine.
- Six skill-creator validations, 24 positive/negative unit tests, at least 18 forward-evaluation cases, suite validation, frontmatter audit, lifecycle audit, source-review, execution-tier validation, route verification, and the unchanged 100/100 vendor-routing regression protect the promotion. The historical Canonical Portable inventory and authorized Live execution mirror had parity at 254 Codex Skills, 11 Agent adapters, and 101 non-`.git` memory files.

## Current Content And Office P1 Skill Promotion — 2026-07-18

- Four PAISHU-owned intent-routed Skills now cover distinct second-batch workflow gaps: `research-whitepaper-writer` owns evidence-led whitepaper research architecture and manuscript packets; `case-study-proof-builder` owns consent-aware baseline, intervention, outcome, attribution, and case variants; `podcast-production-studio` owns provider-neutral series and episode production packets; and `multilingual-transcreation-governor` owns locale briefs, meaning-unit adaptations, terminology locks, back-translation, and semantic-delta review.
- All four remain under the sole `PAISHU Source Route` and the lookup-only `Content / Creative` compatibility group. They do not replace generic writing, data analysis, legal review, software i18n, media editing, or provider operations. `content-evidence-auditor` is bounded support when claim calibration is needed, while one Skill remains the final artifact owner.
- Four skill-creator validations, 16 positive/negative unit tests, 16 forward-evaluation cases, `scripts/validate_content_office_p1_skills.py`, strict frontmatter, lifecycle, source-review, execution-tier, route, and 100/100 vendor-routing gates protect the promotion. The historical Canonical Portable inventory and authorized Live execution mirror had parity at 258 Codex Skills, 11 Agent adapters, and 101 non-`.git` memory files.

## Current Content And Office P2 Skill Promotion — 2026-07-18

- Three PAISHU-owned intent-routed Skills now cover the final reviewed batch: `book-manuscript-editor` owns author-controlled developmental, continuity, line/copy, proof, and production-handoff packets; `document-records-lifecycle-governor` owns proposal-only naming, version, duplicate, permission, retention, legal-hold, archive/transfer, and disposition governance; and `e-signature-workflow-operator` owns locked-document, signer/order, field, consent, confirmation, provider-state, and audit packets.
- All three remain under the sole `PAISHU Source Route` and lookup-only `Content / Creative` compatibility group. Generic long-form writing, legal conclusions, document formatting, workspace administration, deletion, permission mutation, signature execution, provider authentication, and remote envelope operations remain with existing owners and separate authority gates.
- Three skill-creator validations, 12 positive/negative unit tests, 12 forward-evaluation cases, `scripts/validate_content_office_p2_skills.py`, strict frontmatter, lifecycle, source-review, execution-tier, route, and 100/100 vendor-routing gates protect the promotion. The historical Canonical Portable inventory and authorized Live execution mirror had parity at 261 Codex Skills, 11 Agent adapters, and 101 non-`.git` memory files.

## Current SOP Runbook Builder Promotion — 2026-07-18

- `sop-runbook-builder` is an independent PAISHU-owned, intent-routed Content / Creative Skill under the sole `PAISHU Source Route`. It compiles oral walkthroughs, transcripts, recordings, screenshots, existing material, and observed real operations into versioned `sop-runbook/v1` packets with roles, prerequisites, evidence-bearing steps, checkpoints, exceptions, rollback, approvals, and drill records.
- Ownership remains narrow: company rules and legal clauses stay with `policy-drafting-expert`; approved SOP classification, metadata, retrieval, and RAG publishing stay with `knowledge-base-architect`; executable scripts and scheduler activation stay with `runtime-automation-scripting`; live or remote operations require a separately authorized owner and adapter. The Skill itself remains documentation-only with `live_action_performed_by_skill: false`.
- Official skill validation, seven positive/negative unit tests, six forward-evaluation cases, `scripts/validate_sop_runbook_builder.py`, strict frontmatter, lifecycle, source-review, execution-tier, route, and unchanged 100/100 vendor-routing gates protected the then-current 264-Skill promotion with 11 Agent-Skill adapters. The CEO-as-Skill and competing runtime-asset Skill entrypoints are superseded; the newer 287/287 state is governed by the 2026-07-19 section above.

## PAISHU CEO Custom Agent Replacement — 2026-07-18

- `paishu-ceo-agent` is a personal Codex custom Agent, not an Engineering compatibility Skill. Its canonical definition and resources belong under `portable-runtime/.codex/agents/`, with `$HOME/.codex/agents/` as the personal Live execution mirror. Every substantive task now passes the always-read `CEO_SCOPE_V1` semantic gate; matching complete owner capsules, G01-G15/cross-layer governance, repeated-work Skill evolution, and separately evaluated Agent evolution are automatically delegated without requiring a repeated manual phrase. The Agent itself is not a Skill route, role, plugin, MCP server, daemon, scheduler, or second startup router.
- The Agent has six primary modes: `STATUS`, `CAPSULE`, `AUDIT`, `REMEDIATE`, `SKILL_FACTORY`, and `EVOLVE_AGENT`. It includes a 15-category fail-closed capsule builder, supported visible-conversation exporter, seven-file global-audit artifact gate, repetition store, executable structured routing policy, and dual-control evolution engine. Restorable runtime, owner-only conversation archive, and tool reprovision metadata remain separate; raw sessions, secrets, hidden prompts, login state, browser/plugin caches, and credentials remain excluded.
- STATUS, AUDIT, and REMEDIATE are maximum depths of one 104-task foreground durable queue. STATUS directly proves G07 user preferences, G14 restore readiness, and G15 package freshness. AUDIT covers every G01-G15 owner and assigns G13 to its own privacy/secrets/permissions boundary rather than a commercial-content proxy. REMEDIATE creates per-Finding exact-target bindings after the plan, then gates project recording, manifest refresh, conditional durable-memory synchronization, A4 Live sync, and safe cleanup.
- VERIFY generates and validates a strict independent post-audit seven-file G01-G15 set in a separate directory; the pre-repair Audit set cannot be reused. It then requires Live parity, fresh-session registry discovery, `VERIFY-POST-FRESH-MEMORY-SETTLEMENT`, A4 Current build, rebuilt-Current parity, restore, freshness, checksum, and full release in sequence. The settlement's host-side-effect field is derived evidence, never Agent mutation or durable-memory authority.
- Each STATUS, AUDIT, and REMEDIATE target has its own `fingerprint -> record -> query -> route -> optional handoff -> closeout` path. Qualified repetitions are handed to a separate foreground `SKILL_FACTORY` or `EVOLVE_AGENT` transaction; the current queue neither installs Skills nor self-upgrades.
- The former one-Agent carrier is historical. The then-current Canonical Portable inventory contained 290 Skills, two personal Custom Agents, and 11 Agent Skills with zero authorized Live-mirror drift; fresh routing probes passed. Current derivative acceptance is governed only by the 2026-07-20 activation rule and its build, checksum, restore, freshness, release, and CLOSEOUT gates.

## Current Writing Skill Promotion — 2026-07-18

- `compact-article-writer` owns Chinese micro, short, and medium articles of roughly 100-2500 characters. `master-voice-writer` v1.2 is globally callable and owns long-form or deeply structured writing. `human-voice-polisher` is a global support-only final pass and never becomes a second user-facing delivery owner.
- `communication-style.md` v1.3 applies the lightweight human-voice gate to every user-facing natural-language final without loading the full professional Skill for routine replies. Facts, uncertainty, names, dates, numbers, code, commands, paths, identifiers, quotations, clauses, policy terms, and other controlled text remain locked.
- The two Hemingway files, Shu copywriting method, Wittgenstein writing application, and the existing self-media style file are governed internal knowledge sources. Both article Skills use distilled, traceable mechanisms; they do not reproduce long source passages, impersonate an author, inherit an author's stance, or grant source redistribution rights.
- The historical Canonical Portable inventory and authorized Live execution mirror had parity at 254 Codex Skills, 11 Agent adapters, and 101 non-`.git` memory files. Focused tests, skill validation, navigation, frontmatter, lifecycle, knowledge, source-review, execution-tier, route, and frozen vendor-routing gates pass before rebuilding the Current derivative.

## Current Skill Promotion — 2026-07-17

- The ecommerce six-blades suite contributes exactly six independent Content / Creative Skills under the sole `PAISHU Source Route`. `commerce-content-pipeline/v1` composes them from review pain evidence to spoken scripts without creating a seventh orchestrator Skill. Portable/live parity, 93 stage validator tests, two six-stage end-to-end tests (positive chain and coordinated-tampering rejection), six `.skill` package comparisons, and the outer release archive are enforced by `scripts/validate_ecommerce_six_blades.py`.
- `multimodal-architecture-analyst` v1.2 is promoted under the sole `PAISHU Source Route` as a controlled intent-routed Engineering compatibility skill with reversible `PRIMARY`/`SUPPORT` roles. Explicit `$skill` calls force participation but not primary ownership. Passive selection uses a central-deliverable gate for primary architecture/evidence work and a material-claim gate for bounded support inside another domain artifact. Support returns an Architecture Calibration Packet, while the single final-delivery owner preserves Prompt-only one-code-block output and evidence labels. Negative controls keep generic Prompt, semantic-translation, media-production, Agent-delivery, product-copy, and software-architecture responsibilities outside this skill.
- `mcp-server-builder` is promoted under the sole `PAISHU Source Route` as an Engineering compatibility skill for provider-neutral MCP server design, implementation, repair, security, host integration, and evaluation. It selectively adapts the Apache-2.0 `mcp-builder` source at `composio-community/awesome-codex-skills` commit `9c9da64cf1bbea611d43dd14a10788d55369b353`; upstream scripts and static SDK guides are excluded in favor of current official MCP documentation. A second pass merges bounded mechanisms from 18 additional top-level entries into five existing PAISHU owners without adding another skill or route. See `00_RUNTIME_GOVERNANCE/audits/CURRENT_COMPOSIO_AWESOME_CODEX_SKILLS_REVIEW.md`.
- The Composio intake is closed at mechanism level: top-level accounting is 1 independent adaptation, 18 contributors to existing owners, and 29 entries with no retained mechanism; all 832 generated Rube/Composio adapters remain absent. Seven directly adapted folders retain Apache/MIT notices; 11 unlicensed folders served only as gap evidence with no source wording, scripts, commands, examples, or assets copied. No Composio CLI, Rube MCP, authentication, remote setup, or provider operation was installed or executed.
- `doubt-driven-development`, `idea-refine`, `interview-me`, and `observability-and-instrumentation` are promoted under the sole `PAISHU Source Route` as Engineering compatibility skills. They selectively adapt `addyosmani/agent-skills` commit `c1974de476a39cb002a3b8e51e6a7e8e57b808c6` for Codex-local use.
- The addyosmani intake is closed selectively: 19 already-covered skills were not duplicated, `using-agent-skills` was not installed because PAISHU routing already owns skill discovery and invocation, and upstream hooks/scripts/evals/plugin metadata were excluded. Its non-conflicting pre-invocation checklist is now merged into `routing-core.md`, `skill-router-style.md`, and `skill-lifecycle-governance-style.md` without adding an active route or skill folder. See `00_RUNTIME_GOVERNANCE/audits/CURRENT_ADDY_AGENT_SKILLS_REVIEW.md`.
- `human-ai-semantic-translator` is promoted under the sole `PAISHU Source Route` as an Engineering compatibility skill. It provides bidirectional human/model semantic translation, cross-domain terminology interpretation, bounded automatic completion, explicit inference traceability, and G3 confirmation gates for consequential gaps.
- `agent-skill-catalog-intake` is promoted under the sole `PAISHU Source Route` as an Engineering compatibility skill for large external Agent Skill catalogues, awesome lists, marketplace indexes, and link-only skill repositories. `VoltAgent/awesome-agent-skills` was reviewed at commit `c97eda5e3406670f3285c6bf9eb7639a7ecc03cc` and adapted into one PAISHU-owned intake skill; the 1182 linked third-party entries were not bulk-installed. See `00_RUNTIME_GOVERNANCE/audits/CURRENT_AGENT_SKILL_CATALOG_REVIEW.md`.
- `domain-modeling-workbench` is promoted under the sole `PAISHU Source Route` as an Engineering compatibility skill. It fuses reviewed domain-language and deep-module design mechanisms while preserving the project's existing glossary, ADR, memory, and evidence authority.
- Its safety boundary excludes automatic project-rule edits, remote issue operations, Git commits, and mandatory subagent orchestration. Upstream provenance is pinned to commit `9603c1cc8118d08bc1b3bf34cf714f62178dea3b` with the MIT notice retained in the canonical skill folder.
- `design-contract-workbench` is promoted under the sole `PAISHU Source Route` as a narrow Engineering compatibility skill. It turns reference evidence into one cross-surface design contract and handoff without assuming the Open Design application, daemon, MCP server, CLI, browser tooling, vendor APIs, or direct production ownership.
- Open Design intake is selective and closed: four mechanisms are merged into that one skill, while separate upstream skill folders, the unselected catalogue, the external checkout, intake manifests, archives, and deferred candidates are absent from the current state.
- Provider-neutral `cloud-foundation-workbench` and `data-platform-workbench` replace the Google-only active skills; reusable Agent/RAG/evaluation mechanisms are merged into `agent-product-delivery-lead`. Google concepts remain optional provider references, not assumed Codex runtime integrations.
- `skill-router-style.md` v2.12 routes generic cloud, Agent, data, enterprise collaboration, commerce operations, MCP server work, the bounded ecommerce six-blades intents, the writing stack, the thirteen content/office P0-P2 suite intents, and the supplemental real-operation SOP intent to PAISHU-owned skills, while retaining the reversible multimodal primary/support matrix and professional-skill pre-invocation checklist. `role-host-style.md` v2.3 enforces exactly one user-facing final-delivery owner. `provider-adapter-style.md` still requires the PAISHU owner before an explicitly invoked vendor adapter and does not expand the V5.5 main prompt.
- The 2026-07-17 provider-ownership release was verified at 264 user-managed Codex Skills, one personal custom Agent, 11 Agent-Skill adapters, and 107 non-`.git` memories with zero drift and is now historical. The 2026-07-19 Canonical Portable inventory, Live execution-mirror parity, and Current derivative were verified at 290/290/290 and passed rebuild, checksum, restored-runtime, freshness, cleanup, and full-release checks. The multimodal architecture Skill keeps its existing controlled invocation boundary, and all 11 provider adapters remain `explicit-or-paishu-selected` with report-only setup/auth.
- `enterprise-collaboration-workbench` owns email/calendar/chat/document/approval/note workflows; `commerce-operations-workbench` owns remote seller/store operations. The duplicate `.codex/workctl` and nested `workctl-operator` entry are absent.
- Frozen routing evaluation `paishu-vendor-agent-routing-v1.1` improves from 69/100 to 100/100; auto-setup safety, mutation gates, and negative controls are all 1.0.
- The Chinese-vendor review is selective: ByteDance/Volcengine and Coze, Tencent CloudBase, DingTalk and Alibaba Cloud, Huawei AgentArts, InclusionAI AEnvironment, Xiaomi MiMo TTS, and YoudaoNote were adapted; unsupported, overlapping, non-commercial, unlicensed, or non-Skill candidates were not retained. See `00_RUNTIME_GOVERNANCE/audits/CURRENT_CHINA_VENDOR_AGENT_SKILLS_REVIEW.md`.
- Historical closeouts do not prove current freshness. The corrected Current derivative had matching checksum/ZIP, restore, Canonical-Portable-to-Live-mirror parity, evidence freshness, package freshness, and full V5.5 release results. Personal, Colleague, and Daily artifacts remain separately request-scoped and require their own profile gates when rebuilt.
- The historical Open Design selective absorption remains recorded in `00_RUNTIME_GOVERNANCE/audits/CURRENT_OPEN_DESIGN_SKILLS_REVIEW.md`; its design-contract boundary is unchanged by this provider-ownership release.

## Current Repair State — 2026-07-11

- `mvp-slice-builder` is the current canonical MVP/prototype slice skill; the reviewed `mvp-builder` and `prototype-war-room` inputs are not installed separately, and production ownership remains with `agent-product-delivery-lead`.
- `skill-optimizer-loop` v1.2 is the current canonical optimizer contract: strict held-out gain, reproducible evaluation manifests, regression floors, observable-only evidence, and machine-validated optimization logs are required for Standard/Pro delivery.
- `agent-product-delivery-lead` is defined in Canonical Portable and available through its authorized Live execution mirror for ambiguous-need discovery through Agent implementation, release, evaluation, and iteration.
- Portable runtime is the confirmed synchronization source for live skills, memories, and Agent skills.
- `PAISHU-Codex-Current` is rebuilt from the repaired canonical source; personal, colleague, and daily profiles are built and audited only when explicitly requested.
- The external transaction backups for plans `PAISHU-DAILY-FUSION-0f0985a2-V2` and `PAISHU-ASSET-PROFILES-V2` remain outside this workspace and require separate cleanup authority.
- The former `codex-asset-pack-operator` and legacy `codex-asset-pack-manager` Skill entrypoints are retired after full mechanism absorption into the CEO Agent; project package scripts remain deterministic internal execution surfaces.

## Required Validation

1. Run focused regression tests.
2. Run `python3 -B scripts/validate_content_office_p0_skills.py` for the six content/office P0 owners.
3. Run `python3 -B scripts/validate_content_office_p1_skills.py` for the four content/office P1 owners.
4. Run `python3 -B scripts/validate_content_office_p2_skills.py` for the three content/office P2 owners.
5. Run `python3 -B scripts/validate_sop_runbook_builder.py` for the executable-SOP owner.
6. Run `python3 -B scripts/validate_paishu_ceo_agent.py` and `python3 -B scripts/validate_paishu_cleaner_agent.py` for both personal Custom Agents and Portable/Live carrier parity.
7. Run portable route verification and live/portable parity audit.
8. Run `python3 scripts/audit_runtime_version_contract.py`, `python3 scripts/audit_role_activation_contract.py`, `python3 scripts/audit_skill_execution_tiers.py`, and `bash scripts/final_release_check.sh --package PAISHU-Codex-Current`.
9. Build each requested profile and run its profile audit.
10. Verify checksum, package freshness, and restored-runtime parity.
