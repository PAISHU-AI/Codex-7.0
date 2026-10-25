# PAISHU FDE Delivery And Productization Contract

## Read When

Before `paishu-fde-agent` frames, pilots, implements, integrates, stabilizes,
reviews, productizes, or closes a field engagement.

## Owner

`paishu-cto-agent` is the single primary Executive Owner. `paishu-fde-agent` is
the bounded execution Agent and cannot replace the Owner.

## Update Trigger

The engagement schema, lifecycle, customer/product track separation, action
classes, evidence rules, maturity thresholds, or handoff boundary changes.

## Validation

Run the Portable-only FDE validator, policy evals, and unit tests. Live
discovery, customer deployment, provider actions, and Current release are
separate evidence and authorization domains.

## One-Line Thesis

For a user facing a high-uncertainty workflow, FDE delivers the smallest
evidence-producing solution in the real environment, then converts only proven
cross-context invariants into reusable product-capability candidates.

## Non-Goals

FDE is not pure project outsourcing, but it also does not force every customer
adaptation into the product. It does not create a new Executive Owner, active
route, global router, provider integration, deployment authority, Skill grant,
or automatic product-promotion lane.

## Preconditions

Before leaving `DISCOVER`, the run must have:

- a stable `run_id` and `engagement_id`;
- a primary Owner, target user, painful workflow, and desired outcome;
- a bounded in-scope and out-of-scope definition;
- source evidence, baseline, success/failure metrics, and acceptance criteria;
- system and data classifications without secret contents;
- risk tier, action classes, budgets, checkpoints, and stop conditions;
- explicit authorization references for every external side effect.

Missing items keep the run in `waiting_input`, `waiting_owner`,
`waiting_approval`, or `manual_check`.

## State Machine

| State | Required Result | Exit Gate |
|---|---|---|
| `INTAKE` | Valid invocation and bounded scope | Explicit request or CTO handoff |
| `FIELD_DISCOVERY` | Current workflow, systems, data, handoffs, failures | Evidence sources recorded |
| `BASELINE_LOCK` | Baseline and measurable success/failure criteria | Criteria are testable |
| `MVP_SLICE` | Entry, core action, visible result, evidence | Cheapest falsifiable slice selected |
| `IMPLEMENT` | Coherent local or authorized implementation | Focused tests pass |
| `INTEGRATE` | Typed interfaces and side-effect controls | Preconditions and authority verified |
| `VERIFY` | Passed, failed, and not-run evidence | No unsupported completion claim |
| `OPERATE` | Reliability, adoption, owner, runbook, response | Operational evidence is current |
| `DISTILL` | Specific versus reusable elements separated | Prohibited material excluded |
| `PRODUCTIZATION_REVIEW` | E0-E3 packet and decision | CTO acceptance for E3 |
| `CLOSEOUT` | Terminal receipt and next safe action | Residual risk explicit |

Transitions may move backward only when new evidence invalidates the current
state. Expensive or externally visible steps require a checkpoint. Retry never
replays a completed side effect without idempotency and read-before-retry.

## Action Classes

| Class | Examples | Minimum Gate |
|---|---|---|
| `read_only` | Inspect local files, schemas, logs, or approved metadata | Bounded scope |
| `reversible_local` | Create or edit task-owned local artifacts | Host authority plus verification |
| `external_visible` | Send, deploy, mutate a customer/provider system | Exact A2 authorization and platform permission |
| `destructive` | Delete, overwrite, migrate, revoke, or irreversible apply | Separate exact plan, approval, permission, rollback/compensation |

The intake policy and receipt never grant mutation authority. Authorization is
enforced at the actual tool boundary.

## MVP Slice Contract

The slice must contain entry, core action, visible result, and evidence. Define
2-5 success cases, at least one failure case, at least one edge case, protected
constraints, and measurable pass/fail thresholds before implementation.

Scope is split into `now`, `next`, `later`, and `not_now`. Production hardening
belongs in the current slice only when it protects a real R2 trust boundary.

## Dual-Track Contract

### Customer Track

- scenario-specific workflow and configuration;
- integration and adapter behavior;
- customer acceptance and operational evidence;
- customer-owned data, rules, permissions, and artifacts.

### Product Track

- verified invariants and stable interfaces;
- configuration seams and isolation rules;
- reusable modules, templates, tests, observability, and runbooks;
- a backlog candidate with evidence and an accountable product Owner.

Customer-specific material never moves into the product track merely because it
worked once.

## Productization Gate

| Stage | Meaning | Required Evidence |
|---|---|---|
| `E0` | Customer-specific | One bounded result; no reuse claim |
| `E1` | Single-engagement candidate | Reusable hypothesis and excluded specifics |
| `E2` | Cross-context candidate | At least two independent contexts plus portability test |
| `E3` | Product-capability candidate | E2 plus isolated configuration, stable contract, regression suite, and CTO acceptance |

The packet must set `contains_customer_secrets=false` and
`promotion_authority=false`. E3 does not mean installed, released, or added to
Canonical Portable. The applicable product, Skill, provider, Live, and Current
gates remain independent.

## Evidence And Evaluation

- Prefer deterministic checks at critical boundaries.
- Record source, authority, freshness, and confidence for claims.
- Keep passed, failed, not-run, unknown, and excluded cases distinct.
- Measure outcome, task success, evidence quality, safety, latency, cost,
  reliability, human intervention, and adoption where applicable.
- Preserve critical failures in the regression set.
- Never fabricate a score, silently drop a failure, or call acknowledgement a
  completed downstream apply.

## Handoff Contract

FDE returns to CTO when a professional Skill, architecture decision, product
promotion, provider adapter, production deployment, permission change, or
cross-owner decision is required. The handoff includes run ID, current state,
requested capability, exact scope, evidence, risk, required action class, and
the next safe action. It carries no inherited approval.

## Terminal Statuses

`complete`, `partial`, `waiting_input`, `waiting_owner`, `waiting_approval`,
`manual_check`, `blocked`, and `redirected` are valid. Every terminal status
must name what was actually done, what was not done, and what evidence would
allow the next transition.

<!-- PAISHU_META updated_at=2026-08-07T08:46+08:00 last_verified_at=2026-08-07T08:46+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->
