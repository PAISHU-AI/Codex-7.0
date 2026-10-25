# Project AI Rules

Read When: At the start of tasks in this workspace, especially migration, prompt, skill, memory, or route-governance work.
Owner: Project assistant + Rule Governor.
Update Trigger: The workspace migration model, prompt constants, skill sources, or runtime mirror paths change.
Validation: Check `.ai_project.md`, `docs/migration/portable-runtime-migration.md`, and `portable-runtime/MANIFEST.md` remain consistent.
System Prompt Impact: This project updates the V7.0 active prompt pair and its 7.0.0 machine revision contract when portable-runtime authority, Owner dispatch, or cleanup policy changes.

## Freshness And Supersession Standard

Read `docs/governance/paishu-freshness-supersession-standard.md` before merging, iterating, fusing, cleaning, integrating, superseding, or reconciling long memory, user preferences, project rules, user-skills, governance docs, Portable, Live, or Current runtime assets.

Durable memory and rule assets should carry structured temporal metadata where the format supports it: `created_at`, `updated_at`, `last_verified_at`, `source_hash`, `authority_scope`, `freshness_status`, `supersedes`, and `superseded_by`. Markdown rule and memory files should also maintain a compact `PAISHU_META` tail stamp after material edits.

Conflict resolution is authority-first: latest explicit user instruction, current canonical authority, verified freshness, updated time, supersession relation, then manual review. A newer timestamp alone must not override Canonical Portable, a verified project rule, or a higher-priority system/platform instruction.

## Memory And Knowledge Extraction Gate

Before writing any durable memory, project rule, local knowledge asset, or
personal Obsidian note, first extract the reusable execution signal. Do not
store common knowledge, generic methods, low-value one-off details, raw long
texts, chat transcripts, process logs, or information the model can reasonably
reconstruct.

Durable storage is limited to:

- cross-project user preferences, working style, expression habits, and stable
  collaboration rules, routed to global user memory or global rules;
- this project's collaboration rules, execution boundaries, safety gates, and
  validation thresholds, routed to project `AGENTS.md`;
- this project's facts, structure, decisions, evidence, roadmap, and reusable
  materials, routed to `.ai_project.md`, `docs/`, or governed local knowledge.

The goal is to reduce context pollution and keep future calls faster, more
accurate, and closer to PAISHU's real workflow.

## PAISHU Personal IP Identity Assets

Read When: Producing PAISHU personal IP branded content in any channel or carrier, or selecting its logo, signature, watermark, cover or closing-page identity.
Owner: Brand Owner; each content/file/media executor applies the selected original asset.
Update Trigger: User changes the approved identity assets or usage preference.
Validation: Read `PAISHU标识/README.md` and `PAISHU标识/manifest.json`; verify the selected original PNG path and SHA-256 before use and inspect legibility in the final carrier.

- The user designated `PAISHU标识/` as the identity source for future PAISHU personal IP content across domains and channels on 2026-09-10. Select one of its six original color variants according to the actual background and content context; use the manifest's stable asset ID and relative file path.
- Apply this semantically to PAISHU personal IP content even when the user does not repeat “logo” or the folder name. Do not apply it to unrelated client brands, white-label packages, or ordinary conversation replies.
- Preserve the original artwork and proportions. Prefer contrast and readability; do not redraw, invent a logo or recolor an original as a substitute. If the asset is unavailable, report the missing source instead of claiming it was applied.
- The folder is the source location; this index does not automatically upload assets, install a Skill, synchronize runtime mirrors or embed logos in content already delivered.

<!-- PAISHU_META updated_at=2026-09-10T20:51:53+08:00 last_verified_at=2026-09-10T20:51:53+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

## Workspace Purpose

`GPT Codex PAISHU HONE` is the portable workspace for PAISHU Codex runtime governance, skill sources, installed-runtime mirrors, memories, V7.0 prompt files, and reusable content assets.

## Required Reads

