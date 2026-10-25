# CBO Round 3 evidence

Status: transaction-local protocol repair complete; fresh CQO review required.

The Logo-to-VI protocol now has one canonical `selection_binding` containing
the selected concept ID, selected artifact ID, same-ID user approval evidence,
artifact checks whose mandatory artifact IDs equal the selected artifact, and
the identity lock. `selection_binding_digest` covers that entire payload.

Canonical serialization is UTF-8 JSON with recursively sorted keys, comma/colon
separators, `ensure_ascii=false`, and no insignificant whitespace, followed by
SHA-256 with a `sha256:` prefix. Both Logo and VI require ordinary deterministic
tooling. Natural-language output cannot prove the digest; unavailable tooling
returns `manual_check` without installing a runtime.

VI recomputes the whole digest, verifies approval concept/artifact IDs, verifies
every mandatory check artifact ID, verifies any present check concept ID, and
rejects substitution. The artifact-switch fixture changes only
`selected_artifact_id`; it fails approval, check, and digest verification without
adding a test-only field.

Final tree hashes:

- `logo-designer`: `22cd98b93165d4b6e910676398603d9505b2c9fdd6c5833a394d97eff20dfe00`
- `vi-system-designer`: `490638b2ec4ca1551c10c4a214568805cb13dedb9758c62fc03a0eba5617cf09`
- unchanged `graphic-design-rules`: `dbfd5bd801586ff697699a7a22f582eed5e4c659daacbf7879d452452f9a31f6`
- aggregate: `32b2158b7c021fd56842adcfd49c1f66b77cb48747e5de2ae705b36f12e8834a`

Focused tests pass 26/26 and deterministic Round 3 contract cases pass 12/12.
The harness is deterministic contract simulation only—not Skill/model behavior,
uplift evidence, fresh-session validation, or independent acceptance.

No Portable, Live, Current, provider, source, project-memory, cleanup, or apply
action occurred. Round 1/2 CQO FAIL evidence was not modified.

