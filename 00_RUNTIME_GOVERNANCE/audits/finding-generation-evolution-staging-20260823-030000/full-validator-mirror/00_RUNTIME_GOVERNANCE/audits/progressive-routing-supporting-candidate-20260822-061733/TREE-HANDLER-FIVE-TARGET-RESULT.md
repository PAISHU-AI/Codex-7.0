# Tree Handler Five-Target Calibration Result

Status: `passed_waiting_independent_rule_governor`; no promotion performed.

The isolated catalog candidate changes exactly one value: `capability_registry.sha256` from the current registry hash to `e9e78877628029f2284db5674465b598aeed2681a9d0064636db5408cabcf240`. Catalog version remains 1.4.0, task count remains 104, and task definitions, handlers, `task_queue.py`, `runtime-version.json` and global Queue rev111 are unchanged.

Five candidate posthashes:

- Catalog: `e929f115e06faef82971b399d70ce8504c8f47c178a0284637d7749b2d238441`
- Registry: `e9e78877628029f2284db5674465b598aeed2681a9d0064636db5408cabcf240`
- Contract: `edd94191aa350a2ba3a59287eca15447f68fe767168490d452db6fd9a831903d`
- Handler: `0c3c77a0fec7e962aba95a06a0d41b0c9862c474c7f7249b3edfec03b5700fca`
- Tests: `25cec26bb17ec785fb114a77d94d2f2a735c2283ff24a3bb0f5d4648361ad4be`

Staging tree digest: `e60f4f53c572edd0afe2b6d1853cb7fa7e2e3366c1af72167b586c3c65f85da8`.

Validation passed: catalog validator 104 tasks; registry validator 5 capabilities/17 task bindings; 16/16 frozen tests; all held-out gates; syntax; zero secret hits; native no-replace publish and collision rejection.

New Portable-promotion proposal:

- `TREE-HANDLER-RULE-GOVERNOR-PORTABLE-PROMOTION-PROPOSAL.json`
- SHA-256: `74ceb6abba871866e41627a6951a797501ba85d6baadf40c1465012a94ab9585`
- Target-set digest: `88b141b48c0fca088b41013daf7dd758b3dc9e5e7808deb099ee12fa7f911768`
- Plan digest: `9dedeafeadc09894182518006c61e6bd6ce0333e9e7cc9ef3ebb012121208521`

The candidate is stopped at the independent Rule Governor approval boundary. No Portable, Live, Current, real Skill tree or global Queue write occurred.