- Read `.ai_project.md` before changing project structure, prompts, skills, migration docs, or runtime mirrors.
- Read `00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md` and `docs/CURRENT_OPERATING_STATE.md` before continuing runtime remediation, release, cleanup, or structural governance work.
- Read `docs/migration/portable-runtime-migration.md` before migration or restore tasks.
- Read `portable-runtime/MANIFEST.md` before answering whether the project is sufficient to move to another computer.
- Read `docs/operations/post-delivery-automation.md` before changing delivery closeout, memory update, cleanup, packaging, or sharing behavior.
- Read `portable-runtime/.codex/skills/yonghu-preferences/references/skill-install-workflow.md` before creating, installing, importing, upgrading, merging, promoting, mirroring, packaging, or retiring a user-managed Skill.
- Read the selected registered knowledge root's local guidance plus
  `knowledge-retrieval/README.md` and
  `docs/knowledge/local-knowledge-base-workflow.md` before ingesting FAQ, SOP,
  people, product, case, research, policy, technical interface, RAG, or
  knowledge-governance content.
- Read `docs/knowledge/markdown-first-knowledge-ingestion-standard.md` before
  landing or materially updating any knowledge asset from PDF, Word, Excel,
  PowerPoint, Markdown, HTML, image, archive, export, or another source format.
- Read `docs/knowledge/ip-personal-knowledge-architecture-v2.md` before
  classifying, refreshing, linking, or migrating PAISHU personal-IP knowledge,
  content assets, product/growth knowledge, methods, AI assets, research, or
  governance records.
- Read `docs/knowledge/content-production-knowledge-gate.md` before changing or auditing the content-production knowledge gate.

## Runtime Asset Rule

The live runtime reads from the home directory on the current machine:

- `$HOME/.codex/skills`
- `$HOME/.codex/memories`
- `$HOME/.codex/agents`
- `$HOME/.agents/skills`

The project-local migration copy lives under:

- `portable-runtime/.codex/skills`
- `portable-runtime/.codex/memories`
- `portable-runtime/.codex/agents`
- `portable-runtime/.agents/skills`

Do not treat the portable runtime as the live runtime. `portable-runtime/.codex/skills/` is the sole canonical skill authority and `portable-runtime/.codex/agents/` is the canonical personal custom-Agent authority after verified promotion and cleanup; their home-directory counterparts are synchronized execution mirrors. A custom Agent TOML is an Agent identity/configuration layer, not a Skill, route, `AGENTS.md`, Plugin, MCP server, or automation.

## PAISHU Authority And Management Model

Current and workspace restore are scoped to code, Skills, custom Agents, Agent Skills and the active runtime prompt. Host `$HOME/.codex/memories` is observe-only: it is not created, copied or overwritten, even when absent. `CURRENT_PACKAGE_RUNTIME.md` remains a package-only read-only note; `memory_restored=false` is not full memory acceptance. Do not redirect the note into the platform’s append interface or propagate project-private facts into global memory.

Current builds require `--expected-prestate` bound to the already-approved Queue `current_pre_hashes` for exactly six targets, plus independent platform permission. Startup snapshots never create approval. Portable memory ownership does not grant a direct Host-memory restore or overwrite permission.

Portable Runtime is the non-rival canonical authority for source truth: it owns
the verified definitions of Skills, Custom Agents, memories, and runtime rules.
Live Runtime is the synchronized execution mirror on the current machine; it does
not compete with Portable or become a second source of truth.

`paishu-ceo-agent` is the highest execution-management layer under that authority.
It governs cross-layer execution, audits, Skill Factory, and Agent evolution by
issuing bounded work to lower owners; it is not the chairman/source authority and
does not override Portable, Live, or platform permissions. Domain directors own
vertical task areas such as image, video, copy, planning, legal, office, product,
security, and runtime integration. Skills are department members under those
directors: they perform scoped work, do not submit upward as competing managers,
and do not interfere downward outside their contract. CEO may dispatch to domain
directors; domain directors may coordinate their Skills; ordinary Skills do not
compete with CEO, Portable, or Live.

Cleanup priority labels `P0` through `P4` are Cleaner triage priorities, not
system safety levels, approval tiers, or permission classes. Platform filesystem
permission, A1/A2 user authorization, and engine capability remain separate
gates. A `P0` classification means highest cleanup priority after evidence and
protection checks; it does not by itself grant filesystem permission. `P1` to
`P4` are progressively lower cleanup priorities or review buckets, not stricter
security levels.

