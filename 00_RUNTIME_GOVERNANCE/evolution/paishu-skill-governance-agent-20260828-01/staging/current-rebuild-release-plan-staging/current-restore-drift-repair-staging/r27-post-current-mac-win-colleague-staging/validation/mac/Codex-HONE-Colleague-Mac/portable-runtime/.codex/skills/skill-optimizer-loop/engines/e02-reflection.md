# E02 · Reflection — Diagnose Failure Patterns ("Gradient")

> **Analogy**: gradient. Don't just see *that* it failed — work out *why*, and in which direction the doc should move.

## §1 · Position
The thinking engine. Converts raw failures into a small set of concrete, testable edit directions. Used standalone in DIAGNOSE mode.

## §2 · Responsibilities
1. Cluster failures by symptom tag; rank clusters by frequency × score-impact.
2. For each top cluster, ask: what *rule*, if present, would have prevented this class of failure?
3. Consult the **rejected-edit log** (from prior rounds) so you never re-propose a direction already gated out (AP-04).
4. Express each direction as a candidate rule that is **operational** — names an action/condition, not an exhortation (AP-02).
5. Cap proposals so the next edit stays bounded (feed ≤ 4 to E03).

## §3 · I/O Contract
- **Input**: rollout record (E01) + rejected-edit log (E04 history).
- **Output**: ranked failure-pattern report + ≤4 candidate edit directions, each with the failure evidence it addresses.

## §4 · Anti-Patterns Bound
- **AP-02** (vague rules): every direction must be operational ("write static values, don't rely on auto-recalc"), not "be careful with Excel".
- **AP-04** (lost memory): must read the rejected-edit log first.

## §5 · Failure Modes
- Over-diagnosing: proposing a rule for a one-off failure. Require a cluster (≥2 instances) before proposing.
- Hindsight rules that only fit the train set → E04's held-out gate will catch it; flag suspicion here.

## §6 · Handoff
Pass the candidate directions to **E03 Bounded-Edit**.

---

## 📍 Next-Read
| Context | Next |
|---------|------|
| Have directions, make edits | → `e03-bounded-edit.md` |
| Want detectors for vague rules | → `../shared/anti-patterns.md` |

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
