# Project AI Rules

Read When: At the start of tasks in this workspace, especially migration, prompt, skill, memory, or route-governance work.
Owner: Project assistant + Rule Governor.
Update Trigger: The workspace migration model, prompt constants, skill sources, or runtime mirror paths change.
Validation: Check `.ai_project.md`, `docs/migration/portable-runtime-migration.md`, and `portable-runtime/MANIFEST.md` remain consistent.
System Prompt Impact: This project updates the V6.0 runtime/full prompt when portable-runtime authority or cleanup policy changes.

## Workspace Purpose

`GPT Codex PAISHU HONE` is the portable workspace for PAISHU Codex runtime governance, skill sources, installed-runtime mirrors, memories, V6.0 prompt files, and reusable content assets.

## Required Reads

- Read `.ai_project.md` before changing project structure, prompts, skills, migration docs, or runtime mirrors.
- Read `00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md` and `docs/CURRENT_OPERATING_STATE.md` before continuing runtime remediation, release, cleanup, or structural governance work.
- Read `docs/migration/portable-runtime-migration.md` before migration or restore tasks.
- Read `portable-runtime/MANIFEST.md` before answering whether the project is sufficient to move to another computer.
- Read `docs/operations/post-delivery-automation.md` before changing delivery closeout, memory update, cleanup, packaging, or sharing behavior.
- Read the selected registered knowledge root's local guidance plus
  `knowledge-retrieval/README.md` and
  `docs/knowledge/local-knowledge-base-workflow.md` before ingesting FAQ, SOP,
  people, product, case, research, policy, technical interface, RAG, or
  knowledge-governance content.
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
permission, A3/A4 governance approval, and engine capability remain separate
gates. A `P0` classification means highest cleanup priority after evidence and
protection checks; it does not by itself grant filesystem permission. `P1` to
`P4` are progressively lower cleanup priorities or review buckets, not stricter
security levels.

## Passive Trigger Discipline

Professional skills, knowledge-base workflows, and Office / Creative execution layers are passive capabilities by default.

- Do not invoke a professional skill only because a matching folder, file, route row, or isolated keyword exists.
- Invoke a skill when the user's request names it, the task intent clearly matches it, or a higher-priority project rule requires it.
- Treat `installed-professional-skills-index.md` as a routing index, not an auto-execution queue.
- Treat every `.paishu-knowledge-root.json` registered root, including
  `knowledge-retrieval/`, as a storage and retrieval area, not an automatic
  ingestion daemon.
- Keep the startup user-skill read and post-delivery closeout as intentional active hooks, because they are runtime/project governance gates.
- Treat `docs/operations/pptx-creation-hook.md` as the active PPTX/deck production hook before creating, rebuilding, beautifying, exporting, or handing off presentation files.

## PAISHU CEO Custom Agent Automatic Routing

`paishu-ceo-agent` is a true custom Agent, not a Skill. For every substantive
task, the host applies the always-read `routing-core.md` contract
`CEO_SCOPE_V1`. When that semantic gate matches a complete owner-environment
capsule, complete G01-G15 or evidenced cross-layer Runtime governance, repeated
work Skill evolution, or a separately evaluated upgrade of the CEO Agent itself,
the host automatically delegates once to `paishu-ceo-agent`; the user does not
need to repeat a manual delegation phrase.

When `routing_policy.py` returns `delegate=true`, the Host copies its
machine-readable `handoff` object directly and never omits or renames a field.
The object contains exactly `route_contract=CEO_SCOPE_V1`,
`mode=<selected mode>`, `match_reason=<policy reason>`, and
`scope=<bounded scope>`. The policy copies the compatible top-level `reason`
value byte-for-byte into `handoff.match_reason`; the Host must not hand-edit the
value or rename `match_reason` to `reason`.

This semantic gate runs before professional-Skill routing. When it matches,
`paishu-ceo-agent` is the sole user/host entrypoint and the same-class Skill set
must be empty. The Agent executes absorbed environment-package, evidence-audit,
Skill-factory, and Agent-evolution mechanisms through its own capability
registry, contracts, scripts, queue owners, and validators; it must not dispatch
or fall back to a Skill for the same outcome. The former runtime asset operator
and manager alias are retired. Retained generic audit/Skill/Agent Skills remain
eligible only for an explicit non-CEO residual use after the CEO gate misses.

