# Mode and evidence gates

## PUBLIC_RESEARCH

Accept E0-E3. Output only profile, conditional comparison, falsifiable hypothesis, validation experiment, conflicts, and unknowns. If the source cannot be located or the claim exceeds its allowed use, return `WAITING_EVIDENCE`.

E2 is a company’s formal disclosure. It supports the disclosed operating shape for the bound company, line, place, and period. It does not independently prove effectiveness or causality. E3 requires genuinely comparable sources and periods; a pile of incompatible E2 documents is not E3.

## INTERNAL_DECISION

Require E4 for the exact decision. E4 must include metric definition, owner, permission, period, sample, quality status, and decision threshold. Useful examples include line-level revenue, gross/contribution margin, acquisition, retention/repeat, conversion, fulfillment cost, service time, capacity use, refund/complaint, and cash-cycle metrics.

If E4 is missing or invalid, return `WAITING_E4` and withhold the decision. Public evidence may still support a safe hypothesis and experiment.

## Universal stop rules

Stop on scope ambiguity, unavailable source, unresolved material conflict, prohibited personal health data, medical advice, requested legal/policy judgment, profitability promise, automatic best-format selection, or causal inference unsupported by design.

📍 Next: [Case schema](case-schema.md)

↩ Back: [Skill root](../SKILL.md)
