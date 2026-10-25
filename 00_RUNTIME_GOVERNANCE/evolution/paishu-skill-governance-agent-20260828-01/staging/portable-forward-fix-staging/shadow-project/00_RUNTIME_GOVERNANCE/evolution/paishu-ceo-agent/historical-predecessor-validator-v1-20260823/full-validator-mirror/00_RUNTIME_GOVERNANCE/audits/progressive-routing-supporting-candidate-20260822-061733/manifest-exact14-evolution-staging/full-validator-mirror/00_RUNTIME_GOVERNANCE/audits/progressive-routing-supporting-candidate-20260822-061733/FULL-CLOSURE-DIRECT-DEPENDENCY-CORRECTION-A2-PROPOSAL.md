# Full-Closure Direct-Dependency Correction A2

Status: `waiting_exact_A1`; `mutation_authority=false`.

The sixth dependency target is `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json`.

- Current prehash: `ec41adbd5b7798ed875581ee65c39dae7302ecf1abc6c5544c92f40c42ef4392`
- Candidate posthash: `a05d1348755eeb6f83533c8f105fb447eb6466eb39d2953d450bb50fadc70ada`
- Apply-target digest: `ee7ea9c457f3656a5ce73fa3e6d75877969a21679a80c7024c6160efd561ce6e`
- Six-target dependency-closure digest: `b2fabd794f02253a15d67823068a6eb972ad16f9af95c50733708797e446ebae`
- Plan digest: `cda58ec041a5c1358e3413810e4865b39615a98238ad80d7e8c252dd2477a903`
- JSON proposal SHA-256: `be36168c2598dc14647b820cf18e43418adf8303b28a0f86682b36dc24b00fc1`

The candidate changes only `catalog_sha256` and `capability_registry_sha256` to the already promoted current hashes. Nodes, edges, gate order, `status=shadow`, route, mutation authority and runtime-version dependency are unchanged.

Validation completed without applying the candidate:

- Registry validator: pass; 12 nodes, 11 edges, zero cycles/forbidden/unreachable.
- Focused progressive tests: 8/8 pass.
- Actual canonical validator before correction: 742 tests with exactly one progressive-registry dependency-hash failure.
- Isolated full overlay: 742 tests; the candidate-related failure is cleared. The remaining temporary-fixture error is solely the copied historical Queue's absolute path binding and is not candidate logic.
- Mandatory post-apply gate: rerun the full validator at the real canonical path and require actual all-green before any Live operation.

Unique authorization sentence is contained in the JSON proposal. No sixth-target apply, Live, Manifest, Current, Queue or Skill write occurred.