For complete Runtime governance, `STATUS`, `AUDIT`, and `REMEDIATE` are maximum
targets of one durable foreground queue, not independent commands. `AUDIT` must
first refresh STATUS; `REMEDIATE` must preserve the same Queue ID, catalog hash,
Audit artifact hashes, stable Finding IDs, approval bindings, verification, and
closeout lineage through `STATUS -> AUDIT -> REMEDIATE -> VERIFY -> CLOSEOUT`.

V6.0 uses executable catalog `1.4.0` with 104 fixed tasks. Before any claim or
Queue write, the engine must validate the current ledger, dependencies, exact
handler mapping, target confinement, and required authority/platform permission.
A rejected preflight creates no lease, attempt, command, or mutation. Every
post-claim launch, interrupt, or finalization failure clears the lease and stores
only a stable redacted `error_class`/`error_code` outcome; raw exception text,
command output, secrets, and session content never become durable Queue evidence.

After strict post-audit validation, VERIFY must run in this order: authorized
Live parity, fresh-session Agent discovery,
`VERIFY-POST-FRESH-MEMORY-SETTLEMENT`, `VERIFY-BUILD-CURRENT-PACKAGE`, then
Current-dependent parity, restored-runtime, package freshness, checksum, and
release. The settlement task records before/after Portable/Live snapshots and
classifies `agent_runtime_mutation` separately from
`host_side_effect_observed`; the latter is derived from root digests and diff
count. It never writes memory or authorizes durable-memory union. A missing or
stale old Current cannot block construction of its replacement, while a
post-discovery memory drift cannot be hidden inside the package.

`VERIFY-RESTORE` is excluded from generic retry. Its dedicated `retry-restore`
preflight runs canonical `restore_on_new_mac.sh --dry-run`, compares governed
runtime hashes before and after, and may reset the task only when exit is zero,
`restore_dry_run_ready=1`, `restore_dry_run_ready=0` is absent, and no governed
runtime hash changed. Not-ready, timeout, launch, stale-binding, or mutation
evidence leaves the Queue revision, attempt, task state, and prior result
unchanged. A3/A4 plan approval and host/platform filesystem or tool permission
remain independent gates: neither one manufactures the other, and both must
match the exact task.

Do not assume `--help`, `--version`, an unknown flag, or a dry-looking argument
makes a write-capable script read-only. Before invoking a mutable entrypoint for
introspection, inspect its parser/source or use a separately proven read-only
validator. A script that ignores unknown arguments must be treated as its normal
mutation path and requires the same Queue binding and A3/A4/platform gates.

Single-file fixes, single project ZIPs, one-domain audits, simple Skills inventory,
ordinary content, and corporate CEO strategy stay with their narrow owners. The
automatic gate is foreground orchestration only: it grants no A3/A4 permission,
does not create a daemon or scheduler, and cannot recursively spawn the same Agent.
Canonical behavior lives in Portable `routing-core.md` plus the custom Agent TOML
and runtime contracts; Live is a byte-identical execution mirror.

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
existing authorization permit it. It never supplies A3/A4 approval, consumes an
approval, bypasses a pre-hash or fresh-audit gate, performs Live synchronization,
rebuilds Current, deletes assets, starts a background process, or overrides a
current task's explicit safety boundary. This is a Host-level alias for the
existing control plane, not a new route, custom Agent, Skill, scheduler, or
cross-window state channel.

## PAISHU Cleaner Custom Agent Automatic Routing

`paishu-cleaner-agent` is a true personal Custom Agent, not a Skill. It is the
second Host gate and may be evaluated only after `CEO_SCOPE_V1` returns a
conclusive narrow-owner miss. When `CLEANER_SCOPE_V1` matches a clear foreground
request to scan a supplied project/directory target, produce the complete P0-P4
cleanup-priority report, or continue a plan-bound cleanup workflow, the Host
delegates once to `paishu-cleaner-agent`; the user does not need to name it.

Ordinary cleanup uses two independent scan-cost tiers. `S1_FAST` is the passive
default and stops at 60 seconds or 50,000 visited entries by default; it performs
the cheap metadata/name/age/Git/ignore inventory and emits a `deep_scan_queue`
instead of doing whole-population duplicate hashing, complete candidate-directory
fingerprints, or bounded reference indexing. `S2_DEEP` requires explicit
deep/deduplication intent or a confirmed S1 escalation. Each S2 batch owns exactly
one bounded root/zone, defaults to 300 seconds or 250,000 entries, and binds its
own Session ID, Batch ID, Zone ID, Run ID, and plan digest. Budget exhaustion
empties the batch P0 plan, while partial evidence downgrades the affected
candidates to unknown. S1 may recommend S2 but never starts it automatically,
and approvals never cross zone or batch boundaries.

