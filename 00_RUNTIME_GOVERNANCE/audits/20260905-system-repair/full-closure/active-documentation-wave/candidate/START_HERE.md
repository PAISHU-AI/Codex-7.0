# START HERE - GPT Codex PAISHU HONE

Read When: First file to open before using, sharing, packing, restoring, or auditing this workspace.
Owner: Project assistant + Rule Governor.
Update Trigger: Core directory names, restore workflow, runtime mirror counts, or package boundary changes.
Validation: Run `python3 scripts/audit_portable_runtime.py` and check `portable-runtime/MANIFEST.md`.

## What This Is

`GPT Codex PAISHU HONE` is the portable workspace for PAISHU Codex runtime governance, skill sources, installed-runtime mirrors, memories, prompt files, and migration documentation.

## Core Paths

| Path | Use |
|---|---|
| `portable-runtime/` | Primary root of the sole Canonical Portable authority domain for user-managed `.codex/skills`, `.codex/memories`, personal `.codex/agents`, and `.agents/skills`; Codex-managed `.system` stays on the target machine. |
| `OPEN-INSTALLED-CODEX-SKILLS` | Visible shortcut to `portable-runtime/.codex/skills/`, so installed expanded skills can be opened without manually revealing hidden `.codex`. |
| `portable-runtime/.codex/skills/` | Current single-route canonical skill authority; source of migration and future package builds. |
| `portable-runtime/.codex/agents/` | Canonical personal custom-Agent definitions and supporting assets; top-level TOML files create independent Agent tasks. |
| `knowledge-retrieval/` | Local knowledge retrieval area for FAQ, SOP, people, products, cases, research, policies, technical interfaces, RAG materials, and generated knowledge skills. |
| `skill_system/codex-v5/` | Active V6.0 prompt/runtime-rule companion files in the same Canonical Portable authority domain; the directory name is retained lineage, not a second source authority. |
| `00_RUNTIME_GOVERNANCE/` | Manifests, route indexes, audit records, and governance ledger. |
| `docs/` | Migration, operations, governance, and skill decision records. |
| `scripts/` | Audit, memory closeout, and cleanup scripts. |

## Current Runtime Snapshot

| Item | Count |
|---|---:|
| All runtime and canonical portable counts | `00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json` |
| Live/portable parity | `python3 scripts/audit_portable_runtime.py` |

## Start Here For Common Tasks

| Task | Open |
|---|---|
| Read the current bilingual manual | `docs/V6.0_BILINGUAL_USER_MANUAL.md` |
| Restore on a new Mac | `RESTORE_ON_NEW_MAC.md` |
| Dry-run restore on a new Mac | Use the `$HOME`-based command block in `RESTORE_ON_NEW_MAC.md` |
| Verify restored runtime | `bash scripts/verify_restored_runtime.sh` |
| Build the colleague package | `bash scripts/build_colleague_pack.sh` |
| Verify colleague package checksum | `bash scripts/verify_colleague_pack_checksum.sh` |
| Prove package matches canonical portable runtime | `bash scripts/final_release_check.sh --package PAISHU-Codex-Current` |
| Run final release gate | `bash scripts/final_release_check.sh` |
| Ingest local knowledge | `knowledge-retrieval/README.md` and `docs/knowledge/local-knowledge-base-workflow.md` |
| Produce knowledge-grounded content | `docs/knowledge/content-production-knowledge-gate.md` |
| Check whether the portable runtime is fresh | `portable-runtime/MANIFEST.md` |
| Understand migration rules | `docs/migration/portable-runtime-migration.md` |
| Review current operating state | `docs/CURRENT_OPERATING_STATE.md` |
| Continue global governance work | `00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md` |
| Run final audit | `python3 scripts/audit_portable_runtime.py` |
| Report post-delivery residue candidates (read-only) | `python3 scripts/clean_after_delivery.py --include-output-junk` |

## Colleague Package

Current full administrator package name:

```text
PAISHU-Codex-Current
```

Build output:

```text
PAISHU-Codex-Current/
PAISHU-Codex-Current.zip
PAISHU-Codex-Current.SHA256.txt
```

Only the current package is retained. Rebuild it after verified source changes; do not keep previous packages or rollback archives.

## Boundaries

Current and workspace restore are scoped to code, Skills, custom Agents, Agent Skills and the active runtime prompt. Host `$HOME/.codex/memories` is observe-only: it is not created, copied or overwritten, even when absent. `CURRENT_PACKAGE_RUNTIME.md` remains a package-only read-only note; `memory_restored=false` is not full memory acceptance. Do not redirect the note into the platform’s append interface or propagate project-private facts into global memory.

Current rebuilds require the approved exact-six prestate interface documented in `README.md`; a fresh surface snapshot is not approval.

Do not copy secrets, OAuth tokens, API keys, app login state, plugin caches, browser profiles, Codex-managed `.system` skills, or large external source clones into this workspace.

Large source clones belong outside normal migration packs, under:

```text
/Users/hinchamtsang/Downloads/GPT-Codex-PAISHU-HONE-external-source/
```

The live runtime on a target computer must be restored into that computer's home directory. `portable-runtime/` is the primary root of the canonical migration source, not the live execution mirror.

Professional skills, route rows, and knowledge folders are passive by default. The intentional active hooks are the startup user-skill bootstrap and memory/report-only post-delivery closeout. Closeout never deletes; any residue continuation must enter a fresh bounded `paishu-cleaner-agent` SCAN, plan, approval, preflight, platform-permission, and engine-capability flow.

For final Office / Creative content production, read related local knowledge first. If no related local knowledge exists, ask the user to submit source material before writing.