User-facing action labels are only A1/A2. The current execution Queue uses the
compatibility bridge `A1 -> legacy/internal A3` and
`A2 -> legacy/internal A4`; the bridge does not rewrite historical evidence or
create additional user authorization levels. A2 and host/platform permission
remain independent exact-task gates.

## Passive Trigger Discipline

Professional skills, knowledge-base workflows, and Office / Creative execution layers are passive capabilities by default.

- Do not invoke a professional skill only because a matching folder, file, route row, or isolated keyword exists.
- Invoke a skill when the user's request names it, the task intent clearly matches it, or a higher-priority project rule requires it.
- Treat `installed-professional-skills-index.md` as a routing index, not an auto-execution queue.
- Treat every `.paishu-knowledge-root.json` registered root, including
  `knowledge-retrieval/`, as a storage and retrieval area, not an automatic
  ingestion daemon.
- Keep the startup user-skill read and post-delivery closeout as intentional active hooks, because they are runtime/project governance gates.
- Treat `portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md` as the single output-rule entry before deciding whether PPTX/deck output is needed. The former PPTX hook has been absorbed and removed from the active rule path; use the final rule plus the native presentation chain instead.

## PAISHU CEO Custom Agent Automatic Routing

Read `docs/governance/paishu-ceo-agent.md` and `docs/governance/runtime-routing-controls.md` before delegating to, changing, validating, packaging, or extending `paishu-ceo-agent`.

Minimum active contract:

- `CEO_SCOPE_V1` is evaluated before professional Skill routing for substantive runtime-governance, G01-G15, repeated-work Skill evolution, and CEO-Agent evolution tasks.
- When the gate delegates, `paishu-ceo-agent` is the sole same-class host entrypoint. Do not fall back to a Skill for the same outcome.
- The host handoff object is frozen as `route_contract=CEO_SCOPE_V1`, `mode=<selected mode>`, `match_reason=<policy reason>`, and `scope=<bounded scope>`; copy `handoff.match_reason` directly and never rename `match_reason` to `reason`.
- `STATUS`, `AUDIT`, and `REMEDIATE` are one durable foreground queue lineage, not independent commands.
- Queue mutation still requires exact scope, preflight, approval binding, platform permission, validation, redacted evidence, and closeout.
- VERIFY order is Live parity, fresh-session Agent discovery, memory settlement, Current/package build, Current-dependent parity, restore, freshness, checksum, and release.
- Missing or stale old Current cannot block building its verified replacement, but post-discovery memory drift cannot be hidden inside the package.
- Do not treat `--help`, `--version`, unknown flags, or dry-looking arguments as proof that a write-capable script is read-only.
- This gate creates no daemon, scheduler, recursive Agent dispatch, user authorization, or platform permission.

## Foreground Task Merge Trigger

When the user sends the exact command `合并任务，继续执行！` in a new Codex
task opened on this workspace, treat it as a foreground coordination request to
resume the existing governed work. It is not permission to merge Git branches,
replace task state, or mutate a runtime asset.

The Host must discover the current workspace's durable queues, handoff packets,
and audit artifacts; validate every candidate queue before selecting one; and
reuse the single compatible Queue ID, catalog hash, audit lineage, Finding IDs,
plan digest, and approval bindings. It must not create a parallel queue merely
because another task window is open. If candidates conflict, source freshness
has changed since the bound audit, or a coordinator constraint is unresolved,
report the bounded conflict and stop before advancing the queue.

The command may continue only a currently READY task whose action class and
existing authorization permit it. It never supplies A2 authorization, consumes an
approval, bypasses a pre-hash or fresh-audit gate, performs Live synchronization,
rebuilds Current, deletes assets, starts a background process, or overrides a
current task's explicit safety boundary. This is a Host-level alias for the
existing control plane, not a new route, custom Agent, Skill, scheduler, or
cross-window state channel.

## PAISHU Cleaner Custom Agent Automatic Routing

Read `docs/governance/paishu-cleaner-agent.md` before routing to, changing, validating, packaging, or using `paishu-cleaner-agent`.

Minimum active contract:

