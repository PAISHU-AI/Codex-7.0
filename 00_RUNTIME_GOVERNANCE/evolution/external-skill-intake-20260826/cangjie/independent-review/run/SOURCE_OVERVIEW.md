# Whole-source comprehension

## Thesis

Separate two uncertainty problems: test demand or feasibility with a reversible pre-scale probe, then govern scaled execution with precommitted rollback signals.

## Structure

1. `[S1]` defines the planning problem.
2. `[S2]` defines two independent threshold crossings.
3. `[S3]` and `[S4]` apply the probe to unrelated domains.
4. `[S5]` supplies a transfer failure.
5. `[S6]` distinguishes pre-scale evidence from post-launch governance.
6. `[S7]` applies rollback governance.
7. `[S8]` gives a negative example and generic non-methods.

## Claims and evidence chain

- A reversible probe should precede irreversible scale: `[S1]`, applied in `[S3]` and `[S4]`.
- Two independent windows reduce single-event noise: `[S2]`, demonstrated in `[S3]` and `[S4]`, bounded by `[S5]`.
- A rollback signal needs metric, threshold, source, and owner: `[S6]`, applied in `[S7]`, contradicted in `[S8]`.
- Generic reminders without a mechanism should not become Skills: `[S8]`.

## Terminology

- `reversible probe`: a bounded, low-commitment test before scale.
- `independent window`: an observation period not driven by the same exceptional cause.
- `rollback signal`: a predeclared metric and threshold that forces review after launch.

## Limitations

- The source is synthetic and tiny; it proves pipeline mechanics, not long-source context management.
- The rollback method has one positive case and one negative case, so its independent-support gate relies on rule-plus-case contexts and is weaker than the probe method.
- No empirical claim establishes that two windows are statistically sufficient for every domain.

## Non-binding output estimate

Two candidate Skills, one rejected generic candidate, five logical lane ledgers.
