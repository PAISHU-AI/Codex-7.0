# Prompt Slimming Contract — V7 Candidate

## Purpose

Keep only pre-routing safety and orchestration invariants in the hot prompt.
Machine facts belong to `runtime-version.json`, `runtime-manifest.json`, authority
registries and validators. Conditional workflows remain cold.

## Acceptance

- Runtime prompt, fixed user bootstrap and route dependency closure stay inside
  declared byte/context-proxy budgets.
- Every manifest reference resolves through the project/payload overlay.
- Rule IDs have one canonical owner.
- Current routing golden cases remain passing.
- All 26 V7 behavior cases are accounted.
- Missing tools, models, plugins or Skills are never reported as available.
- Candidate validation grants no apply, Live, Current, provider, install, cleanup
  or deletion authority.

## Verification

Run `validate_prompt_slimming_contract.py`, `validate_runtime_manifest.py`, their
tests, runtime routing controls, and the isolated V7 payload validator. Real
fresh-session behavior remains a separate post-apply gate.