- Evaluate `CLEANER_SCOPE_V1` only after a conclusive CEO miss.
- Cleaner always starts read-only and emits `paishu-cleaner/scan-report-v2` before any cleanup continuation.
- Ordinary scans use `S1_FAST` by default; `S2_DEEP` requires explicit deep/deduplication intent or confirmed S1 escalation and one bounded root/zone per batch.
- P0-P4 are cleanup priorities only. They are not approval tiers, security levels, mutation authority, or platform permission.
- High-risk governed-asset review uses `AUDIT_HIGH_RISK` / `REVIEW_HIGH_RISK_SELECTION`, remains outside P0-P4, and always starts with `mutation_authority=false`.
- No background/home-root scans, symlink traversal, secret-content reads, Live sync, Current rebuild, archive/quarantine fallback, or deletion without exact plan-bound approval and platform permission.
- This workspace forbids repository-local cleanup archive/backup/staging roots unless a separate approved external destination or final disposition exists.

## PAISHU Governance Master Post-Gate Routing

Read `docs/governance/governance-master-routing.md` before classifying or presenting bounded multi-owner governance tasks after CEO and Cleaner both miss.

Minimum active contract:

- Governance Master is a read-only mode of the existing `paishu-ceo-agent`, not a new Agent, Skill, route, dispatcher, cleanup channel, daemon, or permission source.
- It may emit only one `governance-master/route-plan-v1` with `mutation_authority=false` and `direct_dispatch=false`.
- Complete Runtime governance remains CEO-owned; ordinary/high-risk cleanup remains Cleaner-owned; single-domain work stays with the narrow owner.

## PAISHU Content Design Custom Agent Automatic Routing

Read `docs/governance/paishu-content-design-agent.md` before routing to, changing, validating, packaging, or using `paishu-content-design-agent` for B+ content-production packages.

Minimum active contract:

- Evaluate `CONTENT_DESIGN_SCOPE_V1` only after CEO, Cleaner, and Governance Master all return conclusive non-delegating narrow-owner decisions.
- Matching final or near-final Office / Creative content assets delegate exactly once to `paishu-content-design-agent` before downstream professional Skill selection.
- The Agent coordinates content brief, knowledge-gate receipt, carrier plan, typed owner handoff, manifest, QA, delivery package, and `mutation_authority=false` closeout.
- Text, Office/file, and Multimedia/GPT-Image vertical owners retain final authority for their own artifacts.
- Missing source material, local knowledge, carrier, owner assignment, allowed facts, or acceptance criteria must return PLAN / waiting_input instead of invented content.
- This gate grants no platform permission, provider access, Live sync, Current rebuild, cleanup, deletion, Portable promotion, or still-image execution authority.

## PAISHU Executive Domain Owner Dispatch

Read `docs/governance/paishu-executive-agents.md` before routing to, validating,
packaging, or changing CTO/CFO/CIO/COO/CRO/CMO/CDO/CCO/CBO/CNO/CQO/CGO
Custom Agents.

Minimum active contract:

- Evaluate `EXECUTIVE_OWNER_DISPATCH_V1` only after applicable control-plane
  gates resolve without retaining the task and before professional Skill
  selection.
- Select exactly one registered primary Executive Owner Agent from the final
  decision or artifact domain. Support Owners use bounded typed handoff.
- Legal paths are `paishu-ceo-agent -> Owner Agent -> professional Skill` or,
  after a conclusive CEO miss, `Host -> Owner Agent -> Skill`. Host/CEO direct
  professional-Skill bypass is forbidden.
- `executive-skill-capability-map.json` is advisory-only after Owner selection;
  it changes no Skill binding, frontmatter, trigger, route, runtime logic, TOML
  grant, approval, or platform permission.
- Visible Role Mesh labels and spawned-session Owner Agents are separate layers.
  Missing discovery returns `manual_check`; do not impersonate a successful
  Agent run.

## V7.0 Role Mesh

V7.0 uses `role-mesh-style.md` for expanded role routing. Multi-step, cross-domain, prompt/skill governance, Office / Creative content production, project-file editing, and high-risk tasks should classify:

