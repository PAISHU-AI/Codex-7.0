# PAISHU Risk Compliance System A2 Candidate

This source package stages `paishu-risk-compliance-system` before any installation or
runtime mutation. It is explicit-only, support-only, and remains
outside Portable, Live, and Current.

Source matrix rows: 16
Frozen eval: `00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/risk-compliance-frozen-eval-v1.json`

## Validate

```bash
cd 00_RUNTIME_GOVERNANCE/evolution/paishu-risk-compliance-system-v1-20260721/paishu-risk-compliance-system
python3 scripts/validate_risk_compliance_system.py validate-candidate
python3 -B -m unittest discover -s tests
```
