# Lane 1 Skill Drift A2 Receipt - 2026-08-13

Read When: Before evaluating Portable/Live user-skill drift, continuing global-release-green remediation, or rebuilding Current after this lane.
Owner: PAISHU CEO control plane + Host fallback orchestration.
Update Trigger: Either target file changes, runtime audit results change, or a successor plan supersedes `SUCCESSOR-REMEDIATION-FROZEN-PLAN.md`.
Validation: Recompute target hashes, run `python3 -B scripts/audit_portable_runtime.py`, and independently review this receipt before relying on this lane as accepted.

## Bound plan

- Frozen plan: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/SUCCESSOR-REMEDIATION-FROZEN-PLAN.md`
- Frozen plan SHA-256: `0769a28c7c649cfe578784b3475c1ce44383fb468c7e4b9f37d60f702fe6845d`
- Hash report: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/SUCCESSOR-REMEDIATION-CURRENT-HASH-REPORT.md`
- Hash report SHA-256: `72f615037dda55dd37ff4eb9b355f10c219576edcfb7205e51fd129b10b6b98f`
- Independent plan review: `PASS_WITH_NOTES`, no blocking finding.

## Action

Exact A2 Live mirror completed for two user-skill files.

Direction: Canonical Portable -> Live mirror.

Targets:

1. `portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md`
   -> `$HOME/.codex/skills/yonghu-preferences/user-skills/role-host-style.md`
2. `portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md`
   -> `$HOME/.codex/skills/yonghu-preferences/user-skills/routing-core.md`

No Portable runtime asset was changed by this lane. No Current package, memory file, Queue, provider, or cleanup target was changed.

## Pre-hash check

Fresh pre-hash immediately before apply matched the paired hash report:

| Scope | File | Pre SHA-256 |
|---|---|---|
| Portable | `role-host-style.md` | `f7e86e84b6564bf20422662de5d9513ff6b0538fd5ba173e459bbd82dbdb138d` |
| Portable | `routing-core.md` | `dfbc6795887afc043bb45dc34a9097430cf49d6e21054d6b39562df7b29cfb0e` |
| Live | `role-host-style.md` | `1b6073ae802b7cab4e85f0326452393d6f84eec13fe3354a8b7df80e30829f82` |
| Live | `routing-core.md` | `b527f632c5cc11566c6bd0c0999f72966231ee43e74ada2db9505c49374a6b0a` |

## Platform permission

Two exact `cp` commands writing to `$HOME/.codex/skills/yonghu-preferences/user-skills/` were run with platform escalation and succeeded.

## Post-hash check

Post-apply hashes:

| Scope | File | Post SHA-256 |
|---|---|---|
| Portable | `role-host-style.md` | `f7e86e84b6564bf20422662de5d9513ff6b0538fd5ba173e459bbd82dbdb138d` |
| Live | `role-host-style.md` | `f7e86e84b6564bf20422662de5d9513ff6b0538fd5ba173e459bbd82dbdb138d` |
| Portable | `routing-core.md` | `dfbc6795887afc043bb45dc34a9097430cf49d6e21054d6b39562df7b29cfb0e` |
| Live | `routing-core.md` | `dfbc6795887afc043bb45dc34a9097430cf49d6e21054d6b39562df7b29cfb0e` |

Result: Lane 1 direct target parity achieved.

## Runtime audit after Lane 1

`python3 -B scripts/audit_portable_runtime.py` still exits nonzero, but Lane 1's target class is closed:

- `diffs.codex_skills`: `[]`
- `skill_content_parity.ok`: `true`
- `custom_agents.ok`: `true`
- `agent_skills.ok`: `true`
- Remaining blockers:
  - `diffs.codex_memories` is still non-empty.
  - sensitive/cache hits remain.
  - global release is still not green.

## Non-actions

This lane did not:

- modify Canonical Portable;
- modify Live memories;
- rebuild Current;
- delete files;
- clean caches;
- call providers;
- mutate Queue state;
- declare release green.

<!-- PAISHU_META updated_at=2026-08-13T04:03+08:00 last_verified_at=2026-08-13T04:03+08:00 authority_scope=project source_hash=sha256:0769a28c7c649cfe578784b3475c1ce44383fb468c7e4b9f37d60f702fe6845d freshness_status=current supersedes=none -->