- role chain: visible assistant -> host -> primary domain role -> optional support roles;
- project memory level: L0/L1/L2/L3;
- knowledge gate level: KG0/KG1/KG2/KG3.

Use current audit scripts for route validation and counts. Do not copy external screenshot counts as facts.

## Global Remediation Boundary

Global remediation must preserve runtime compatibility first.

Do not move live installed skill folders from:

```text
$HOME/.codex/skills/<skill-name>/SKILL.md
```

into nested route folders unless Codex nested skill discovery has been tested in a sandbox and explicitly approved.

Use `00_RUNTIME_GOVERNANCE/` for route-organized indexes, manifests, and audit records.

## Safety

Do not copy secrets, OAuth tokens, browser profiles, plugin caches, app login state, or API keys into this project. Re-auth external services on a new computer.

## Post-Delivery Automation

After each completed project delivery, run the closeout workflow unless the user explicitly asks not to:

```bash
scripts/post_delivery_closeout.sh \
  --title "交付标题" \
  --summary "交付摘要" \
  --deliverable "交付路径" \
  --validation "验证结果" \
  --memory "可复用记忆"
```

The closeout workflow must:

- Stage a `mutation_authority=false` project delivery memory proposal under `memory_staging/post-delivery/`.
- Never write Canonical Portable or Live memory from closeout. A reviewed proposal must become a Portable-owned compiled candidate; any later Portable promotion or Portable-to-Live mirror follows the current A1/A2 authorization and platform-permission gates.
- Emit a read-only candidate report for known residue; never delete from the closeout hook.
- Route any cleanup continuation through a fresh bounded `paishu-cleaner-agent` SCAN, exact plan, A2 authorization, preflight, platform permission, and engine capability.
- Report if memory sync or read-only residue reporting cannot run because of permissions.

## Generated Content Version Rotation

All generated content deliverables use a two-version retention rule.

- Keep at most one current new version and one immediately previous old version for the same generated content line.
- Version labels advance monotonically: when `v3.0` is generated, delete `v1.0` immediately and treat `v2.0` as the old version; when `v4.0` is generated, delete `v2.0` immediately and treat `v3.0` as the old version; continue the same pattern.
- Do not create archive, backup, staging, rollback, comparison, or quarantine copies inside this workspace to preserve superseded generated-content versions.
- Before creating a new version, identify the current and previous version files or folders by exact path. If the version lineage cannot be proven, stop and ask before generating another retained version.
- Version-residue deletion is limited to generated content or user-facing deliverable version leftovers. Do not scan or delete unrelated files, caches, OS junk, source trees, knowledge roots, memory staging, runtime assets, package artifacts, dependency folders, governance records, or other non-deliverable material under this rule.
- A version-residue check must be path-level and lineage-bound: inspect only candidate paths already tied to the same generated-content line, not the whole workspace or broad output trees.
- The deletion step is part of the version-creation transaction but still obeys platform filesystem permission and any higher-priority safety boundary.

## Large Source Boundary

Large source clones are not migration assets for this workspace. Keep them outside `GPT Codex PAISHU HONE`, preferably under:

```text
/Users/hinchamtsang/Downloads/GPT-Codex-PAISHU-HONE-external-source/
```

Do not include large source clones in `portable-runtime/`, colleague packs, or migration packs unless the user explicitly requests it for a source-code handoff.

## Local Knowledge Retrieval

Future user-fed FAQ, SOP, people, product, case, research, policy, technical
interface, RAG material, and knowledge-governance content should be stored under
the selected registered knowledge root. The default is:

```text
knowledge-retrieval/
```

Use `knowledge-base-architect` first for local knowledge base creation. Use
`knowledge-graph-skill-builder` only when compiling a local knowledge base into
an installable `.skill`. Promoted assets belong only to the canonical portable
runtime under the single PAISHU Source Route.

PAISHU personal-IP knowledge uses three independent coordinates:

- Johnny.Decimal is the semantic navigation/address layer;
- `00_知识源文件_SOURCE` / `10_知识文档_KB` /
  `20_治理索引_GOVERNANCE` are the physical governance layers;
- production/review state is metadata and generated views, not a reason to move
  the authoritative knowledge file.

