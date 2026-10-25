# Exact-14 Manifest Transaction Evolution

Status: `blocked_before_portable_promotion`; `mutation_authority=false`.

The isolated wrapper, contract, tests and catalog-overlay design are complete:

- Staging tree digest: `3d9094b487e6b867679ec8dde84725b660b47c49b3212a4336173ee063d690b2`
- Staging target-set digest: `efe1aeaf5ac77f2520519ef1d9850667ff474ebc803da27157fd45eece840f86`
- Plan digest: `b433ed6452d4466cc817827e44030868570788fcf45c4837439727a3d54ea366`
- JSON proposal SHA-256: `3fe2a4428e1d7a1f379499ef107194c75f9646a4a63573465dc41f34a6faa508`

Validation: 9/9 focused tests, actual generator redirected to temporary OUT produces exactly 14 outputs, zero extras, no legacy path, syntax pass, secret hits zero, injected replace failure restores all touched preimages.

The wrapper never runs the original generator against the real governance root. `installed-by-route` appearance fails closed and is never deleted. Real publish is exact-14, per-file atomic/fsynced, with complete preimage rollback.

Portable promotion is intentionally blocked: current `task_queue.py` maps the catalog handler directly to the original project generator. A catalog overlay by itself cannot provide the wrapper plan/authorization argv or settle its exact14 receipt. A separate isolated integration candidate is required for `task_queue.py`, catalog, internal capability registry and progressive Registry; task count, dependency graph and approval thresholds must remain unchanged.

No Canonical Portable, Live, Current, Queue, Manifest, Memory or Skill file was modified.
