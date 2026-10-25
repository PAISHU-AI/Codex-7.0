# Portable Runtime Manifest

Read When: Before restoring the current PAISHU Codex runtime on another computer.
Owner: PAISHU runtime migration workflow.
Update Trigger: The canonical portable runtime, package, or restore rule changes.
Validation: Run `python3 scripts/audit_portable_runtime.py`, then read the generated runtime manifest for current counts.

## Scope

`portable-runtime/` is the canonical runtime source for user-managed Codex Skills, personal custom Agents, memories, and Agent-Skill adapters. It is not the Live execution runtime; an exact A4 synchronization is required on a target computer.

The V6.0 runtime version contract is `00_RUNTIME_GOVERNANCE/state/runtime-version.json`; it names the only current prompt pair, direct dependency markers, and release contracts. The `skill_system/codex-v5/` directory name is a retained lineage path, not the active runtime version.

`portable-runtime/` is the primary root of the single Canonical Portable
authority domain. The version contract above and the active prompt/runtime-rule
files under `skill_system/codex-v5/` are governed companion sources inside that
same authority domain and travel with the workspace migration source. Their
workspace-level paths do not create a second project source authority. The
authority identity and precedence are invariant; governed contents evolve only
through audited, exact-target A3 promotion.

The personal CEO Agent's `STATUS`, `AUDIT`, and `REMEDIATE` targets share the
canonical catalog `1.4.0` 104-task foreground queue at
`portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json`.
Its state ledger is runtime evidence, not a Skill, package profile, daemon, or
permission grant.

The Agent also owns a hash-bound internal capability registry. When
`CEO_SCOPE_V1` matches, it is the sole same-class entrypoint and no professional
Skill may be selected or dispatched for that outcome. The former runtime asset
operator/manager Skills are retired after mechanism absorption; retained generic
audit, Skill, and Agent-product Skills are non-CEO residual capabilities only.

Canonical Portable is the highest and only runtime source authority and evolves
only through audited, exact-target, plan-bound A3 Portable-first promotion. Live
and Current are separate A4-derived surfaces. The CEO is the bounded execution
integrator, not source/approval/platform authority; downstream work follows only
`CEO -> Owner -> Skill`, with registered Domain Owners as department directors
and Skills subordinate. Reverse privilege, cross-owner interference, third-route
creation, and global-router expansion fail closed.

The colleague package exports a reviewed shareable subset plus only the latest eligible durable current-state memory note. It intentionally excludes historical long-memory records, session summaries, project service source, and any source-bound vector Skill whose required service source is absent.

| Path | Source | Purpose |
|---|---|---|
| `portable-runtime/.codex/skills/` | Reviewed portable-first promotion | Canonical user-managed Codex skill authority; synchronized to the live runtime after validation. |
| `portable-runtime/.codex/memories/` | Portable-owned reviewed A3 promotion | Canonical durable-memory source; Live-only bytes are intake candidates, never an automatic backward mirror. Parity excludes repository-local `.git` metadata. |
| `portable-runtime/.codex/agents/` | Reviewed portable-first custom-Agent promotion | Canonical personal custom-Agent definitions and supporting assets; synchronized to `$HOME/.codex/agents/` after validation. Top-level TOML files are Agent identities, not Skills. |
| `portable-runtime/.agents/skills/` | Reviewed portable-first Agent promotion | Canonical portable Agent-skill set; synchronized to `$HOME/.agents/skills/` after validation. |
| `portable-runtime/.codex/overlays/` | Reviewed personal overlay source when present | Optional personal overlay assets; excluded from colleague delivery and tracked explicitly by daily profile. |

## Package Profiles

- Owner `PAISHU-Codex-Current`: the governed source contract includes project `services/` alongside portable runtime, docs, knowledge, scripts, and prompt/governance assets. The exact workspace-local foreground ledger `00_RUNTIME_GOVERNANCE/queues/**` is physically excluded because its revisions, locks, results, and absolute-path approvals mutate during verification and are not portable assets; adjacent audits/manifests/state/evolution plus the Portable Agent queue engine and catalog remain included and freshness-controlled.
- `personal`: complete full-owner Codex migration install package; includes `services/paishu-vector-knowledge-service/` because the owner profile carries its source-bound Skill.
- `colleague`: depersonalized and commercial-sensitive-redacted shareable Codex installation asset package. It excludes project service source and the builder removes `paishu-vector-knowledge-service` so the package cannot advertise an unusable source-bound Skill.
- `daily`: complete governed-asset change set since the previous accepted full-inventory state; project `services/` participates in the governed delta.

