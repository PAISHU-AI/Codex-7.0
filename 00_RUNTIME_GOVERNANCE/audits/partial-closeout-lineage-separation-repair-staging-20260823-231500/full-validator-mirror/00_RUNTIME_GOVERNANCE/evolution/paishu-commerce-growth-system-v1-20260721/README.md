# PAISHU Commerce Growth System A2 Candidate

This source package stages `paishu-commerce-growth-system` before any installation or
runtime mutation. It is explicit-only, support-only, and remains
outside Portable, Live, and Current.

Source matrix rows: 31
Frozen eval: `00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/commerce-growth-frozen-eval-v1.json`

## Validate

```bash
cd 00_RUNTIME_GOVERNANCE/evolution/paishu-commerce-growth-system-v1-20260721/paishu-commerce-growth-system
python3 scripts/validate_commerce_growth_system.py validate-candidate
python3 -B -m unittest discover -s tests
```
