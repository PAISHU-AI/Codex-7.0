# GPT Codex PAISHU HONE

Read When: At the start of workspace governance, migration, prompt, skill, toolkit, colleague-pack, or delivery-closeout work.
Owner: Project assistant + Rule Governor.
Update Trigger: Core directory roles, runtime paths, migration scope, closeout workflow, or external source locations change.
Validation: Check `.ai_project.md`, `AGENTS.md`, `portable-runtime/MANIFEST.md`, and `docs/operations/post-delivery-automation.md` stay consistent.

## Purpose

This workspace stores PAISHU Codex runtime governance assets:

- the primary root and governed companions of the single Canonical Portable authority domain
- active V6.0 prompt/runtime-rule files
- canonical portable skill runtime under `portable-runtime/.codex/skills/`
- canonical personal custom-Agent runtime under `portable-runtime/.codex/agents/`
- local knowledge retrieval assets
- long-memory and migration documentation
- generated colleague-facing guides and toolkits

## First Files To Open

| File | Use |
|---|---|
| `docs/V6.0_BILINGUAL_USER_MANUAL.md` | Current bilingual user manual for directories, source/runtime rules, restore, packs, and validation. |
| `START_HERE.md` | First entry for using, sharing, packing, restoring, or auditing this workspace. |
| `RESTORE_ON_NEW_MAC.md` | Minimal restore instructions for a new Mac. |
| `docs/CURRENT_OPERATING_STATE.md` | Current-only runtime, release, cleanup, and validation contract. |

## Core Directories

| Path | Role |
|---|---|
| `00_RUNTIME_GOVERNANCE/` | Global runtime governance ledger for prompts, rules, memories, skill sources, installed skills, route indexes, and audits. |
| `portable-runtime/` | Primary root of the sole Canonical Portable authority domain for `.codex/skills`, `.codex/memories`, personal `.codex/agents`, and `.agents/skills`. |
| `OPEN-INSTALLED-CODEX-SKILLS` | Visible shortcut to installed expanded Codex skills at `portable-runtime/.codex/skills/`. |
| `portable-runtime/.codex/skills/` | Persisted canonical single-route skill authority used for migration, validation, and package generation. |
| `portable-runtime/.codex/agents/` | Persisted personal custom-Agent authority; mirrored to `$HOME/.codex/agents/` and kept distinct from Skills and Agent-Skill adapters. |
| `skill_system/codex-v5/` | Active V6.0 prompt/runtime-rule companions in the same Canonical Portable authority domain; the directory name is retained lineage. |
| `knowledge-retrieval/` | Local knowledge retrieval area for FAQ, SOP, people, products, cases, research, policies, technical interfaces, RAG materials, and compiled knowledge skills. |
| `docs/` | Migration, operation, and governance documentation. |
| `scripts/` | Audit, memory, cleanup, and delivery closeout tools. |
| `输出/` | Single generated-output root for current packages, generated documents, PPT/deck outputs, daily-task outputs, visual assets, and legacy retained deliverables. |
| `缓存/` | Single cache and temporary-artifact root for render workspaces, QA intermediates, temporary probes, and build caches. |
| `memory_staging/` | Staged memory notes before or alongside live memory sync. |

## Output And Cache Roots

Current project-bound generated deliverables must land under:

```text
输出/
```

Current project-bound caches, temporary render workspaces, QA intermediates,
probes, and build caches must land under:

```text
缓存/
```

The only retained external Codex-Agent output exit is:

```text
/Users/hinchamtsang/Downloads/Codex-Agent/输出/
```

The retired external `GUANGHE-PAISHU-Output/` root was migrated on 2026-08-21
to:

```text
/Users/hinchamtsang/Downloads/Codex-Agent/输出/历史迁移_GUANGHE-PAISHU-Output_20260821/
```

Do not recreate root-level `output/`, `outputs/`, `tmp/`, `temp`, `previews/`,
or `automation-output-*` exits in this workspace.

## External Large Source

Large source clones are not part of the normal migration plan and should not live inside this workspace.

Current external holding area:

```text
/Users/hinchamtsang/Downloads/GPT-Codex-PAISHU-HONE-external-source/
```

The `codex-paishu` source clone belongs there and should be used only when source-code work resumes.

## Required Closeout

After every completed delivery, run:

```bash
scripts/post_delivery_closeout.sh \
  --title "交付标题" \
  --summary "交付摘要" \
  --deliverable "交付路径" \
  --validation "验证结果" \
  --memory "可复用记忆"
```

This creates a `mutation_authority=false` post-delivery memory proposal under
project staging and emits a read-only residue report. It never writes Canonical
Portable or Live memory and never deletes. A reviewed memory proposal must first
be compiled and promoted through exact A3 into Portable, then mirrored from
Portable to Live through a separate A4. Any cleanup continuation requires a fresh bounded
`paishu-cleaner-agent` SCAN/plan workflow with separate approval, platform
permission, and engine capability.

## Global Governance

Before global remediation, read:

```text
00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md
docs/CURRENT_OPERATING_STATE.md
```

Do not move live installed skills into nested folders unless Codex nested discovery has been tested and approved. Use the compatibility-group indexes under `00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group/` for human navigation.

Professional skills, compatibility-index rows, content execution layers, and knowledge folders are passive by default. Startup bootstrap and the memory/report-only post-delivery closeout are intentional active governance hooks; closeout cannot bypass Cleaner ownership.

Final content production has a knowledge gate: read related local knowledge first, and ask the user to submit source material when no related knowledge exists.

## Validation

Run portable route and runtime audits after refreshing runtime assets:

```bash
node portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs
python3 scripts/audit_portable_runtime.py
bash scripts/final_release_check.sh
```

All current assets use only `PAISHU Source Route`. `Engineering` and `Content / Creative` are lookup-only compatibility groups, not routes. Superseded assets are deleted after replacement validation; rollback archives are not kept.

## Current Full Administrator Package

Current and workspace restore are scoped to code, Skills, custom Agents, Agent Skills and the active runtime prompt. Host `$HOME/.codex/memories` is observe-only: it is not created, copied or overwritten, even when absent. `CURRENT_PACKAGE_RUNTIME.md` remains a package-only read-only note; `memory_restored=false` is not full memory acceptance. Do not redirect the note into the platform’s append interface or propagate project-private facts into global memory.

Current full administrator package name:

```text
PAISHU-Codex-Current
```

Build it with:

`PAISHU_APPROVED_CURRENT_PRESTATE` must point to a JSON object exported unchanged from the approved Queue build task’s `current_pre_hashes`: exactly six absolute Current target paths mapped to raw SHA256 or `missing`. The caller independently validates Queue/plan approval and host/platform permission. Do not generate approval by snapshotting the current surface; the builder compares the approved map before staging and before publication.

```bash
python3 scripts/build_current_package.py --expected-prestate "$PAISHU_APPROVED_CURRENT_PRESTATE"
```

The colleague delivery surfaces are `输出/资产包工作区/Mac/` and `输出/资产包工作区/Win/`. Any colleague rebuild follows its own bounded, authorized workflow; this Current procedure does not build Mac/Win packages.
