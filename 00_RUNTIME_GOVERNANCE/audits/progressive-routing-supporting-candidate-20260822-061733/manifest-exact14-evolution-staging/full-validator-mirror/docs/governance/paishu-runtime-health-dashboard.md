# PAISHU Runtime Health Dashboard

## Read When

Before checking the current PAISHU runtime status, scoring the system, deciding
whether release evidence is current, or preparing a Current/Portable/Live
handoff.

## Owner

Rule Governor + Project assistant + Runtime Agent Expert.

## Update Trigger

The health dashboard fields, parity surfaces, package evidence, queue summary,
or release-gate boundary changes.

## Validation

Run:

```bash
python3 -B scripts/paishu_runtime_health.py --format json
python3 -B -m unittest tests/test_paishu_runtime_health.py
```

## Purpose

`scripts/paishu_runtime_health.py` is a read-only dashboard for the active
PAISHU Runtime. It gives one compact view of:

- runtime version and authority domain;
- Portable/Live parity for Codex Skills, memories, custom Agents, and Agent
  Skills;
- Current package directory, ZIP, and checksum status;
- latest observed Queue file and state;
- checks that are intentionally not run by the dashboard.

## Boundary

The dashboard has:

```text
mutation_authority=false
direct_dispatch=false
```

It must not:

- create or advance a Queue;
- synchronize Live;
- rebuild Current;
- delete, move, archive, overwrite, or clean files;
- change permissions;
- call providers or connectors;
- claim package freshness, restore readiness, fresh-session discovery, or full
  release gate success unless those validators were run separately and supplied
  as evidence.

`checksum_status=PASS` only proves the local ZIP matches
`PAISHU-Codex-Current.SHA256.txt`. It does not prove freshness, restore,
fresh-session discovery, or full release.

## Acceptance Use

For Phase 1 full-score upgrade work, the dashboard is complete when:

- it prints the active V6.0 runtime version;
- it reports all four parity surfaces;
- it reports Current package checksum status;
- it reports Queue observation without advancing that Queue;
- it lists formal validators as `not_run_by_design`;
- its unit tests pass.

For release acceptance, use the dashboard only as a preflight summary. The
actual release acceptance still requires the governed validators and release
gates.