The Cleaner always starts read-only. It must show the full priority
classification and a fixed Run ID/plan hash before any cleanup continuation. P0
is the highest-priority cleanup bucket and may proceed only when every evidence,
protection, plan-binding, platform-permission, and engine-capability gate is
affirmative. P1-P4 require Codex host review or plan-bound approval workflow
before action according to their bucket; they are not security levels. If the
current shipped engine cannot prove safe mutation for a P0 target, it must return
a no-write `blocked` or `manual_check` receipt rather than pretending approval
equals deletion. Any uncertainty or drift downgrades or skips the item and never
expands the plan.

After a conclusive CEO miss, bounded stale-governance requests use Cleaner modes
`AUDIT_HIGH_RISK` and `REVIEW_HIGH_RISK_SELECTION`. This is a separate channel,
not an extension of P0-P4. It covers long/platform memory, project
memory/evidence/KG, user preferences/profile/user-skills, Live runtime, Current
package artifacts, governance mechanisms, and other governed assets that may be
stale. A complete cross-layer Runtime governance request remains CEO-owned.
High-risk mode is separate from both S1 and S2; mixing an ordinary scan tier into
the same request is invalid and fails closed.

The high-risk report must be Chinese-facing but preserve original identifiers and
exact paths byte-for-byte. Its copyback block begins with
`【PAISHU 高风险治理资产选择单 v1】`; a returned `申请删除` is only a plan-bound review
request. The intake must bind Run ID, plan SHA-256, candidate ID, exact path, and
current fingerprint and state `mutation_authority=false`. It grants no deletion or
move authority, does not enter ordinary Cleaner apply code, and cannot imply Live
synchronization or Current rebuild. Any binding, authority, replacement,
reference, freshness, unique-memory, hold, or secret-boundary drift fails closed.

Do not trigger Cleaner from an isolated cleanup word, code cleanup/refactoring,
one exact file action, records-lifecycle work, Git cleanup, or a memory-only
post-delivery hook. If closeout discovers cleanup candidates, it may emit only a
read-only report; every continuation must become a new bounded foreground
Cleaner SCAN/plan workflow. CEO Runtime coordination may hand cleanup evidence
to Cleaner but cannot execute deletion itself. Background/scheduled scans, unbounded
`/` or Home scans, symlink traversal, secret-content reads, and deletion without
current plan-bound approval are forbidden. This automatic gate grants no A3/A4
permission and creates no daemon, scheduler, Skill route, or compatibility Skill.

This workspace's Current-only policy overrides generic P1 quarantine behavior:
the Cleaner must not create `archive/`, trash, backup, or staging roots inside the
repository. A P1 observation choice leaves the delivery `CLEANUP_PENDING` until a
separately approved external destination or final disposition is resolved.

Canonical Cleaner behavior lives in
`portable-runtime/.codex/agents/paishu-cleaner-agent.toml`, its same-named resource
directory, and Portable `routing-core.md`. Live mirrors are byte-identical exact
targets under `$HOME/.codex/agents/` and `$HOME/.codex/skills/`; fresh-task Agent
discovery remains a separate manual verification after synchronization.

## PAISHU Governance Master Post-Gate Routing

Governance Master is the seventh read-only coordination mode of the existing
paishu-ceo-agent, not a new Custom Agent, Skill, active route, background daemon,
or broad cleanup channel. It is evaluated only after CEO_SCOPE_V1 and
CLEANER_SCOPE_V1 both return a conclusive NARROW_OWNER decision with
delegate=false and safety_disposition=continue.

When GOVERNANCE_MASTER_SCOPE_V1 matches a bounded read-only request across at
least two governance domains and owner boundaries, the Host delegates exactly one
existing paishu-ceo-agent in GOVERNANCE_MASTER mode. The Agent emits only a
governance-master/route-plan-v1 packet: operation, selected domains, primary
owner, handoff owners, fixed blocked actions, and one next foreground task. It
must keep mutation_authority=false and direct_dispatch=false.

