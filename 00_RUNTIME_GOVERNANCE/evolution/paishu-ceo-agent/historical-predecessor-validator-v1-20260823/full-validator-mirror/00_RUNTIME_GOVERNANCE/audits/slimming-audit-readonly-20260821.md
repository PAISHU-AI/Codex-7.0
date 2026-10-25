# PAISHU Runtime Slimming Audit - Read Only - 2026-08-21

Read When: reviewing cleanup, slimming, retention, or governance-asset reduction candidates for this workspace.
Owner: Project assistant + Rule Governor.
Update Trigger: a new slimming scan is run, candidates are reclassified, or a cleanup plan is authorized.
Validation: this report is read-only evidence only. It does not authorize deletion, move, Live sync, Current rebuild, or memory promotion.

## Scope

- Workspace: `/Users/hinchamtsang/GPT Codex PAISHU HONE `
- Mode: S1-style read-only slimming audit.
- Mutation authority: `false`.
- Actions performed: directory listing, size checks, candidate grouping, package-surface inspection.
- Actions not performed: deletion, move, rename, archive, hash deduplication, Live sync, Current rebuild, provider action, queue mutation, memory promotion.
- Custom Agent note: this request matches the Cleaner read-only scan boundary, but the current host session did not expose a direct Custom Agent spawn surface. This report is a Host-side read-only equivalent, not proof that `paishu-cleaner-agent` ran.

## High-Level Counts

| Area | Count / Size | Classification |
|---|---:|---|
| `00_RUNTIME_GOVERNANCE/` | 190,748 KiB | review-heavy governed evidence |
| `portable-runtime/` | 98,688 KiB | protected canonical authority |
| `输出/` | 1,867,040 KiB | largest user-facing output surface |
| `memory_staging/` | 364 KiB | proposal backlog |
| `docs/` | 2,692 KiB | protected docs unless superseded |
| `scripts/` | 1,740 KiB | protected executable source unless superseded |
| Evolution staging/baseline-like dirs | 91 | merge/retire review candidates |
| Remediation top-level dirs | 61 | governed evidence; review only |
| Generated skill package files | 29 | lineage review required |
| Post-delivery proposals | 91 | merge/review candidates |
| `.DS_Store` files | 6 | cleanup candidates after protection check |
| `__pycache__` dirs | 2 | cleanup candidates after protection check |
| Queue JSON files at queue root | 44 | governed queue evidence |
| Queue lock files at queue root | 14 | stale-lock review candidates |

## Protected

These should not be deleted by a broad slimming pass:

- `portable-runtime/`: Canonical Portable authority.
- `/Users/hinchamtsang/.codex/...` Live mirrors: outside this report and not touched.
- `输出/资产包工作区/Current/`: active Current delivery surface.
- `输出/资产包工作区/Mac/`: active Mac colleague delivery surface.
- `输出/资产包工作区/Win/`: active Windows colleague delivery surface.
- `.ai_project.md`, `AGENTS.md`, `docs/CURRENT_OPERATING_STATE.md`, `00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md`, `portable-runtime/MANIFEST.md`.
- `knowledge-retrieval/`: semantic source authority for local knowledge.
- `00_RUNTIME_GOVERNANCE/queues/authorizations/`: approval evidence; do not delete by filename age.
- `00_RUNTIME_GOVERNANCE/remediation/*`: governed evidence until supersession is proven.

## Findings

### F1 - Evolution Staging Trees Are The Clearest Bloat Candidate

Evidence:

- Found 91 staging/baseline/shadow/integration-staging-like directories.
- `00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent` alone accounts for 78 such directories and about 60,776 KiB.
- Examples include:
  - `00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/single-finding-prebinding-scope-v5-20260820/staging`
  - `00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/single-finding-prebinding-scope-v5-20260820/integration-staging`
  - `00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/external-receipt-adoption-v9-20260820/staging`
  - `00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/external-receipt-adoption-v9-20260820/baseline`
  - `00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/single-finding-prebinding-scope-v6b-20260820/staging`

Classification: `MERGE_CANDIDATE` / `RETIRE_REVIEW_CANDIDATE`.

Reason: many are likely absorbed into Canonical Portable or superseded by later v8/v9/6.0.4 evidence, but they may still contain unique receipts, baselines, or failure evidence.

Safe next step: build a supersession map by evolution family, then mark each directory as `current evidence`, `historical receipt`, or `retire candidate`. Do not delete from this report.

### F2 - Cleanup Evidence Has Duplicate-Looking S2 Session Pairs

