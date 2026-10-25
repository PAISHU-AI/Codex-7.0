# V5.4 Runtime Upgrade Implementation Plan

## Read When

Only when reviewing the historical V5.4 upgrade plan; V5.5 current-state documents and `runtime-version.json` are authoritative for present work.

## Owner

Rule Governor + Project assistant.

## Update Trigger

Only to correct this historical record or its supersession pointer.

## Validation

Confirm `00_RUNTIME_GOVERNANCE/state/runtime-version.json` and `docs/CURRENT_OPERATING_STATE.md` identify V5.5 as current before reusing any command from this plan.

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Promote the PAISHU runtime from V5.3 to V5.4 with an auditable version contract, minimal visible-role activation, skill execution tiers, and release-gate coverage.

**Architecture:** The portable runtime remains the sole source of truth. V5.4 adds a small machine-readable version manifest and audits it before existing runtime, role, lifecycle, package, and freshness checks. Live runtime and the current package are regenerated only after portable validation passes.

**Tech Stack:** Markdown prompts and user-skills; Python `unittest` and audit scripts; shell release gate; JSON governance manifests.

---

### Task 1: Define the V5.4 contract and prompt filenames

**Files:**
- Create: `00_RUNTIME_GOVERNANCE/state/runtime-version.json`
- Create: `skill_system/codex-v5/codex-prompt-v5.4-runtime.md`
- Create: `skill_system/codex-v5/codex-prompt-v5.4-full.md`
- Modify: `AGENTS.md`, `.ai_project.md`, `README.md`, `START_HERE.md`, `docs/CURRENT_OPERATING_STATE.md`, `portable-runtime/MANIFEST.md`
- Delete after validation: the two V5.3 prompt files

- [ ] Define `runtime_version`, active prompt filenames, portable authority, and required release-contract components in one JSON manifest.
- [ ] Promote the current prompt pair to V5.4 and require the smallest sufficient visible role chain.
- [ ] Update current governance references without rewriting historical evidence.
- [ ] Run the version audit once it exists.

### Task 2: Add version and minimal-role contract audits

**Files:**
- Create: `scripts/audit_runtime_version_contract.py`
- Modify: `scripts/audit_portable_runtime.py`, `scripts/audit_role_activation_contract.py`, `scripts/final_release_check.sh`
- Test: `tests/test_runtime_version_contract.py`

- [ ] Write failing tests for a valid V5.4 manifest and for rejection of V5.3 prompt references.
- [ ] Validate the manifest, exact active prompt files, and all required prompt markers.
- [ ] Make the role audit require the V5.4 minimal-role marker in both prompts.
- [ ] Require the version audit from the final release gate.

### Task 3: Establish skill execution tiers

**Files:**
- Create: `00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json`
- Create: `scripts/audit_skill_execution_tiers.py`
- Test: `tests/test_skill_execution_tiers.py`
- Modify: `scripts/final_release_check.sh`, `docs/governance/skill-execution-tiers.md`

- [ ] Classify every portable skill as `intent-routed`, `foundation`, or `explicit-only`; classify the three unpromoted source skills as `source-only`.
- [ ] Verify active tier names equal the portable frontmatter-name set and that no source-only asset is active.
- [ ] Add tier audit to the final release gate.

### Task 4: Validate, synchronize, and package

**Files:**
- Modify: live `$HOME/.codex/skills` mirror through the project-approved portable-to-live sync
- Regenerate: `PAISHU-Codex-Current/`, `PAISHU-Codex-Current.zip`, checksum, personal/colleague/daily profiles, governance manifests

- [ ] Run the complete unittest suite and all focused audits.
- [ ] Sync portable authority to live runtime only after portable checks pass.
- [ ] Rebuild current and profile packages.
- [ ] Run package-scoped final release verification and closeout.

## Risks and mitigations

| Risk | Mitigation |
|---|---|
| Prompt filename migration leaves stale references | Exact filename audit plus release-gate assertion |
| Live runtime drift | Canonical portable validation before approved rsync and parity audit after |
| Skill tier catalog diverges | Audit compares exact frontmatter-name sets |
| Rebuild leaves obsolete packages | Existing current-only builders and release check enforce replacement hygiene |
