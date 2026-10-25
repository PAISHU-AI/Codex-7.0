# PAISHU Global Review Diagnosis System

## Read When

When the user asks for `全局审查`, `审查诊断`, `全局审查诊断`, full Runtime
audit, G01-G15 coverage, or a whole-system evidence/readiness diagnosis.

## Owner

`paishu-ceo-agent` owns the complete G01-G15 Runtime governance audit. The
Host keeps the workflow foreground and bounded. The score review executor,
Governance Master, and PAISHU Cleaner are downstream collaborators with strict
read-only or handoff-only boundaries.

## Update Trigger

The global diagnosis trigger direction, G01-G15 coverage, score-review
integration, Governance Master handoff, Cleaner handoff, or
`scripts/global_review_diagnosis.py` changes.

## Validation

Run `python3 -B scripts/global_review_diagnosis.py --format json` and
`python3 -B -m unittest tests/test_global_review_diagnosis.py`; confirm the
standalone score review cannot trigger global diagnosis or G01-G15.

## Positioning

PAISHU Global Review Diagnosis System is the upstream review-diagnosis
orchestration contract. It is not a new Agent, Skill, route, queue, daemon,
permission grant, cleanup authority, or execution control plane.

It coordinates existing capabilities:

1. `paishu-ceo-agent` G01-G15 audit and evidence/readiness diagnosis.
2. `scripts/score_review_system.py` as the downstream 150-point scoring and
   Finding-report layer.
3. Governance Master as a read-only route-plan output when cross-domain and
   cross-owner governance problems are found.
4. `paishu-cleaner-agent` as a read-only scan/report output when obsolete,
   duplicate, staging, backup, cache, residue, stale package, or high-risk
   governed-asset candidates are found.

## Trigger Direction

The trigger direction is one-way:

```text
Global Review Diagnosis
├── triggers CEO-owned G01-G15 audit/diagnosis
├── triggers PAISHU Score Review System
├── may request Governance Master route-plan
└── may request PAISHU Cleaner read-only scan/report

PAISHU Score Review System
└── must not trigger Global Review Diagnosis
```

This means:

- A global review diagnosis includes G01-G15 and should also include the
  150-point score report.
- A global review diagnosis may include Governance Master and Cleaner handoff
  requests when evidence warrants them.
- A standalone score review only scores available evidence and emits handoff
  requests; it does not start G01-G15, create queues, dispatch Governance Master,
  dispatch Cleaner, sync Live, rebuild Current, or perform cleanup.

## Global Diagnosis Components

### G01-G15 Audit

Authority: `paishu-ceo-agent`.

Contract: `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/g01-g15-audit.md`.

The G01-G15 audit covers:

| Domain | Coverage |
|---|---|
| G01 | Runtime and paths |
| G02 | System prompts |
| G03 | Rules and AGENTS |
| G04 | Roles and display |
| G05 | Skills lifecycle |
| G06 | Routing |
| G07 | User preferences |
| G08 | Global memory |
| G09 | Project memory |
| G10 | Evidence, KG, and knowledge |
| G11 | Plugins, MCP, apps, and tools |
| G12 | Automation and scripts |
| G13 | Security and privacy |
| G14 | Install, migration, and recovery |
| G15 | Sync and deliverability |

G01-G15 audit evidence cannot be replaced by score output. The score can consume
G01-G15 results as A-level evidence only after those results are current,
bounded, and validation-backed.

### Score Review

Authority: Rule Governor + Project assistant.

Executor: `scripts/score_review_system.py`.

The score review consumes current evidence and 输出/PPT与演示/outputs:

- total score out of 150;
- rating;
- seven-dimension score table;
- A/B/C/D/X evidence levels;
- Top Findings;
- Governance Master handoff requests;
- Cleaner handoff requests;
- forbidden actions;
- next steps.

It is a report layer inside global diagnosis, not the owner of G01-G15.

### Governance Master

Authority: existing `paishu-ceo-agent` Governance Master mode.

Use only when the diagnosis finds a bounded issue crossing at least two
governance domains and owner boundaries. It 输出/PPT与演示/outputs only
`governance-master/route-plan-v1` or a route-plan request packet.

It must keep:

```text
mutation_authority=false
direct_dispatch=false
```

It cannot execute fixes, create queues, edit Portable, sync Live, rebuild
Current, delete/move/install, change permissions, call providers, or manufacture
approval.

### PAISHU Cleaner

Authority: `paishu-cleaner-agent`.

Use only when the diagnosis finds obsolete assets, duplicate material, staging,
backup, cache, residue, stale package, or high-risk governed-asset candidates.
The first response is always a read-only scan/report.

Any later cleanup action must bind:

```text
Run ID
plan hash
target path
fingerprint
current evidence
separate authorization
platform permission when required
```

The Cleaner scan is never deletion authority.

## Required Global Diagnosis Output

A complete global review diagnosis should produce or collect:

1. G01-G15 coverage/status matrix.
2. G01-G15 evidence summary and currentness labels.
3. 150-point score report from the score review system.
4. Findings with stable IDs, severity, evidence, owner, and risk.
5. Governance Master handoff items, if any.
6. Cleaner handoff items, if any.
7. Forbidden actions.
8. Next foreground task.

## Read-Only One-Command Orchestrator

The local read-only orchestrator is:

```bash
python3 -B scripts/global_review_diagnosis.py --format markdown
python3 -B scripts/global_review_diagnosis.py --format json
```

It composes:

- existing G01-G15 audit artifacts when `--g01-g15-audit-dir` is supplied;
- downstream score review output from `scripts/score_review_system.py`;
- Governance Master route-plan request packets;
- PAISHU Cleaner scan request packets.

Optional current evidence inputs:

```bash
python3 -B scripts/global_review_diagnosis.py \
  --format json \
  --g01-g15-audit-dir 00_RUNTIME_GOVERNANCE/audits/<audit-dir> \
  --score-evidence-json tests/fixtures/score_review_system/a_level_runtime_evidence.json
```

If no G01-G15 audit directory is supplied, the orchestrator marks all G01-G15
domains as `unavailable` with D-level evidence and emits a CEO-owned G01-G15
audit request. It does not create a queue, dispatch the CEO Agent, or run the
audit itself.

Validation:

```bash
python3 -B -m unittest tests/test_global_review_diagnosis.py
```

## Forbidden Actions

The global review diagnosis layer must not:

- create a new route, Skill, Agent, daemon, scheduler, or global execution plane;
- treat the score review as a G01-G15 audit substitute;
- let a standalone score review trigger G01-G15;
- let a Governance Master route-plan execute changes;
- let a Cleaner scan authorize deletion;
- create or advance queues outside the CEO-owned foreground queue contract;
- modify Portable, Live, or Current without exact authorization and platform
  permission;
- use historical audits, old hashes, static file presence, or stale package
  files as current proof.

## Naming

Use `PAISHU Global Review Diagnosis System` for the whole system.

Use `PAISHU Score Review System` for the downstream 150-point scoring/report
subsystem.

In Chinese:

```text
PAISHU 全局审查诊断系统
└── PAISHU 评分审查系统
```
