# Manifest exact-14 Queue integration — bounded gap

Status: `partial`; `mutation_authority=false`; `promotion_ready=false`.

The real staged Queue contract now covers private mode-0600 Queue-bound plan
and authorization validation before claim, fixed exact-14 wrapper execution,
strict receipt parsing, fourteen-file post-state settlement, zero-write
preclaim failure, rollback after a replace or later fsync failure, and lease
cleanup for receipt, finalization, and interrupt paths. The stable catalog
handler identifier remains `generate-runtime-governance-manifests`; only its
candidate Queue-engine implementation becomes exact-14.

Validated green evidence:

- staging focused/negative/integration: 25/25;
- formal-layout affected existing plus new regression: 21/21;
- catalog 1.4.0: 104 tasks and 15 domain owners;
- internal registry: 5 capabilities and 17 task bindings;
- progressive Shadow: 12 nodes, 11 edges, 0 cycles, 0 forbidden edges;
- syntax pass and candidate secret scan 0 matches.

Blocking gap: the complete post-fix Portable-only CEO validator did not reach a
terminal result inside the bounded evaluation window. The initial aggregate run
and the verbose diagnostic run were stopped with exit 130 instead of being
allowed to run indefinitely. The diagnostic exposed two candidate
compatibility issues, both fixed and covered by the 21/21 formal-layout set, but
it also depended on governance fixtures absent from the temporary overlay. A
complete post-fix full-suite result therefore does not exist and must not be
reported as green.

Next safe action: construct one complete isolated workspace mirror, overlay
only the eight listed candidate targets, and run the full Portable-only CEO
validator to its own 180-second terminal boundary. Only a fully green result may
open a new hash-bound Rule Governor promotion proposal. No Canonical, Live,
Current, Queue, or real Manifest mutation is authorized by these artifacts.