Do not map existing `01_FAQ`–`10_GOVERNANCE` folder numbers, vector publish
sequence numbers, or filenames directly to Johnny.Decimal addresses. Use the
content meaning, final business owner, evidence, and human-reviewed mapping in
`docs/knowledge/ip-personal-knowledge-architecture-v2.md`.

### Markdown-First Knowledge Landing

All new knowledge assets and every materially updated asset use the prospective
Markdown-first contract in
`docs/knowledge/markdown-first-knowledge-ingestion-standard.md`:

- original files live only under `00_知识源文件_SOURCE/`, keep their original
  names, receive stable source IDs, and are registered with hashes computed from
  the real bytes;
- formal searchable knowledge lives only under `10_知识文档_KB/` and consists
  solely of UTF-8 `.md` documents;
- `20_治理索引_GOVERNANCE/` owns `KNOWLEDGE_INDEX.md`, `SOURCE_INDEX.md`,
  `VERSION_INDEX.md`, `TAG_INDEX.md`, and the asset governance note;
- a source file and its organized knowledge Markdown must never share a folder;
- `last_verified_at` changes only after source and applicability review;
  `review_due_at` expiry means `待复核`, not automatic invalidity;
- query current knowledge through the four indexes, exclude WORKSPACE, ARCHIVE,
  EXPORT, staging, source-evidence and derived-projection duplicates, and report
  the knowledge file, source date, verification state, source ID, and location;
- existing `source/`, `kb/`, and `metadata.yml` assets remain readable legacy
  layouts. Do not bulk rename, move, delete, or auto-infer IDs for them. A
  bounded migration or material update must preserve evidence and pass the new
  validator before switching layouts.

Run `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root
knowledge-retrieval --format json` before accepting a new-contract asset. This
rule grants no vector publication, provider, Live, Current, cleanup, or deletion
authority.

## Local Obsidian Auto-Write

Read `docs/operations/obsidian-auto-write.md` before writing, saving, cleaning, polishing, or archiving Codex conversation-derived knowledge, and before finalizing content-generation tasks in this workspace.

Minimum active contract:

- Write cleaned Markdown notes by filesystem path into `PAISHU Knowledge Base/PAISHU个人长期记忆/PAISHU个人长期记忆/Codex自动写入/` when the task requires the personal Obsidian memory hook.
- Use one simple note per Codex task/window, titled `主题 - YYYY-MM-DD.md`; update same-thread same-topic same-date notes instead of duplicating them.
- Do not launch Obsidian unless explicitly asked. Do not write raw transcripts, secrets, credentials, private account data, or unpolished sensitive material.
- This vault is user-managed personal knowledge, not runtime authority, RAG ingestion, Live memory mirror, or governed memory replacement.
- Derived-state deletion or disablement may use `docs/governance/derived-state-safe-fast-path.md` only when its machine-evidence, backup, exact-id, exclusion, and non-retroactivity gates all pass.

## Content Production Knowledge Gate

Before producing final or near-final Office / Creative content, read the related local knowledge base content first.

This applies to articles, copy, speeches, scripts, social posts, cards, posters, PPT/deck/courseware text, reports, proposals, strategy memos, business analysis, legal/policy/tender drafts, FAQ, SOP, and customer-facing materials.

Required behavior:

- Identify the content subject and likely knowledge categories.
- Search the matching folders across registered knowledge roots, beginning with
  `knowledge-retrieval/` when it owns the subject.
- Read relevant local knowledge files before writing.
- If relevant knowledge exists but is incomplete, ask for the missing source before making unsupported claims.
- If no relevant knowledge exists, stop content production and ask the user to submit source material.

This is a content-production gate, not a background ingestion daemon. It belongs to the single source route.

## GPT-Image Still-Image System

Read `docs/governance/gpt-image-skill-system.md` before creating, routing, editing, validating, extending, installing, or packaging still-image Skills.

Minimum active contract:

- Still-image generation and editing use only registered `gpt-image-*` vertical Skills plus `gpt-image-visual-engine` invoking the system built-in image surface identified by `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image`.
- External still-image models, provider APIs, Gamma image generation, SVG, HTML/CSS, Canvas, Python, screenshots, or other code-rendered 输出/PPT与演示/outputs cannot substitute for the system built-in image surface identified by `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image`.
- Repeated supported still-image demand may trigger one foreground `CEO_SCOPE_V1` / `SKILL_FACTORY` packet after the documented threshold; promotion, Live sync, deletion, installation, and Current replacement remain approval-bound.