Evidence:

- Cleanup dirs found:
  - `00_RUNTIME_GOVERNANCE/cleanup/current-release-residue-s1-20260821`
  - `00_RUNTIME_GOVERNANCE/cleanup/current-release-residue-s2-parent-zones-20260821`
  - `00_RUNTIME_GOVERNANCE/cleanup/current-release-residue-s2-20260821`
  - `00_RUNTIME_GOVERNANCE/cleanup/current-release-p0-apply-20260821`
  - `00_RUNTIME_GOVERNANCE/cleanup/python-cache-directory-apply-20260821`
  - `00_RUNTIME_GOVERNANCE/cleanup/final-two-ds-store-20260821`

Classification: `MERGE_CANDIDATE`.

Reason: the two S2 residue directories appear to carry similar batch filenames. They may be parent-zone versus direct-zone evidence, so this is not a deletion recommendation.

Safe next step: compare session summary IDs and batch plan digests; if one is a generated duplicate with no unique receipt, keep only an index pointer after separate approval.

### F3 - Queue Locks Need Stale-Lock Review, Not Deletion

Evidence:

- Found 44 queue JSON files and 14 queue lock files at `00_RUNTIME_GOVERNANCE/queues`.
- Lock files include:
  - `queue-20260820-v9-live-parity-audit.json.lock`
  - `queue-20260820-v8-live-parity-audit.json.lock`
  - `queue-20260820-v6b-live-parity-audit.json.lock`
  - `queue-20260820-v6b-live-parity-audit-current.json.lock`
  - `queue-20260820-v6b-live-parity-audit-final.json.lock`
  - `queue-20260817-layout-quality-remediate.json.lock`

Classification: `REVIEW_CANDIDATE`.

Reason: lock files may be stale residue, but queue state is governed evidence. Filename alone is insufficient.

Safe next step: inspect each paired queue's state, lease owner, timestamp, and current lineage. Only classify as cleanup after a queue validator confirms no active lease.

### F4 - Generated Skill Packages Mostly Need Lineage Review

Evidence:

- Found 29 `.skill` / `.zip` package files under `输出/Skill包与插件包/generated-skills`.
- Groups with four carrier files:
  - `seedance-prompt`: 20260731 `.skill`/`.zip` and 20260802 `.skill`/`.zip`
  - `kimi-cli-adapter`: 20260802 `.skill`/`.zip` and 20260803 `.skill`/`.zip`
  - `paishu-motion-visual-system`: 20260802 `.skill`/`.zip` and 20260803 `.skill`/`.zip`

Classification: `LINEAGE_REVIEW_CANDIDATE`.

Reason: four files often means two retained versions with two carrier formats, which may comply with the two-version retention rule. Do not delete without proving the current and immediately previous version.

Safe next step: for each generated Skill line, identify current version, immediately previous version, package hash, and whether both `.skill` and `.zip` are required carriers.

### F5 - Active Package Surfaces Look Compliant

Evidence:

- `输出/资产包工作区/Current`: 6 files, about 255,828 KiB.
- `输出/资产包工作区/Mac`: 6 files, about 75,732 KiB.
- `输出/资产包工作区/Win`: 6 files, about 75,756 KiB.
- Retired paths absent:
  - `输出/资产包工作区/colleague`
  - `输出/资产包工作区/colleague-whitelabel`

Classification: `PROTECTED`.

Reason: current state matches the single-version delivery-surface rule. Do not clean active package surfaces except through a replacement package transaction.

Note: `输出/资产包工作区/对比清单/2026-08-13_Current-vs-Colleague-能力比对.md` is outside the three active package surfaces and may be reviewed as a historical comparison note, not as package residue.

### F6 - Output Content Carries Large Versioned Deliverables

Evidence:

- `输出/内容文档`: about 784,208 KiB.
- `输出/PPT与演示`: about 559,144 KiB.
- Visible version lines include:
  - `大健康投资包_权威来源标准化终版_v4`
  - `大健康投资包_AI新业态投资人终版_v5`
  - `article-theme-adapter-upgrade-20260725`
  - `article-theme-adapter-upgrade-20260726-v2`
  - `AI课程重组课件_20260814`
  - `AI课程重组课件_能力增长UI_20260814`

Classification: `VERSION_LINEAGE_REVIEW_CANDIDATE`.

Reason: these are user-facing deliverables, not runtime residue. Some may be superseded by newer versions, but deletion requires exact lineage proof and user-facing retention intent.

Safe next step: run a separate generated-content version lineage audit for `输出/内容文档` and `输出/PPT与演示`.

