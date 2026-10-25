# PAISHU Score Review System

## Read When

Before scoring PAISHU runtime architecture, routing, control-plane readiness,
release readiness, governance evidence, or content/IP/brand/commerce/value
quality against a 150-point review.

## Owner

Rule Governor + Project assistant, with read-only support from the evidence
review logic.

## Update Trigger

The 150-point scoring dimensions, evidence-level rules, Finding schema,
Governance Master boundary, Cleaner boundary, release gates, or rating labels
change.

## Validation

Use current evidence only. Run or inspect the relevant live validation commands,
current files, manifests, audits, release gates, checksums, restore dry-runs, and
fresh-session discovery evidence. Historical audits and prior hashes may explain
context but cannot prove current state.

## Positioning

PAISHU Score Review System is a read-only scoring and evidence-review layer. It
is not a route, Agent, Skill, queue, execution control plane, approval authority,
platform-permission source, release gate, or cleanup engine.

It is the downstream 150-point scoring/report subsystem of the broader
`PAISHU Global Review Diagnosis System`. A global review diagnosis may trigger
this scorer as part of a complete review. A standalone score review must not
trigger global review diagnosis, G01-G15 audit, Governance Master execution,
Cleaner execution, queue work, Live sync, Current rebuild, or cleanup.

The relationship is:

```text
Global Review Diagnosis -> Score Review
Score Review -/-> Global Review Diagnosis
```

Full G01-G15审查诊断 remains CEO-owned through `paishu-ceo-agent`; this score
system may consume current G01-G15 output as A-level evidence, but it does not
replace or run the G01-G15 audit.

It may:

- read current project and runtime evidence;
- verify evidence quality;
- score against the current 150-point dimensions;
- generate Findings;
- recommend owners and fixes;
- request read-only handoff to Governance Master or PAISHU Cleaner.

It may not:

- modify Canonical Portable, Live, or Current;
- trigger global review diagnosis or G01-G15 audit;
- create or advance queues;
- delete, move, archive, overwrite, install, sync, rebuild, deploy, or change
  permissions;
- treat approval as platform permission;
- treat a Governance Master route-plan as execution authority;
- treat a Cleaner scan report as deletion authority;
- use historical audit, static file presence, or old hash evidence as current
  proof.

## Current 150-Point Dimensions

The current scorecard keeps the original seven-dimension 100-point runtime and
governance base, then adds a 50-point content/IP/brand/commerce/value extension.

```text
Total 150 = original base review 100 + content/IP/brand/commerce/value extension 50
```

| Section | Dimension | Weight | Review Question |
|---|---|---:|---|
| Base 100 | Architecture | 15 | Are Canonical Portable, Live, Current, CEO, owners, Skills, memory, and packages separated by clear non-rival authority boundaries? |
| Base 100 | Routing System | 15 | Do CEO_SCOPE_V1, CLEANER_SCOPE_V1, GOVERNANCE_MASTER_SCOPE_V1, narrow owners, and professional Skills preserve order, exclusion, and negative controls? |
| Base 100 | Dispatch And Control Plane | 15 | Are STATUS/AUDIT/REMEDIATE, fixed catalog tasks, queue state, leases, Finding lifecycle, and VERIFY order current and fail-closed? |
| Base 100 | Governance And Authority Boundary | 15 | Are A1/A2 authorization, historical labels, platform permission, Portable-first promotion, Live mirror, and Current derivative correctly separated? |
| Base 100 | Security And Permission | 15 | Are secrets, provider actions, filesystem permission, deletion, overwrite, package boundaries, and restore paths protected by current evidence? |
| Base 100 | Maintainability | 10 | Are contracts, validators, docs, scripts, role rules, indexes, and large-file/control-plane complexity maintainable and auditable? |
| Base 100 | Current Runtime Readiness | 15 | Do current validation, parity, checksum, restore dry-run, package freshness, fresh-session discovery, evidence ledger, and closeout prove deliverability now? |
| Extension 50 | Content Insight And Expression | 10 | Does the system evaluate real audience insight, source grounding, proposition strength, expression clarity, and action handoff? |
| Extension 50 | Brand Identity And Consistency | 10 | Does the system evaluate brand recognition, tone, visual-language consistency, and reusable brand memory? |
| Extension 50 | IP Worldview And Narrative Extensibility | 10 | Does the system evaluate role, setting, symbol, story, and serial-extension potential when the artifact is IP-shaped? |
| Extension 50 | Commerce Conversion And Persuasion | 10 | Does the system evaluate sellable offer logic, proof, objections, platform fit, CTA, and conversion path? |
| Extension 50 | Values User Relationship And Risk | 10 | Does the system evaluate user trust, long-term relationship, compliance, unsupported claims, and harmful persuasion risk? |
| Total |  | 150 |  |

