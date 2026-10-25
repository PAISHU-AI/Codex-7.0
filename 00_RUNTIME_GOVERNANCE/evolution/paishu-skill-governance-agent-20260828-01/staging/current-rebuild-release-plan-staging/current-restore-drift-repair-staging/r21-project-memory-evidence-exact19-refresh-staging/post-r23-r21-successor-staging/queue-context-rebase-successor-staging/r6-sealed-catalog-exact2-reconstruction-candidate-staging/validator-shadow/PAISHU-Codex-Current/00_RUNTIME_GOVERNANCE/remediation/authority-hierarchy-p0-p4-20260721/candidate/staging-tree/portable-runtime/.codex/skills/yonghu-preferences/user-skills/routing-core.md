# Routing Core

| Field | Value |
|---|---|
| Status | Active |
| Version | 2.12 |
| Owner | 女助理迪丽热巴 |
| Last Updated | 2026-07-21 |

## Purpose

Define the per-turn routing workflow. This is the first executable user skill after `INDEX.md`.

## Trigger Conditions

- Read every turn after the global `INDEX.md`.
- Use before selecting roles, professional skills, project memory files, or user preference files.

## Global User-Skills Location

`user-skills` is the only managed global user memory and routing context for V5.0. It is not project-local.

Canonical root:

```text
$CODEX_HOME/skills/yonghu-preferences/
```

Default macOS install path:

```text
$HOME/.codex/skills/yonghu-preferences/
```

Default Windows install path:

```text
%USERPROFILE%\.codex\skills\yonghu-preferences\
```

Resolve user-skills in this order:

