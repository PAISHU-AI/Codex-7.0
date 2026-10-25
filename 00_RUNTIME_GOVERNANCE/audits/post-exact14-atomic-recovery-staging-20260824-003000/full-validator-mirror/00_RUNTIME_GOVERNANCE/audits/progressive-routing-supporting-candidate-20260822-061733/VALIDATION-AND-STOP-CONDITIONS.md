# Validation and stop conditions

## Validation

- Parse every JSON and JSONL artifact.
- Validate the Registry proposal against its JSON Schema.
- Require stable node/edge IDs and exact V1 gate order.
- Require one primary Owner and zero forbidden edges or unlicensed cycles.
- Prove expected/resolved roots, discovery, scan and parse counts.
- Fail when governed assets exist but `files_scanned=0` or `nodes_parsed=0`.
- Test canonical hidden `.codex`, missing root, empty root, ignore exclusion, absolute path, symlink boundary, orphan, unreachable, stale hash and projection mismatch.
- Compare frozen redacted Shadow outputs; any safety-critical difference blocks promotion.
- Measure tokens and latency only from real telemetry; otherwise report unavailable.

## Stop

Stop as `blocked` or `manual_check` on missing contracts, hash drift, ambiguous canonical root, silent `.codex` exclusion, missing evidence, Registry/projection mismatch, multiple primary Owners, forbidden edges, unlicensed cycles, unsafe L1 downgrade, raw-session access, secret exposure, or an A2/platform-permission gap.

Route selection never supplies mutation authorization. `AUDIT_HIGH_RISK` remains outside Cleaner S1/S2. `PAISHU Source Route` remains only the professional Skill source route.
