# Post-failure acceptance candidate

Read When: Reviewing or independently validating this isolated candidate.
Owner: CTO implementation under CEO; Root owns trust binding and promotion.
Update Trigger: Candidate interface or fixture tests change.
Validation: Run the open-tests command below and independent Root holdouts.

This candidate implements inspect / accept / validate. Binding SHA supplied independently by Root is the trust entry point. No input script is imported or executed. The attestation is locally reviewed provenance, not cryptographic identity authentication. All native FAILED/PARTIAL records remain unchanged. Acceptance remains accepted_with_residuals.

The binding schema is defined by BINDING_KEYS, ROLES and ATTEST_KEYS in post_failure_acceptance.py. Canonical inventory hashing uses UTF-8 JSON, sorted keys, separators comma/colon, ensure_ascii=False. Each dependency/inventory entry is exactly {path,sha256}. A request fixes one audit-root output path; accept exclusively creates mode 0600. Repeating accept at that path fails. Expired bindings also fail validate, without removing historical receipts. A filesystem write failure removes only its newly created incomplete receipt.

Source freshness coverage is exactly the independently approved source_snapshot inventory. The implementation does not claim to discover every runtime dependency or authenticate an arbitrary Root actor cryptographically. Root must include every relevant source dependency and all six Current files in the trusted binding.

Commands (replace the two Root-supplied values):

```sh
python3 -B candidate/post_failure_acceptance.py inspect --project-root "$PROJECT" --binding "$BINDING" --binding-sha256 "$BINDING_SHA"
python3 -B candidate/post_failure_acceptance.py accept --project-root "$PROJECT" --binding "$BINDING" --binding-sha256 "$BINDING_SHA" --output "$OUTPUT"
python3 -B candidate/post_failure_acceptance.py validate --project-root "$PROJECT" --binding "$BINDING" --binding-sha256 "$BINDING_SHA" --receipt "$OUTPUT"
python3 -B -m unittest discover -s open-tests -v
```

Open tests use synthetic temporary fixtures and never claim a real Root approval. No promotion, Live sync, Current rebuild, Host memory write or source mutation is performed here.
