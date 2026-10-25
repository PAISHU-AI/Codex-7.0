# Codex managed-memory exact-byte export and restore — support request

**Unsent, deidentified draft.** No private paths, memory or conversation bodies,
account identifiers, credentials, or project files are included. This request
seeks capability documentation; it does not authorize a reset, restore or write.

We need a supported way to compare a Host-managed generated-memory store with an
authorized reference and, where possible, recover exact original bytes. Raw-byte
parity remains unresolved. We do not assume the current UI has an import/export
entrypoint or that generic filesystem writes provide a managed-memory restore.

## Public-source review and its limits

We checked ten public files in the official `openai/codex` repository, pinned to
commit `a5130128697b10022a88e8f5eae6dca77393b4b0`:

- `codex-rs/memories/README.md`
- `codex-rs/app-server-protocol/src/protocol/common.rs`
- `codex-rs/app-server-protocol/src/protocol/v2/memory.rs`
- `codex-rs/memories/write/src/control.rs`
- `codex-rs/memories/write/src/workspace.rs`
- `codex-rs/git-utils/src/baseline.rs`
- `codex-rs/memories/write/src/phase2.rs`
- `codex-rs/memories/write/src/storage.rs`
- `codex-rs/memories/write/src/extensions/prune.rs`
- `codex-rs/memories/write/src/lib.rs`

At this commit, the experimental protocol exposes `memory/status`,
`memory/reset` and `thread/memoryMode/set`. Status reports readiness/count fields
(`v2ConsolidatedThreads`, `v2Ready`), not an atomic byte export. Reset clears
generated memory; it is destructive, not restoration. Memory-mode settings
control use/generation, not original-byte restoration.

The reviewed internal code has phase2 coordination, generation/pruning and a
replaceable Git baseline. These internal mechanisms do not establish a supported
external snapshot barrier or historical restore interface. We did not execute
reset, pruning or baseline-reset functions.

The reviewed sources did not document a consistent managed-memory export or
exact-byte restore contract. This is a bounded documentation finding, not a claim
that such a capability can never exist. The installed Host version was not
confirmed against this commit. Public code alone does not identify which process
or actor caused any local rename, update or disappearance.

[Official memory overview at the pinned commit](https://github.com/openai/codex/blob/a5130128697b10022a88e8f5eae6dca77393b4b0/codex-rs/memories/README.md)

## Observed comparison semantics

One fixed comparison reported **233 output lines**: 19 same-path content
changes, 30 Host-only lines and 184 reference-only lines. This is not a claim of
233 missing files: a directory-only line folds a subtree. Expanding one historical
sample yielded 287 different regular files; that historical count must not be
presented as the current count after dynamic updates.

Timestamp/permission differences are recorded separately from content loss.
Renamed or updated summaries can retain useful knowledge, but are not proof that
an earlier byte version was restored. Exact candidates for seven earlier summary
versions were not found within the checked sources. Neither a stored SHA-256 nor
a surviving original conversation can reconstruct those exact summary bytes by
itself.

## Requested supported capabilities

Please provide the supported API/CLI, applicable Host version, schema, constraints,
authorization requirements and failure behavior for:

1. A read-only, consistent managed-memory export/snapshot across the relevant
   files and database state. Define the selected semantic set, exclusions and
   snapshot barrier; return relative paths, node kinds, byte sizes and SHA-256
   without credentials or hidden conversation payloads.
2. A selected-path restore/reconciliation transaction that preserves exact bytes,
   checks the expected prestate, rejects drift, retains provenance and reports
   actual writes. If unavailable, state that limitation; regenerated summaries
   must not be presented as byte-equivalent originals.
3. A supported historical artifact or retrieval mechanism for previous exact
   generated-summary bytes, if any, and a way to preserve the relationship to
   existing original conversation evidence without rewriting or copying raw
   conversation payloads during reconciliation.

## Verifiable acceptance

- Compare both sides at the same fixed timepoint and over the same explicit
  semantic set. Show a stable pair and complete directory expansion.
- Compare original bytes by relative path, node kind, size and SHA-256; keep
  metadata differences separate. Do not replace raw-byte acceptance with a
  summary, checksum ledger or normalized-text comparison.
- Preserve existing original conversation evidence and provenance. Keep missing
  older bytes unresolved when no exact candidate exists; hashes alone cannot
  recover them.
- Supply a redacted actual transaction receipt and independently reverify the
  result. No private absolute paths, accounts, keys or conversation bodies should
  be sent with this request.

No Host memory or Host database write was performed by this investigation.
The support request remains unsent; raw-byte parity remains false.
