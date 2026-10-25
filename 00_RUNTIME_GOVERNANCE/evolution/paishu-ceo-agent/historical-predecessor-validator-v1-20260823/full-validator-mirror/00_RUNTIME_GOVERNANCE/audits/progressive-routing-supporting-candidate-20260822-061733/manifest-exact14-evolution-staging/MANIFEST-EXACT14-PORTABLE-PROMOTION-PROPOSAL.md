# Manifest exact-14 Portable promotion proposal

Status: `waiting_rule_governor_approval`; `mutation_authority=false`.

The staging candidate is now fully green: symlink-focused checks, the targeted
57-test regression, 29 focused and negative tests, 771 Portable-only Agent
tests, all routing evals, all Governance Master evals, catalog, internal
registry, progressive Shadow, syntax, and secret scan passed.

The promotion set contains nine exact Portable targets: four no-overwrite
creates and five preimage-bound replacements. The ninth target is the current
`test_queue_e2e.py` candidate required to exercise real exact14 plan and
authorization behavior; it is separate from the two mirror-only path
normalizations, which are explicitly excluded from promotion.

Promotion must be one exclusive transaction with no Queue execution during the
apply window. Any failure restores all five preimages and removes only the four
files created by this transaction. This proposal does not authorize its own
application and grants no Live, Current, Queue, Manifest, provider, deletion,
publication, permission, or runtime-version authority.
