# Progressive Validator Project-Root Correction

Status: `waiting_phased_A1_A2`; `mutation_authority=false`.

The validator now supports an explicit `--project-root` that must be absolute, canonical, non-symlink and marker-validated. Portable canonical layout retains its existing no-argument default. Live or staged contexts without an explicit root fail closed with `resolution_status=manual_check`; there is no HOME scan, `/Users` guess or environment fallback.

Required markers:

- `AGENTS.md`
- `00_RUNTIME_GOVERNANCE/state/runtime-version.json`
- `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json`

Exact targets: Portable validator/test followed by the same two Live resources.

- Validator prehash: `82425707e83f782519e7a64d9c77d651bbc5dee735281aee53ab0898361a6a72`
- Validator candidate: `7b3e412d4647a7f8e99da7a087b68213ea6017c57ea49d25b1c4adf4891c0871`
- Tests prehash: `a0e4629fa00bd7dda47b874ced424b8d66099a8538676baf68ff8940f18d908a`
- Tests candidate: `7f7be2ae85167ae5f31151a626a2a7ad648fea12333acd85defe8312f5c19ed5`
- Target-set digest: `ad12a583d05a0d224159a5952708fb12b0d865dbd898726efb90b9f7df087e8c`
- Plan digest: `17221d7f2572feca5539d644fbda7cca771366e1fe0b4434ad9b9fc9941028d0`
- JSON proposal SHA-256: `52a7c7210706286edbac22da06a94aacc041708c0c79ebaa880e0d94c6ec6f85`

Validation: 13/13 focused tests; Live-context explicit-root overlay passes with Shadow 12 nodes/11 edges and zero errors; missing root returns manual_check; syntax passes; secret scan has zero hits.

Required sequence: Portable two-file A1 apply and full validation → Live two-file A2 and explicit-root/fresh-session discovery → separate Manifest A2. No current Runtime, Queue, Portable or Live file was modified by this freeze.
