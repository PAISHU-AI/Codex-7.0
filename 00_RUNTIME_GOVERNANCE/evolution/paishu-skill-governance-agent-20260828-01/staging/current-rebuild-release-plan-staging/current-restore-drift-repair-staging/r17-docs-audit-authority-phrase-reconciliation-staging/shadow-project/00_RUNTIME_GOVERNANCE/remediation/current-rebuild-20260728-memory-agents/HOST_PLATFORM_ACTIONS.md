# Host Platform Actions

Generated: 2026-07-28T22:28:27.099128+08:00

Live mirror has already been observed as complete. No additional `$HOME` action is required before final Current rebuild.

Final Current rebuild commands after this evidence snapshot:

```bash
python3 -B scripts/build_current_package.py
python3 -B scripts/audit_asset_pack_freshness.py --package PAISHU-Codex-Current
bash scripts/final_release_check.sh --package PAISHU-Codex-Current
```

Do not edit this run evidence after final rebuild, or Current freshness will become stale again.
