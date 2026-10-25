# PAISHU V7 Thin Runtime Candidate

Status: `STAGED_NOT_ACTIVE`

This directory is an isolated, project-local candidate package. It does not
change the active Prompt Revision 6.0.4 runtime, Canonical Portable, Live,
Current, permissions, providers, installed Skills, or any durable control-plane
Queue.

## Frozen Handoff

```text
route_contract=CEO_SCOPE_V1
mode=REMEDIATE
match_reason=cross_layer_runtime_governance_requires_ceo
scope=GLOBAL_CONTROL_PLANE
mutation_authority=false for this staging package
```

## Contents

- `QUEUE-DISCOVERY.md` — compatibility decision for existing Queue evidence.
- `BASELINE-V6.0.4.json` — current hot-path identities, hashes, sizes, and routing
  golden-case summary.
- `RULE-OWNERSHIP-MATRIX.md` — one canonical owner per rule family.
- `BEHAVIOR-ACCEPTANCE-MATRIX.md` — V6.0.4-to-V7 behavior parity gates.
- `V7-CANDIDATE-ARCHITECTURE.md` — target layering and activation boundary.
- `FROZEN-IMPLEMENTATION-PLAN.md` — staged migration sequence and stop gates.
- `candidate/codex-prompt-v7.0-runtime.candidate.md` — non-active thin prompt
  candidate.
- `candidate/runtime-manifest-v7.candidate.json` — non-active machine manifest
  candidate.
- `validate_candidate.py` — read-only validation for this staging package and
  the frozen V6.0.4 source hashes.

## Current Boundary

The next mutation is not authorized. Before any active prompt, runtime-version,
Portable, Live, or Current target changes, a fresh compatible G01-G15 Queue must
bind the exact target set, current pre-hashes, plan digest, Finding IDs, approval,
and independent platform permission where applicable.

Root acceptance also observed concurrent non-terminal rights-selected
Current-release Queue lineages, including a revision that changed during
read-only inspection. The staging package therefore makes no unique-current-
Queue claim; coordinator resolution must precede any prompt-migration Queue.
