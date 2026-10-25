# Progressive Validator Test-Only Correction

Status: `waiting_exact_A1`; `mutation_authority=false`.

Only `portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_progressive_routing.py` is in scope. Validator logic remains at SHA-256 `7b3e412d4647a7f8e99da7a087b68213ea6017c57ea49d25b1c4adf4891c0871` and is not edited.

- Test prehash: `7f7be2ae85167ae5f31151a626a2a7ad648fea12333acd85defe8312f5c19ed5`
- Candidate posthash: `868fe73ad9c33dbe22edb1a2a259dba669c0b75568f742332d222a13d789e451`
- Apply-target digest: `bb3d20d2d31bb07b92c141a5cd02e636b26831571683e9df2f4987517d30e82f`
- Plan digest: `3752ff45f9859f0d1cb9e37be28f870ee76a4a0f852e4fc424667322a38847f2`
- JSON proposal SHA-256: `18df6d0e8ecbb76e044f066a10535796a5dc29d6fff3157cf856bbc05656f37f`

The missing-root CLI test now copies the validator to a temporary non-Portable location and verifies nonzero `manual_check`; the separate Portable no-argument success test remains. Candidate focused tests pass 13/13.

After apply, actual canonical 13/13, syntax/secret scan and the full Portable-only CEO validator must pass before freezing a new Live two-file A2. No apply or runtime write occurred in this freeze.