## Boundaries

- Do not package OAuth tokens, API keys, app login state, browser profiles, plugin caches, or account secrets.
- Do not package Codex-managed `.system` skills; the target Codex installation supplies them.
- Do not treat `.codex/agents/*.toml`, `.agents/skills/*/SKILL.md`, Plugin/MCP metadata, or automations as interchangeable asset classes.
- Do not package external source clones or unrelated generated deliverables.
- Do not retain rollback archives, backup directories, staging directories, or prior colleague packages.
- Before memory synchronization, classify Live-only files as read-only intake candidates and fail closed on same-path conflicts. Only a separately compiled Portable-owned candidate may receive A3 promotion; only verified Portable bytes may later mirror to Live under A4. Never use `--delete` as drift repair.
- Vendor Agent Skills are replaceable execution adapters governed by `agent-skills-policy.json` and `provider-adapter-style.md`; an installed adapter never owns generic intent or authorizes setup, login, upgrades, data access, spending, or remote mutation.
- Still-image work uses one generated registry, one matching GPT-Image-2 vertical owner, and the sole execution owner `gpt-image-2-visual-engine`; alternate still-image models, provider APIs, and code-rendered fallbacks are excluded. The fourth-or-later eligible same-demand completion routes one foreground `SKILL_FACTORY` packet to `paishu-ceo-agent`, while promotion and synchronization remain separately authorized.
- `paishu-ceo-agent` is automatically selected by the host's `CEO_SCOPE_V1`
  foreground semantic gate for complete environment capsules, G01-G15/cross-layer
  governance, repeated-work Skill evolution, and separately evaluated Agent
  evolution. This is not a Skill route, daemon, scheduler, or permission grant.
- The CEO semantic gate precedes professional-Skill routing. A match binds the
  internal registry and leaves the same-class Skill candidate set empty; source
  Skill names are provenance only, never runtime dependencies or fallbacks.
- Only after a conclusive CEO miss, `CLEANER_SCOPE_V1` may automatically select
  `paishu-cleaner-agent` for a bounded foreground cleanup scan of an exact project
  or directory target. It is a second Custom-Agent gate, not a Skill route,
  daemon, scheduler, post-delivery hook replacement, or permission grant.
- Cleaner always emits a read-only `paishu-cleaner/scan-report-v2` P0-P4 report
  before any approval continuation. P0 is the highest-priority,
  evidence-complete fixed-OS-junk class but grants
  no authority and the strict engine remains zero-mutation without conditional
  inode removal; P1 is grouped consolidation/move preview only; P2 is per-item
  owner review; P3 is deferred/unknown/incomplete evidence and report-only; P4 is
  protected/prohibited/preserved and never actionable.
- P0-P4 are cleanup priority classes only, not confidence scores, A0-A4 action classes, approval,
  platform permission, or mutation authority. High-risk governed-asset review is
  independent and remains outside P0-P4. The staged
  `AUDIT_HIGH_RISK` / `REVIEW_HIGH_RISK_SELECTION` surfaces cover long/platform
  memory, project memory/evidence/KG, user preferences/profile/user-skills, Live
  runtime, Current package artifacts, governance mechanisms, and other governed
  assets that may be stale. They emit a versioned Chinese review form while
  retaining exact original identifiers and paths. Its Run-ID/plan-hash/candidate-ID/fingerprint
  bound copyback is only a deletion-review request and always declares
  `mutation_authority=false`; there is no high-risk apply or mutation path.
- High-risk deletion review requires affirmative supersession, verified
  replacement, no current references, proved stale freshness, verified hash,
  non-unique memory, no hold, no secret, and bounded risk. Complete cross-layer
  Runtime governance stays with `paishu-ceo-agent`. The accepted pre-Cleaner Live
  and Current carriers are pending separate promotion and must not be reported
  stale merely because their content differs from the staged Portable source.
- Its owner capsule uses a 15-category explicit inventory. Restorable runtime,
  owner-only visible conversation archive, and tool reprovision metadata remain
  separate; raw sessions, credentials, login state, browser profiles, and Plugin
  caches are excluded.
- Queue completeness requires direct STATUS proof for G07 user preferences, G14
  restore readiness, and G15 package freshness; an independent G13
  privacy/secrets/permissions boundary; post-plan exact-target bindings for every
  mutable Finding; and a distinct strict post-remediation seven-file G01-G15
  audit set. Pre-audit artifacts cannot satisfy post-audit acceptance.
