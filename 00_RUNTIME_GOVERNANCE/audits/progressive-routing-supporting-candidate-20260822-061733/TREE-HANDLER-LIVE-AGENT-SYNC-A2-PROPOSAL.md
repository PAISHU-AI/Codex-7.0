# Tree Handler Live Agent Resource Sync A2

Status: `waiting_HOME_platform_permission`; `mutation_authority=false`.

Portable is green: 742/742 unit tests, 35/35 evals, 8/8 Governance Master evals, zero warnings/errors. The exact Portable/Live diff relevant to this closure is 11 Agent resource files:

- Two replacements: executable catalog and internal capability registry.
- Nine no-overwrite creates: progressive Registry, three schemas, progressive validator/test, tree-promotion contract/handler/test.

Target-set digest: `21cb2ec951c003c04f24abb83c6ea31894fe9a5104eb2fc2798f8c3dd5d68bee`  
Plan digest: `81270180c9e4aa0dbb215a2566466f212d31d3da4df9e6662a7b2f30f41a63a1`  
JSON proposal SHA-256: `990654a3fe5c5695d46df9e5a49e1de8a3a2dfb4a234bd6e418962ea8b348bf2`

Excluded and untouched: Live `scripts/__pycache__`, `tests/__pycache__`, root-level `task_queue.py`, root-level `test_queue_e2e.py`, every other Agent/Runtime/Memory/Skill target and Current.

Apply requires separate HOME permission. It prevalidates all 11 targets, atomically replaces two existing files, creates nine files no-overwrite, fsyncs, and requires exact posthash parity. Transaction failure may restore the two captured preimages and remove only the nine files created by that transaction; it grants no unrelated deletion authority.

Post-sync gates: 11-file parity; default Live+Portable CEO validator green with `live_parity=true` and `live_resource_parity=true`; Live Registry remains `shadow` with zero graph errors; fresh session discovers the updated Agent handler/registry; production routing behavior remains unchanged; `runtime-version.json` and global Queue remain unchanged.

Manifest refresh is not included. `custom-agents-live.json`, `custom-agents-portable.json`, `runtime-governance-manifest.json` and related governed evidence require a later separately prehashed A2.

The unique authorization sentence is stored in the JSON proposal. No Live write or platform-permission request occurred.
