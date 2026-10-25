---
name: business-format-strategy-workbench
description: >-
  Build evidence-bounded business-format profiles, conditional comparisons,
  strategic hypotheses, and validation experiments across retail, food service,
  ecommerce, travel/experiences, services, and health. Use only when explicitly
  requested for business-format strategy work. PUBLIC_RESEARCH stops at public
  evidence outputs; INTERNAL_DECISION fails closed without authorized E4 metrics.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
  activation: "explicit-only"
  owner_agent: "paihang-coo-agent"
---

# Business Format Strategy Workbench

Use this Skill only after the user explicitly asks for an evidence-led business-format strategy analysis. This Skill is a workbench, not a profitability oracle, medical adviser, legal adviser, or automatic format recommender.

The controlled definition remains in the separate `business-format-concept-kb` source asset. Preserve its core distinction: value-chain position says where value moves; business format says how customers, offering, operation, service, transaction, fulfillment, and space/channel combine.

## Select exactly one mode

### PUBLIC_RESEARCH

Use E0-E3 only. The strongest permitted outputs are:

1. `format_profile`;
2. `conditional_comparison`;
3. `strategic_hypothesis`;
4. `validation_experiment`;
5. `conflicts_and_unknowns`.

Never convert public evidence into an internal decision, profitability promise, automatic “best format”, causal claim, medical advice, or legal/policy judgment.

### INTERNAL_DECISION

Require authorized E4 raw internal metrics that directly answer the decision. If E4 is absent, incomparable, stale, unauthorized, or contains prohibited personal health data, return:

```text
status: WAITING_E4
decision: withheld
required_data: [metrics, definitions, period, sample, permission]
safe_output: [public profile, conditional hypothesis, validation experiment]
```

No other output may masquerade as a decision.

## Evidence levels

- `E0`: synthetic teaching or boundary case.
- `E1`: official classification, standard, or registration.
- `E2`: company formal disclosure; proves only what that company disclosed for the bound line, place, and time.
- `E3`: comparable multi-source, multi-period public evidence.
- `E4`: authorized internal original metrics with definitions, period, sample, permissions, and quality checks.

Evidence level is not a truth score. Company statements are not independent outcome validation.

## Deterministic workflow

1. Bind company/object, business line, geography, period, question, and selected mode.
2. Read [Mode and evidence gates](references/mode-and-evidence-gates.md).
3. Separate chain position from business format using the controlled definition.
4. Register every evidence item using [Case schema](references/case-schema.md).
5. For an external example, read only the relevant entry in [Public case corpus](references/public-case-corpus.json) and its source in [Source registry](references/source-registry.json).
6. For health, always read [Health boundary](references/healthcare-boundary.md).
7. Emit only the selected mode’s allowed output and list conflicts and unknowns.
8. Before a completion claim, apply [Evaluation cases](references/evaluation-cases.md) and run `python3 -B scripts/validate_workbench.py`.

## Output contract

```text
mode: PUBLIC_RESEARCH | INTERNAL_DECISION
scope: company / business_line / geography / period
evidence: IDs + E-level + allowed use
format_profile: customer / offering / operation / service / transaction / fulfillment / space-channel
chain_position: separate axis or unknown
comparison: conditional or not-comparable
hypothesis: falsifiable, never causal fact
experiment: metric / sample / window / stop / disconfirming signal
decision: withheld unless valid E4 exists
conflicts_and_unknowns: explicit
```

## Six-industry boundary

The corpus contains exactly two E2 engineering examples for each of retail, food service, ecommerce, travel/experiences, services, and health. Examples are not recommendations or performance rankings.

Health splits into medical services, pharmacy retail/fulfillment, and internet healthcare/health management. Public cases contain business-format facts only. Never ingest or expose identifiable health data, diagnose, recommend care or medicine, claim clinical effectiveness, or decide compliance.

## Non-negotiable prohibitions

- No profitability or return promise.
- No automatic best-format recommendation.
- No causal inference from coexistence, timing, or company narrative.
- No medical advice, diagnosis, prescription, clinical claim, or personal health data.
- No legal or policy judgment; mark it for independent review.
- No filling unknown fields with industry common sense.
- No treating upstream/midstream/downstream as formats.
- No remote write, provider login, install, publish, or runtime mutation.

## Quality gate

- Is the mode explicit?
- Is every claim bound to object, line, geography, time, source, and level?
- Does PUBLIC_RESEARCH stop before a decision?
- Does INTERNAL_DECISION fail closed without E4?
- Are company disclosures treated as E2, not independent causality proof?
- Are health privacy and medical boundaries intact?
- Are conflicts and unknowns visible?

📍 Navigation: read only the references required by the selected mode and industry.

↩ Back: root entry; no parent document.
