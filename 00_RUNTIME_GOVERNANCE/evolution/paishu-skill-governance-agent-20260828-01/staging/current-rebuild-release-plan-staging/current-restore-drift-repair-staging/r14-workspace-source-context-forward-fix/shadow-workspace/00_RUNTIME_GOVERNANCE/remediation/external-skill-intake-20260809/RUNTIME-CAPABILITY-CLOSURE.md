# 88-source Runtime Capability Closure

Read When: Auditing, restoring, or using the reviewed 88-source Skill intake.
Owner: Rule Governor.
Update Trigger: Any source ZIP, capability mapping, canonical target, or source-alias policy changes.
Validation: `python3 scripts/validate_source_capability_registry.py` and exact Portable-to-Live comparison of the listed registry files.

## Decision

The 88 ZIPs are closed as **88 explicit source aliases over 50 canonical Skills**,
not as 88 competing Skill folders. `source:<source_slug>` is a lookup-only syntax:
it resolves only when explicitly named, then enters the normal canonical-Skill
owner/intent/safety gate. Bare source names keep their normal language meaning.

This avoids duplicate trigger scopes while preserving a direct, portable, auditable
path for every reviewed source. It adds no active route and no global source router.

## Portable Deliverables

- `portable-runtime/.codex/skills/yonghu-preferences/references/paishu-source-capability-registry.json`
- `portable-runtime/.codex/skills/yonghu-preferences/references/paishu-source-capability-catalog.md`
- `scripts/validate_source_capability_registry.py`
- Lookup-only routing notes in the Portable `skill-router-style.md` and installed-professional-skills index.

## Acceptance

- Source records: 88/88.
- Canonical destinations: 50/50 discovered by frontmatter name.
- States: 45 `fused_into_canonical_skill`, 34 `covered_by_existing_canonical_skill`, 9 `explicit_only_adapter`.
- Every record carries its individual source ZIP SHA-256, canonical folder, capability digest, evidence paths, alias, and acceptance cases.
- Explicit-only adapters remain unable to auto-login, upload, download, publish, or install tooling.

Current and external providers are outside this closure. Live mirroring remains a
separate exact-target action after Portable verification; Current is not rebuilt.

<!-- PAISHU_META created_at=2026-08-09T00:00+08:00 updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=project source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