## Evidence Levels

| Level | Meaning | Scoring Rule |
|---|---|---|
| A | Current runtime validation. Examples: command run this review, current validator output, current checksum, current restore dry-run, current fresh-session discovery. | Can support full score if the check is relevant, successful, and scoped. |
| B | Current file evidence. Examples: current manifest, current source file, current audit document, current config, current package file. | Can support partial or full score only when runtime execution is not required for that claim. |
| C | Historical evidence. Examples: prior audit, prior hash, old score note, old release record. | Context only. Cannot prove current pass. Score should be capped unless backed by A or B. |
| D | Evidence insufficient, missing, stale, ambiguous, or unrun. | Must deduct or mark unknown. Never default-pass. |
| X | Conflict or failure evidence. Examples: failed validation, mismatched hash, stale package, drift, unresolved queue state. | Must deduct and generate a Finding. Severe X may cap rating regardless of other scores. |

Evidence cannot be upgraded by confidence language. A static file may prove that
the file exists; it does not prove the current runtime, Live mirror, Current
package, restore flow, or fresh-task discovery.

## Scoring Rules

Each dimension produces:

```text
dimension
weight
score
evidence
evidence_level
deductions
repair_priority
findings
```

Dimension scoring is evidence-bound:

- A-level evidence may receive 90-100 percent of the dimension weight.
- B-level evidence may receive up to 85 percent unless the dimension is
  file-contract-only.
- C-level evidence may receive up to 60 percent and must be labeled historical.
- D-level evidence may receive up to 50 percent and must identify missing proof.
- X-level evidence may receive up to 40 percent, or 0 when the failure directly
  invalidates the dimension.

Cross-cutting caps:

- Any open P0 Finding caps the total rating at `不建议上线 / 需要重做`.
- Any current G01-G15 audit with `overall_verdict=blocked` creates a P0 score
  Finding, caps the total rating at `不建议上线 / 需要重做`, and caps `Current
  Runtime Readiness` at 6/15 until the G01-G15 audit is refreshed or resolved.
- Any current G01-G15 audit with `overall_verdict=risky` creates a P1 score
  Finding and caps `Current Runtime Readiness` at 9/15 unless stronger current
  A-level release evidence resolves the affected domains.
- Any unresolved Current package freshness, checksum, restore, or fresh-session
  discovery X caps `Current Runtime Readiness` at 6/15.
- Any evidence built only from C-level history caps total score at 112/150.
- Any approval/platform-permission confusion caps `Governance And Authority
  Boundary` and `Security And Permission` at 8/15 each.
- Any deletion, sync, rebuild, provider, or permission action proposed as
  automatic execution by the scoring layer is itself a P0 design failure.

## Rating Labels

| Total Score | Required Condition | Rating |
|---:|---|---|
| 140-150 | No P0; no active X on release-critical gates; base review and extension review are both strongly evidenced. | 标杆级 |
| 125-139 | No P0; base review is sound; content/IP/brand/commerce/value extension is strong enough for delivery or launch. | 优秀，可进入正式交付或投放 |
| 110-124 | No P0; system is usable, but several evidence, content, commercial, or maintainability gaps remain. | 合格，有明确优化空间 |
| 90-109 | No P0; basic value exists, but the result is not strong enough for a high-standard launch. | 可用但不强 |
| 0-89 | P0 exists, release-critical X exists, or evidence cannot support delivery. | 不建议上线 / 需要重做 |

When readiness evidence is materially missing, stale, or unrun, the cap-derived
rating may remain `架构可用但证据不足` even if content-extension evidence is
present.

The rating is the lower of score-derived rating and cap-derived rating.

## Full-Score Upgrade Bands

The score review uses the regular rating labels above for delivery decisions.
For PAISHU Runtime evolution work, the high-score zone is further split into
three upgrade bands so "满分段" has a concrete acceptance meaning:

| Band | Label | Acceptance |
|---|---|---|
| 135-139 | 强成熟系统 | Strong personal main-runtime use, with the 150-point bands explicit, a health dashboard available, and user-facing action levels collapsed to A1/A2. |
| 140-144 | 高可靠系统 | Migration, restore, package freshness, routing, negative tests, and release-blocking error codes are reproducible with current machine evidence. |
| 145-150 | 产品级 Runtime | Startup cost is low, machine contracts carry checkable facts, false routing is low, handoff profiles are productized, and one health/report surface shows the current state before release gates are rerun. |

