# PAISHU Content OS

## Read When

Before invoking, promoting, routing, validating, or packaging the PAISHU Content OS support engine.

## Owner

运行时治理专家吉恩·金 + 项目知识与状态专家蒂亚戈·福特；最终内容仍由已选中的垂直 Skill 负责。

## Status

`PAISHU Content OS` is a formally registered PAISHU-owned governed source asset. Its source registration is [paishu-content-os-asset-registration-v1.json](../../00_RUNTIME_GOVERNANCE/manifests/paishu-content-os-asset-registration-v1.json).

The current source is an explicit-only, support-only `paishu-content-production-engine` candidate under the single `PAISHU Source Route`. It validates `paishu-content-job/v1`, returns `paishu-content-engine-result/v1`, and never selects a vertical or emits the user-visible final.

## Current evidence

- Candidate tree: `sha256:2302889ac6c4564e2818f9c90ac13aba6fd1e5de0fd5dd096a1ffb81d5af999a` (14 files).
- Secure v6 evaluation: baseline 35, candidate 100, gain 65, zero critical failures and zero protected regressions.
- Engine contract tests: 31/31.
- Integration-readiness tests: 12/12 after rebinding the current router target hash.
- The A2 preview and staged targets are read-only and do not grant promotion authority.
- The current Portable/Live audit observes 129/129 memory files with zero diffs; the older candidate packet's 20-diff finding is historical and must be superseded by a fresh candidate audit before any A2 packet.

## Runtime boundary

The candidate is not yet installed in `portable-runtime/.codex/skills/`, is not mirrored to Live, and is not included in a rebuilt Current package. The 12 existing vertical owners remain unchanged. Promotion requires a fresh exact A2 plan when it changes runtime state, current authorization, platform permission, Portable validation, and separately authorized Live/Current work.

## Open gates

The candidate remains promotion-blocked until the official repetition threshold is met, the exact runtime call path is authorized and verified, and a fresh digest-bound A2 authorization is obtained when required. The historical 20-memory-diff finding is no longer observed by the current parity audit, but the candidate packet must be re-bound before it can be used for authorization. No evidence in this document manufactures those gates.

## Validation

Run the candidate validator, the engine test suite, the integration-readiness test suite, `scripts/audit_portable_runtime.py`, `scripts/audit_skill_lifecycle.py`, and the route verifier before any promotion plan is regenerated.

## Update Trigger

Update this record when the candidate tree, owner registry, integration contract, A1/A2 state, or runtime activation boundary changes.
