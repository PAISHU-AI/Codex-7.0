# Post-Apply Validation

Status: `portable_applied_verified`

## Transaction

- Plan SHA-256: `46942f5e3875912759ec3bad061298ed4ba15218d0dd0f3d776de301faf34386`
- Target-set SHA-256: `93fb2dee13618430f36e3e0841919d76678cf5f31a9afb19bd734fc0a6c2b32b`
- Apply receipt SHA-256: `afbd253ebe05d48143dbf1bc2e1c845cba49741e10e8fddf79b5e9ab503b948f`
- Result: `applied`, target count `8`, rollback `false`, Live touched `false`, Current touched `false`.
- All eight canonical post-hashes and modes match the frozen plan.
- Transaction temporary residue under the exact target parents: `0`.

## Canonical Skill

- Path: `portable-runtime/.codex/skills/llm-whisperer-pro/`
- Tree SHA-256: `sha256:1689848892b815c28b90c0938cc7a38b1388ea68b03223758b8d0cc06a5d37e2`
- Files: `10` regular files; no symlink or special-file entries.
- Version: `3.1.1`; license: `Proprietary`; execution: explicit-only.

## Focused Gates

- Unit tests: `6/6` passed.
- Strict frontmatter: `336/336`, invalid `0`.
- Execution tiers: active `336`, explicit-only `44`, errors `0`.
- Source review: records `336`, errors `0`.
- Lifecycle: blocker `0`, warning `0`.
- Portable route verification: `ok=true`, Skill names `336`, Custom Agents `16`, missing targets `0`, duplicates `0`.
- Active route: exactly one, `PAISHU Source Route`.

## Full Audit Boundary

The full real-workspace audit completed without validator or routing errors but remains globally
non-green for expected out-of-scope drift:

- Live has `335` Skills while Portable has `336` because `llm-whisperer-pro` and the refreshed
  installed index were intentionally not mirrored in this A1 transaction.
- Existing Portable/Live memory drift remains unchanged.
- Sensitive-name path hits remain report-only; sensitive-content hits are `0`.

No Live sync, fresh-session Live discovery, Current rebuild, provider/network action, cleanup,
distribution, or attachment mutation was performed.
