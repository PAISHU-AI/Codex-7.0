# Repeated Work And Skill Evolution Contract

Read for `SKILL_FACTORY`. This mode observes repeated work, decides the right
asset class, and executes the complete Agent-owned Skill Factory. It does not
turn this Agent into a Skill, dispatch another Skill as the factory owner, or
install unreviewed code.

## Redacted Repetition Evidence

Only structured fingerprints may enter `scripts/repetition_store.py`:

- slug-like goal class and output type;
- ordered slug-like workflow steps and owner capabilities;
- observable validation status and optional failure category;
- independent run ID, UTC observation time, and SHA-256 source reference;
- `sensitive_data_included: false`.

Never store raw conversation text, prompt text, attachments, customer/user
identity, email, phone, credentials, absolute paths, hidden instructions, terminal
logs, source content, or private tool output. The database is a PAISHU-owned
derived index, not a conversation archive.

A candidate needs at least three supported occurrences across at least two
independent runs. Counts are necessary but not sufficient.
The threshold is always at least two independent runs; one run can never qualify.

## Asset Decision

Search current Skills and owners by capability, not wording, then choose one:

- `extend-existing`: a bounded improvement belongs to an existing owner;
- `new-skill`: distinct repeatable capability with a narrow trigger;
- `knowledge-only`: facts, SOP, evidence, or examples belong in knowledge;
- `automation-only`: deterministic implementation belongs in scripts/automation;
- `reject`: duplicate, unstable, unsafe, sensitive, low-value, or unmeasurable.

Prefer extend-existing and knowledge/automation assets over parallel Skills.

## Frozen Evaluation

Before editing, freeze task IDs, train/tuning/held-out split, positive/negative/
adversarial cases, deterministic scoring, baseline hash, candidate hash, harness
assumptions, protected metrics, minimum effect, critical cases, and stop condition.

New complex Skills need at least six forward cases and three negative controls.
Existing improvement requires at most four rule-level edits per round, strict held-out gain greater than the frozen minimum effect, no protected-metric
regression, no new critical failure, a rejected-edit log, a three-gated-round
held-out reuse limit, and an explicit stop condition. Ties, noise-level gains,
incomplete evidence, changed scoring, or inconclusive variance are rejects. Use
the Agent-owned `scripts/skill_factory.py`; no professional Skill is a runtime
owner or dependency inside `CEO_SCOPE_V1`.

## Promotion Gates

Required applicable gates, in order:

1. Agent-owned `scripts/skill_factory.py validate-folder` structure validation;
2. strict frontmatter, concise progressive disclosure, and focused tests;
3. positive, negative, adversarial, and held-out evaluation;
4. lifecycle and security scan;
5. source review and execution-tier verification;
6. compatibility-index and sole-route verification;
7. canonical Portable audit;
8. exact Portable-to-Live mirror and byte parity;
9. fresh-session registry/discovery check;
10. package/profile/release validation after pre-existing blockers close.

The final candidate packet uses
`paishu-ceo-agent/skill-factory-candidate-v1` and is validated by
`scripts/skill_factory.py validate-candidate`. It binds redacted repetition
evidence, source/candidate/evaluation hashes, the frozen case counts and scores,
bounded edits, rejected-edit memory, protected metrics, critical cases, stop
condition, every promotion gate, and `runtime_skill_dispatch: false`.

Default generated Skills to explicit-only. Implicit routing, active owner behavior,
router/role/prompt changes, executable code, external dependencies, network/MCP/
Plugin behavior, authentication, remote writes, deletion, permissions, automation,
or background persistence are never automatic promotions.

## Approved Safe Promotion

Inside a host-routed or explicitly invoked `SKILL_FACTORY` run, a user-approved A3 plan may
authorize automatic completion of one narrowly bound promotion only when the
candidate is PAISHU-owned, local-only, dependency-free, code-free, binary-free,
network-free, authentication-free, explicit-only, and every frozen promotion gate
passes. The approved plan must bind candidate hash, canonical Portable target,
Live mirror target, pre-hashes, validation set, and cleanup scope. The same run may
then promote Portable first, mirror the exact reviewed bytes to Live, verify parity,
and report fresh-session discovery.

Any executable code, external dependency, network/MCP/Plugin action, broad trigger,
existing active Skill behavior change, router/role/prompt/AGENTS/policy change,
permission expansion, remote action, delete/overwrite outside the bound targets,
or failed/inconclusive gate stops at Candidate or requires a new A3/A4 approval.
Automatic completion never means background installation.

The Agent, its TOML, runtime contract, validators, repetition thresholds, approval
policy, and route policy are protected from self-modification in a candidate
transaction. Two rejected rounds trip the circuit breaker. Installation on disk is
not discovery; report restart/new-session requirements until a fresh registry
surface verifies the candidate.
