# Manifest exact-14 narrow correction proposal

The targeted 57-test reproduction identified the complete terminal set: one
stable-profile expectation failure, two candidate Queue/E2E defects, and eight
relocation-only mirror fixture errors. There is no unrelated baseline failure.

The recommended correction preserves the stable
`project-writer-manifests` profile identifier and puts exact14-specific checks
behind the manifest handler. The wrapper is confined to the Queue-bound Agent
root; generator and all fourteen mutable targets remain independently confined
to the project root. The two full remediation E2E flows receive real private,
current-Queue-bound exact14 fixtures rather than bypasses or mocks.

Mirror normalization is evaluation-only. It may adjust only copied test fixture
path bindings after exact source-hash verification. It cannot alter Canonical
tests, historical Queue bytes, task state, assertions, expected outcomes,
hashes, approvals, or the two candidate-defect E2E cases.

This proposal grants no mutation authority. A new approval may authorize only
the five staging correction targets, two mirror-only normalization derivatives,
the targeted 57-test gate, and one fresh 180-second full validator run. Portable
promotion remains a later, separately hash-bound Rule Governor decision.