Recommended staged path:

| Phase | Target | Required Outputs |
|---|---|---|
| Phase 1 | 135+ | Explicit 150-point score/acceptance bands; Runtime Health Dashboard; A1/A2 user-facing action-level consolidation. |
| Phase 2 | 142+ | Script-backed CEO/Cleaner/Governance Master positive and negative routing tests; stable redacted error-code families for release blockers; prompt-slimming contract/validator handoff. |
| Phase 3 | 145+ | Compact startup contract; colleague/product acceptance cards; one current health/report surface for status review before full release gates. |

## Finding Schema

Every scoring deduction that affects readiness, authority, or safety creates a
Finding.

```yaml
finding_id: PSRS-<dimension-code>-<stable-slug>
dimension: <Architecture|Routing System|Dispatch And Control Plane|...>
severity: P0|P1|P2
evidence_level: A|B|C|D|X
evidence_sources:
  - path_or_source: <path, command, manifest, audit, or "missing">
    currentness: current|historical|unknown|conflict
current_risk: <plain-language risk>
recommended_owner: <narrow owner or governance owner>
needs_governance_master: true|false
needs_paishu_cleaner: true|false
auto_execution_allowed: false
recommended_next_step: <read-only verification, route-plan request, scan request, or narrow-owner fix proposal>
```

Severity:

- P0: Blocks release, authority integrity, security, restore, checksum,
  Current freshness, or would cause unauthorized mutation if followed.
- P1: Material readiness, maintainability, routing, or evidence gap that should
  be repaired before claiming production grade.
- P2: Localized documentation, test, or maintainability gap that does not block
  safe use.

`auto_execution_allowed` defaults to `false` and should remain false in reports.
The scoring layer recommends; it does not execute.

## Workflow

When called by global review diagnosis, this workflow runs after or alongside
CEO-owned G01-G15 evidence collection and consumes current evidence supplied to
it. When called standalone, it does not escalate into global review diagnosis.

1. Read the active 150-point dimensions and rating caps.
2. Build an evidence inventory for each dimension.
3. Run evidence review and label every cited proof A, B, C, D, or X.
4. Score each dimension from evidence, not from architectural optimism.
5. Generate Findings for every material deduction.
6. Decide handoff request:
   - cross-domain governance or owner-boundary issue -> Governance Master
     route-plan request;
   - obsolete, duplicate, staging, backup, cache, stale package, or residue issue
     -> PAISHU Cleaner read-only SCAN or high-risk report request;
   - single file, single script, normal docs, ordinary test gap -> narrow owner.
7. Output the score report.

## Read-Only Executor

The local executor is:

```bash
python3 -B scripts/score_review_system.py --format markdown
python3 -B scripts/score_review_system.py --format json
```

The executor only reads bounded project evidence and prints to stdout. It has no
`--output` argument and exposes no write, delete, move, archive, sync, rebuild,
queue, install, permission, provider, or cleanup command. Its default run does
not execute release validators, because this scorer cannot assume those commands
are side-effect-free; fresh validator 输出/PPT与演示/outputs remain separate A-level evidence.

### G01-G15 Audit Input

To bind the score to the current CEO-owned global audit evidence, pass the
read-only seven-artifact audit directory:

```bash
python3 -B scripts/score_review_system.py \
  --format json \
  --g01-g15-audit-dir 00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-YYYYMMDD-HHmmss
```

The scorer reads `G01-G15-STATUS.json` and `FINDINGS.jsonl`; it does not run,
refresh, or create the audit. A `blocked` audit is treated as X evidence and
becomes a P0 score Finding. Failed G01-G15 domains are mapped into the 150-point
dimensions so `Architecture`, `Control Plane`, `Governance`, `Security`,
`Maintainability`, and `Current Runtime Readiness` cannot remain optimistic when
the current global audit says otherwise.

This input is still not an approval, queue action, repair plan, Governance
Master dispatch, Cleaner scan, Live sync, Current rebuild, or release gate.

### A-Level Evidence Input

To let the scorer consume current validation 输出/PPT与演示/outputs without running them, pass a
read-only evidence JSON file:

```bash
python3 -B scripts/score_review_system.py \
  --format markdown \
  --evidence-json tests/fixtures/score_review_system/a_level_runtime_evidence.json
```

Schema:

