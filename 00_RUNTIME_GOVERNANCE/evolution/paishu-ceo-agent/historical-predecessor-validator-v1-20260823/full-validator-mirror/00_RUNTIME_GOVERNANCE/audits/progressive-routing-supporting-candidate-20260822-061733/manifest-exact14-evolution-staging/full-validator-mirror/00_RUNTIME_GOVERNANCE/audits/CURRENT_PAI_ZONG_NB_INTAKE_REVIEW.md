# PAI-zong-NB 364-Skill Intake Review

Read When: reviewing the current install, absorption, no-op, knowledge-fusion, or rejection decision for `/Users/hinchamtsang/Desktop/PAI-zong-NB/skills`.

Owner: `paishu-ceo-agent` (`SKILL_FACTORY`) + Rule Governor.

Update Trigger: the source snapshot, Portable authority, 364-row decision ledger, Live parity, or Current release state changes.

Validation: `python3 scripts/validate_pai_zong_nb_full_intake.py --run-tests`, `python3 scripts/validate_pai_zong_nb_technical_skills.py`, `python3 scripts/validate_gpt_image_2_skill_system.py --run-tests`, the normal Portable gates, the exact Live manifest, then Current checksum/restore/freshness/final-release gates.

## Current decision

Status: `complete — A3 Portable promotion, exact A4 Live sync, deterministic Current rebuild, evidence refresh, cleanup, and final release gates are verified`.

- Canonical authority is `portable-runtime/.codex/skills/`; Live is a byte-parity execution mirror.
- The authoritative JSON ledger contains exactly 364 current rows. It uses no supplemental override.
- Row-derived decisions are: `already-installed/no-op=131`, `absorb-into-existing-owner=49`, `fuse-into-governed-knowledge=1`, `installed-owner-authorized=26`, `reject=157`.
- The 49 genuine absorptions are the 19 earlier owner fusions, 25 technical mechanisms, and five manually reviewed rich-source mechanisms.
- Portable, Live, and Current each contain 290 Skills. The exact 14-target Live transaction reached 290/290 parity with zero name/content drift, and the rebuilt Current passed checksum, restore, full-source freshness, and the V5.5 final release gate.
- Active route remains exactly `PAISHU Source Route`. No provider setup, login flow, remote job, alternate still-image engine, daemon, or scheduler was introduced.
- Public redistribution remains a separate manual-review boundary; this transaction authorizes the governed local runtime only.

## Full 364-row authority

- Machine-readable ledger: `CURRENT_PAI_ZONG_NB_INTAKE_LEDGER.json`.
- Deterministic human view: `CURRENT_PAI_ZONG_NB_364_SKILL_DECISIONS.md`.
- Current Portable comparison: source 364, Portable 290, overlap 165, tree-identical 77, tree-divergent 88, source-only 199, Portable-only 125.
- Same-name relation uses normalized whole-tree SHA-256 and retains the `SKILL.md` SHA-256 separately.
- Every row records the source hashes, current relation, nearest and selected owner, qualification rationale, method/command/example/test/trigger delta, value judgment, disposition, exact target, and mutation boundary.
- License or source ownership is recorded but is never used as the decision blocker.

## Runtime changes accepted

Three new owners were promoted Portable-first and remain explicit-only:

| Owner | Bounded responsibility |
|---|---|
| `llm-training-workbench` | Reproducible training, fine-tuning, preference/RL, distributed, checkpoint, and SAE interpretation plans |
| `structured-output-workbench` | Schema, regex, grammar, and type-constrained output contracts and evaluation |
| `vector-retrieval-workbench` | Provider-neutral exact, ANN, and vector-service evaluation |

Each has `allow_implicit_invocation: false`, a local packet validator, six validator unit tests, nine frozen evaluation cases including four risk cases, source attribution, and a retained no-provider-action boundary.

Eight existing technical owners received bounded clean-room references covering 25 mechanisms: `llm-training-workbench`, `structured-output-workbench`, `vector-retrieval-workbench`, `multimodal-architecture-analyst`, `agent-product-delivery-lead`, `cloud-foundation-workbench`, `latency-critical-systems`, and `auto-video-editing`.

Five rich source-only assets were manually reviewed and absorbed without creating competing owners:

| Source | Selected owner |
|---|---|
| `brandkit` | `gpt-image-2-brand-identity-studio` |
| `font-design-prompt-generator` | `gpt-image-2-typography-studio` |
| `imagegen-frontend-mobile` | `gpt-image-2-frontend-mobile` |
| `imagegen-frontend-web` | `gpt-image-2-frontend-web` |
| `taizhang-collage-prompter` | `gpt-image-2-collage-editor` |

The sole still-image execution path remains the registered GPT-Image-2 vertical to `gpt-image-2-visual-engine`. `stable-diffusion-image-generation` and the safety-weakening `obliteratus` remain rejected.

## Evidence and validation

- Full reconsideration freeze: `../evals/pai-zong-nb-full-intake-reconsideration/evaluation-manifest.json` with 25 cases.
- Rich-source review: `../evals/pai-zong-nb-full-intake-reconsideration/manual-rich-source-review.json`.
- Supporting 50-row technical matrix: `CURRENT_PAI_ZONG_NB_ABSORPTION_MATRIX.json`; it is evidence, not an override of the 364-row ledger.
- Technical freeze: `../evals/pai-zong-nb-technical-skill-completion/evaluation-manifest.json` with 44 cases.
- Exact Live plan: `../evals/pai-zong-nb-full-intake-reconsideration/exact-live-sync-plan.json`, original digest `sha256:24a4021b34a4ecd8d4cafcafea3b1bf36bef5d96afab52f7cb412bec025a5c69`.
- Exact Live result: `CURRENT_PAI_ZONG_NB_LIVE_SYNC_MANIFEST.json`, 14/14 verified; three created and eleven replaced.
- Full-ledger validator: 364/364, exact decision and relation counts, unchanged source, nine unit tests.
- Technical validator: 50 matrix rows, 30 technical rows, 18 focused unit tests.
- GPT-Image-2 validator: 207 checks, 21/21 evaluation cases, ten unit tests.
- Source review 290/290; frontmatter 290/290; lifecycle blocking findings 0; execution tiers 290 active and 28 explicit-only; vendor routing 100/100.
- Portable/Live memories are 110/110, custom Agents are 1/1, and Agent-Skill adapters are 11/11 with zero drift.
- Current checksum is governed by `PAISHU-Codex-Current.SHA256.txt`; restore, source/package freshness, safe cleanup (`cleanup_targets=0`), and the full V5.5 release gate pass.
- Python bytecode/cache generation is disabled for the focused validator subprocesses, and no `__pycache__`, `.pyc`, or `.pyo` remains in Portable or Live.

## Frozen source

- Read-only source: `/Users/hinchamtsang/Desktop/PAI-zong-NB/`.
- Normalized source manifest: 1,182 regular files after excluding `.DS_Store`.
- SHA-256: `56b4ef88a35271dcfae145479982136dfcd5b09842ae6f37d69a73b6f2771f63`.
- Source contains 364 Skill directories and 364 `SKILL.md` files and remains unchanged.
- No source mutation, installer, provider command, model download, external API, credential flow, or maintenance scheduler ran.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.
