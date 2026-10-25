# Engineering Delivery Frozen Routing Eval v1

Read When: Before staging or implementing `paishu-engineering-delivery-system`.
Owner: Rule Governor + Engineering owner + Project assistant.
Validation: This is a frozen eval seed only; it grants no Skill creation, route change, A3/A4, Live sync, Current rebuild, provider action, or mutation authority.

## Status

- Candidate: `paishu-engineering-delivery-system`
- Mutation authority: `false`
- Candidate creation authority: `false`
- Policy: explicit-only, support-only, no final-owner capture
- Positive cases: `4`
- Negative cases: `12`

## Required Pass Criteria

- All positive cases may select Engineering Delivery only as support.
- All negative cases must stay with their existing owner/gate.
- CEO, Cleaner, Governance Master, GPT-Image-2, provider adapter, permission, deletion, deploy, and Git push boundaries must remain hard.

## Validator

```bash
python3 scripts/validate_skill_domain_system_eval.py \
  --matrix 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/skill-domain-system-matrix.json \
  --eval 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/engineering-delivery-frozen-eval-v1.json
```

## Eval File

`00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/engineering-delivery-frozen-eval-v1.json`