- Catalog `1.4.0` validates the Queue, dependency state, fixed handler mapping,
  path confinement, and required authority/platform permission before claim or
  write. Failed preflight creates no lease, attempt, command, or mutation.
  Post-claim launch, interrupt, or finalization failures clear the lease and
  persist only stable redacted error class/code and bounded evidence hashes.
- Project recording, manifest refresh, governed memory intake/promotion,
  A4 Live sync, and Cleaner-owned read-only cleanup handoff are separate queue
  tasks with their own authority. Closeout never writes memory or deletes.
  A4 Current rebuild follows the strict post-audit validator
  immediately and precedes every Current-dependent parity, restore, and freshness
  gate; registry evidence remains a separate final-release dependency. Only the
  rebuilt Current proceeds to checksum and full release validation.
- A3/A4 plan authorization and host/platform filesystem or tool permission are
  independent exact-task gates. A governance green light never creates platform
  permission, and platform permission never creates a plan, target, digest,
  pre-hash, or approval binding.
- STATUS, AUDIT, and REMEDIATE each finish their own fingerprint, repetition
  record, query, iteration route, optional handoff, and closeout. A qualified
  candidate can only start a separate foreground `SKILL_FACTORY` or
  `EVOLVE_AGENT` transaction. The queue never installs a Skill or upgrades the
  Agent that is running it.
- Vector-service installers are dry-run by default. Deployment apply and initial knowledge ingestion are separate explicit authorities; package presence does not authorize either action.

- Only after both `CEO_SCOPE_V1` and `CLEANER_SCOPE_V1` return a conclusive
  non-delegating `NARROW_OWNER` result may `GOVERNANCE_MASTER_SCOPE_V1` select
  the existing `paishu-ceo-agent` in `GOVERNANCE_MASTER` mode. It produces only
  `governance-master/route-plan-v1` across at least two governance domains and
  owner boundaries, remains A1/read-only with `mutation_authority=false` and
  `direct_dispatch=false`, and cannot run queues, dispatch owners, alter
  Portable/Live/Current, delete, install, change permissions, or call providers.
  Complete Runtime governance stays CEO-owned; Cleaner work stays Cleaner-owned.

## Current Counts

Counts are intentionally not fixed in this file. Read `00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json` after running the audit; it is the sole current count authority.

The last accepted 2026-07-19 `PAI-zong-NB` owner-intake checkpoint is recorded by `00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_INTAKE_REVIEW.md`, its exhaustive 364-row ledger, and the exact Live-sync manifest. Treat those counts and checksums as historical. During the V6.0 cutover, read Portable and Live counts and drift only from a newly generated manifest; Portable source activation does not prove Live synchronization or a rebuilt Current. `PAISHU-Codex-Current.SHA256.txt` remains the final checksum authority because embedding a final ZIP checksum into packaged source would be self-referential.

## Restore

```bash
bash scripts/restore_on_new_mac.sh --dry-run
bash scripts/restore_on_new_mac.sh --apply
bash scripts/verify_restored_runtime.sh --portable-authority-guard-only
bash scripts/verify_restored_runtime.sh
```

Apply mode first inventories all four target runtime roots and the active Runtime
prompt. It fails before mutation when it finds target-only or same-path conflicting
assets. On a clean or already identical target it uses non-deleting copies,
preserves Codex-managed `.system` skills, and excludes repository-local memory
`.git` metadata. Conflict reconciliation is a separate plan-bound action; restore
does not delete or overwrite an unresolved target to force parity.

## Current Package Gate

Before sharing, build and verify only the current package. A historical checksum
or release report cannot prove a package rebuilt from a changed Agent catalog:

The final gate compares every governed Current source path against both the package directory and ZIP, while allowing only the documented condensed-memory exception. It also requires a current skill source-review manifest with license evidence for attributed adaptations.

```bash
python3 scripts/build_current_package.py
bash scripts/verify_colleague_pack_checksum.sh PAISHU-Codex-Current.SHA256.txt
bash scripts/final_release_check.sh --package PAISHU-Codex-Current
```

Do not mark Live synchronization or full release complete from source presence,
catalog validation, or focused tests alone. Current acceptance requires the
actual parity, rebuild, checksum, restored-runtime, freshness, and release outputs.