### F7 - Post-Delivery Proposal Backlog Is Large

Evidence:

- `memory_staging/post-delivery` contains 91 proposal files.
- Samples include:
  - `memory_staging/post-delivery/20260821-025758-189796-Candidate-D-Current-Release-Closure.md`
  - `memory_staging/post-delivery/20260820-230022-622746-CEO-validator-watchdog-fail-closed-repair.md`
  - `memory_staging/post-delivery/20260821-000936-908263-v9-CEO-Queue-三文件-Live-同步与-Current-前闭环.md`
  - `memory_staging/post-delivery/20260811-140634-722960-20260811-asset-package-workspace-rebuild.md`

Classification: `MERGE_CANDIDATE`.

Reason: proposals are mutation-authority-false staging records. They should not be deleted blindly, but the backlog likely contains merged, superseded, or low-value proposals.

Safe next step: classify proposals as `promoted`, `superseded`, `still_pending`, or `reject/low-value`. Keep a compact index before any later pruning.

### F8 - Small Direct Cleanup Candidates Exist

Evidence:

- `.DS_Store` files:
  - `skill_system/.DS_Store`
  - `输出/.DS_Store`
  - `输出/开发原型/.DS_Store`
  - `输出/资产包工作区/.DS_Store`
  - `输出/开发输出/.DS_Store`
  - `skill_system/codex-v5/.DS_Store`
- `__pycache__` dirs:
  - `scripts/__pycache__`
  - `tools/personalize/__pycache__`

Classification: `DELETE_CANDIDATE_AFTER_APPROVAL`.

Reason: these are conventional generated residue, but this report remains read-only and does not authorize deletion.

Safe next step: verify regular file/dir status, protected path status, and current open handles before any deletion plan.

## Candidate Tables

### DELETE_CANDIDATE_AFTER_APPROVAL

| Candidate | Count | Risk | Required Gate |
|---|---:|---|---|
| `.DS_Store` files listed in F8 | 6 | Low | exact-path approval + lstat |
| `__pycache__` dirs listed in F8 | 2 | Low | exact-path approval + lstat |

### MERGE_CANDIDATE

| Candidate | Count | Reason |
|---|---:|---|
| `00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent` staging/baseline-like dirs | 78 | likely absorbed or superseded but evidence-sensitive |
| `00_RUNTIME_GOVERNANCE/cleanup/current-release-residue-s2*` session dirs | 2 | possible duplicate session shape |
| `memory_staging/post-delivery` proposals | 91 | large pending proposal backlog |
| repeated current-state narrative across `.ai_project.md`, `CURRENT_OPERATING_STATE.md`, `CURRENT_RUNTIME.md`, `MANIFEST.md` | not counted | should be summarized by authority role, not deleted |

### REVIEW_CANDIDATE

| Candidate | Count | Reason |
|---|---:|---|
| queue lock files | 14 | may be stale, but queue evidence is governed |
| remediation top-level dirs | 61 | historical/audit evidence requires supersession proof |
| generated Skill package files | 29 | current + previous carrier pairs may be compliant |
| `输出/内容文档` and `输出/PPT与演示` version lines | large | user-facing deliverables require lineage proof |

### PROTECTED

| Candidate | Reason |
|---|---|
| `portable-runtime/` | Canonical Portable authority |
| `输出/资产包工作区/Current`, `Mac`, `Win` | active delivery surfaces and currently single-version compliant |
| `knowledge-retrieval/` | semantic source authority |
| `00_RUNTIME_GOVERNANCE/queues/authorizations` | approval evidence |
| active runtime prompts, routers, role files, manifests, and validators | governed source/control plane |

## Recommended Next Passes

1. `queue-lock-review`: read-only queue validator pass for 14 lock files.
2. `evolution-supersession-map`: group 91 staging-like dirs by family and current acceptance state.
3. `post-delivery-proposal-index`: classify 91 proposals as promoted, superseded, pending, or low-value.
4. `output-version-lineage-audit`: verify generated-content retention in `输出/内容文档` and `输出/PPT与演示`.
5. `exact-low-risk-residue-plan`: prepare exact approval card for the 6 `.DS_Store` files and 2 `__pycache__` dirs only.

## Closeout

This audit found real slimming opportunities, but only the `.DS_Store` and `__pycache__` items are direct low-risk deletion candidates after exact approval. The larger bloat is not junk; it is governed evidence and generated deliverable history. It should be compressed through supersession indexes and lineage maps before any deletion.
