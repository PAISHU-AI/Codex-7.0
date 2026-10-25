# E03 · Bounded-Edit — Change ≤4 Rules ("Weight Update")

> **Analogy**: weight update with a small learning rate. A big step makes the gate unable to attribute the change.

## §1 · Position
The mutation engine. Turns candidate directions into actual structured edits to the doc. Used standalone in EDIT mode.

## §2 · Responsibilities
1. Select **≤4** of E02's directions for this round. Apply a soft decay: later rounds prefer 1–2.
2. Realize each as one of three structured ops: **add** a rule / **delete** a dead or harmful rule / **replace** an imprecise rule.
3. Keep each rule operational and tight; do not pad with content the model already knows (AP-07).
4. Produce a single candidate doc Sₜ₊₁ plus a diff list (stable edit ID, op, old, new, the failure it targets). Record source and candidate SHA-256 plus artifact paths before gating.

## §3 · I/O Contract
- **Input**: ≤4 candidate directions (E02) + current doc Sₜ.
- **Output**: immutable candidate artifact + source/candidate hashes + structured diff + per-edit expected effect for the gate to check.

## §4 · Anti-Patterns Bound
- **AP-01** (unbounded rewrite): hard cap of 4 ops; reject "rewrite the whole thing".
- **AP-07** (bloat): no model-prior basics; every added line must be differential.

## §5 · Failure Modes
- Edits that conflict with E05 protected rules → forbidden; flag and drop.
- Two edits targeting the same failure → keep the simpler; the gate can't separate entangled changes.

## §6 · Handoff
Pass Sₜ₊₁ + diff to **E04 Validation-Gate**.

---

## 📍 Next-Read
| Context | Next |
|---------|------|
| Edits ready, gate them | → `e04-validation-gate.md` |
| Log format | → `../schemas/optimization-log.schema.md` |

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
