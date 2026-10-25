---
name: rollback-trigger-ledger
description: Use when a launch or scale decision is planned or already active and a team needs precommitted observable pause or rollback triggers. Do not use to decide whether an uncertain idea deserves its first pilot or to summarize source material.
---

# Rollback Trigger Ledger

## R — source anchor

The source requires metric, threshold, evidence source, and pause owner before scale, and forbids silently renaming a red signal. Evidence: `[S6]`–`[S8]`; see [source-evidence.md](references/source-evidence.md).

## I — interpretation

Post-launch teams are vulnerable to motivated reinterpretation. A trigger works only when its observable fields and decision owner are fixed before adverse evidence appears.

## A1 — prior application

- A library paused kiosk expansion after verified accessibility incidents crossed the predeclared weekly threshold, then restarted after two clean weeks `[S7]`.
- A warehouse could not act on “monitor quality closely” because it lacked a metric, threshold, source, and owner `[S8]`.

## A2 — future trigger

Use for “rollback criteria,” “pause threshold,” “post-launch red lines,” or “who stops the rollout.” If the team has not yet tested uncertain demand or feasibility, select `probe-before-scale`. Do not invoke for a source summary.

## E — execution

1. Name the active or planned scaled change and the failure mode that should force review.
2. Record a measurable signal, threshold, evidence source, observation window, and named pause owner.
3. Define `green`, `review`, and `pause` states without changing historical readings.
4. Record recovery conditions and who may restart.
5. At each check, bind the evidence snapshot and assign the state. A crossed pause threshold cannot be relabeled without a new governed decision.

Completion evidence includes a trigger ledger, source snapshot, current state, owner, and next check. Stop before any production rollback, account change, deletion, or external mutation that lacks separate authorization.

## B — boundary

This is a decision-support ledger, not permission to alter production. It is not useful when monitoring lacks an observable source, the trigger cannot be tied to an owner, or consequences demand a regulated safety process.
