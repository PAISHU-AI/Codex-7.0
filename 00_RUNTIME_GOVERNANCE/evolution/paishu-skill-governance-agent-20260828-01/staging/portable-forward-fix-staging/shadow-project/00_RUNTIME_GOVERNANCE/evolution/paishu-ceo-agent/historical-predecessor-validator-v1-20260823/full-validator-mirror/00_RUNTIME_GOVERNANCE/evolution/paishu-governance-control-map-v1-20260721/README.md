# PAISHU Governance Control Map A2 Candidate

This source package stages `paishu-governance-control-map` before any installation or
runtime mutation. It is explicit-only, support-only, and remains
outside Portable, Live, and Current.

Source matrix rows: 31
Frozen eval: `00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/governance-control-map-frozen-eval-v1.json`

## Validate

```bash
cd 00_RUNTIME_GOVERNANCE/evolution/paishu-governance-control-map-v1-20260721/paishu-governance-control-map
python3 scripts/validate_governance_control_map_system.py validate-candidate
python3 -B -m unittest discover -s tests
```
