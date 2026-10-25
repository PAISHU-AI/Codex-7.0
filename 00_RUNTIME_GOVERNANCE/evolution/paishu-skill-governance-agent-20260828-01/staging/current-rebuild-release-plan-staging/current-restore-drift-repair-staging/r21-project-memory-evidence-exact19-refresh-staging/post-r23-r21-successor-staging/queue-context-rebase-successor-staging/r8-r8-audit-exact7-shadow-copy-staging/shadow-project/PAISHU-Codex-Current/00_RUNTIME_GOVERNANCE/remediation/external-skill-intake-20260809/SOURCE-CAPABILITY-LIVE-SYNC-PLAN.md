# 88-source Capability Closure: Exact Live Sync Plan

Scope: only the two Portable registry artifacts and the two lookup-only user-skill metadata files below. No other Skill, Agent, memory, source ZIP, Current package, or provider action is in scope.

| Relative target under `yonghu-preferences/` | Live pre-hash | Portable post-hash | Action |
|---|---|---|---|
| `references/paishu-source-capability-registry.json` | `ABSENT` | `3ea086e6b52ac125faec3feb0597a95714061c7ae61bda85a53481f629a50a26` | exact create |
| `references/paishu-source-capability-catalog.md` | `ABSENT` | `7a4503fa55655b8c6a18febab62281f1e774d5414c18c9d2e68053502104c22e` | exact create |
| `user-skills/installed-professional-skills-index.md` | `4dae221c10ec39aef00aac5a9bce8e6440f633067cf4b6cdb30eafbb9eed7106` | `18c6ec56f8a09a8c6b6230827009afa466a7673760e1289530d5453c74ab2a84` | exact replace |
| `user-skills/skill-router-style.md` | `4932a19b6754ec76a879541c4fe8da7e91fedc8292fa02dab158351d250656bd` | `8ff5e3d71bc73955b00661c21104a207efcf2bc03e71670ccb1018779f500ebf` | exact replace |

## Preconditions and Acceptance

1. All four Live preconditions must still match exactly; otherwise stop before writing any file.
2. Run `python3 scripts/validate_source_capability_registry.py` before and after mirror; it must report 88 source records, 50 canonical Skills, 9 explicit-only adapters, and no errors.
3. Every resulting Live hash must equal its listed Portable post-hash.
4. Run Live route validation. This sync creates no active route, provider authorization, login state, Current rebuild, or source-package copy.

<!-- PAISHU_META created_at=2026-08-09T00:00+08:00 updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=project source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