Complete owner-environment capsules, G01-G15 or cross-layer Runtime governance,
repeated-work Skill evolution, and CEO self-evolution remain CEO-owned. Ordinary
P0-P4 cleanup-priority triage and high-risk governed-asset review remain
Cleaner-owned. A
single-domain or single-owner request remains with the narrow owner. Governance
Master cannot create a queue task, directly invoke any owner, dispatch a Skill or
another Agent, edit Portable, synchronize Live, rebuild Current, delete/move,
install, alter permissions, call providers, or manufacture an approval.

Canonical behavior lives in Portable routing-core.md,
portable-runtime/.codex/agents/paishu-ceo-agent.toml, and the CEO Agent
governance-master contract. Live and Current remain unchanged until separate A4
authorization; staged Portable work is not evidence of fresh-task discovery.

## V6.0 Role Mesh

V6.0 uses `role-mesh-style.md` for expanded role routing. Multi-step, cross-domain, prompt/skill governance, Office / Creative content production, project-file editing, and high-risk tasks should classify:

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
- Never write Canonical Portable or Live memory from closeout. A reviewed proposal must become a Portable-owned compiled candidate and receive exact A3 promotion before any later Portable-to-Live A4 mirror.
- Emit a read-only candidate report for known residue; never delete from the closeout hook.
- Route any cleanup continuation through a fresh bounded `paishu-cleaner-agent` SCAN, exact plan, approval, preflight, platform permission, and engine capability.
- Report if memory sync or read-only residue reporting cannot run because of permissions.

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

PAISHU CEO G10 governance discovers roots from `.paishu-knowledge-root.json` and
must not hardcode how many knowledge roots or records exist. New files under a
registered root are included on the next foreground audit. Metadata-bearing
assets outside registered roots are reported for owner review; discovery never
authorizes background ingest or mutation. A vector projection such as
`paishu-global-v2` is derived state and requires both health and source-parity
evidence. Vector ingest or state change is exact-plan A4.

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

## GPT-Image-2 Still-Image System

All still-image generation and editing use exactly one execution path: a matching
registered `gpt-image-2-*` vertical Skill compiles `paishu-image-job/v1`, then
`gpt-image-2-visual-engine` alone invokes the system built-in GPT-Image-2 surface.
No external still-image model, provider API, Gamma image generator, or code-rendered
fallback may satisfy that task. The generated registry is the vertical-routing
authority; the engine is not a global router.

After a supported completed still-image task, record at most one redacted semantic
occurrence per user task. At the first eligible completion after the count exceeds
three and at least two independent run IDs exist, emit one foreground
`CEO_SCOPE_V1` / `SKILL_FACTORY` packet and delegate it to `paishu-ceo-agent`.
Prefer extending the registered vertical owner; create a new vertical candidate
only when no owner exists. Candidate generation/evaluation may be automatic, but
Portable promotion, Live sync, deletion, installation, and Current replacement
remain separately approval-bound. Read
`docs/governance/gpt-image-2-skill-system.md` for the full contract.

## Commercial Content Image Chain

For sales, marketing, poster, listing, ecommerce, Xianyu, Xiaohongshu, course-pack, knowledge-product, or image-ad workflows that need analysis, copywriting, and image generation, use this workflow inside the single source route:

```text
content-strategy-master -> ad-copywriter -> matching GPT-Image-2 vertical -> gpt-image-2-visual-engine
```

Rules:

- Analyze audience, buying scene, offer, objections, channel, proof, and compliance risk before writing copy.
- Write slogan, headline, body copy, CTA, teaser, and platform wording before image generation.
- Select `gpt-image-2-poster-studio`, `gpt-image-2-ecommerce-visual-studio`, or another registered vertical only after the selling logic and copy direction are set.
- Only `gpt-image-2-visual-engine` may invoke the system built-in GPT-Image-2 surface.
- Keep Codex / AI training-pack sales language compliant: describe the product as non-official tutorial resources, workflow packs, templates, or learning materials unless official authorization is verified.
- Apply the content-production knowledge gate before final or near-final public-facing content.
- Keep this workflow inside the single source route.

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
- After a replacement verifies, delete superseded packages, archives, backups, staging directories, dated migration reports, and obsolete delivery notes.
- Do not retain deprecated assets for provenance, comparison, or potential rollback.
- Release validation fails while a retired root or the previous colleague package remains.