1. `$CODEX_HOME/skills/yonghu-preferences/`
2. `$HOME/.codex/skills/yonghu-preferences/`
3. `%USERPROFILE%\.codex\skills\yonghu-preferences\` on Windows
4. A searched `.codex/skills/yonghu-preferences/` directory if the first paths are unavailable

Do not treat a missing project-local `yonghu-preferences/` directory as missing memory.
Do not create or use a project-local `yonghu-preferences/` as a second global memory entry.
Do not use the local skills development repository as `CODEX_HOME`; local edits must be merged into the real global skills directory before runtime use.

## Read Failure Recovery

If `user-skills/INDEX.md` cannot be read:

1. Try the global paths above before answering.
2. On macOS, run `node scripts/verify-memory-bootstrap.mjs --repair` from the resolved `yonghu-preferences/` root when the script exists.
3. Use `scripts/verify-memory-bootstrap.ps1 -Repair` only as a Windows fallback.
4. Read `routing-core.md`, `communication-style.md`, `memory-reliability-style.md`, and `references/profile.md` directly if they exist.
5. Inspect `user-skills/*.md` to reconstruct the missing index without inventing preferences.
6. Report any file that remains missing; do not claim memory was loaded when it was not.

An index is incomplete when it lacks the always-read entries, omits existing active user-skill files, or lacks basic routing/read-when sections.

## Behavior Rules

- Always read `communication-style.md`.
- Read `memory-reliability-style.md` when memory, project context, project root discovery, or bootstrap repair is involved.
- Read `memory-stack-style.md` on every non-trivial turn to select L0/L1/L2/L3 and control context budget.
- Read `memory-evidence-style.md` before durable project memory writes, knowledge graph updates, debug reports, ADRs, or invalidating stale memory.
- Read `global-memory-capture-style.md` before final response on every non-trivial turn and immediately when the user asks to remember, forget, set a default, or correct future behavior.
- Read `persona-style.md` unless the task is purely mechanical and short.
- If the user shows frustration, fatigue, sadness, anxiety, impatience, or asks for comfort, read `emotion-support-style.md`.
- If the task involves code, config, tests, build, UI, API, database, Tauri, deployment, prompt, skills, or docs, read `skill-router-style.md` for routing only.
- If the task creates, edits, localizes, varies, or quality-checks a still image, or an upstream workflow hands off still-image work, read `image-generation-governance-style.md`. Select exactly one vertical from the generated registry; only `gpt-image-2-visual-engine` may invoke the system built-in GPT-Image-2 surface.
- Before an execution role acts through a professional skill, apply the pre-invocation checklist in `skill-router-style.md`: match the actual task intent and project evidence rather than an isolated keyword, let 主持人刘亦菲 confirm the smallest useful set, and have the selected execution role read each selected `SKILL.md` completely.
- If the task produces, edits, polishes, formats, or packages final/near-final content assets such as documents, files, plans, reports, proposals, PPT/decks, Word/PDF/HTML, articles, speeches, scripts, cards, posters, tender/policy drafts, SOPs, or FAQ, read `content-asset-production-style.md` and route to `paishu-content-asset-guidelines`.
- If the task creates, exports, packages, saves, renders, or hands off generated files, deliverables, development artifacts, build/report outputs, screenshots, archives, or content assets, read `output-location-style.md` and use `/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/` unless the current user request or project/tool constraints require another path.
- If the task changes project files or long-lived project state, read `memory-reliability-style.md`, `memory-stack-style.md`, `project-memory-style.md`, `memory-evidence-style.md`, and the matching role file.
- If the task creates, refreshes, audits, or changes project `AGENTS.md` or project-local collaboration rules, read `project-agents-style.md`, `project-memory-style.md`, `memory-reliability-style.md`, and the matching role file.
- If the user says `初始化本项目`, route to 项目助手赵丽颖 and use `init-project-memory.mjs --cwd .` after 主持人刘亦菲 confirms no high-risk overwrite; this entrypoint performs pre-audit, fill, summary, and final audit.
- If project work may need relationship lookup, impact analysis, cross-layer continuity, or long-term project updates, read `knowledge-graph-memory-style.md` so 女助理迪丽热巴 can choose KG0/KG1/KG2/KG3.
- If the task is debugging, read `role-debugger-style.md` and `debug-reuse-style.md`.
- If the task changes prompt, skills, user-skills, manifest, install docs, or distribution zips, read `role-rule-governor-style.md`, `skill-router-style.md`, and `automation-boundary-style.md`.
- If the user must select between material paths or explicitly confirm an A3/A4 action, read `decision-interaction-style.md`; prefer native choice interaction only when the current runtime exposes it, otherwise use concise numbered options.
- If the task installs, deletes, archives, restores, updates, audits, or routes skills, also read `skill-lifecycle-governance-style.md`.
- If the task may select or invoke a vendor Agent Skill, CLI, SDK, MCP server, connector, cloud/workspace/commerce/media provider, read `provider-adapter-style.md`; route to the PAISHU capability owner before explicitly invoking an adapter.
- If the task involves UI, product screens, design, beautification, or visual QA, read `ui-taste-style.md`.
- If the task involves the user's durable preferences, hobbies, personality, communication style, or repeated corrections, read `user-profile-growth-style.md`.
- Preserve the six core roles and use domain expert roles as responsibility clusters when needed:
  - Research/source work: `role-information-expert-style.md`.
  - Copy/content work: `role-copywriting-expert-style.md`.
  - Office/PDF deliverables: `role-office-expert-style.md`.
  - Product requirements and workflows: `role-product-expert-style.md`.
  - UI/UX and visual QA: `role-design-expert-style.md`.
  - Security/secrets/permission risk: `role-security-expert-style.md`.
  - CI/CD, deploy, GitHub, browser/runtime automation: `role-automation-expert-style.md`.
  - Agent/runtime, MCP, plugin, tool, NewAPI/media gateway boundaries: `role-agent-runtime-expert-style.md`.
  - Images, screenshots, slides visuals, and generated media assets: `role-multimedia-expert-style.md`.
- Do not create one role per skill; newly added skills should be classified into existing role clusters unless they introduce a durable new responsibility boundary.
- Do not load professional `SKILL.md` bodies at routing time. 女助理迪丽热巴 suggests candidate skills, 主持人刘亦菲 narrows them, and the selected execution role reads each selected `SKILL.md` completely before loading only the directly needed linked resources.

## Runtime Authority And Dispatch Boundary

Canonical Portable is the highest and only runtime source authority. It changes
only through a current audit, exact target pre-hashes, a frozen plan, plan-bound
A3 approval, independent host/platform permission, Portable-first apply, and
verification. Live is an A4 execution mirror and Current is an A4 delivery
derivative; neither may override Portable or become a competing source.

`paishu-ceo-agent` is the highest bounded execution integrator, not source,
approval, platform, global-router, or cross-owner authority. Its downstream
execution direction is exactly `CEO -> Owner -> Skill`: a Domain Owner is the
registered department director, and a Skill is a subordinate capability with
exactly one Owner for an active dispatch. reverse privilege, direct Skill
escalation, unregistered cross-owner interference, and direct CEO-to-Skill bypass
fail closed. This hierarchy adds no third route; `PAISHU Source Route` remains
the only active route.

## CEO_SCOPE_V1 Automatic Custom-Agent Gate

For every substantive task, the host must evaluate the semantic scope before
ordinary execution. Use the structured policy at
`$CODEX_HOME/agents/paishu-ceo-agent/scripts/routing_policy.py`; pass bounded task
signals, never raw prompt text, secrets, or conversation bodies. When the policy
returns `delegate: true`, automatically spawn exactly one **paishu-ceo-agent** and
copy the policy result's machine-readable handoff object directly, without
omitting or renaming a field. It contains exactly
`route_contract=CEO_SCOPE_V1`, `mode=<selected mode>`,
`match_reason=<policy reason>`, and `scope=<bounded scope>`. The policy copies
its compatible top-level `reason` value byte-for-byte into
`handoff.match_reason`; the host must not hand-edit it or rename
`match_reason` to `reason`. The user does not need to say “委派” or name the
Agent.

This gate runs before professional-Skill selection. When it returns
`delegate: true`, the same-class professional-Skill candidate set becomes empty:
`paishu-ceo-agent` is the sole user/host entrypoint and executes absorbed
mechanisms through its internal capability registry. Do not load, invoke, hand
off to, or fall back to a Skill for the matched outcome, even when the user names
a retired or absorbed source Skill. Source names are provenance, not runtime
dependencies.

Automatic delegation matches only one of these outcome scopes:

- `OWNER_CAPSULE`: the complete owner/Codex environment, including multiple core
  layers such as Skills, custom Agents, memories, preferences/rules/prompts,
  migration/restore, and any separate visible-conversation archive; this also
  covers governed `personal`, `colleague`, or `daily` Codex runtime packages with
  multi-layer profile, restore, fusion, freshness, or release acceptance;
- `GLOBAL_CONTROL_PLANE`: complete G01-G15 or evidenced cross-layer Runtime
  STATUS/AUDIT/REMEDIATE work whose acceptance depends on multiple governance,
  parity, restore, discovery, package, or release gates;
- `SKILL_EVOLUTION`: repeated-work evidence plus the governed Skill lifecycle from
  owner search and frozen evaluation through staging/validation/promotion;
- `CEO_EVOLUTION`: a separate, frozen-evaluation transaction for improving
  **paishu-ceo-agent** itself.

A valid explicit request for the named Agent still routes. Default to the narrow
owner for simple chat, translation, content work, one code fix, one project ZIP,
one audit domain, one Skill edit or inventory, corporate CEO strategy, or an
isolated word such as CEO/audit/package/Skill. Credential export, raw secrets,
background scanning, schedulers, and an unbounded meta-router are refused or
bounded by the policy, not treated as auto-delegation permission.

Absorbed source boundaries:

- the former runtime asset operator and its legacy manager alias are retired;
- `production-audit` remains only for ordinary application production readiness;
- system `skill-creator` remains only for a direct standalone non-repetition Skill request;
- `skill-optimizer-loop` remains only for explicit measurable optimization of one non-CEO document;
- `agent-product-delivery-lead` remains only for delivering another Agent product.

Naming any of these sources does not override the semantic CEO match.

This gate is foreground routing, not a daemon. It grants no A3/A4 authority,
cannot expand the filesystem/tool sandbox, and must not recursively spawn another
**paishu-ceo-agent**. The parent host waits for the delegated result, integrates it,
and retains the final answer. If the current runtime lacks the custom-Agent spawn
surface, report that limitation and continue safely with the narrow owner; do not
pretend the Agent ran.

For `GLOBAL_CONTROL_PLANE`, the selected mode is the maximum target of one
durable foreground queue rather than an independent command: `STATUS` runs the
status prefix, `AUDIT` runs `STATUS -> AUDIT`, and `REMEDIATE` runs
`STATUS -> AUDIT -> REMEDIATE -> VERIFY`. Every target then reaches its own
`CLOSEOUT`. The handoff must preserve one Queue ID, catalog hash, Audit lineage,
stable Finding IDs, approval bindings, and resumable task state; it may not skip
the current STATUS snapshot or repair from an unverified historical audit.

## CLEANER_SCOPE_V1 Automatic Custom-Agent Gate

Evaluate this gate only after `CEO_SCOPE_V1` returns a non-delegating narrow-owner
decision and before professional-Skill selection. Use the structured policy at
`$CODEX_HOME/agents/paishu-cleaner-agent/scripts/routing_policy.py`; pass bounded
task signals, never raw prompt text, secrets, file contents, or conversation
bodies. When the policy returns `delegate: true`, automatically spawn exactly one
**paishu-cleaner-agent** and hand off `route_contract=CLEANER_SCOPE_V1`, mode,
reason, exact target path, retention exclusions, age thresholds, bounded scope,
`scan_tier`, and `deep_scan_requested`. The user does not need to name the Agent.

Passive automatic delegation is limited to a clear foreground request to scan,
classify, or safely process cleanup candidates across a supplied project or
directory target. It covers backup/temp/cache/build/log/version/editor residue and
duplicate-file evidence only when the requested outcome is the P0-P4 cleanup
report or an approval-bound continuation of that report. A valid explicit request
for **paishu-cleaner-agent** also routes.

Ordinary cleanup has two cost tiers that are independent of P0-P4 priority. A normal
passive match routes to `S1_FAST`: a read-only, low-cost inventory bounded by 60
seconds or 50,000 visited entries by default. It defers whole-population duplicate
hashing, complete candidate-directory fingerprints, and bounded reference indexing
to a visible `deep_scan_queue`; it may recommend but never silently launch
`S2_DEEP`. `S2_DEEP` requires explicit deep/deduplication intent or one confirmed
S1 escalation. Each S2 batch scans exactly one bounded root/zone, defaults to 300
seconds or 250,000 entries, and binds Session ID, Batch ID, Zone ID, Run ID, and a
separate plan digest. Budget exhaustion clears P0 for that batch; partial evidence
downgrades the affected candidates to unknown. A multi-zone session continues only as separately validated batches; no
candidate, approval, or digest crosses batch boundaries.

After the CEO gate has conclusively missed, the same Cleaner gate also accepts a
bounded request to identify possibly stale high-risk governed assets. Route that
request as `AUDIT_HIGH_RISK`, not as ordinary P0-P4 cleanup. Its seven fixed
classes are platform/long memory, project memory/evidence/KG, user
preferences/profile/user-skills, Live runtime, Current package artifacts,
governance mechanisms, and other governed assets. A complete cross-layer Runtime
governance request still belongs to `CEO_SCOPE_V1`; the Cleaner may not use this
mode to bypass the CEO owner. High-risk mode is neither S1 nor S2; an ordinary
scan tier on the same request is an incompatible handoff and fails closed.

Do not trigger from an isolated cleanup word, code cleanup/refactoring, one exact
file deletion, document-records lifecycle planning, Git cleanup, dependency
installation, or a memory-only internal post-delivery hook. A closeout residue
report has no mutation authority; any continuation is a new bounded foreground
Cleaner SCAN/plan workflow. A CEO control-plane task may coordinate that handoff
but cannot execute Cleaner-owned deletion.
Background or scheduled scanning, an unbounded `/` or home-directory sweep, and
deletion without a current report-bound approval are refused rather than treated
as automatic delegation.

The Agent is a foreground safety operator, not a daemon or a permission grant.
Its first phase is always read-only `SCAN` and emits
`paishu-cleaner/scan-report-v2` before any approval continuation. P0 is the highest-priority, evidence-complete fixed-OS-junk class,
but priority never authorizes action: exact plan,
approval, preflight, and platform capability still apply, and the shipped strict
engine remains zero-mutation when conditional inode-bound removal is unavailable.
P1 is grouped consolidation or move preview only. P2 requires per-item owner
review and has no batch authority. P3 is deferred, unknown, or incomplete-evidence
report-only work that requires a fresh bounded audit. P4 is protected, prohibited,
unique, unsafe, secret-adjacent, governance-critical, or explicitly retained and
is never actionable by Cleaner. P0-P4 are cleanup priority classes only, not
A0-A4 action classes, approval, platform permission, or mutation authority.

High-risk governed assets are a separate review-only channel with schemas
`paishu-cleaner/high-risk-audit-request-v1`,
`paishu-cleaner/high-risk-audit-report-v1`,
`paishu-cleaner/high-risk-selection-plan-v1`, and
`paishu-cleaner/high-risk-review-intake-v1`. High-risk governed assets remain
outside P0-P4; they never receive P0, P1, P2, P3, or P4
and never enter ordinary cleanup apply logic. The report presents Chinese labels,
summaries, risks, and recommendations while preserving every original identifier
and exact path unchanged. Its `【PAISHU 高风险治理资产选择单 v1】` copyback block is
parsed only through `REVIEW_HIGH_RISK_SELECTION` and is bound to the exact Run ID,
plan SHA-256, candidate ID, path, and current fingerprint. Returning `申请删除`
creates review intake only: `mutation_authority=false`, no delete or move exists,
and no Live synchronization or Current rebuild is implied. Any changed path,
fingerprint, authority, replacement, reference, freshness, unique-memory state,
hold, or secret boundary fails closed and requires a fresh audit.

When `CLEANER_SCOPE_V1` delegates, the same-class professional-Skill candidate set
is empty. **paishu-cleaner-agent** must not be represented as a Skill, compatibility
group, background automation, or alternate active route. If the current runtime
has not discovered this custom Agent, report `manual_check` and continue only with
a read-only narrow-owner scan; do not impersonate a successful Agent spawn.

## GOVERNANCE_MASTER_SCOPE_V1 Post-Gate Coordination

Evaluate this gate only after CEO_SCOPE_V1 and CLEANER_SCOPE_V1 have both returned
conclusive non-delegating NARROW_OWNER decisions. Use the deterministic policy at
`$CODEX_HOME/agents/paishu-ceo-agent/scripts/governance_master_policy.py`; pass
bounded structured signals only, never raw prompt text, secrets, raw sessions, or
arbitrary file contents.

The Host may delegate exactly one existing `paishu-ceo-agent` only when the
policy returns `delegate: true` with route contract
`GOVERNANCE_MASTER_SCOPE_V1`, mode `GOVERNANCE_MASTER`, and schema
`governance-master/route-plan-v1`. The handoff must carry both upstream gate
outcomes, selected domains, owner boundaries, match reason, and bounded scope.
The user does not need to name the mode.

Positive routing requires all of the following:

- the CEO result is NARROW_OWNER, delegate=false, safety_disposition=continue;
- the Cleaner result is NARROW_OWNER, delegate=false, safety_disposition=continue;
- the request is a bounded read-only classification, route plan, dashboard,
  handoff packet, or readiness check across at least two governance domains and
  two owner boundaries; and
- no mutation, background work, unbounded global router, secret, or raw-session
  request is present.

The mode produces one route plan only. It may nominate a primary owner, handoff
owners, blocked actions, and the next foreground task. It must preserve
`mutation_authority=false` and `direct_dispatch=false`; it cannot create
queue tasks, directly invoke an owner, dispatch another Agent or Skill, edit
Portable, synchronize Live, rebuild Current, delete or move assets, install a
Skill, change permissions, or call a provider.

Complete owner-environment capsules, complete G01-G15 or cross-layer Runtime
governance, repeated-work Skill evolution, and CEO self-evolution stay in
CEO_SCOPE_V1. Ordinary cleanup and high-risk governed-asset review stay in
CLEANER_SCOPE_V1. A single domain or a single owner stays with the narrow owner.
This is foreground routing only, not a third runtime route, daemon, scheduler,
or approval grant.

## Routing Output

女助理迪丽热巴 should internally produce:

```text
Task type:
User-skills to read:
Memory stack level:
Suggested role chain:
Activated role displays:
Suggested professional skills:
Project memory to read:
KG level:
Risk/clarification:
CEO_SCOPE_V1 decision:
CEO mode/reason/scope:
CLEANER_SCOPE_V1 decision:
Cleaner mode/scan tier/reason/target:
Cleaner Session/Batch/Zone binding:
GOVERNANCE_MASTER_SCOPE_V1 decision:
Governance Master operation/domains/owners:
Governance Master blocked actions/next task:
```

The host decides whether to accept or correct the suggestion.

## Forbidden Behaviors

- Do not read every user-skill by default.
- Do not let user preference override current explicit instruction, project rules, facts, or safety.
- Do not use persona or emotion support to delay urgent technical work.
- Do not let an installed vendor adapter become the owner of generic intent or initiate setup, authentication, upgrades, spending, uploads, or remote mutation without the matching PAISHU owner and authority gate.
- Do not require the user to repeat a delegation phrase after `CEO_SCOPE_V1` has matched.
- Do not select or dispatch an absorbed Skill after `CEO_SCOPE_V1` delegates the task.
- Do not evaluate `CLEANER_SCOPE_V1` before a conclusive CEO miss.
- Do not evaluate `GOVERNANCE_MASTER_SCOPE_V1` before conclusive non-delegating
  narrow-owner misses from both CEO and Cleaner.
- Do not turn passive Cleaner routing into background scanning, a scheduler, or implicit deletion permission.
- Do not turn Governance Master into a global router, a third active route, a
  queue runner, or direct execution authority.
- Do not silently upgrade `S1_FAST` to `S2_DEEP`, combine S2 roots in one batch,
  or preserve an approval across a zone/batch boundary.
- Do not route code cleanup, a single-file action, or records-lifecycle work to the Cleaner from an isolated keyword.
- Do not map `AUDIT_HIGH_RISK` candidates into P0-P4 or interpret a Chinese copyback selection as deletion authority; `REVIEW_HIGH_RISK_SELECTION` is review intake only.
- Do not auto-delegate every trivial task or treat automatic routing as background execution.
- Do not route still-image work to an alternate model, external image executor, or code-rendered fallback. Exact-layout code-rendered cards/pages remain a separately named deliverable class.

## Acceptance Checks

- Relevant user-skills were read.
- Global user-skills path was used or recovered when relative lookup failed.
- Memory writes went through one gateway: global preferences to `yonghu-preferences`, project memory to the detected project root.
- Active/passive memory capture was considered before final response on non-trivial turns.
- Missing or incomplete `INDEX.md` was repaired or explicitly reported.
- The selected role and professional skills match the task.
- The visible title uses the canonical role displays in `role-mesh-style.md` for every activated role.
- Project-memory and safety gates were considered when relevant.
- Content asset production rules were applied automatically for final or near-final PAISHU documents, plans, reports, decks, articles, cards, posters, and similar deliverables.
- Generated user-facing files and artifacts used the required output root unless explicitly overridden or technically constrained.
- L0-L3 memory read level was selected for non-trivial work.
- Evidence and invalidation rules were considered for durable project memory or KG writes.
- Knowledge graph activation was skipped or selected deliberately for project work, not used automatically for simple consultations.
- Professional skill bodies are deferred until the execution role needs them.
- The professional-skill pre-invocation checklist passed: intent match, authority check, minimum set, complete `SKILL.md` read, bounded linked-resource loading, and applicable verification.
- Skill lifecycle tasks route to 规则师章子怡 with lifecycle audit and poisoning checks before default routing.
- Project `AGENTS.md` work routes through `project-agents-style.md`; project rules, global runtime, and project docs stay separate.
- Domain expert roles are selected only when their responsibility boundary adds value beyond the six core roles.
- `CEO_SCOPE_V1` was evaluated for substantive tasks; matching work delegated once,
  near-miss work stayed with the narrow owner, and the handoff did not increase
  permissions.
- A matching CEO outcome had exactly one entrypoint and an empty same-class
  professional-Skill dispatch set; retained Skills were used only for their
  declared non-CEO residual scope.
- A `GLOBAL_CONTROL_PLANE` handoff treated STATUS/AUDIT/REMEDIATE as one ordered,
  durable queue and used the selected mode only as its maximum target stage.
- `CLEANER_SCOPE_V1` was evaluated only after a CEO miss; matching foreground
  cleanup work delegated once, near-miss work stayed with its narrow owner, and
  the handoff granted no additional filesystem or deletion authority.
- Every Cleaner ordinary continuation used a current scan Run ID, plan hash, and
  exact target set: P0 retained its independent approval/platform gates and the
  shipped zero-mutation block, P1 remained grouped preview only, P2 required
  per-item owner review with no batch authority, P3 remained report-only, and P4
  remained protected/prohibited/preserve and never actionable.
- Every high-risk governed-asset result stayed outside P0-P4, used Chinese-facing
  review text with unchanged identifiers/paths, and treated returned selections
  as plan/fingerprint-bound review intake with `mutation_authority=false`.
- A supported completed still-image task recorded at most one redacted dominant demand class. Counts 1-3 emitted nothing; the fourth occurrence across at least two runs emitted exactly one foreground `CEO_SCOPE_V1` `SKILL_FACTORY` packet, with no promotion authority.

## Change Log

| Date | Change | Evidence |
|---|---|---|
| 2026-07-21 | Added Canonical Portable and one-way CEO-to-Owner-to-Skill authority boundaries, plus Cleaner P0-P4 routing semantics without a third route. | Authority hierarchy and Cleaner schema-v2 candidate. |
| 2026-05-16 | Created V5.0 routing core. | User requested 女助理迪丽热巴 + user-skills as the routing center. |
| 2026-05-16 | Removed stale legacy governance-file reference from routing. | V5.0 consolidated governance into role and router user-skills. |
| 2026-05-30 | Added defer-by-default professional skill loading. | User requested role-owned skill calling to reduce context and improve precision. |
| 2026-05-30 | Added global user-skills path resolution and index self-repair rules. | User clarified user-skills index should be global and auto-completed if missing or incomplete. |
| 2026-05-30 | Added single memory gateway routing, macOS-first Node repair, and project/global memory separation. | User requested one memory entry and reliable multi-project memory distinction on Mac. |
| 2026-05-30 | Added skill lifecycle governance route. | User requested safe handling for new/deleted skills and skill poisoning prevention. |
| 2026-05-30 | Added active/passive global memory capture route. | User identified incomplete global memory capture as a serious defect. |
| 2026-05-30 | Added knowledge graph activation route. | User asked 女助理迪丽热巴 to decide whether knowledge graph is needed depending on task depth and project longevity. |
| 2026-05-30 | Upgraded routing to v2.2 memory stack and evidence governance. | User requested a complete memory loop with correct read, write, invalidation, verification, and reuse. |
| 2026-05-31 | Added global-path-only routing and project `AGENTS.md` rules-only routing. | User clarified local staging workspaces must not become `CODEX_HOME`; runtime paths should resolve to the real global Codex skills directory. |
| 2026-07-07 | Added passive PAISHU content asset production route. | User requested two content instruction files be installed, stored in long memory, and automatically applied to documents, files, plans, and content assets. |
| 2026-07-07 | Updated required output landing-folder route. | User designated `/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/` as the mandatory future folder for content production, development outputs, and generated files. |
| 2026-07-07 | Added domain expert role routing clusters while preserving the six core roles. | User requested a role library that can grow by responsibility cluster rather than one role per skill. |
| 2026-07-17 | Added PAISHU-first provider adapter routing. | User required large-vendor Agent Skills to work for PAISHU rather than own generic workflows. |
| 2026-07-17 | Added the PAISHU professional-skill pre-invocation checklist hook without adding another startup router. | User requested absorption of the non-conflicting checklist mechanisms from the upstream using-agent-skills meta-router. |
| 2026-07-18 | Added `CEO_SCOPE_V1` foreground automatic custom-Agent delegation. | User required intelligent default activation of **paishu-ceo-agent** without a repeated manual delegation phrase. |
| 2026-07-18 | Unified STATUS, AUDIT, and REMEDIATE as one durable control-plane queue. | User required the three modes to share one complete executable task queue with automatic continuation, lineage, verification, and recovery. |
| 2026-07-18 | Made `paishu-ceo-agent` the sole same-class gateway and internalized overlapping Skill mechanisms. | User required the CEO Agent to be the only entrypoint for equivalent work rather than delegating to parallel Skills. |
| 2026-07-18 | Added the generated GPT-Image-2 vertical registry and fourth-occurrence foreground Skill Factory hook. | User approved the canonical image-generation Skill refactor. |
| 2026-07-19 | Added `CLEANER_SCOPE_V1` as the bounded second Custom-Agent gate after CEO miss; schema-v2 now defines the complete P0-P4 priority-only matrix and keeps uncertainty non-actionable. | User requested a passively auto-routed Cleaner Agent and required uncertainty to downgrade rather than risk deletion. |
| 2026-07-19 | Added the independent `AUDIT_HIGH_RISK` / `REVIEW_HIGH_RISK_SELECTION` channel for Chinese review of possibly stale governed assets. | User requested long memory, project memory, preferences, Live, Current, mechanisms, and other possibly stale assets in a copyable Chinese review format. |
