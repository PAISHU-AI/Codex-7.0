# Prompt Revision 6.0.4 A2 Preflight Status And Audit

Read When: before any attempt to activate Prompt Revision 6.0.4 in Live or
rebuild Current.

Owner: PAISHU CEO control plane + Rule Governor.

Mutation Authority: `false`

## Queue Discovery

- Current catalog: `1.4.0`, 104 tasks, SHA-256
  `8fe9a402be56eb229143df789612a794b925d797217092971f1c4b661ea232fe`.
- Current Portable queue engine SHA-256:
  `6efdd4670d3f970784165b2f46096c7bec3fc800cc594a5dc80e60354e201c3c`.
- The 37 previously existing top-level durable Queue files under
  `00_RUNTIME_GOVERNANCE/queues/` returned stable `QUEUE_INVALID` under the
  current canonical engine. None was reused as executable state.
- The preferred historical global lineage is Queue ID
  `queue-28961c860b713acf23e6efca`. Its latest candidate is
  `queue-20260816-085555-multi-agent-memory-small-iteration-audit-successor.json`,
  `AUDIT / COMPLETE / CLOSEOUT / revision 102`, but it is not executable under
  the current engine and its audit predates the 6.0.4 source changes.
- Queue ID `queue-452cddc6a91a3468dc5ae47a` is the newer layout-quality
  lineage. It is scope-incompatible and its latest Queue is `PARTIAL/CLOSEOUT`.
- Historical approvals and authorizations are stale by Queue revision, engine,
  audit, Finding, target and pre-hash. None may be reused.

The first successor reached a fail-closed canonical Finding mismatch after a
legal AUDIT-to-REMEDIATE continuation. It was cancelled by the current
queue-level termination operation at revision `104`; final state is
`CANCELLED/CLOSEOUT`, with zero leases and zero approvals. It is historical and
non-reusable.

The authorized prerequisite then created exactly one current foreground
successor:

- Queue ID: `queue-16164d40524eaaf19939473d`
- Run ID: `run-20260820-043000-prompt-604-g01-successor`
- Queue revision: `102`
- State/stage: `COMPLETE / CLOSEOUT`
- Current Audit ID: `audit-20260820-043000`
- Artifact-set SHA-256:
  `6afd0b58135cef3ef1743e8a4ab44e51dbdf04fe24050af6e61fbd7c4a190d43`
- Canonical Finding snapshot SHA-256:
  `6d2e06ce04e31836b07b38b96a43a8625809174b206a16885823473f4125adcf`

The strict validator reports 7/7 artifacts, 15 domains, 15 evidence rows, four
canonical open Findings and `launchable`. The canonical set now includes
`G01-LIVE-RUNTIME-PARITY-DRIFT`; this is audit readiness, not release green and
not A2 approval.

## Current Surfaces

| Surface | Current evidence | Classification |
|---|---|---|
| Companion runtime source | `skill_system/codex-v5/codex-prompt-v6.0-runtime.md`, SHA-256 `7feda192de2ca4e2e81792e08c8036983c33d97be7cc5ae1ddeb0f5fca86524e`, Prompt Revision 6.0.4 | canonical companion source; source-ready |
| Companion full prompt | SHA-256 `055ea9792bd1ddd0efb99051e7bcbb9a556e2169d5788f240b238bd1e4553b82` | audit reference; not a Live target |
| Runtime version contract | SHA-256 `f18cffb592430ed6452a6868fd9ea38efa949fd3635fb710d28d250d9452243f` | canonical companion source |
| Live global prompt | `/Users/hinchamtsang/.codex/AGENTS.md`, SHA-256 `2775f3c86a3394424c804c7295bbe35b72c4244076b858205058d4c7d9b8c989`, mode `0644`, 37,714 bytes | exact immediate A2 target candidate; stale |
| Portable Skills | 333 skills; normalized snapshot file count 2,699 | source authority; not this plan's target |
| Live Skills | 333 skills; `paishu-content-file-design` differs | release blocker; separate remediation |
| Portable Agents | 16 definitions; normalized snapshot file count 156 | source authority; not this plan's target |
| Live Agents | 16 definitions; CEO Agent resource drift | release blocker; separate remediation |
| Portable memories | audit count 295 | source authority subject to union-first review |
| Live memories | audit count 272 | release blocker; separate union-first remediation |
| Current prompt sidecar | Prompt Revision 6.0.3, SHA-256 `b21861c7af0a21448b3ae35e42d8faeb54a67a1810595c74a530e124fa92f78a` | stale delivery derivative; rebuild excluded now |
| Current ZIP | SHA-256 `f261d35d42c3de2f014f5e91fbce7c73e5fc1d959665480f4a45eebde05d1eed` | stale; rebuild excluded now |