## Commercial Content Image Chain

Read `docs/governance/commercial-content-three-skill-chain.md` before creating, auditing, or revising commercial selling materials that need strategy, copy, and image generation.

Minimum active contract:

- Use `content-strategy-master -> ad-copywriter -> matching GPT-Image vertical -> gpt-image-visual-engine` inside the single source route.
- Analyze audience, scene, offer, objections, channel, proof, and compliance risk before copy and image routing.
- Apply the content-production knowledge gate before final or near-final public-facing content.
- Keep Codex / AI training-pack sales language compliant unless official authorization is verified.

## Routing

All current route-bearing Skill assets have exactly one active route. Personal custom Agents are registered by Agent name/TOML and do not acquire a Skill route:

- `PAISHU Source Route`

The installed skill index may use `Engineering` and `Content / Creative` as passive compatibility groups for a flat catalog. They are not routes and must never be written as canonical portable provenance or reported as additional active routes.

Migration rule: promote reviewed skill changes into `portable-runtime/.codex/skills/`, remove temporary intake classifications before validation, validate the single-route portable authority, then delete duplicate assets after verified promotion.

Custom Agent rule: promote reviewed personal custom-Agent definitions into `portable-runtime/.codex/agents/`, validate required TOML identity fields and supporting assets, then mirror them byte-for-byte into `$HOME/.codex/agents/`. Do not create a same-named Skill or project-scoped Agent as a compatibility shim.

## Portable Authority Cleanup

Treat this as a system-prompt upgrade and portable-authority migration rule: clean/promote useful runtime assets into `portable-runtime/`, re-verify, then delete old duplicate assets without preserving them as evidence bundles. Keep only current runtime memory, manifests, inventories, and verification summaries.

## Current-Only Lifecycle

- The workspace has no rollback contract. Use only the verified canonical portable runtime and `PAISHU-Codex-Current` package.
- Current and colleague user-facing deliverables are stricter than ordinary generated-content rotation: under the permanent folders `输出/资产包工作区/Current/`, `输出/资产包工作区/Mac/`, and `输出/资产包工作区/Win/`, each surface may retain exactly one latest package version plus its matching installer, runtime prompt, and checksum sidecars. After a new package is successfully generated, the builder must immediately delete the old package files in the same surface before publishing the new files; no dated, old, previous, backup, archive, comparison, rollback, or second version may remain there.
- Current and colleague package ZIP payloads are white-label delivery artifacts: ZIP member names and UTF-8 text content must not contain retired package-facing brand tokens defined by the sole `RETIRED_PACKAGE_BRAND_TOKENS` table in `scripts/current_package_contract.py`; package builders scrub them to `PAIHANG`, and delivery-surface validation fails on residue. Historical source files, memories, knowledge, and governance evidence may retain retired tokens when they are factual provenance; do not batch rewrite them solely to make a delivery ZIP clean.
- `输出/资产包工作区/colleague/` and `输出/资产包工作区/colleague-whitelabel/` are retired storage paths. Colleague white-label staging must be temporary and removed after publish; final colleague deliverables belong only in `输出/资产包工作区/Mac/` and `输出/资产包工作区/Win/`.
- After a replacement verifies, delete any remaining non-surface superseded packages, archives, backups, staging directories, dated migration reports, and obsolete delivery notes. This does not weaken the stricter Current/Mac/Win surface rule above: those three permanent folders must not retain the old package while publishing the new one.
- Do not retain deprecated assets for provenance, comparison, or potential rollback.
- Generated content also follows the two-version rotation rule: only the newest version and its immediately previous version may remain, and deletion is limited to generated-content or deliverable version residue rather than broad cleanup scanning.
- Release validation fails while a retired root or the previous colleague package remains.

<!-- PAISHU_META updated_at=2026-09-21T03:55:10+08:00 last_verified_at=2026-09-21T03:55:10+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
