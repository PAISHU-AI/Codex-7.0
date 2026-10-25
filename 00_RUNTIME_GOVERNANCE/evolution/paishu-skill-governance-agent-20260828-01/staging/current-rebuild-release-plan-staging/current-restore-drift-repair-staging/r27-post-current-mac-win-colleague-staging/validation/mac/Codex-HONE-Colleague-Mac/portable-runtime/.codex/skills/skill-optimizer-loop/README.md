# skill-optimizer-loop

Optimize a Skill / agent-instruction doc the way SkillOpt trains a neural net: treat the doc as the only trainable weight and run **rollout → reflection → bounded edit → validation gate → meta review**.

## Why
Hand-written agent docs are guesses you never get to correct. This loop makes the doc *learnable*: every rule earns its place by surviving a held-out check.

## Iron rule
No edit is accepted without (1) a frozen scoring/evaluation manifest, (2) strict held-out improvement above `minimum_effect`, and (3) zero protected-metric or critical-task regressions. Ties and inconclusive gains reject.

## Modes
FULL-LOOP · DIAGNOSE · EDIT · GATE · QUICK — see `SKILL.md`.

## Limit
Needs a task with an automatable/reliable score. Open-ended tasks → QUICK heuristics only (AP-08).

## Structure
`engines/` E01–E05 · `references/` theory + router · `shared/` anti-patterns + packaging · `checklists/` final gate · `schemas/` log format · `scripts/` machine validator · `tests/` regression tests · `examples/` worked case and fixtures.

Forged from the SkillOpt methodology via skill-forge (M1).

## 📍 Next-Read
| Context | Next |
|---------|------|
| Understand routing + modes | → `SKILL.md` |
| Learn the method + limits | → `references/methodology.md` |

---
**<UserName>** | Copyright © 2026 by <UserName>. All rights reserved.
