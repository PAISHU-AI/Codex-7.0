# Canonical CP literal safety

Only four Python string literals change spelling to ASCII hex/Unicode escapes. Full AST and runtime replacement/token tuples remain equal to the source. No renderer, scanner, exclusion, validation or mutation algorithm changes. New code has no retired token UTF-8 spellings and is byte-invariant under the real package scrub. Four focused tests passed, including executing the scrubbed code to reject each retired token and accept PAIHANG.

New CP SHA537113953967155efc9e06555ba3342c378531050e8dff729b028fd6dcd23e4b. Exact hash-only consumers are staged separately and must be Root-reviewed/applied: restore's one workspace guard, final_release's one residue contract pin, and engine's one CURRENT_PROFILE_CONTRACT_SHA256. Engine candidate does not grant handover permission; current Queue/approval metadata consequences remain Root-owned. Package-runtime validator candidate also pins the new byte-invariant CP. No source, Live, engine or Current was applied.

The earlier derived823382 candidate admission is withdrawn. A scrub-corrupted PAIHANG-to-PAIHANG token table must not be published or accepted.
