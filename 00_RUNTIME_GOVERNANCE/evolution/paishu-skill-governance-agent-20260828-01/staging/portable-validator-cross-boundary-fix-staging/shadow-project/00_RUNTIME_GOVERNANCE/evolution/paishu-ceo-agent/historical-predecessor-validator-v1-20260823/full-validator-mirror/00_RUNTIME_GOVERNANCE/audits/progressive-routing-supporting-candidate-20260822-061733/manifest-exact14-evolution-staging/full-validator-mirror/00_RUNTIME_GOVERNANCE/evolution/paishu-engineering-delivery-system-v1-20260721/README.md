# PAISHU Engineering Delivery System A2 Candidate

Read When: Before reviewing, validating, staging, promoting, or packaging the PAISHU Engineering Delivery System candidate.

Owner: Rule Governor + Project assistant + Engineering owner.

Status: A2 staged candidate only. No Portable promotion, Live sync, Current rebuild, provider action, permission change, queue creation, deletion, or Skill merge is authorized by this package.

## Purpose

`paishu-engineering-delivery-system` is a proposed explicit-only, support-only
domain system for cross-domain engineering delivery. It coordinates existing
engineering Skills across frontend, backend, API, database, desktop, testing,
debugging, performance, DevOps, architecture, product delivery, and release
planning without replacing the selected final owner.

It exists to produce bounded support packets for complex engineering tasks that
span multiple existing owners. It is not a global router and not an execution
owner.

## Candidate Files

- `paishu-engineering-delivery-system/SKILL.md`
- `paishu-engineering-delivery-system/agents/openai.yaml`
- `paishu-engineering-delivery-system/contracts/engineering-delivery-registry.source.json`
- `paishu-engineering-delivery-system/generated/engineering-delivery-registry-v1.json`
- `paishu-engineering-delivery-system/contracts/engineering-delivery-handoff-v1.schema.json`
- `paishu-engineering-delivery-system/examples/engineering-delivery-handoff.valid.json`
- `paishu-engineering-delivery-system/scripts/validate_engineering_delivery_system.py`
- `paishu-engineering-delivery-system/tests/test_engineering_delivery_system.py`
- `paishu-engineering-delivery-system/reports/A2-readiness-report.json`
- `plans/A2-staging-plan.json`

## Boundary

This candidate may classify engineering ownership, validate handoff packets,
surface cross-owner conflicts, and require verification gates. It may not select
itself as final owner, trigger implicitly, authorize A3/A4 actions, run provider
adapters, deploy, commit, push, delete, migrate production data, change
permissions, or bypass CEO/Cleaner/Governance Master.

## A2 Validation

Current local validation passes:

```bash
python3 scripts/validate_engineering_delivery_system.py validate-candidate
python3 -B -m unittest discover -s tests
python3 scripts/validate_skill_domain_system_eval.py \
  --matrix 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/skill-domain-system-matrix.json \
  --eval 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/engineering-delivery-frozen-eval-v1.json
python3 scripts/audit_portable_runtime.py
```

The readiness report is
`paishu-engineering-delivery-system/reports/A2-readiness-report.json`.

