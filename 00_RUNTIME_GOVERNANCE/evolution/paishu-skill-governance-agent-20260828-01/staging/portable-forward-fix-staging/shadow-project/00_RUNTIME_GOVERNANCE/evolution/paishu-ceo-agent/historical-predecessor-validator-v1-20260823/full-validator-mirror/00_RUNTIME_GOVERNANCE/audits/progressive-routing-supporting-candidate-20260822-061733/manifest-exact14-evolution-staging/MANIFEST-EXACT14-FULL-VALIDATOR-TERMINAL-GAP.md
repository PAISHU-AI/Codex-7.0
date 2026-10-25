# Manifest exact-14 full-validator terminal gap

The one authorized complete validator run reached a terminal result in 137.924
seconds. It did not time out, but returned exit 1. Catalog structure, G01-G15,
the five internal capabilities, all 35 routing evals, and all eight Governance
Master evals passed. The 767-test suite ended with one failure and ten errors.

The terminal evidence confirms two candidate issues: the Queue-bound exact-14
wrapper is rejected when E2E uses a temporary project outside the Agent tree,
and an existing preflight-registry regression still expects the stable
`project-writer-manifests` profile. It also confirms a relocated-mirror fixture
issue: copied historical Queues retain absolute path bindings and cannot be
treated as portable test fixtures. Because the validator stores only a bounded
failure tail, all ten error identities are not available from this run.

This is a hard evaluation stop. No promotion proposal was created, and the full
validator was not rerun. A future transaction must first freeze a narrow
correction plus a structured failing-test diagnostic, preserve historical Queue
bytes, and then perform one new bounded complete validation.
