# UALS successor-v1 portability-fix closeout

Status: `complete`.

Root acceptance rejected the earlier completion because the promoted formal
`verify.py` retained candidate-layout sibling dependencies and failed with a
missing `services/evidence/clean-room-spec.json` path. The formal target was not
modified during this continuation and remains the 28-file tree
`b15e034c8bf7c3dc13140515747bf1b9e8c2f22bf677e553da1c0467432c75d2`.

A minimal 29-file candidate changes only `verify.py` and adds
`tests/test_verify_portability.py`. Its tree is
`3260ad14fa6104dea720eb68179ed37f1c414527bc41b4031ec8b482cee19194`.
Original tests pass 49/49, the new regression passes 1/1, the combined suite
passes 50/50, and the exact verifier entrypoint passes from an isolated temporary
formal-service directory with no sibling evidence/candidate/evolution/Portable
directories and no writes.

Fresh independent CQO verdict is `pass`. The new non-applying exact replacement
plan SHA-256 is
`64e023df28fd4eff8046e7a15b6fcc1ba7dfaf6772397be1afc93129fdfabc2d`;
handler SHA-256 is
`b10d8f5180ee98fbaea9a01e85ff6ee38b1d2aa0abb01f9ccebe6c5acbde7d04`.
A frozen rollback preimage matches the current formal 28-file tree.

The exact replacement was applied once under the separately approved plan. The
formal target now contains 29 files and tree
`3260ad14fa6104dea720eb68179ed37f1c414527bc41b4031ec8b482cee19194`.
Direct formal verification, original 49/49, portability 1/1, combined 50/50,
focused 5/5, vectors 76/76, coverage 38/38, security/load/recovery and education
absence all pass. The verifier reports `writes_performed=false` and preserves
the target tree. Rollback was not needed.

Portable, Live and Current pre/post hashes remain identical. Provider, accounts,
permissions, cleanup and attachment were not modified. The project audit remains
non-green only for pre-existing `codex_memories` drift.
