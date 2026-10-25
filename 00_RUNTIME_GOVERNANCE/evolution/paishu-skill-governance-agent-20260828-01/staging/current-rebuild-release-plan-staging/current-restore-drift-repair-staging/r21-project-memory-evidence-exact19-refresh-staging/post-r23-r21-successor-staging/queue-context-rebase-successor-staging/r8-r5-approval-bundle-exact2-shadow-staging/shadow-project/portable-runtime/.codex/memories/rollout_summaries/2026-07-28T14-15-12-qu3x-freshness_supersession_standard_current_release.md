thread_id: 019fa914-609e-7163-85ba-eac3103ac1a3
updated_at: 2026-07-28T14:43:07+00:00
rollout_path: /Users/hinchamtsang/.codex/archived_sessions/rollout-2026-07-28T22-15-12-019fa914-609e-7163-85ba-eac3103ac1a3.jsonl
cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE 

# Freshness/supersession governance was designed, implemented, repaired, and released successfully

Rollout context: In `/Users/hinchamtsang/GPT Codex PAISHU HONE `, the user first proposed minute-level timestamps on long memory, preferences, and rules, then explicitly authorized: “写成规则并落盘”.

## Task 1: Define freshness and supersession policy

Outcome: success

Preference signals:
- The user asked for every long-memory, preference, and rule asset to carry a time suffix so merge/iteration/fusion/cleanup can identify the freshest source -> similar governance work should expose freshness metadata and deterministic merge behavior without requiring repeated clarification.
- The user accepted implementation after the assistant clarified that timestamps must not override authority -> preserve the user’s goal while distinguishing freshness from authority.

Key steps:
- Defined the standard as **PAISHU Freshness And Supersession Standard / PAISHU 时态证据与新鲜度合并标准** rather than relying on filename timestamps alone.
- Specified `created_at`, `updated_at`, `last_verified_at`, `source_hash`, `authority_scope`, `supersedes`, `superseded_by`, and `freshness_status`.
- Added a human-readable `PAISHU_META` tail stamp while retaining structured evidence as the machine authority.
- Established priority: latest explicit user instruction, canonical authority, verified freshness/hash, update time, supersession relation, then manual review.
- Preserved the invariant: Canonical Portable is authoritative; Live is an execution mirror; Current is a derivative. Newer Live content is intake evidence, not automatic overwrite authority.

Reusable knowledge:
- Portable-first, union-first reconciliation is required when Portable/Live memory or runtime assets differ. Never let a newer timestamp alone override Canonical Portable.
- Durable evidence uses `docs/memory/evidence/index.jsonl` plus `docs/memory/invalidations.jsonl`; stale records should be superseded or invalidated, not silently rewritten.

References:
- `docs/governance/paishu-freshness-supersession-standard.md`
- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/memory-reliability-style.md`
- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/memory-evidence-style.md`
- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/global-memory-capture-style.md`

## Task 2: Apply runtime parity repair and rebuild Current package

Outcome: success

Key steps:
- Repaired exact Portable/Live drift, including qiaomu-bento-ppt eval-source placement and missing mirrored skill content.
- Moved `qiaomu-bento-ppt/evals/output/run_fixture.py` to `evals/output_quality/run_fixture.py` so source evaluation code is not confused with generated output residue.
- Rebuilt `Asset package ZIP/Current/PAISHU-Codex-Current.zip`.
- Updated `.ai_project.md`, `docs/CURRENT_OPERATING_STATE.md`, `00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md`, and project evidence/invalidation records.
- Encountered and fixed a release-doc regression where “canonical portable and live” implied co-authority; changed active documentation to “Canonical Portable and its Live execution mirror”.
- Detected a package freshness recursion caused by recording package sidecar hashes inside packaged evidence; removed those sidecar-evidence records and rebuilt from stable source state.

Validation:
- Portable/Live: 296 Codex skills, 187 memory files, 3 custom agents, 11 Agent skills; all controlled diffs empty.
- `audit_project_memory_evidence.py`: 858 evidence records, 659 invalidations, zero errors/warnings/findings.
- `audit_asset_pack_freshness.py --package PAISHU-Codex-Current`: current, checksum/layout clean.
- `verify_colleague_pack_checksum.sh`: ZIP and package hygiene OK.
- `final_release_check.sh --package PAISHU-Codex-Current`: PASS.
- `verify_restored_runtime.sh`: PASS.
- No `__pycache__` or `.pyc` residue remained.

Failures and how to do differently:
- Do not treat an initial focused validation or prior package as final release evidence; any source/evidence/state change requires rebuilding Current and rerunning freshness, checksum, release, and restore gates.
- Active consumer documentation is tested for authority wording; avoid phrases that make Portable and Live appear to be competing authorities.
- Do not embed final package sidecar hashes into the package’s own evidence source, as this creates a self-referential freshness loop.

References:
- `scripts/audit_portable_runtime.py`
- `scripts/build_current_package.py`
- `scripts/audit_asset_pack_freshness.py --package PAISHU-Codex-Current`
- `bash scripts/final_release_check.sh --package PAISHU-Codex-Current`
- `bash scripts/verify_restored_runtime.sh`
- Closeout proposal: `memory_staging/post-delivery/20260728-224241-941687-PAISHU-Codex-Current-rebuild-green.md` (`mutation_authority=false`, `cleanup_targets=0`).
