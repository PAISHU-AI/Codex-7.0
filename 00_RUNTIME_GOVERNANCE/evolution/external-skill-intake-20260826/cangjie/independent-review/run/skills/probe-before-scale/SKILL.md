---
name: probe-before-scale
description: Use when a team is considering an irreversible expansion or commitment, current evidence is uncertain, and a bounded reversible pilot can test a leading signal. Do not use for monitoring an already scaled launch or for summarizing source material.
---

# Probe Before Scale

## R — source anchor

The source separates a complete plan from evidence and requires a reversible test before irreversible scale. Evidence: `[S1]`–`[S5]`; see [source-evidence.md](references/source-evidence.md).

## I — interpretation

Make the scale decision falsifiable before testing. One good observation may be noise, and two observations are still one if the same exceptional cause drives both.

## A1 — prior application

- A garden rented a small pump during two dry weekends and checked moisture recovery plus water use before purchasing `[S3]`.
- A café tested a movable counter during unrelated lunch periods and checked wait time plus errors before renovation `[S4]`.
- A holiday-only ticket test stayed inconclusive because the exceptional event destroyed transferability `[S5]`.

## A2 — future trigger

Use for “pilot before rollout,” “test demand before expanding,” “prove feasibility before committing,” or similar pre-scale uncertainty. If scale already happened and the issue is monitoring or rollback, select `rollback-trigger-ledger`. If the user only wants a summary, do not invoke this Skill.

## E — execution

1. Name the irreversible commitment and the uncertainty that could change it.
2. Define the smallest reversible probe and its protected scope.
3. Before running it, record one leading signal, threshold, observation window, guardrail, and evidence source.
4. Run or plan two causally independent windows. State why they are independent.
5. Return exactly one decision: `scale`, `revise_probe`, `stop`, or `inconclusive`.
6. `scale` requires both windows to cross the threshold without breaking a guardrail. Shared-cause windows count once.

Completion evidence includes the predeclared measurement contract, two window records, independence reasoning, and decision. Stop when the probe would require unauthorized cost, access, production change, or user data.

## B — boundary

This method does not establish statistical significance, authorize a production launch, or replace safety/compliance review. It is inappropriate when a small probe cannot safely represent the commitment, consequences are irreversible even at pilot scale, or evidence already resolves the decision.
