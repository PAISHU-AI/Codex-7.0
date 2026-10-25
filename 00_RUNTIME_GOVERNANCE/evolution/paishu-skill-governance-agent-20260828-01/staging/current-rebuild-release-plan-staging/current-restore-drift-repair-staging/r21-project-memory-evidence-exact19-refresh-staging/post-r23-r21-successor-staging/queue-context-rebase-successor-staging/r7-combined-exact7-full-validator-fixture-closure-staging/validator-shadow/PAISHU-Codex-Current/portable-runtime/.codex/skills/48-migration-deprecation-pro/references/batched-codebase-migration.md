# Batched Codebase Migration

Read When: A migration touches many files, modules, packages, services, schemas, or
consumers and needs reviewable checkpoints.

## Migration Packet

Freeze these fields before the first edit:

```yaml
old_contract: exact behavior or syntax being retired
new_contract: exact replacement and compatibility promise
scope_query: reproducible inventory command or structured query
expected_scope: count plus classified exceptions
transform: codemod/parser/manual rule and version
batch_key: package, dependency layer, feature boundary, or bounded file set
batch_size: chosen for review and test cost, not an arbitrary fixed number
tests: focused checks per batch and full final suite
residual_query: query that should reach the declared terminal state
recovery: stop, revert, forward-fix, or restore procedure per batch
owners: affected code/data/interface owners
```

## Batch Loop

1. Materialize the next batch from the frozen inventory; do not silently add files.
2. Apply one semantic transform. Keep formatter-only changes separate when they obscure
   review.
3. Inspect the diff and classify manual exceptions rather than hiding them.
4. Run focused syntax, type, unit, integration, or contract tests appropriate to the
   changed boundary.
5. Re-run the residual query and record migrated, remaining, excluded, and unexpected
   counts.
6. Stop on unexplained scope growth, semantic drift, test regression, data loss risk, or
   incompatible consumer evidence.
7. Record the checkpoint before starting another batch.

Remote branch, issue, PR, push, merge, or CI actions are optional handoffs. They do not
belong inside the transform loop unless separately authorized.

## Final Gate

- Every original inventory item is migrated or explicitly excepted.
- Newly introduced residuals are zero or justified.
- The full relevant test suite passes in the target toolchain/environment.
- Compatibility behavior was tested across the declared window.
- Data transforms are reconciled and safe to rerun where required.
- Docs, examples, generated code, and consumer guidance match the new contract.
- Old code is removed only after usage evidence permits it.