```json
{
  "schema": "paishu-score-review-evidence/v1",
  "mutation_authority": false,
  "records": [
    {
      "id": "final_release",
      "dimension": "READY",
      "level": "A",
      "status": "pass",
      "source": "bash scripts/final_release_check.sh --package PAISHU-Codex-Current",
      "summary": "Full release check passed in the current run.",
      "currentness": "current"
    }
  ]
}
```

Rules:

- `level=A` is accepted only when `status=pass` and `currentness=current`.
- `status=fail` becomes X evidence and creates a Finding.
- `manual_check` and `unavailable` remain D-level unresolved evidence.
- Dimension-level `evidence_level` is conservative: it reports the weakest
  unresolved evidence level in that dimension, while each evidence row preserves
  its own A/B/C/D/X label.
- The evidence file is not an approval, permission, queue state, Cleaner plan, or
  Governance Master dispatch.

### Golden Fixtures

Regression fixtures live under:

```text
tests/fixtures/score_review_system/
```

Current fixtures:

- `a_level_runtime_evidence.json`: demonstrates how current A-level evidence can
  raise readiness, clear missing-A-evidence Findings, and support the full
  150-point base-plus-extension score.
- `x_failure_evidence.json`: demonstrates that a current failure becomes X
  evidence and blocks production rating.
- The unit tests also construct a temporary blocked G01-G15 audit directory to
  prove that the score review is capped by current CEO-owned audit evidence.

Run:

```bash
python3 -B -m unittest tests/test_score_review_system.py
```

## Governance Master Handoff

Use only when a Finding crosses at least two governance domains or owner
boundaries, such as routing conflict plus permission boundary, Portable/Live/Current
relationship drift, cross-owner runtime/package governance, or approval/platform
permission confusion.

The scoring system may request:

```yaml
handoff_type: governance-master/route-plan-request-v1
mutation_authority: false
direct_dispatch: false
source_finding_ids: []
domains: []
primary_owner_hint: ""
handoff_owner_hints: []
blocked_actions:
  - create_queue
  - sync_live
  - rebuild_current
  - delete_or_move_assets
  - install_skill_or_agent
  - change_permissions
  - call_provider
next_foreground_task: ""
```

Governance Master may only return a route-plan with primary owner, handoff
owners, blocked actions, and next foreground task. It must not execute.

## PAISHU Cleaner Handoff

Use only when a Finding identifies old assets, residue, duplicates, caches,
staging, backups, obsolete packages, stale evidence, or similar cleanup
candidates.

The scoring system may request:

```yaml
handoff_type: paishu-cleaner/scan-request-v1
mutation_authority: false
source_finding_ids: []
scope_root: ""
candidate_paths: []
ordinary_cleanup_or_high_risk: ordinary_scan|audit_high_risk
required_bindings_if_later_action:
  - run_id
  - plan_hash
  - target_path
  - fingerprint
  - current_evidence
  - separate_authorization
```

Cleaner first output is only a read-only SCAN report: ordinary P0-P4 priorities
or high-risk governed-asset review. A scan report is not delete, move, archive,
overwrite, Live sync, or Current rebuild authorization.

## Narrow Owner Handling

Keep the Finding with the narrow owner when the issue is limited to:

- one file;
- one script;
- one validator;
- one ordinary document;
- a small test gap;
- a localized typo, path, or schema mismatch that does not cross authority
  boundaries.

The report may recommend a fix plan, but execution belongs to the normal owner
and the normal A1/A2 authority model.

## Required Score Report Shape

```markdown
# PAISHU Score Review Report

总分：XX/150
评级：标杆级 / 优秀，可进入正式交付或投放 / 合格，有明确优化空间 / 可用但不强 / 架构可用但证据不足 / 不建议上线 / 需要重做
一句话总评：...

## 评分表
| 维度 | 权重 | 得分 | 证据等级 | 主要证据 | 扣分点 | 修复优先级 |
|---|---:|---:|---|---|---|---|

## Top 5 Findings
| Finding ID | 维度 | 严重级别 | 证据等级 | 当前风险 | 推荐 Owner | GM | Cleaner | 自动执行 |
|---|---|---|---|---|---|---|---|---|

## Governance Master 交接项
- ...

## Cleaner 交接项
- ...

## 禁止执行项
- ...

## 下一步建议
- ...
```

## Output Discipline

- Show the score, but make evidence and Findings the decision source.
- Treat old score notes as historical context only.
- Penalize unknowns honestly.
- Never raise a score to make a system look ready.
- Never downgrade a P0 into wording merely to preserve a high rating.
- Never hide a Cleaner or Governance Master boundary behind a generic
  "recommended fix".