The package freshness audit is non-green. It reports both Portable-to-package
and project-source-to-package staleness, including the new application-delivery
contracts, Prompt Revision 6.0.4 sources, character composer, content-file
design, CEO Agent and governance evidence. Current must not be rebuilt until
the upstream blockers below have independent current findings and resolution.

## Findings And Classification

### Exact target for the eventual bounded A2 plan

- `F604-LIVE-GLOBAL-AGENTS-DRIFT`: replace exactly
  `/Users/hinchamtsang/.codex/AGENTS.md` from the active runtime source after a
  current Queue/audit binding exists. No other Live path is in this target set.

### Release blockers requiring separate current findings

- `F604-QUEUE-NO-CURRENT-EXECUTABLE-LINEAGE`: all discovered Queue ledgers are
  invalid under the current engine. This is the immediate A1 blocker.
- `F604-CONTENT-FILE-DESIGN-PARITY`: seven reported Portable/Live differences,
  including one Portable-only schema and changed Skill/reference/validator/test
  files. It is unrelated to the prompt copy but blocks full release.
- `F604-DURABLE-MEMORY-PARITY`: Portable and Live memory inventories differ.
  It requires an independent union-first, privacy-whitelisted plan; direct
  overlay is forbidden.
- `F604-CEO-AGENT-PARITY`: current audit reports four CEO Agent resource diffs
  plus two separately governed Live-only compatibility shims. It requires its
  own compatibility-aware finding set.
- `F604-PROJECT-EVIDENCE-14`: project evidence audit has 14 historical
  source-hash mismatches. They are outside the prompt target but must be
  superseded or otherwise resolved before release evidence is green. Exact
  current IDs:
  - `ev.2026-08-02.ui-content-layout-standard.004`
  - `ev.2026-08-10.minimax-voiceover-script.003`
  - `ev.2026-08-10.minimax-pipeline-gate.003`
  - `ev.2026-08-10.current-a2-release-refresh.001`
  - `ev.2026-08-10.current-a2-release-refresh.002`
  - `ev.2026-08-10.current-a2-release-refresh.003`
  - `ev.2026-08-10.current-a2-release-refresh.007`
  - `ev.2026-08-13.knowledge-os-2-governance-closure.005`
  - `ev.2026-08-13.global-release-green-evidence-refresh.002`
  - `ev.2026-08-13.global-release-green-evidence-refresh.009`
  - `ev.2026-08-13.global-release-green-evidence-refresh.010`
  - `ev.2026-08-13.global-release-green-evidence-refresh.012`
  - `ev.2026-08-13.global-release-green-evidence-refresh.013`
  - `ev.2026-08-13.global-release-green-evidence-refresh.014`
- `F604-CURRENT-STALE`: Current contains Prompt Revision 6.0.3 and is stale
  against both Portable and project companion sources. It is a release blocker,
  not permission to rebuild now.

### Isolated from the immediate one-file Live prompt target

The content-file-design, memory, CEO Agent and evidence findings can be isolated
from the one-file Live prompt copy, so they do not require expansion of
`F604-LIVE-GLOBAL-AGENTS-DRIFT`. They cannot be isolated from a Current/full
release claim. The layout-quality Queue lineage and its partial closeout are
also unrelated and must not be reused for this prompt task.

## Audit Lineage Boundary

Latest complete historical seven-artifact audit:
`audit-20260816-085555`, directory
`00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260816-085555`.
Its artifact hashes remain historical evidence only. Prompt 6.0.4, its schemas,
validator, tests and evidence changed after that audit, so it cannot authorize
or prove current remediation.

## Result

`waiting_approval`. The rebound one-target A2 candidate is frozen against
the current Queue, Audit, canonical/focused Finding snapshots, exact source and
target hashes, mode and byte count. It remains `approval_consumable=false` and
no approval packet exists until the user sees and explicitly selects the exact
A2 card. The old plan digest and old user approval are explicitly invalid and
non-reusable because their Queue/Audit/Finding bindings changed.

<!-- PAISHU_META updated_at=2026-08-20T03:40+08:00 last_verified_at=2026-08-20T03:40+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
