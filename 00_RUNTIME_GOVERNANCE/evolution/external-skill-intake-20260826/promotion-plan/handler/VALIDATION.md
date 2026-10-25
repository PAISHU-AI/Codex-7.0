# Promotion handler validation

## Result

`pass / check-only delivered / no real apply`

| Check | Result |
|---|---|
| Handler SHA-256 | `89d56f1915fd9c55d09546b9d34a4451361e56700ad14ee4287b7498c8e0f06d` |
| Plan file SHA-256 | `794cacc4705a49bd7cab3491e930b0fbb4f518924ee19b4d947cf7e321e544a6` |
| Embedded plan SHA-256 | `d21df0ac2b9836d94e44be876a9d069d2e2cbbcaecba5149b5b2f21d431b4372` |
| Target-set SHA-256 | `1827c0fd0adb94b143b9ba2c86638b2a37b58b00a8fc08fa22e72fbde048b49c` |
| Preimages manifest SHA-256 | `76997a384e08978d6a37e68ff31daeaf5cb2bb35d20c26320cd17fe54a90f661` |
| Logical targets | 9: two Skill trees plus seven derived files |
| Default no-write check | `ready`, target count 9 |
| Explicit `--check` | `ready`, target count 9 |
| Temporary-directory tests | 8/8 pass |
| Real apply | not performed |
| Authorization artifact | not created |
| Whiteboard Portable target | remains absent |
| Live / Current | not targeted or touched |

## Tested contracts

1. Check does not create staging or modify target bytes.
2. Plan canonical digest, target-set digest, handler hash, authorization schema, CQO evidence, frozen-preimages manifest, and validation assets fail closed on drift.
3. Apply requires a mode-0600 artifact bound to the current plan file, embedded plan, target set, handler, project root, and dynamic full-plan confirmation token.
4. Staging is on the same filesystem as all targets.
5. Commit covers exactly two trees plus the plan-bound derived-file set.
6. Rollback uses frozen plan-owned preimages, restores the Distillation tree and every derived file, and removes only the newly created Whiteboard tree.
7. Exact plan postgate argv runs with `shell=False`, project cwd, and bound timeouts; nonzero or injected postgate failure restores all preimages.
8. Live and Current sentinels remain byte-identical in every simulated success and failure path.

The project runtime-script validator named by the supporting Skill is not present at `scripts/validate_runtime_script.py`; this is recorded as unavailable rather than passed. Python AST/schema checks and representative behavioral tests passed.
