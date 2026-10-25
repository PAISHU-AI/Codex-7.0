# Catalog-Drift Settled Mutation Recovery v1

Status: `WAITING_APPROVAL`. The candidate is frozen and shadow-passed. No Canonical Portable, Live, Current, memory, provider, cleanup, or Queue mutation occurred.

The baseline rejects the real rev177 successor because it contains two `runtime_mutation=true` receipts. The candidate admits only the successful lease-free fixed manifest refresh and the successful lease-free A4 G15 Current slice bound to the exact six Chinese Current targets with complete typed SHA-256 verification. Every other runtime mutation remains rejected.

The candidate also keeps the historical engine digest private to read-only catalog-drift source validation. It does not expose a compatibility override to ordinary validation or any mutable entrypoint. A marker-bound terminal predecessor is checked through its existing terminal marker and preserved successful-result hashes rather than reinterpreted under the successor policy.

The R3 external rejection `FIELD_SET_INVALID: source ledger history 0 field set is invalid` invalidated the prior waiting hashes. R4 now writes the complete structured `{from,to,actor,at,evidence_hash}` lineage. The project-level promoter `prepare` and `inspect` gates both pass; prepare creates no approval or receipt and performs no Portable mutation, while inspect confirms Portable-only scope and zero mutation. Tampered structured history is rejected as `WAITING_LEDGER_INVALID`, and a non-Portable promotion bundle is rejected as `BUNDLE_SCOPE_INVALID`.

Validation passed: frozen candidate 21/21; canonical postimage tests 9/9; full integration-staging Queue regression with candidate engine 305/305; real rev177 read-only termination bindings pass; 10/10 negative and 7/7 held-out controls reject. Current R4 candidate hash is `sha256:e72ada2cb12bb928fec1d7c70f198daa126e052a6392c7d43d826bb0a6edc2e4`; Agent waiting bundle hash is `sha256:7032fe25dbe07142eecaed06275348ca3b4686ede019af4a69689108c136cb5c`; external Rule-Governor bundle body hash is `sha256:a6aca0a8882926c6f6ad71ffbdea4e2b69d05013e68132a6f831d05c74fc0cd3`.

Promotion remains a separate Rule-Governor transaction. The candidate must not self-approve, self-promote, mirror Live, rebuild Current, or modify the old Queue.
