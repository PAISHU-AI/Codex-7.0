# Logo to VI handoff

Emit `logo-to-vi-handoff/v1` only after the user explicitly approves one actual
artifact and required application checks have results.

```json
{
  "schema": "logo-to-vi-handoff/v1",
  "from_owner": "paishu-cbo-agent/logo-designer",
  "to_skill": "vi-system-designer",
  "brand_name": "approved controlled text",
  "selection_binding": {
    "selected_concept_id": "stable concept ID",
    "selected_artifact_id": "stable returned artifact ID",
    "user_approval": {
      "status": "approved",
      "selected_concept_id": "same stable concept ID",
      "selected_artifact_id": "same stable returned artifact ID",
      "evidence_ref": "non-secret approval reference"
    },
    "artifact_checks": [
      {
        "check_id": "stable check ID",
        "artifact_id": "same stable returned artifact ID",
        "concept_id": "same stable concept ID when this field is present",
        "context": "small-size, monochrome, embroidery, signage, or brief-specific use",
        "result": "pass|needs_work|manual_check",
        "evidence_ref": "artifact evidence reference"
      }
    ],
    "identity_lock": {
      "controlled_spelling": [],
      "must_preserve": [],
      "allowed_variation": [],
      "forbidden_changes": []
    }
  },
  "selection_binding_digest": "sha256 of canonical selection_binding JSON",
  "unresolved_checks": [],
  "mutation_authority": false
}
```

## Canonical serialization

Serialize the entire `selection_binding` value as UTF-8 JSON with keys sorted at
every object level, separators exactly comma and colon, `ensure_ascii=false`, and
no insignificant whitespace. Compute SHA-256 over those exact UTF-8 bytes and
prefix the lowercase hexadecimal digest with `sha256:`. Do not hash a subset,
pretty-printed JSON, a file path, or an identity-lock-only projection.

Use an ordinary available deterministic JSON-and-SHA-256 surface and retain its
receipt. Natural-language output is not proof of the digest. If no deterministic
hashing surface is available for the real binding, return `manual_check`; do not
guess or claim a verified digest and do not install a new runtime.

Reject the handoff when either selected ID is absent; approval is not `approved`;
approval IDs differ from the selected IDs; any check lacks `artifact_id` or its
artifact ID differs; a present check `concept_id` differs; evidence is absent;
or the whole binding digest cannot be reproduced. `vi-system-designer` must
recompute and verify the entire binding before compiling the final VI system and
must not silently replace the selected concept or artifact.
